"""Môi trường, cú pháp và cách chạy — ví dụ chạy độc lập."""
def greet(name: str) -> str:
    return f"Xin chào {name}!"

if __name__ == "__main__":
    print(greet("Huy"))  # Xin chào Huy!
