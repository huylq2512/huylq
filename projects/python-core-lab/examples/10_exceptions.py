"""Ngoại lệ và thiết kế thông báo lỗi — ví dụ chạy độc lập."""
class InvalidQuantity(ValueError):
    pass

def parse_quantity(raw):
    try:
        quantity = int(raw)
    except ValueError as exc:
        raise InvalidQuantity(f"Số lượng không hợp lệ: {raw!r}") from exc
    if quantity < 0:
        raise InvalidQuantity("Số lượng không được âm")
    return quantity

try:
    parse_quantity("abc")
except InvalidQuantity as exc:
    print(exc)  # Số lượng không hợp lệ: 'abc'
