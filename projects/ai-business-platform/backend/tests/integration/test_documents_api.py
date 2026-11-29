import io
import uuid

import pytest
from sqlalchemy import select

from app.core.security import hash_password
from app.modules.auth.models import Role
from app.modules.users.models import User

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]

PASSWORD = "S3cure-password!"
DOCS = "/api/v1/documents"


def pdf(tag: str = "a") -> bytes:
    return f"%PDF-1.4\n% {tag}\n".encode()


async def make_user(session, email: str, role: str) -> User:
    role_obj = (await session.execute(select(Role).where(Role.name == role))).scalar_one()
    user = User(email=email, password_hash=hash_password(PASSWORD), full_name=email.split("@")[0])
    user.roles.append(role_obj)
    session.add(user)
    await session.commit()
    return user


async def headers(client, user: User) -> dict[str, str]:
    r = await client.post("/api/v1/auth/login", json={"email": user.email, "password": PASSWORD})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


async def upload(client, hdrs, name="invoice.pdf", data=None, **form):
    return await client.post(
        DOCS,
        headers=hdrs,
        files={"file": (name, io.BytesIO(data if data is not None else pdf()), "application/pdf")},
        data=form,
    )


@pytest.fixture
async def sales(api_client, session):
    user = await make_user(session, "sales@example.com", "sales")
    return user, await headers(api_client, user)


@pytest.fixture
async def other_sales(api_client, session):
    user = await make_user(session, "sales2@example.com", "sales")
    return user, await headers(api_client, user)


@pytest.fixture
async def employee(api_client, session):
    user = await make_user(session, "emp@example.com", "employee")
    return user, await headers(api_client, user)


@pytest.fixture
async def manager(api_client, session):
    user = await make_user(session, "mgr@example.com", "manager")
    return user, await headers(api_client, user)


# --- upload ----------------------------------------------------------------------------


async def test_upload_stores_file_and_metadata(api_client, sales, tmp_path):
    response = await upload(api_client, sales[1], category="invoice")

    assert response.status_code == 201
    body = response.json()
    assert body["filename"] == "invoice.pdf"
    assert body["mime_type"] == "application/pdf"
    assert body["visibility"] == "private"
    assert body["category"] == "invoice"
    assert body["owner_id"] == str(sales[0].id)
    assert len(body["sha256"]) == 64
    assert "storage_path" not in body  # internal detail never exposed


async def test_upload_requires_authentication_and_permission(api_client, employee):
    anonymous = await api_client.post(DOCS, files={"file": ("a.pdf", pdf())})
    forbidden = await upload(api_client, employee[1])  # employee lacks document:upload

    assert anonymous.status_code == 401
    assert forbidden.status_code == 403


async def test_upload_rejects_wrong_type_and_mismatched_content(api_client, sales):
    exe = await upload(api_client, sales[1], name="run.exe", data=b"MZ...")
    fake = await upload(api_client, sales[1], name="fake.pdf", data=b"<html></html>")

    assert exe.status_code == 415 and fake.status_code == 415


async def test_upload_rejects_empty_file(api_client, sales):
    response = await upload(api_client, sales[1], data=b"")

    assert response.status_code == 400


async def test_upload_rejects_oversized_file(api_client, sales):
    limit = api_client.app.state.settings.max_upload_bytes
    response = await upload(api_client, sales[1], data=b"%PDF-" + b"x" * limit)

    assert response.status_code == 413


async def test_duplicate_upload_by_same_owner_is_conflict(api_client, sales):
    first = await upload(api_client, sales[1])

    second = await upload(api_client, sales[1], name="renamed.pdf")

    assert second.status_code == 409
    assert second.json()["error"]["details"]["document_id"] == first.json()["id"]


async def test_same_file_by_a_different_user_is_allowed(api_client, sales, other_sales):
    assert (await upload(api_client, sales[1])).status_code == 201
    assert (await upload(api_client, other_sales[1])).status_code == 201


async def test_deleted_document_can_be_uploaded_again(api_client, manager):
    first = await upload(api_client, manager[1])
    await api_client.delete(f"{DOCS}/{first.json()['id']}", headers=manager[1])

    assert (await upload(api_client, manager[1])).status_code == 201


async def test_hostile_filename_is_reduced_to_basename(api_client, sales):
    response = await upload(api_client, sales[1], name="../../evil.pdf")

    assert response.json()["filename"] == "evil.pdf"


# --- visibility ------------------------------------------------------------------------


async def test_private_document_is_invisible_to_others_even_by_id(api_client, sales, other_sales):
    doc_id = (await upload(api_client, sales[1])).json()["id"]

    assert (await api_client.get(f"{DOCS}/{doc_id}", headers=sales[1])).status_code == 200
    other = await api_client.get(f"{DOCS}/{doc_id}", headers=other_sales[1])
    assert other.status_code == 404  # not 403: existence is not revealed
    assert (await api_client.get(f"{DOCS}/{doc_id}/download", headers=other_sales[1])).status_code == 404
    listed = await api_client.get(DOCS, headers=other_sales[1])
    assert listed.json()["total"] == 0


