# Sổ tay Python Core: cơ bản → middle

Mỗi bài: hiểu khái niệm → chạy ví dụ → tự làm bài tập → đọc lời giải → trả lời câu hỏi.

Python 3.11+. Ví dụ đã được chạy trên CPython 3.12.3. Nội dung không phụ thuộc Odoo.

[Hướng dẫn](README.md) · [100 câu hỏi và trả lời](QUESTIONS.md) · [Bài thực hành](PRACTICE.md)

- [01. Môi trường, cú pháp và cách chạy](#bai-01)
- [02. Biến, object, mutable và tham chiếu](#bai-02)
- [03. Số, boolean, None và toán tử](#bai-03)
- [04. Chuỗi, Unicode, bytes và định dạng](#bai-04)
- [05. List, tuple, set, dict và độ phức tạp](#bai-05)
- [06. Điều kiện, vòng lặp và comprehension](#bai-06)
- [07. Hàm, tham số và giá trị trả về](#bai-07)
- [08. Scope, closure và late binding](#bai-08)
- [09. Copy, hash và quản lý bộ nhớ](#bai-09)
- [10. Ngoại lệ và thiết kế thông báo lỗi](#bai-10)
- [11. File, pathlib, CSV, JSON và context manager](#bai-11)
- [12. Module, package, import và cấu hình](#bai-12)
- [13. Class, dataclass và thiết kế object](#bai-13)
- [14. Data model, property, MRO và descriptor](#bai-14)
- [15. Iterable, iterator, generator và itertools](#bai-15)
- [16. Hàm bậc cao, decorator và cache](#bai-16)
- [17. Type hints, union, TypedDict và Protocol](#bai-17)
- [18. Collections, sorting và công cụ chuẩn](#bai-18)
- [19. Ngày giờ, regex và chuẩn hóa dữ liệu](#bai-19)
- [20. Unit test, mock, logging và debug](#bai-20)
- [21. Thread, process, GIL và chia sẻ trạng thái](#bai-21)
- [22. Async, await, timeout và cancellation](#bai-22)
- [23. Hiệu năng, độ phức tạp và chất lượng thiết kế](#bai-23)
- [24. Biên dữ liệu, bảo mật và thực hành code an toàn](#bai-24)

<a id="bai-01"></a>

## 01. Môi trường, cú pháp và cách chạy

Mức độ: **Cơ bản**

Python chạy mã trong một interpreter. Với CPython, mã nguồn được biên dịch thành bytecode rồi được thực thi; vì vậy gọi Python là “chỉ thông dịch từng dòng” là chưa đầy đủ. Thụt lề xác định khối lệnh; dùng bốn dấu cách để thống nhất phong cách.

Dùng `python3 -m venv .venv` để tạo môi trường riêng và `python3 -m pip` để cài package vào đúng interpreter. Module là file Python; package tổ chức nhiều module. `if __name__ == "__main__":` giúp code chạy trực tiếp mà không tự chạy khi import. REPL phù hợp thử nhanh; script và test phù hợp lưu lại kết quả. Dự án này dùng Python 3.11 trở lên, đã kiểm tra bằng Python 3.12.

### Ví dụ chạy được

```bash
python3 examples/01_runtime.py
```

```python
def greet(name: str) -> str:
    return f"Xin chào {name}!"

if __name__ == "__main__":
    print(greet("Huy"))  # Xin chào Huy!
```

### Lỗi thường gặp

Không đặt tên file là json.py, typing.py hoặc collections.py vì có thể che module chuẩn. Không commit .venv; không dùng assert để xác thực dữ liệu người dùng vì có thể bị loại khi chạy với -O.

### Tự thực hành

Tạo hàm hello trả chuỗi và chỉ in kết quả khi chạy file trực tiếp.

<details><summary>Xem lời giải tham khảo</summary>

```python
def hello():
    return "Hello Python"

if __name__ == "__main__":
    print(hello())
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 1`.


<a id="bai-02"></a>

## 02. Biến, object, mutable và tham chiếu

Mức độ: **Cơ bản**

Biến là tên liên kết tới object, không phải chiếc hộp tự sao chép giá trị khi gán. `b = a` cho hai tên cùng trỏ tới object. Rebind là cho tên trỏ tới object khác; mutate là sửa object hiện có.

List, dict, set là mutable. int, float, str, tuple là immutable, nhưng tuple có thể chứa list mutable. `==` so sánh giá trị theo giao thức của object; `is` so sánh danh tính. Dùng `is None`. Không dựa vào việc interpreter tái sử dụng số nguyên hoặc chuỗi để so sánh giá trị.

### Ví dụ chạy được

```bash
python3 examples/02_objects.py
```

```python
a = [1]
b = a
b.append(2)
print(a)  # [1, 2]
b = [9]
print(a, b)  # [1, 2] [9]
print(a is b, a == [1, 2])  # False True
```

### Lỗi thường gặp

Gán lại tham số trong hàm không gán lại biến của caller; sửa list mà tham số trỏ tới thì caller thấy thay đổi.

### Tự thực hành

Viết hàm thêm một phần tử nhưng không sửa list đầu vào.

<details><summary>Xem lời giải tham khảo</summary>

```python
def added(items, value):
    return [*items, value]
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 2`.


<a id="bai-03"></a>

## 03. Số, boolean, None và toán tử

Mức độ: **Cơ bản**

int có độ lớn tùy bộ nhớ; float biểu diễn nhị phân nên nhiều số thập phân không biểu diễn chính xác. Dùng Decimal tạo từ chuỗi cho tiền, math.isclose cho so sánh số thực theo sai số phù hợp. `/` chia thực, `//` làm tròn xuống âm vô cùng, `%` lấy dư.

Giá trị rỗng như 0, None, chuỗi rỗng và collection rỗng thường là falsy. `and` và `or` trả một toán hạng, không bắt buộc trả bool. None biểu thị thiếu giá trị; đừng đánh đồng None với 0. `bool` là lớp con của int nên cần quyết định có chấp nhận True như số hay không khi validate.

### Ví dụ chạy được

```bash
python3 examples/03_numbers.py
```

```python
from decimal import Decimal
import math
print(0.1 + 0.2 == 0.3)  # False
print(math.isclose(0.1 + 0.2, 0.3))  # True
print(Decimal("0.1") + Decimal("0.2"))  # 0.3
print(-7 // 3, -7 % 3)  # -3 2
value = 0
print(10 if value is None else value)  # 0
```

### Lỗi thường gặp

Không dùng float cho tính tiền cần độ chính xác thập phân. Không dùng value or default nếu 0 là dữ liệu hợp lệ.

### Tự thực hành

Tính tổng giá 19.90 nhân số lượng 3 mà không dùng float.

<details><summary>Xem lời giải tham khảo</summary>

```python
from decimal import Decimal
print(Decimal("19.90") * 3)  # 59.70
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 3`.


<a id="bai-04"></a>

## 04. Chuỗi, Unicode, bytes và định dạng

Mức độ: **Cơ bản**

str là văn bản Unicode; bytes là dãy byte dùng khi đọc dữ liệu nhị phân hoặc trao đổi qua mạng. Encode chuyển str thành bytes bằng encoding; decode làm chiều ngược lại. UTF-8 là một encoding phổ biến, không phải đồng nghĩa với Unicode.

Chuỗi immutable. Dùng strip để bỏ khoảng trắng đầu cuối, split để tách, join để ghép nhiều mảnh và f-string để định dạng. Slicing dạng [start:stop:step] loại trừ stop. len(str) đếm code point, không luôn bằng số ký tự mà mắt người thấy. casefold phù hợp đối chiếu văn bản không phân biệt hoa thường hơn lower trong nhiều trường hợp Unicode.

### Ví dụ chạy được

```bash
python3 examples/04_strings.py
```

```python
text = "  Xin chào Huy  ".strip()
raw = text.encode("utf-8")
print(raw.decode("utf-8"))  # Xin chào Huy
print("ERP-001".removeprefix("ERP-"))  # 001
print(", ".join(["Python", "Odoo"]))  # Python, Odoo
print(f"{12.345:.2f}")  # 12.35
```

### Lỗi thường gặp

strip("abc") bỏ tập ký tự ở hai đầu, không phải bỏ nguyên tiền tố. Dùng removeprefix khi muốn bỏ tiền tố chính xác.

### Tự thực hành

Chuẩn hóa mã sản phẩm: bỏ khoảng trắng đầu cuối và chuyển sang chữ hoa.

<details><summary>Xem lời giải tham khảo</summary>

```python
def normalize_sku(raw):
    return raw.strip().upper()
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 4`.


<a id="bai-05"></a>

## 05. List, tuple, set, dict và độ phức tạp

Mức độ: **Cơ bản**

List giữ thứ tự, cho phép trùng và truy cập theo chỉ số. Tuple phù hợp biểu diễn nhóm phần tử cố định. Set lưu phần tử hashable duy nhất và hỗ trợ giao, hợp, hiệu. Dict ánh xạ khóa hashable tới giá trị và bảo toàn thứ tự chèn.

Với CPython, truy cập chỉ số list là O(1), tìm bằng in trên list là O(n), append trung bình khấu hao O(1). Lookup dict/set trung bình O(1), trường hợp xấu có thể O(n). Không coi đây là bảo đảm thời gian tuyệt đối; hash, so sánh và kích thước dữ liệu cũng có chi phí. Xóa rồi chèn lại một khóa dict đưa nó về cuối.

### Ví dụ chạy được

```bash
python3 examples/05_collections.py
```

```python
items = ["A", "B", "A"]
print(list(dict.fromkeys(items)))  # ['A', 'B']
stock = {"A": 3}
stock["B"] = 5
print(stock.get("C", 0))  # 0
print(sorted(set(items)))  # ['A', 'B']
```

### Lỗi thường gặp

set không có thứ tự sử dụng được như hợp đồng. dict.get không phân biệt khóa không tồn tại với khóa có giá trị None nếu không dùng sentinel.

### Tự thực hành

Đếm số lần xuất hiện của từng mã sản phẩm.

<details><summary>Xem lời giải tham khảo</summary>

```python
from collections import Counter
print(dict(Counter(["A", "B", "A"])))  # {'A': 2, 'B': 1}
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 5`.


<a id="bai-06"></a>

## 06. Điều kiện, vòng lặp và comprehension

Mức độ: **Cơ bản**

for lặp qua iterable, không bắt buộc dùng chỉ số. enumerate cung cấp số thứ tự và phần tử, zip ghép các iterable. zip mặc định dừng ở iterable ngắn nhất; dùng strict=True nếu lệch độ dài là lỗi.

break thoát vòng lặp, continue sang lượt kế tiếp. else của vòng lặp chỉ chạy khi vòng lặp kết thúc mà không qua break. Comprehension phù hợp biến đổi hoặc lọc ngắn; dùng vòng lặp thường khi logic nhiều nhánh hoặc cần xử lý lỗi. match/case là so khớp cấu trúc; tên trần trong pattern thường là biến nhận giá trị, không phải hằng số để so sánh.

### Ví dụ chạy được

```bash
python3 examples/06_control.py
```

```python
rows = [("A", 3), ("B", 0), ("C", 2)]
print([sku for sku, qty in rows if qty > 0])  # ['A', 'C']
for index, sku in enumerate(["A", "B"], start=1):
    print(index, sku)
print(list(zip(["A", "B"], [1, 2], strict=True)))
```

### Lỗi thường gặp

Không xóa phần tử của list đang lặp nếu chưa hiểu việc dịch chỉ số. Không dùng comprehension chỉ để tạo side effect.

### Tự thực hành

Lọc số chẵn và bình phương chúng từ 1 đến 6.

<details><summary>Xem lời giải tham khảo</summary>

```python
print([n * n for n in range(1, 7) if n % 2 == 0])  # [4, 16, 36]
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 6`.


<a id="bai-07"></a>

## 07. Hàm, tham số và giá trị trả về

Mức độ: **Cơ bản**

Hàm nên có trách nhiệm rõ và đầu ra dễ kiểm tra. Không có return hoặc return trống thì kết quả là None. Có thể trả nhiều giá trị bằng tuple và unpack ở caller.

Tham số trước / là positional-only; sau * là keyword-only. *args thu positional arguments vào tuple; **kwargs thu keyword arguments vào dict. Default được tính lúc định nghĩa hàm, không phải mỗi lần gọi. Vì vậy dùng None rồi tạo list mới bên trong khi cần mặc định mutable. Đừng lạm dụng **kwargs khiến chữ ký hàm mất rõ ràng.

### Ví dụ chạy được

```bash
python3 examples/07_functions.py
```

```python
def add_item(value, items=None):
    if items is None:
        items = []
    items.append(value)
    return items

def total(price, quantity, *, discount=0):
    return price * quantity - discount

print(add_item("A"), add_item("B"))  # ['A'] ['B']
print(total(10, 3, discount=2))  # 28
```

### Lỗi thường gặp

Không dùng items=[] làm default. Phân biệt return dừng hàm và print chỉ ghi ra output.

### Tự thực hành

Viết hàm chia trả None khi mẫu số bằng 0; còn lại trả kết quả.

<details><summary>Xem lời giải tham khảo</summary>

```python
def safe_divide(a, b):
    if b == 0:
        return None
    return a / b
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 7`.


<a id="bai-08"></a>

## 08. Scope, closure và late binding

Mức độ: **Middle**

Python tìm tên theo LEGB: Local, Enclosing, Global, Builtins trong các trường hợp hàm thông thường. Có phép gán tên trong hàm thì tên đó thường được xem là local, trừ khi khai báo global hoặc nonlocal. global tham chiếu scope module; nonlocal dùng binding trong hàm bao ngoài.

Closure là hàm giữ truy cập tới biến ở scope bao ngoài. Closure thường giữ binding chứ không đóng băng giá trị tại thời điểm tạo, gây late binding trong vòng lặp. Có thể dùng default argument hoặc hàm factory để lưu giá trị riêng cho mỗi hàm. Hạn chế trạng thái global để code dễ test.

### Ví dụ chạy được

```bash
python3 examples/08_scope.py
```

```python
def make_counter():
    count = 0
    def next_value():
        nonlocal count
        count += 1
        return count
    return next_value

counter = make_counter()
print(counter(), counter())  # 1 2
funcs = [lambda i=i: i for i in range(3)]
print([f() for f in funcs])  # [0, 1, 2]
```

### Lỗi thường gặp

Đọc một tên rồi gán nó ở sau trong cùng hàm có thể gây UnboundLocalError. Không coi nonlocal là cách mặc định để thiết kế state.

### Tự thực hành

Tạo hàm factory sinh hàm nhân với hệ số cho trước.

<details><summary>Xem lời giải tham khảo</summary>

```python
def multiplier(factor):
    def apply(value):
        return value * factor
    return apply
print(multiplier(3)(4))  # 12
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 8`.


<a id="bai-09"></a>

## 09. Copy, hash và quản lý bộ nhớ

Mức độ: **Middle**

Assignment không copy object. Shallow copy tạo container mới nhưng giữ tham chiếu tới các object con. deepcopy sao chép đệ quy theo giao thức copy và theo dõi object đã gặp để xử lý chu kỳ; không mặc định phù hợp cho file, socket hay tài nguyên ngoài.

CPython chủ yếu dùng reference counting và có garbage collector phát hiện một số chu kỳ. del x xóa binding, không bảo đảm tài nguyên ngoài được đóng ngay. Dùng context manager cho tài nguyên. Hash không phải mã định danh bền vững qua các lần chạy; dùng hashlib cho checksum phù hợp, không dùng hash() lưu chữ ký dữ liệu lâu dài.

### Ví dụ chạy được

```bash
python3 examples/09_copy.py
```

```python
from copy import deepcopy
original = [[1], [2]]
shallow = original.copy()
deep = deepcopy(original)
original[0].append(9)
print(shallow)  # [[1, 9], [2]]
print(deep)  # [[1], [2]]
grid = [[0] * 2 for _ in range(3)]
grid[0][0] = 1
print(grid)  # [[1, 0], [0, 0], [0, 0]]
```

### Lỗi thường gặp

[[0] * 2] * 3 tạo ba tham chiếu tới cùng một list. sys.getsizeof không tự cộng toàn bộ object con.

### Tự thực hành

Tạo ma trận 2x2 độc lập và chứng minh sửa một hàng không đổi hàng kia.

<details><summary>Xem lời giải tham khảo</summary>

```python
matrix = [[0 for _ in range(2)] for _ in range(2)]
matrix[0][0] = 7
assert matrix == [[7, 0], [0, 0]]
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 9`.


<a id="bai-10"></a>

## 10. Ngoại lệ và thiết kế thông báo lỗi

Mức độ: **Cơ bản**

try bao quanh thao tác có thể lỗi; except bắt loại lỗi cụ thể; else chạy khi khối try thành công; finally dùng cho dọn dẹp dù có lỗi hoặc return. Dùng raise để báo thất bại ở tầng có thông tin đúng; xử lý hoặc chuyển thành thông báo ở biên ứng dụng.

Tạo exception nghiệp vụ kế thừa Exception để caller phân biệt lỗi dữ liệu với lỗi hệ thống. `raise NewError(...) from exc` giữ nguyên nhân. Không nuốt lỗi bằng except: pass. KeyboardInterrupt và SystemExit không phải Exception thông thường để bắt tùy tiện.

### Ví dụ chạy được

```bash
python3 examples/10_exceptions.py
```

```python
class InvalidQuantity(ValueError):
    pass

def parse_quantity(raw):
    try:
        quantity = int(raw)
    except ValueError as exc:
        raise InvalidQuantity(f"Số lượng không hợp lệ: {raw!r}") from exc
    if quantity < 0:
        raise InvalidQuantity("Số lượng không được âm")
    return quantity

try:
    parse_quantity("abc")
except InvalidQuantity as exc:
    print(exc)  # Số lượng không hợp lệ: 'abc'
```

### Lỗi thường gặp

Return trong finally có thể che mất return hoặc exception trước đó. Chỉ bắt lỗi tại nơi biết cách xử lý.

### Tự thực hành

Viết hàm lấy khóa bắt buộc từ dict và báo ValueError dễ hiểu khi thiếu.

<details><summary>Xem lời giải tham khảo</summary>

```python
def required(data, key):
    try:
        return data[key]
    except KeyError as exc:
        raise ValueError(f"Thiếu trường {key}") from exc
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 10`.


<a id="bai-11"></a>

## 11. File, pathlib, CSV, JSON và context manager

Mức độ: **Cơ bản**

Dùng pathlib.Path cho đường dẫn và with open(...) để đóng file dù đọc lỗi. Chọn encoding utf-8 rõ ràng. CSV cần module csv vì dấu phẩy có thể nằm trong trường được quote; mở với newline="" khi dùng csv.

JSON hỗ trợ số, chuỗi, boolean, null, array và object; Decimal và datetime cần chuyển đổi rõ ràng. Đọc json.load thường nạp toàn bộ tài liệu. Với file lớn, cân nhắc CSV theo dòng hoặc JSON Lines. Context manager định nghĩa __enter__/__exit__ hoặc dùng contextlib.contextmanager với try/finally. __exit__ trả truthy thì suppress exception.

### Ví dụ chạy được

```bash
python3 examples/11_files.py
```

```python
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "rows.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["sku", "qty"])
        writer.writeheader()
        writer.writerow({"sku": "A, B", "qty": 2})
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    print(json.dumps(rows, ensure_ascii=False))
    # [{"sku": "A, B", "qty": "2"}]
```

### Lỗi thường gặp

Không dùng pickle cho dữ liệu không đáng tin vì việc load có thể thực thi mã. Path tương đối tính theo working directory, không tự theo vị trí file Python.

### Tự thực hành

Đọc file văn bản UTF-8 và trả số dòng không rỗng.

<details><summary>Xem lời giải tham khảo</summary>

```python
from pathlib import Path

def count_nonempty(path):
    with Path(path).open(encoding="utf-8") as stream:
        return sum(1 for line in stream if line.strip())
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 11`.


<a id="bai-12"></a>

## 12. Module, package, import và cấu hình

Mức độ: **Cơ bản**

Import tìm module, thực thi code cấp module khi nạp lần đầu và lưu module trong sys.modules. Import lại thông thường tái sử dụng module đã cache. Tránh thao tác mạng, ghi file hoặc khởi động chương trình ở cấp module.

Package thường có __init__.py; namespace package có thể không có. Dùng import tuyệt đối rõ ràng trong ứng dụng; chạy entry point bằng -m để relative import có ngữ cảnh. Tách model, xử lý nghiệp vụ và CLI giúp test logic mà không cần giả lập input. Đọc cấu hình ở biên ứng dụng, truyền vào hàm thay vì phụ thuộc global bí mật.

### Ví dụ chạy được

```bash
python3 examples/12_modules.py
```

```python
import importlib
import math
again = importlib.import_module("math")
print(again is math)  # True
print(math.sqrt(16))  # 4.0
# Chạy ứng dụng theo package: python3 -m python_core_lab --help
```

### Lỗi thường gặp

Circular import thường cho thấy trách nhiệm module đang đan xen; tách phần dùng chung thay vì chữa bằng import *.

### Tự thực hành

Thiết kế ba module cho ứng dụng đọc báo cáo: model, service và CLI.

<details><summary>Xem lời giải tham khảo</summary>

```python
# models.py: dataclass ProductionRow
# service.py: load_rows(path), summarize(rows)
# __main__.py: parse arguments, gọi service, in kết quả
# service không import __main__; CLI phụ thuộc service.
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 12`.


<a id="bai-13"></a>

## 13. Class, dataclass và thiết kế object

Mức độ: **Middle**

Class gom trạng thái và hành vi có liên quan. __init__ khởi tạo instance đã được tạo; self là instance truyền vào method theo cơ chế binding. Instance attribute thuộc từng object; class attribute dùng chung trừ khi bị che bằng instance attribute.

Dataclass sinh __init__, __repr__ và equality theo field để giảm mã lặp. Dùng field(default_factory=list) cho field mutable. frozen=True ngăn gán lại field qua cơ chế thông thường, không làm object con bất biến sâu. Composition phù hợp quan hệ “có một”; inheritance phù hợp quan hệ “là một” và khả năng thay thế đúng hành vi.

### Ví dụ chạy được

```bash
python3 examples/13_oop.py
```

```python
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
```

### Lỗi thường gặp

Không đặt list trạng thái riêng của người dùng làm class attribute. Type hint trong dataclass không tự validate kiểu.

### Tự thực hành

Tạo Product có sku, unit_price và method tính giá theo số lượng.

<details><summary>Xem lời giải tham khảo</summary>

```python
from dataclasses import dataclass
from decimal import Decimal

@dataclass
class Product:
    sku: str
    unit_price: Decimal
    def total(self, quantity: int) -> Decimal:
        return self.unit_price * quantity
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 13`.


<a id="bai-14"></a>

## 14. Data model, property, MRO và descriptor

Mức độ: **Middle**

Magic method kết nối class với cú pháp Python: __len__ cho len, __iter__ cho for, __eq__ cho ==, __repr__ cho biểu diễn debug. Trả NotImplemented trong phép so sánh không hỗ trợ để Python có cơ hội thử phía còn lại.

@property cho giao diện truy cập thuộc tính nhưng có logic; classmethod nhận cls và thường dùng làm constructor thay thế; staticmethod không nhận self/cls tự động. super() đi theo MRO, không đơn giản là “gọi cha trực tiếp”. Descriptor có __get__, __set__ hoặc __delete__; property và cơ chế method binding dựa vào giao thức này. Ở mức middle cần đọc hiểu cơ chế, không nhất thiết tự viết metaclass.

### Ví dụ chạy được

```bash
python3 examples/14_data_model.py
```

```python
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
```

### Lỗi thường gặp

Nếu tự định nghĩa __eq__, cân nhắc hợp đồng __hash__. Tránh property gây I/O chậm hoặc side effect bất ngờ.

### Tự thực hành

Thêm classmethod from_text để tạo Celsius từ chuỗi.

<details><summary>Xem lời giải tham khảo</summary>

```python
class Celsius:
    def __init__(self, value):
        if value < -273.15:
            raise ValueError("Dưới độ không tuyệt đối")
        self.value = value

    @classmethod
    def from_text(cls, text):
        return cls(float(text))

print(Celsius.from_text("25").value)  # 25.0
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 14`.


<a id="bai-15"></a>

## 15. Iterable, iterator, generator và itertools

Mức độ: **Middle**

Iterable cung cấp iterator qua iter(). Iterator có __next__ và báo StopIteration khi hết. Generator function chứa yield; gọi nó tạo generator, phần thân chỉ chạy khi lấy phần tử. Generator lưu trạng thái tạm dừng và thường chỉ duyệt được một lần.

Dùng yield from để chuyển tiếp việc lặp. itertools hỗ trợ islice, chain, groupby và các công cụ lười; groupby chỉ nhóm phần tử kề nhau có cùng key, nên thường cần sort trước nếu muốn nhóm toàn cục. Dòng xử lý streaming chỉ tiết kiệm bộ nhớ khi các bước không giữ lại toàn bộ dữ liệu.

### Ví dụ chạy được

```bash
python3 examples/15_iterators.py
```

```python
from itertools import islice

def batches(items, size):
    if size <= 0:
        raise ValueError("size phải dương")
    iterator = iter(items)
    while chunk := list(islice(iterator, size)):
        yield chunk

print(list(batches(range(5), 2)))  # [[0, 1], [2, 3], [4]]
gen = (x * 2 for x in range(3))
print(list(gen), list(gen))  # [0, 2, 4] []
```

### Lỗi thường gặp

Sau khi generator đã cạn, list(generator) lần nữa là rỗng. Sorting toàn bộ vẫn cần bộ nhớ dù đầu vào là generator.

### Tự thực hành

Viết generator yield các dòng có qty > 0 từ iterable dict.

<details><summary>Xem lời giải tham khảo</summary>

```python
def positive_rows(rows):
    for row in rows:
        if row["qty"] > 0:
            yield row
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 15`.


<a id="bai-16"></a>

## 16. Hàm bậc cao, decorator và cache

Mức độ: **Middle**

Hàm là object: có thể gán, truyền vào hàm khác hoặc trả về. Decorator nhận callable và trả callable thay thế; @decorator tương đương gán lại tên hàm sau khi định nghĩa.

Wrapper nên dùng functools.wraps để giữ metadata và __wrapped__. Decorator có tham số thường có ba tầng: cấu hình, nhận hàm, wrapper. lru_cache giữ kết quả theo đối số hashable; phù hợp hàm có kết quả ổn định. Cache có thể gây dữ liệu cũ, giữ bộ nhớ hoặc trả lại cùng object mutable. Retry cần giới hạn số lần và chỉ dùng khi thao tác có thể lặp an toàn.

### Ví dụ chạy được

```bash
python3 examples/16_decorators.py
```

```python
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
```

### Lỗi thường gặp

Decorator chạy lúc định nghĩa/import, wrapper chạy khi gọi. Không cache trực tiếp coroutine object bằng lru_cache.

### Tự thực hành

Viết decorator đếm số lần gọi bằng thuộc tính wrapper.calls.

<details><summary>Xem lời giải tham khảo</summary>

```python
from functools import wraps

def counted(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return func(*args, **kwargs)
    wrapper.calls = 0
    return wrapper
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 16`.


<a id="bai-17"></a>

## 17. Type hints, union, TypedDict và Protocol

Mức độ: **Middle**

Type hint mô tả hợp đồng cho người đọc, IDE và công cụ static checking; Python không tự cưỡng chế annotation khi gọi hàm. `str | None` biểu thị có thể thiếu; dùng narrowing bằng if value is None để xử lý an toàn.

TypedDict mô tả shape của dict; dataclass tạo class runtime. Protocol mô tả khả năng cần có theo structural typing, hữu ích để service phụ thuộc giao diện nhỏ thay vì class cụ thể. Generic liên kết kiểu giữa input/output; dùng TypeVar khi cần tương thích Python 3.11. Any làm mất kiểm tra ở vùng dùng nó, không phải thay thế cho thiết kế kiểu.

### Ví dụ chạy được

```bash
python3 examples/17_typing.py
```

```python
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
```

### Lỗi thường gặp

Không coi isinstance(value, list[str]) là kiểm tra hợp lệ: kiểu generic có tham số không dùng như vậy. Validate input ngoài tại runtime.

### Tự thực hành

Viết hàm nhận str | None, trả chuỗi đã strip hoặc chuỗi rỗng.

<details><summary>Xem lời giải tham khảo</summary>

```python
def clean(value: str | None) -> str:
    return "" if value is None else value.strip()
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 17`.


<a id="bai-18"></a>

## 18. Collections, sorting và công cụ chuẩn

Mức độ: **Middle**

Counter đếm tần suất; defaultdict tạo giá trị mặc định khi truy cập khóa chưa có qua []; deque phù hợp thêm/xóa hai đầu. sorted tạo list mới, list.sort sửa tại chỗ và trả None. Sort của Python ổn định: phần tử cùng key giữ thứ tự tương đối.

Dùng key để chỉ rõ tiêu chí; key tuple cho nhiều tiêu chí. heapq.nsmallest/nlargest phù hợp lấy một số ít phần tử từ tập lớn; bisect tìm vị trí trong dãy đã sắp nhưng việc chèn vào list vẫn O(n). functools.partial cố định một phần tham số; operator.itemgetter có thể thay lambda đơn giản.

### Ví dụ chạy được

```bash
python3 examples/18_stdlib.py
```

```python
from collections import Counter, defaultdict, deque
rows = [("A", 2), ("B", 1), ("A", 3)]
totals = defaultdict(int)
for sku, quantity in rows:
    totals[sku] += quantity
print(dict(totals))  # {'A': 5, 'B': 1}
print(Counter("ABACA").most_common(1))  # [('A', 3)]
queue = deque(["A", "B"])
print(queue.popleft())  # A
print(sorted(rows, key=lambda row: (-row[1], row[0])))
```

### Lỗi thường gặp

Đừng gán result = items.sort() rồi mong nhận list. defaultdict.get không gọi default_factory như truy cập [].

### Tự thực hành

Sắp nhân viên theo điểm giảm dần, nếu bằng điểm thì tên tăng dần.

<details><summary>Xem lời giải tham khảo</summary>

```python
rows = [("Huy", 8), ("An", 9), ("Binh", 8)]
print(sorted(rows, key=lambda row: (-row[1], row[0])))
# [('An', 9), ('Binh', 8), ('Huy', 8)]
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 18`.


<a id="bai-19"></a>

## 19. Ngày giờ, regex và chuẩn hóa dữ liệu

Mức độ: **Middle**

datetime naive không có thông tin múi giờ; aware có tzinfo. Dùng datetime.now(timezone.utc) cho thời điểm UTC và ZoneInfo khi cần quy tắc múi giờ địa phương. date dùng cho ngày nghiệp vụ không có giờ. timedelta biểu diễn khoảng thời gian, không phải tháng lịch.

Regex dùng cho pattern vừa đủ rõ; re.fullmatch kiểm tra toàn chuỗi, re.search tìm ở bất kỳ vị trí. Raw string r"..." giảm nhầm escape. Không dùng regex thay parser cho JSON/HTML phức tạp. Chuẩn hóa rồi validate theo quy tắc nghiệp vụ; lỗi phải cho biết dòng và trường gây lỗi.

### Ví dụ chạy được

```bash
python3 examples/19_dates_regex.py
```

```python
import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

print(bool(re.fullmatch(r"[A-Z]{2}-\d{3}", "AB-012")))  # True
moment = datetime(2026, 12, 2, 0, 0, tzinfo=timezone.utc)
print(moment.astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).isoformat())
# 2026-12-02T07:00:00+07:00
```

### Lỗi thường gặp

Không so sánh thứ tự giữa datetime naive và aware. replace(tzinfo=...) gắn nhãn múi giờ, không phải chuyển đổi thời điểm như astimezone.

### Tự thực hành

Kiểm tra mã dạng SP- và bốn chữ số ASCII.

<details><summary>Xem lời giải tham khảo</summary>

```python
import re

def valid_sku(value):
    return re.fullmatch(r"SP-[0-9]{4}", value) is not None
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 19`.


<a id="bai-20"></a>

## 20. Unit test, mock, logging và debug

Mức độ: **Middle**

Unit test kiểm tra hành vi có ý nghĩa: input bình thường, biên và thất bại. Tách logic thuần để test trực tiếp; dùng TemporaryDirectory cho file. unittest có sẵn trong standard library, không cần framework ngoài.

Mock thay dependency ngoài để kiểm soát thời gian, mạng hoặc lỗi; patch tại nơi tên được tra cứu. Không mock tất cả logic đến mức test chỉ xác nhận mock. Dùng logging thay print trong thư viện, logger theo __name__; logger.exception bên trong except ghi traceback. breakpoint giúp kiểm tra trạng thái; không để debug vô tình dừng chương trình khi bàn giao.

### Ví dụ chạy được

```bash
python3 examples/20_testing.py
```

```python
import unittest
from unittest.mock import Mock

def deliver(sender, message):
    sender.send(message)

class DeliveryTests(unittest.TestCase):
    def test_delivery(self):
        sender = Mock()
        deliver(sender, "ready")
        sender.send.assert_called_once_with("ready")

if __name__ == "__main__":
    unittest.main()
```

### Lỗi thường gặp

Không dùng assert cho validation người dùng. Trong test, ưu tiên assertEqual/assertRaises với thông báo giúp chẩn đoán; tránh test phụ thuộc thứ tự hay thời gian chính xác.

### Tự thực hành

Viết test cho chia số: trường hợp bình thường và chia cho 0.

<details><summary>Xem lời giải tham khảo</summary>

```python
import unittest

class DivideTests(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(6 / 3, 2)
    def test_zero(self):
        with self.assertRaises(ZeroDivisionError):
            6 / 0
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 20`.


<a id="bai-21"></a>

## 21. Thread, process, GIL và chia sẻ trạng thái

Mức độ: **Middle**

Concurrency là tổ chức nhiều công việc tiến triển chồng lấp; parallelism là thực thi đồng thời thực sự. ThreadPoolExecutor thường phù hợp I/O blocking; ProcessPoolExecutor phù hợp CPU-bound Python khi chi phí tạo process và truyền dữ liệu hợp lý.

Trong CPython build có GIL, một thread thực thi bytecode Python tại một thời điểm; I/O và một số extension có thể nhả GIL. Python 3.13 trở lên có build free-threaded tùy chọn, nên không khẳng định mọi Python luôn có GIL. GIL không phải cơ chế bảo vệ transaction nghiệp vụ. Dùng Lock hoặc queue cho state dùng chung, và tránh lock lồng nhau không có thứ tự.

### Ví dụ chạy được

```bash
python3 examples/21_concurrency.py
```

```python
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

lock = Lock()
counts = {"done": 0}
def work(value):
    with lock:
        counts["done"] += 1
    return value * value

with ThreadPoolExecutor(max_workers=2) as pool:
    print(list(pool.map(work, [1, 2, 3])))  # [1, 4, 9]
print(counts["done"])  # 3
```

### Lỗi thường gặp

Không dựa vào thao tác có vẻ atomic để bảo vệ chuỗi đọc–sửa–ghi. Process có bộ nhớ riêng; hàm truyền cho process thường cần import/pickle được.

### Tự thực hành

Chọn công cụ cho tải 100 file bằng thư viện blocking và tính CPU nặng.

<details><summary>Xem lời giải tham khảo</summary>

```python
# I/O blocking: ThreadPoolExecutor, giới hạn số worker và đặt timeout I/O.
# CPU-bound Python: ProcessPoolExecutor, đo chi phí truyền dữ liệu.
# Không cần thêm worker nếu công việc nhỏ hơn overhead điều phối.
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 21`.


<a id="bai-22"></a>

## 22. Async, await, timeout và cancellation

Mức độ: **Middle**

async def tạo coroutine function; gọi nó trả coroutine object chứ chưa chạy thân hàm. await cho phép tác vụ chờ một awaitable. Event loop thường chuyển tác vụ ở điểm await có nhường quyền, không biến mọi lệnh thành song song.

Dùng asyncio.run ở entry point. TaskGroup (3.11+) quản lý vòng đời nhóm task: chờ các task hoàn thành, hủy task còn lại khi một task lỗi không phải cancellation, và tổng hợp lỗi phù hợp. asyncio.timeout giới hạn thời gian của một khối. Hạn chế concurrency bằng Semaphore. Dọn dẹp trong finally và thường phát lại CancelledError. Blocking I/O cần đưa sang thread hoặc dùng thư viện async tương ứng.

### Ví dụ chạy được

```bash
python3 examples/22_asyncio.py
```

```python
import asyncio

async def fetch(code):
    await asyncio.sleep(0.01)  # mô phỏng I/O, không gọi mạng
    return code.lower()

async def main():
    async with asyncio.timeout(2):
        async with asyncio.TaskGroup() as group:
            tasks = [group.create_task(fetch(code)) for code in ["A", "B"]]
    print([task.result() for task in tasks])  # ['a', 'b']

if __name__ == "__main__":
    asyncio.run(main())
```

### Lỗi thường gặp

time.sleep trong coroutine chặn event loop. await hai coroutine lần lượt là tuần tự; muốn chồng lấp phải lập lịch task hoặc dùng TaskGroup/gather.

### Tự thực hành

Giới hạn chỉ hai coroutine được vào vùng I/O cùng lúc.

<details><summary>Xem lời giải tham khảo</summary>

```python
import asyncio

async def limited(code, semaphore):
    async with semaphore:
        await asyncio.sleep(0.01)
        return code
# Tạo asyncio.Semaphore(2) bên trong main rồi truyền cho các task.
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 22`.


<a id="bai-23"></a>

## 23. Hiệu năng, độ phức tạp và chất lượng thiết kế

Mức độ: **Middle**

Tối ưu bắt đầu từ xác định dữ liệu, tải và nút thắt. Dùng perf_counter đo khoảng thời gian, timeit cho microbenchmark, cProfile để tìm hàm tốn thời gian và tracemalloc để theo dõi cấp phát Python. So sánh trong điều kiện tương đương; một phép đo đơn lẻ chưa phải kết luận.

Thay vòng lặp tra cứu lặp lại O(n*m) bằng index dict có thể đổi thuật toán về O(n+m). Streaming giảm bộ nhớ nhưng không thay thế việc giới hạn output hoặc số key nhóm. Dùng function nhỏ, dependency rõ, exception có ngữ cảnh; tối ưu để người sau đọc được. Khi giao tiếp qua mạng, timeout, giới hạn concurrency và idempotency thường quan trọng hơn micro-optimization.

### Ví dụ chạy được

```bash
python3 examples/23_performance.py
```

```python
from time import perf_counter
products = [{"sku": "A", "name": "Motor"}, {"sku": "B", "name": "Sensor"}]
start = perf_counter()
index = {product["sku"]: product for product in products}
print(index["B"]["name"])  # Sensor
elapsed = perf_counter() - start
print(elapsed >= 0)  # True; không cố định thời gian cụ thể
```

### Lỗi thường gặp

Không tối ưu theo cảm giác hoặc dùng benchmark quá nhỏ khác thực tế. Big-O mô tả xu hướng tăng, không quyết định tuyệt đối tốc độ trên dữ liệu nhỏ.

### Tự thực hành

Tối ưu việc tìm tên theo sku cho hàng nghìn dòng đơn hàng.

<details><summary>Xem lời giải tham khảo</summary>

```python
def attach_names(lines, products):
    index = {item["sku"]: item["name"] for item in products}
    return [{**line, "name": index.get(line["sku"], "Unknown")} for line in lines]
# Nếu sku sản phẩm phải duy nhất, validate trùng trước khi tạo index.
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 23`.


<a id="bai-24"></a>

## 24. Biên dữ liệu, bảo mật và thực hành code an toàn

Mức độ: **Middle**

Dữ liệu từ file, HTTP, biến môi trường và người dùng đều cần kiểm tra theo hợp đồng: có trường bắt buộc, đúng kiểu, đúng miền giá trị và giới hạn kích thước. Type hint không thay thế việc này. Không tự đổi dữ liệu sai thành 0 vì có thể biến lỗi thành báo cáo có vẻ hợp lệ.

Không dùng eval/exec để đọc cấu hình. JSON là lựa chọn cho dữ liệu đơn giản; ast.literal_eval chỉ dùng cho literal Python phù hợp và vẫn cần giới hạn tài nguyên với input không tin cậy. Khi gọi subprocess, truyền danh sách đối số và giữ shell=False; kiểm soát cả chương trình lẫn đối số được phép. Dùng secrets cho token, hashlib cho digest; mật khẩu cần thuật toán dẫn xuất mật khẩu chuyên dụng và salt, không chỉ SHA-256.

Context manager cũng hữu ích ngoài file: lock, transaction và cấu hình tạm. Khi tự viết bằng contextlib.contextmanager, đặt phần thu hồi trong finally để vẫn dọn dẹp nếu code trong with phát sinh lỗi.

### Ví dụ chạy được

```bash
python3 examples/24_safe_input.py
```

```python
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
```

### Lỗi thường gặp

Không ghi token vào repository hoặc log. Không xem việc xử lý exception là thay thế cho validation. Đường dẫn do người dùng nhập cần được giới hạn khi ứng dụng chỉ cho phép truy cập một thư mục.

### Tự thực hành

Viết hàm nhận đường dẫn tương đối trong một thư mục gốc, từ chối đường dẫn thoát ra ngoài.

<details><summary>Xem lời giải tham khảo</summary>

```python
from pathlib import Path

def within_root(root: Path, relative: str) -> Path:
    root = root.resolve()
    candidate = (root / relative).resolve()
    if not candidate.is_relative_to(root):
        raise ValueError("Đường dẫn nằm ngoài thư mục cho phép")
    return candidate
# Đây là kiểm tra đường dẫn cho bài tập cục bộ; không tự giải quyết
# cuộc đua symlink khi có bên khác thay filesystem đồng thời.
```

</details>

Ôn câu hỏi chủ đề này: `python3 -m python_core_lab questions --lesson 24`.


## Đọc tiếp từ tài liệu chính thức

Xem [SOURCES.md](SOURCES.md) để đào sâu theo từng nhóm chủ đề.
