"""Hàm bậc cao, decorator và cache — ví dụ chạy độc lập."""
from functools import wraps, lru_cache

def announce(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@announce
@lru_cache(maxsize=16)
def square(n):
    return n * n

print(square(4))  # Calling square rồi 16
print(square.__name__)  # square
