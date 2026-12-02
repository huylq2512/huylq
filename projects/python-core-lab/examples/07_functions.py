"""Hàm, tham số và giá trị trả về — ví dụ chạy độc lập."""
def add_item(value, items=None):
    if items is None:
        items = []
    items.append(value)
    return items

def total(price, quantity, *, discount=0):
    return price * quantity - discount

print(add_item("A"), add_item("B"))  # ['A'] ['B']
print(total(10, 3, discount=2))  # 28
