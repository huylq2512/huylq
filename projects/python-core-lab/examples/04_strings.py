"""Chuỗi, Unicode, bytes và định dạng — ví dụ chạy độc lập."""
text = "  Xin chào Huy  ".strip()
raw = text.encode("utf-8")
print(raw.decode("utf-8"))  # Xin chào Huy
print("ERP-001".removeprefix("ERP-"))  # 001
print(", ".join(["Python", "Odoo"]))  # Python, Odoo
print(f"{12.345:.2f}")  # 12.35
