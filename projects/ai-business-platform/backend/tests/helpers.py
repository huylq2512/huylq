"""Shared test builders: tiny real PDFs and invoice extraction objects."""

import io
import zipfile
from typing import Any

from app.ai.extraction.schemas import (
    DateField,
    FieldStatus,
    InvoiceExtraction,
    InvoiceLine,
    NumberField,
    TextField,
)


def text_pdf(text: str = "Invoice INV-001 total 110.00 USD vendor ACME Corp tax code 0123456789") -> bytes:
    """A minimal but valid one-page PDF with a text layer."""
    stream = f"BT /F1 12 Tf 50 700 Td ({text}) Tj ET".encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    return _assemble(objects)


def blank_pdf() -> bytes:
    """A valid PDF page with no text (behaves like a scan)."""
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] >>",
    ]
    return _assemble(objects)


def _assemble(objects: list[bytes]) -> bytes:
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % number + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    for offset in offsets:
        out += b"%010d 00000 n \n" % offset
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    return bytes(out)


def docx_bytes(paragraphs: list[str]) -> bytes:
    from docx import Document

    document = Document()
    for paragraph in paragraphs:
        document.add_paragraph(paragraph)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def png_bytes() -> bytes:
    from PIL import Image

    buffer = io.BytesIO()
    Image.new("RGB", (20, 20), "white").save(buffer, format="PNG")
    return buffer.getvalue()


def zip_bytes() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("a.txt", "x")
    return buffer.getvalue()


def text_field(value: str | None, status: FieldStatus | None = None, confidence: float | None = 0.95) -> TextField:
    status = status or (FieldStatus.EXTRACTED if value is not None else FieldStatus.MISSING)
    return TextField(value=value, status=status, confidence=confidence, note=None)


def num_field(value: float | None, status: FieldStatus | None = None, confidence: float | None = 0.95) -> NumberField:
    status = status or (FieldStatus.EXTRACTED if value is not None else FieldStatus.MISSING)
    return NumberField(value=value, status=status, confidence=confidence, note=None)


def date_field(value: str | None, status: FieldStatus | None = None) -> DateField:
    status = status or (FieldStatus.EXTRACTED if value is not None else FieldStatus.MISSING)
    return DateField(value=value, status=status, confidence=0.9, note=None)


def make_invoice(**overrides: Any) -> InvoiceExtraction:
    """A consistent invoice: 2 x 50 = 100, tax 10, total 110."""
    fields: dict[str, Any] = {
        "invoice_number": text_field("INV-001"),
        "invoice_date": date_field("2026-11-01"),
        "due_date": date_field("2026-12-01"),
        "currency": text_field("USD"),
        "vendor_name": text_field("ACME Corp"),
        "vendor_tax_code": text_field("0123456789"),
        "customer_name": text_field("Our Company"),
        "customer_tax_code": text_field(None),
        "subtotal": num_field(100.0),
        "tax_amount": num_field(10.0),
        "total_amount": num_field(110.0),
        "lines": [
            InvoiceLine(
                description=text_field("Widget"),
                product_code=text_field("W-1"),
                quantity=num_field(2.0),
                unit_price=num_field(50.0),
                tax_rate=num_field(10.0),
                line_total=num_field(100.0),
            )
        ],
    }
    fields.update(overrides)
    return InvoiceExtraction(**fields)
