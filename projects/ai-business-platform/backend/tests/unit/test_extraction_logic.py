from datetime import date

import pytest

from app.ai.extraction.content import extract_content
from app.ai.extraction.schemas import FieldStatus, TextField, normalize
from app.ai.extraction.validation import has_blocking_issues, validate_invoice
from tests.helpers import (
    blank_pdf,
    date_field,
    docx_bytes,
    make_invoice,
    num_field,
    png_bytes,
    text_field,
    text_pdf,
)

TODAY = date(2026, 11, 28)


def codes(issues):
    return {i.code for i in issues}


# --- normalisation ---------------------------------------------------------------------


def test_missing_fields_never_keep_a_value():
    invoice = make_invoice(invoice_number=TextField(value="HALLUCINATED", status=FieldStatus.MISSING, confidence=0.9, note=None))

    normalize(invoice)

    assert invoice.invoice_number.value is None and invoice.invoice_number.status == FieldStatus.MISSING


def test_extracted_without_a_value_becomes_missing():
    invoice = make_invoice(vendor_name=TextField(value="  ", status=FieldStatus.EXTRACTED, confidence=0.9, note=None))

    normalize(invoice)

    assert invoice.vendor_name.status == FieldStatus.MISSING and invoice.vendor_name.value is None


def test_confidence_is_clamped_and_text_stripped():
    invoice = make_invoice(vendor_name=TextField(value="  ACME  ", status=FieldStatus.EXTRACTED, confidence=7.5, note=None))

    normalize(invoice)

    assert invoice.vendor_name.confidence == 1.0 and invoice.vendor_name.value == "ACME"


def test_uncertain_values_are_kept_but_stay_uncertain():
    invoice = make_invoice(total_amount=num_field(110.0, FieldStatus.UNCERTAIN, 0.4))

    normalize(invoice)

    assert invoice.total_amount.value == 110.0 and invoice.total_amount.status == FieldStatus.UNCERTAIN


# --- business validation ---------------------------------------------------------------


def test_a_consistent_invoice_has_no_issues():
    assert validate_invoice(make_invoice(), TODAY) == []


@pytest.mark.parametrize("field", ["invoice_number", "invoice_date", "vendor_name", "total_amount"])
def test_missing_required_fields_are_blocking(field):
    value = {"invoice_date": date_field(None), "total_amount": num_field(None)}.get(field, text_field(None))
    issues = validate_invoice(make_invoice(**{field: value}), TODAY)

    assert f"missing_{field}" in codes(issues) and has_blocking_issues(issues)


def test_total_mismatch_is_blocking():
    issues = validate_invoice(make_invoice(total_amount=num_field(150.0)), TODAY)

    assert "total_mismatch" in codes(issues) and has_blocking_issues(issues)


def test_rounding_within_tolerance_is_accepted():
    assert "total_mismatch" not in codes(validate_invoice(make_invoice(total_amount=num_field(110.01)), TODAY))


def test_invalid_and_inconsistent_dates():
    bad = validate_invoice(make_invoice(invoice_date=date_field("28/11/2026")), TODAY)
    reversed_dates = validate_invoice(make_invoice(due_date=date_field("2026-10-01")), TODAY)
    future = validate_invoice(make_invoice(invoice_date=date_field("2027-06-01"), due_date=date_field("2027-07-01")), TODAY)

    assert "invalid_invoice_date" in codes(bad) and has_blocking_issues(bad)
    assert "due_before_invoice_date" in codes(reversed_dates) and has_blocking_issues(reversed_dates)
    assert "invoice_date_in_future" in codes(future) and not has_blocking_issues(future)


def test_uncertain_fields_are_warnings_not_errors():
    issues = validate_invoice(make_invoice(vendor_name=text_field("ACME", FieldStatus.UNCERTAIN, 0.3)), TODAY)

    assert "uncertain_vendor_name" in codes(issues) and not has_blocking_issues(issues)


def test_line_arithmetic_and_subtotal_mismatches_warn():
    invoice = make_invoice()
    invoice.lines[0].line_total = num_field(999.0)

    found = codes(validate_invoice(invoice, TODAY))

    assert {"line_1_amount_mismatch", "lines_subtotal_mismatch"} <= found


def test_format_checks_warn_only():
    issues = validate_invoice(make_invoice(currency=text_field("dollars"), vendor_tax_code=text_field("??")), TODAY)

    assert {"invalid_currency", "suspicious_vendor_tax_code"} <= codes(issues) and not has_blocking_issues(issues)


def test_no_lines_is_a_warning():
    assert "no_lines" in codes(validate_invoice(make_invoice(lines=[]), TODAY))


# --- reading files ---------------------------------------------------------------------


def test_text_pdf_yields_text_and_no_images(tmp_path):
    path = tmp_path / "a.pdf"
    path.write_bytes(text_pdf("Invoice INV-001 total 110.00 USD vendor ACME Corp tax code 0123456789"))

    content = extract_content(path, "application/pdf")

    assert "INV-001" in content.text and content.images == []


def test_scanned_pdf_is_rendered_to_images(tmp_path):
    path = tmp_path / "scan.pdf"
    path.write_bytes(blank_pdf())

    content = extract_content(path, "application/pdf")

    assert content.text == "" and len(content.images) == 1
    assert content.images[0].mime_type == "image/png" and content.images[0].data.startswith(b"\x89PNG")


def test_image_text_and_docx_inputs(tmp_path):
    (tmp_path / "a.png").write_bytes(png_bytes())
    (tmp_path / "a.txt").write_text("hello invoice", encoding="utf-8")
    (tmp_path / "a.docx").write_bytes(docx_bytes(["First paragraph", "Second paragraph"]))

    assert len(extract_content(tmp_path / "a.png", "image/png").images) == 1
    assert extract_content(tmp_path / "a.txt", "text/plain").text == "hello invoice"
    docx = extract_content(tmp_path / "a.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    assert "First paragraph" in docx.text and "Second paragraph" in docx.text


def test_corrupt_pdf_and_unknown_type_raise(tmp_path):
    bad = tmp_path / "bad.pdf"
    bad.write_bytes(b"%PDF-1.4 this is not a pdf")
    with pytest.raises(Exception):
        extract_content(bad, "application/pdf")
    with pytest.raises(ValueError):
        extract_content(bad, "application/zip")
