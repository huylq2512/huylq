"""Invoice extraction schema (matches docs/03-odoo-fastapi-contract.md).

Every extracted value is wrapped in a field that says WHETHER it was really found. The model is
told never to guess: a value that is not on the document must come back as `missing`, and one
it is unsure about as `uncertain`. `normalize()` then enforces those rules on whatever the
model returned, so downstream code can rely on them.
"""

from enum import StrEnum

from pydantic import BaseModel


class FieldStatus(StrEnum):
    EXTRACTED = "extracted"
    MISSING = "missing"
    UNCERTAIN = "uncertain"


class TextField(BaseModel):
    value: str | None
    status: FieldStatus
    confidence: float | None
    note: str | None


class NumberField(BaseModel):
    value: float | None
    status: FieldStatus
    confidence: float | None
    note: str | None


class DateField(BaseModel):
    value: str | None  # ISO 8601: YYYY-MM-DD
    status: FieldStatus
    confidence: float | None
    note: str | None


class InvoiceLine(BaseModel):
    description: TextField
    product_code: TextField
    quantity: NumberField
    unit_price: NumberField
    tax_rate: NumberField  # percent, e.g. 10 for 10%
    line_total: NumberField


class InvoiceExtraction(BaseModel):
    invoice_number: TextField
    invoice_date: DateField
    due_date: DateField
    currency: TextField  # ISO 4217, e.g. VND, USD
    vendor_name: TextField
    vendor_tax_code: TextField
    customer_name: TextField
    customer_tax_code: TextField
    subtotal: NumberField
    tax_amount: NumberField
    total_amount: NumberField
    lines: list[InvoiceLine]


_Field = TextField | NumberField | DateField


def _normalize_field(field: _Field) -> None:
    # A confidence outside 0..1 is meaningless: clamp rather than trust it.
    if field.confidence is not None:
        field.confidence = min(1.0, max(0.0, field.confidence))
    # "missing" never carries a value; a value-less "extracted" is really missing.
    if field.status == FieldStatus.MISSING:
        field.value = None
    elif field.value is None or (isinstance(field.value, str) and not field.value.strip()):
        field.value = None
        field.status = FieldStatus.MISSING
    if isinstance(field.value, str):
        field.value = field.value.strip()


def normalize(result: InvoiceExtraction) -> InvoiceExtraction:
    """Enforce the field-status rules in place and return the object."""
    for name in InvoiceExtraction.model_fields:
        if name == "lines":
            continue
        _normalize_field(getattr(result, name))
    for line in result.lines:
        for name in InvoiceLine.model_fields:
            _normalize_field(getattr(line, name))
    return result
