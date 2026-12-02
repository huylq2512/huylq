"""Class, dataclass và thiết kế object — ví dụ chạy độc lập."""
from dataclasses import dataclass, field

@dataclass
class Order:
    code: str
    items: list[str] = field(default_factory=list)
    def add(self, sku: str) -> None:
        self.items.append(sku)

first, second = Order("SO1"), Order("SO2")
first.add("A")
print(first.items, second.items)  # ['A'] []
