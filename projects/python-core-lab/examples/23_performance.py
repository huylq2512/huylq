"""Hiệu năng, độ phức tạp và chất lượng thiết kế — ví dụ chạy độc lập."""
from time import perf_counter
products = [{"sku": "A", "name": "Motor"}, {"sku": "B", "name": "Sensor"}]
start = perf_counter()
index = {product["sku"]: product for product in products}
print(index["B"]["name"])  # Sensor
elapsed = perf_counter() - start
print(elapsed >= 0)  # True; không cố định thời gian cụ thể
