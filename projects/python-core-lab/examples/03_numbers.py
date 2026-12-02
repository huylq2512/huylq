"""Số, boolean, None và toán tử — ví dụ chạy độc lập."""
from decimal import Decimal
import math
print(0.1 + 0.2 == 0.3)  # False
print(math.isclose(0.1 + 0.2, 0.3))  # True
print(Decimal("0.1") + Decimal("0.2"))  # 0.3
print(-7 // 3, -7 % 3)  # -3 2
value = 0
print(10 if value is None else value)  # 0
