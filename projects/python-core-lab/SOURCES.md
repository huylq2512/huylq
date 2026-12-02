# Tài liệu đối chiếu và đọc tiếp

Ví dụ nhắm Python 3.11+, được kiểm tra bằng CPython 3.12.3. Liên kết 3.12 giúp đọc theo phiên bản cố định thay vì phụ thuộc trang `/3/` chuyển sang bản mới. Nội dung bài học được biên soạn bằng tiếng Việt; dùng tài liệu chính thức để đào sâu quy tắc và API.

| Nhóm | Nguồn chính thức |
|---|---|
| Cơ bản | [Python Tutorial](https://docs.python.org/3.12/tutorial/) |
| Hàm, argument, vòng lặp | [Control flow](https://docs.python.org/3.12/tutorial/controlflow.html) |
| List, dict, set | [Data structures](https://docs.python.org/3.12/tutorial/datastructures.html) |
| Scope, class, inheritance | [Classes](https://docs.python.org/3.12/tutorial/classes.html) |
| Object và magic methods | [Data model](https://docs.python.org/3.12/reference/datamodel.html) |
| Kiểu và giao thức | [typing](https://docs.python.org/3.12/library/typing.html) |
| Tiền và số thập phân | [decimal](https://docs.python.org/3.12/library/decimal.html) |
| File và dữ liệu | [csv](https://docs.python.org/3.12/library/csv.html), [json](https://docs.python.org/3.12/library/json.html), [pathlib](https://docs.python.org/3.12/library/pathlib.html) |
| Generator và iterator | [itertools](https://docs.python.org/3.12/library/itertools.html) |
| Decorator/cache | [functools](https://docs.python.org/3.12/library/functools.html) |
| Test và log | [unittest](https://docs.python.org/3.12/library/unittest.html), [logging](https://docs.python.org/3.12/library/logging.html) |
| Thread/process | [concurrent.futures](https://docs.python.org/3.12/library/concurrent.futures.html) |
| Coroutine, timeout, TaskGroup | [asyncio tasks](https://docs.python.org/3.12/library/asyncio-task.html) |
| GIL theo bản build | [Free threading từ CPython 3.13](https://docs.python.org/3.13/howto/free-threading-python.html) |
| Đo hiệu năng | [profile](https://docs.python.org/3.12/library/profile.html), [tracemalloc](https://docs.python.org/3.12/library/tracemalloc.html) |

Ghi chú phiên bản: TaskGroup và asyncio.timeout có từ 3.11. Free-threaded build có từ 3.13 dưới dạng tùy chọn; điều đó không có nghĩa mọi interpreter Python đã bỏ GIL. Khi làm dự án thật, kiểm tra đúng interpreter và bản build đang dùng.
