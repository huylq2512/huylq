"""Pipeline CSV: đọc lười → validate → tổng hợp → xuất JSON.

Một bản ghi là một lệnh sản xuất. order_id phải duy nhất trong một file.
Chi phí = số lượng sản xuất * đơn giá, gồm cả sản phẩm lỗi.
"""
from __future__ import annotations

import csv
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path


class ReportError(ValueError):
    """Dữ liệu không thỏa hợp đồng báo cáo."""


@dataclass(frozen=True)
class ProductionRow:
    order_id: str
    production_date: date
    sku: str
    produced: int
    rejected: int
    unit_cost: Decimal

    @property
    def accepted(self) -> int:
        return self.produced - self.rejected


REQUIRED_FIELDS = {
    "order_id", "production_date", "sku", "produced", "rejected", "unit_cost"
}


def _required(raw: dict, field: str) -> str:
    value = raw.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ReportError(f"Trường {field} bị thiếu hoặc rỗng")
    return value.strip()


def parse_row(raw: dict) -> ProductionRow:
    """Chuẩn hóa input text. Reject dữ liệu không hợp lệ thay vì đoán mặc định."""
    order_id = _required(raw, "order_id")
    sku = _required(raw, "sku").upper()
    try:
        production_date = date.fromisoformat(_required(raw, "production_date"))
        produced = int(_required(raw, "produced"))
        rejected = int(_required(raw, "rejected"))
        unit_cost = Decimal(_required(raw, "unit_cost"))
    except (ValueError, InvalidOperation) as exc:
        raise ReportError(f"Sai định dạng ngày, số lượng hoặc đơn giá: {exc}") from exc
    if produced < 0 or not 0 <= rejected <= produced:
        raise ReportError("Số lượng phải thỏa 0 <= rejected <= produced")
    if not unit_cost.is_finite() or unit_cost < 0:
        raise ReportError("Đơn giá phải hữu hạn và không âm")
    # Giới hạn để phép tính tiền có hợp đồng rõ với Decimal context mặc định.
    if produced > 10**9 or unit_cost > Decimal("1000000000000"):
        raise ReportError("Vượt giới hạn: produced <= 10^9, unit_cost <= 10^12")
    if unit_cost != unit_cost.quantize(Decimal("0.01")):
        raise ReportError("Đơn giá chỉ được có tối đa hai chữ số thập phân có nghĩa")
    return ProductionRow(order_id, production_date, sku, produced, rejected, unit_cost)


def load_rows(path: Path) -> Iterator[ProductionRow]:
    """Giữ file mở trong thời gian generator đang được duyệt.

    Fail-fast; không âm thầm bỏ dòng lỗi hay tự loại lệnh trùng.
    Bộ nhớ O(số order_id) do cần phát hiện trùng toàn file.
    """
    seen: set[str] = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)):
            raise ReportError("Header CSV bị trùng tên cột")
        missing = REQUIRED_FIELDS - set(headers)
        if missing:
            raise ReportError(f"Thiếu cột: {', '.join(sorted(missing))}")
        for record_number, raw in enumerate(reader, start=1):
            try:
                if None in raw:
                    raise ReportError("Số trường vượt số cột header")
                row = parse_row(raw)
                if row.order_id in seen:
                    raise ReportError(f"Trùng order_id {row.order_id!r}")
                seen.add(row.order_id)
            except ReportError as exc:
                raise ReportError(
                    f"Bản ghi {record_number}, kết thúc tại dòng CSV {reader.line_num}: {exc}"
                ) from exc
            yield row


def summarize(rows: Iterable[ProductionRow]) -> dict:
    """Nhóm theo SKU, tính tỷ lệ lỗi có trọng số theo số lượng.

    rows phải đã validate (thông thường qua load_rows hoặc parse_row).
    Không tính trung bình các tỷ lệ phần trăm từng lệnh.
    """
    totals: dict[str, dict] = {}
    for row in rows:
        item = totals.setdefault(row.sku, {
            "produced": 0, "rejected": 0, "cost": Decimal("0.00")
        })
        item["produced"] += row.produced
        item["rejected"] += row.rejected
        item["cost"] += row.unit_cost * row.produced
    products = []
    for sku, item in sorted(totals.items()):
        produced, rejected = item["produced"], item["rejected"]
        rate = (Decimal(rejected) * 100 / produced) if produced else Decimal(0)
        products.append({
            "sku": sku,
            "produced": produced,
            "rejected": rejected,
            "accepted": produced - rejected,
            "reject_rate_percent": str(rate.quantize(Decimal("0.01"))),
            "total_cost": str(item["cost"].quantize(Decimal("0.01"))),
        })
    return {"products": products, "sku_count": len(products)}
