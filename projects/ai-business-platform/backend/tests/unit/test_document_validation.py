import io
import zipfile

import pytest

from app.core.exceptions import BadRequestError, UnsupportedMediaTypeError
from app.modules.documents.validation import clean_filename, validate_upload

PDF = b"%PDF-1.4\n%fake"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 10
JPG = b"\xff\xd8\xff\xe0" + b"\x00" * 10


def _docx() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr("word/document.xml", "<w:document/>")
    return buffer.getvalue()


@pytest.mark.parametrize(
    ("name", "data", "mime"),
    [
        ("invoice.pdf", PDF, "application/pdf"),
        ("scan.PNG", PNG, "image/png"),
        ("photo.jpg", JPG, "image/jpeg"),
        ("photo.jpeg", JPG, "image/jpeg"),
        ("notes.txt", "Xin chào".encode(), "text/plain"),
        ("contract.docx", _docx(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
    ],
)
def test_valid_files_are_accepted(name, data, mime):
    clean, detected_mime, suffix = validate_upload(name, data)

    assert clean == name
    assert detected_mime == mime
    assert suffix == name[name.rfind(".") :].lower()


@pytest.mark.parametrize("name", ["malware.exe", "page.html", "archive.zip", "noextension", "x.pdf.exe"])
def test_unknown_extensions_are_rejected(name):
    with pytest.raises(UnsupportedMediaTypeError):
        validate_upload(name, PDF)


@pytest.mark.parametrize(
    ("name", "data"),
    [
        ("fake.pdf", b"<html>not a pdf</html>"),
        ("fake.png", PDF),
        ("fake.jpg", PNG),
        ("fake.docx", b"PK\x03\x04 not really a zip"),
        ("fake.docx", b"hello"),
        ("binary.txt", b"abc\x00def"),
        ("latin.txt", b"\xff\xfe\xfa"),
    ],
)
def test_content_must_match_extension(name, data):
    with pytest.raises(UnsupportedMediaTypeError):
        validate_upload(name, data)


def test_empty_file_is_rejected():
    with pytest.raises(BadRequestError):
        validate_upload("a.pdf", b"")


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("../../etc/passwd.txt", "passwd.txt"),
        ("C:\\Users\\x\\invoice.pdf", "invoice.pdf"),
        ("  spaced name.pdf  ", "spaced name.pdf"),
        ("bad\x00\x07name.pdf", "badname.pdf"),
    ],
)
def test_filenames_are_reduced_to_a_safe_basename(raw, expected):
    assert clean_filename(raw) == expected


@pytest.mark.parametrize("raw", [None, "", "   ", "../", "\x00"])
def test_missing_filenames_are_rejected(raw):
    with pytest.raises(BadRequestError):
        clean_filename(raw)


def test_very_long_names_are_truncated():
    assert len(clean_filename("a" * 400 + ".pdf")) == 255
