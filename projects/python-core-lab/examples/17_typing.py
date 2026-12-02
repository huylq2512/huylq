"""Type hints, union, TypedDict và Protocol — ví dụ chạy độc lập."""
from typing import Protocol, TypeVar

T = TypeVar("T")
def first(items: list[T]) -> T | None:
    return items[0] if items else None

class Reporter(Protocol):
    def send(self, text: str) -> None: ...

class Console:
    def send(self, text: str) -> None:
        print(text)

def notify(reporter: Reporter) -> None:
    reporter.send("Hoàn tất")

print(first([3, 4]))  # 3
notify(Console())  # Hoàn tất
