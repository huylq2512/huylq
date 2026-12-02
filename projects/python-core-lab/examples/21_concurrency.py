"""Thread, process, GIL và chia sẻ trạng thái — ví dụ chạy độc lập."""
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

lock = Lock()
counts = {"done": 0}
def work(value):
    with lock:
        counts["done"] += 1
    return value * value

with ThreadPoolExecutor(max_workers=2) as pool:
    print(list(pool.map(work, [1, 2, 3])))  # [1, 4, 9]
print(counts["done"])  # 3
