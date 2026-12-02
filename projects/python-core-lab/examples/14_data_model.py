"""Data model, property, MRO và descriptor — ví dụ chạy độc lập."""
class Celsius:
    def __init__(self, value):
        self.value = value
    @property
    def value(self):
        return self._value
    @value.setter
    def value(self, value):
        if value < -273.15:
            raise ValueError("Dưới độ không tuyệt đối")
        self._value = value
    def __repr__(self):
        return f"Celsius({self.value!r})"

print(Celsius(25))  # Celsius(25)
