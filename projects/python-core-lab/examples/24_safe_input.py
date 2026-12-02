"""Biên dữ liệu, bảo mật và thực hành code an toàn — ví dụ chạy độc lập."""
from contextlib import contextmanager
import hashlib

@contextmanager
def operation(name):
    print(f"Bắt đầu {name}")
    try:
        yield
    finally:
        print(f"Kết thúc {name}")

with operation("report"):
    print(hashlib.sha256(b"abc").hexdigest()[:8])  # ba7816bf
