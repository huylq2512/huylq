"""Module, package, import và cấu hình — ví dụ chạy độc lập."""
import importlib
import math
again = importlib.import_module("math")
print(again is math)  # True
print(math.sqrt(16))  # 4.0
# Chạy ứng dụng theo package: python3 -m python_core_lab --help