async def test_company_visibility_is_readable_by_everyone_with_read_permission(api_client, sales, employee):
    doc_id = (await upload(api_client, sales[1], visibility="company")).json()["id"]

    assert (await api_client.get(f"{DOCS}/{doc_id}", headers=employee[1])).status_code == 200


async def test_role_visibility_limits_to_that_role(api_client, sales, employee, other_sales):
    doc_id = (await upload(api_client, sales[1])).json()["id"]
    patch = await api_client.patch(
        f"{DOCS}/{doc_id}", json={"visibility": "role", "roles": ["sales"]}, headers=sales[1]
    )

    assert patch.status_code == 200 and patch.json()["roles"] == ["sales"]
    assert (await api_client.get(f"{DOCS}/{doc_id}", headers=other_sales[1])).status_code == 200
    assert (await api_client.get(f"{DOCS}/{doc_id}", headers=employee[1])).status_code == 404


async def test_role_visibility_needs_roles_and_known_names(api_client, sales):
    doc_id = (await upload(api_client, sales[1])).json()["id"]

    missing = await api_client.patch(f"{DOCS}/{doc_id}", json={"visibility": "role"}, headers=sales[1])
    unknown = await api_client.patch(
        f"{DOCS}/{doc_id}", json={"visibility": "role", "roles": ["wizard"]}, headers=sales[1]
    )

    assert missing.status_code == 400 and unknown.status_code == 400


async def test_switching_back_to_private_clears_roles(api_client, sales):
    doc_id = (await upload(api_client, sales[1])).json()["id"]
    await api_client.patch(f"{DOCS}/{doc_id}", json={"visibility": "role", "roles": ["sales"]}, headers=sales[1])

    back = await api_client.patch(f"{DOCS}/{doc_id}", json={"visibility": "private"}, headers=sales[1])

    assert back.json()["visibility"] == "private" and back.json()["roles"] == []


async def test_manager_with_document_manage_sees_everything(api_client, sales, manager):
    doc_id = (await upload(api_client, sales[1])).json()["id"]

    assert (await api_client.get(f"{DOCS}/{doc_id}", headers=manager[1])).status_code == 200


async def test_only_owner_or_manager_can_change_visible_documents(api_client, sales, other_sales):
    doc_id = (await upload(api_client, sales[1], visibility="company")).json()["id"]

    response = await api_client.patch(f"{DOCS}/{doc_id}", json={"category": "x"}, headers=other_sales[1])

    assert response.status_code == 403  # visible to them, but not theirs


# --- download, list, delete ------------------------------------------------------------


async def test_download_returns_the_original_bytes(api_client, sales):
    content = pdf("download-me")
    doc_id = (await upload(api_client, sales[1], data=content)).json()["id"]

    response = await api_client.get(f"{DOCS}/{doc_id}/download", headers=sales[1])

    assert response.status_code == 200
    assert response.content == content
    assert response.headers["content-type"] == "application/pdf"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert 'filename="invoice.pdf"' in response.headers["content-disposition"]


async def test_list_filters_by_category_and_paginates(api_client, sales):
    for i in range(3):
        await upload(api_client, sales[1], name=f"f{i}.pdf", data=pdf(str(i)), category="invoice" if i < 2 else "contract")

    invoices = await api_client.get(DOCS, params={"category": "invoice"}, headers=sales[1])
    page = await api_client.get(DOCS, params={"limit": 2, "offset": 0}, headers=sales[1])

    assert invoices.json()["total"] == 2
    assert page.json()["total"] == 3 and len(page.json()["items"]) == 2
    assert (await api_client.get(DOCS, params={"limit": 101}, headers=sales[1])).status_code == 422


async def test_delete_requires_permission_and_hides_the_document(api_client, sales, manager):
    doc_id = (await upload(api_client, manager[1])).json()["id"]

    assert (await api_client.delete(f"{DOCS}/{doc_id}", headers=sales[1])).status_code == 403
    assert (await api_client.delete(f"{DOCS}/{doc_id}", headers=manager[1])).status_code == 204
    assert (await api_client.get(f"{DOCS}/{doc_id}", headers=manager[1])).status_code == 404
    assert (await api_client.delete(f"{DOCS}/{doc_id}", headers=manager[1])).status_code == 404


async def test_malformed_id_is_422_and_unknown_is_404(api_client, sales):
    assert (await api_client.get(f"{DOCS}/nope", headers=sales[1])).status_code == 422
    assert (await api_client.get(f"{DOCS}/{uuid.uuid4()}", headers=sales[1])).status_code == 404
