"""List, tuple, set, dict và độ phức tạp — ví dụ chạy độc lập."""
items = ["A", "B", "A"]
print(list(dict.fromkeys(items)))  # ['A', 'B']
stock = {"A": 3}
stock["B"] = 5
print(stock.get("C", 0))  # 0
print(sorted(set(items)))  # ['A', 'B']
