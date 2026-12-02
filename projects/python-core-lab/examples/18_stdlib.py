"""Collections, sorting và công cụ chuẩn — ví dụ chạy độc lập."""
from collections import Counter, defaultdict, deque
rows = [("A", 2), ("B", 1), ("A", 3)]
totals = defaultdict(int)
for sku, quantity in rows:
    totals[sku] += quantity
print(dict(totals))  # {'A': 5, 'B': 1}
print(Counter("ABACA").most_common(1))  # [('A', 3)]
queue = deque(["A", "B"])
print(queue.popleft())  # A
print(sorted(rows, key=lambda row: (-row[1], row[0])))
