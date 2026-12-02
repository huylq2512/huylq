"""Iterable, iterator, generator và itertools — ví dụ chạy độc lập."""
from itertools import islice

def batches(items, size):
    if size <= 0:
        raise ValueError("size phải dương")
    iterator = iter(items)
    while chunk := list(islice(iterator, size)):
        yield chunk

print(list(batches(range(5), 2)))  # [[0, 1], [2, 3], [4]]
gen = (x * 2 for x in range(3))
print(list(gen), list(gen))  # [0, 2, 4] []
