"""Điều kiện, vòng lặp và comprehension — ví dụ chạy độc lập."""
rows = [("A", 3), ("B", 0), ("C", 2)]
print([sku for sku, qty in rows if qty > 0])  # ['A', 'C']
for index, sku in enumerate(["A", "B"], start=1):
    print(index, sku)
print(list(zip(["A", "B"], [1, 2], strict=True)))
