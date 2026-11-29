"""Business validation of an extracted invoice. Pure functions, no AI, no I/O.

These checks catch what a model can get wrong (arithmetic, impossible dates, missing required
fields). They never "fix" values: they report issues so a human decides.
"""

import re
from dataclasses import asdict, dataclass
from datetime import date, timedelta

from app.ai.extraction.schemas import FieldStatus, InvoiceExtraction

AMOUNT_TOLERANCE = 0.02  # currency units; absorbs rounding on invoices
REQUIRED_FIELDS = ("invoice_number", "invoice_date", "vendor_name", "total_amount")
_CURRENCY = re.compile(r"^[A-Z]{3}$")
_TAX_CODE = re.compile(r"^[0-9A-Za-z\-\.\s]{6,20}$")


@dataclass(frozen=True)
class Issue:
    code: str
    severity: str  # "error" blocks confirmation; "warning" is informational
    message: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


def _close(a: float, b: float) -> bool:
    return abs(a - b) <= AMOUNT_TOLERANCE


def _parse_date(value: str | None) -> date | None:
    try:
        return date.fromisoformat(value) if value else None
    except ValueError:
        return None


def validate_invoice(result: InvoiceExtraction, today: date | None = None) -> list[Issue]:
    today = today or date.today()
    issues: list[Issue] = []

    # 1. Required fields.
    for name in REQUIRED_FIELDS:
        if getattr(result, name).status == FieldStatus.MISSING:
            issues.append(Issue(f"missing_{name}", "error", f"{name.replace('_', ' ')} is missing"))

    # 2. Fields the model itself was unsure about need a human look.
    for name in type(result).model_fields:
        if name == "lines":
            continue
        field = getattr(result, name)
        if field.status == FieldStatus.UNCERTAIN:
            issues.append(Issue(f"uncertain_{name}", "warning", f"{name.replace('_', ' ')} is uncertain"))
    for index, line in enumerate(result.lines, start=1):
        for name in type(line).model_fields:
            if getattr(line, name).status == FieldStatus.UNCERTAIN:
                issues.append(Issue(f"uncertain_line_{index}_{name}", "warning", f"line {index} {name.replace('_', ' ')} is uncertain"))  # fmt: skip

    # 3. Dates.
    for name in ("invoice_date", "due_date"):
        field = getattr(result, name)
        if field.value is not None and _parse_date(field.value) is None:
            issues.append(Issue(f"invalid_{name}", "error", f"{name.replace('_', ' ')} is not a valid ISO date"))
    invoice_date, due_date = _parse_date(result.invoice_date.value), _parse_date(result.due_date.value)
    if invoice_date and invoice_date > today + timedelta(days=1):
        issues.append(Issue("invoice_date_in_future", "warning", "Invoice date is in the future"))
    if invoice_date and invoice_date < today - timedelta(days=366 * 10):
        issues.append(Issue("invoice_date_very_old", "warning", "Invoice date is more than 10 years old"))
    if invoice_date and due_date and due_date < invoice_date:
        issues.append(Issue("due_before_invoice_date", "error", "Due date is before the invoice date"))

    # 4. Currency and tax codes: format only (the check digit rules differ per country).
    currency = result.currency.value
    if currency is not None and not _CURRENCY.match(currency.upper()):
        issues.append(Issue("invalid_currency", "warning", "Currency is not a 3-letter ISO code"))
    for name in ("vendor_tax_code", "customer_tax_code"):
        value = getattr(result, name).value
        if value is not None and not _TAX_CODE.match(str(value)):
            issues.append(Issue(f"suspicious_{name}", "warning", f"{name.replace('_', ' ')} has an unusual format"))

    # 5. Arithmetic.
    subtotal, tax, total = result.subtotal.value, result.tax_amount.value, result.total_amount.value
    if subtotal is not None and tax is not None and total is not None and not _close(subtotal + tax, total):
        issues.append(Issue("total_mismatch", "error", f"subtotal ({subtotal}) + tax ({tax}) does not equal total ({total})"))  # fmt: skip
    for value, name in ((subtotal, "subtotal"), (tax, "tax_amount"), (total, "total_amount")):
        if value is not None and value < 0:
            issues.append(Issue(f"negative_{name}", "warning", f"{name.replace('_', ' ')} is negative (credit note?)"))
    line_totals = []
    for index, line in enumerate(result.lines, start=1):
        qty, price, line_total = line.quantity.value, line.unit_price.value, line.line_total.value
        if qty is not None and price is not None and line_total is not None and not _close(qty * price, line_total):
            issues.append(Issue(f"line_{index}_amount_mismatch", "warning", f"line {index}: quantity x unit price does not equal the line total"))  # fmt: skip
        if line_total is not None:
            line_totals.append(line_total)
    if line_totals and subtotal is not None and len(line_totals) == len(result.lines) and not _close(sum(line_totals), subtotal):
        issues.append(Issue("lines_subtotal_mismatch", "warning", "The line totals do not add up to the subtotal"))  # fmt: skip
    if not result.lines:
        issues.append(Issue("no_lines", "warning", "No invoice lines were found"))
    return issues


def has_blocking_issues(issues: list[Issue]) -> bool:
    return any(i.severity == "error" for i in issues)
