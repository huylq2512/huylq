"""Biến, object, mutable và tham chiếu — ví dụ chạy độc lập."""
a = [1]
b = a
b.append(2)
print(a)  # [1, 2]
b = [9]
print(a, b)  # [1, 2] [9]
print(a is b, a == [1, 2])  # False True
