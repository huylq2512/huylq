# Python Core Lab — ôn lại từ cơ bản đến middle

Dành cho lập trình viên đã dùng Python/Odoo nhưng cần lấy lại nền tảng và luyện phỏng vấn. Nội dung bằng tiếng Việt, giữ thuật ngữ tiếng Anh để bạn nhận diện khi đọc tài liệu hoặc trả lời phỏng vấn.

**24 bài học · 24 ví dụ chạy độc lập · 24 bài tập kèm lời giải · 100 câu hỏi–trả lời · một dự án báo cáo sản xuất có test.** Dùng Python 3.11 trở lên, chỉ dùng thư viện chuẩn; không cần API key, database hay cài dependency.

## Bắt đầu đọc ở đâu?

| Tài liệu | Dùng để làm gì? |
|---|---|
| [HANDBOOK.md](HANDBOOK.md) | Học tuần tự: khái niệm, code, lỗi thường gặp, bài tập và lời giải |
| [QUESTIONS.md](QUESTIONS.md) | 100 câu hỏi và đáp án, chia theo chủ đề |
| [PRACTICE.md](PRACTICE.md) | Bài tập tổng hợp và hướng dẫn tự xây pipeline báo cáo sản xuất |
| [ROADMAP.md](ROADMAP.md) | Lịch ôn 4 tuần và tiêu chí tự đánh giá |
| [SOURCES.md](SOURCES.md) | Tài liệu Python chính thức theo nhóm kiến thức |

## Chạy ngay

Từ thư mục kho mã:

```bash
cd projects/python-core-lab
python3 --version
python3 -m python_core_lab list
python3 -m python_core_lab lesson 2
python3 examples/02_objects.py
python3 -m python_core_lab questions --lesson 2
python3 -m python_core_lab quiz --lesson 2 --count 4
python3 -m python_core_lab quiz --count 10 --seed 42
python3 -m python_core_lab report data/production.csv
python3 -m unittest discover -s tests -v
```

Lệnh `quiz` cho bạn tự nhập câu trả lời rồi mới hiện đáp án tham khảo. Đây là cách tự đánh giá, không tự chấm đúng/sai bằng từ khóa hoặc AI. Nhập `q` để kết thúc. `--seed` giúp lặp lại cùng bộ câu khi cần.

Xuất báo cáo ra file mới:

```bash
python3 -m python_core_lab report data/production.csv --output /tmp/python-core-production.json
```

Nếu file đã tồn tại, CLI từ chối ghi đè; thêm `--force` khi bạn muốn thay thế. File output không được trùng input. CLI trả mã lỗi 2 nếu dữ liệu không hợp lệ hoặc không đọc/ghi được file.

Không cần venv vì không có dependency ngoài. Nếu muốn tách môi trường học, dùng `python3 -m venv .venv` và kích hoạt trước; không commit thư mục `.venv`.

## Nội dung

| Mức | Bài | Trọng tâm |
|---|---|---|
| Cơ bản | 01–07 | Interpreter, biến/object, số, chuỗi, collection, vòng lặp, hàm |
| Củng cố | 08–12 | Scope/closure, copy/bộ nhớ, exception, file/CSV/JSON, module/package |
| Middle | 13–18 | OOP/dataclass, data model/MRO, generator, decorator, typing, collections/sorting |
| Middle thực hành | 19–24 | Ngày giờ/regex, test/log/debug, thread/process/GIL, asyncio, hiệu năng, biên dữ liệu |

Mức middle ở đây tập trung vào khả năng đọc, giải thích và viết code Python đáng tin cậy. Framework web, SQL chuyên sâu, machine learning, C extension và metaclass nâng cao không nằm trong phạm vi Python Core này.

## Cấu trúc

```text
content/curriculum.json   Nguồn nội dung bài học, bài tập, đáp án và câu hỏi
examples/                24 file ví dụ, chạy trực tiếp từng file
python_core_lab/
  __main__.py            CLI: list, lesson, questions, quiz, report
  production.py          Model, parser CSV, validation, tổng hợp báo cáo
data/production.csv      Dữ liệu mẫu có sản phẩm không phát sinh sản lượng
tests/                   Test nghiệp vụ, CLI và kiểm tra ví dụ chạy được
tools/build_docs.py      Dựng lại HANDBOOK, QUESTIONS và examples từ nội dung
```

Để chỉnh bài học, sửa `content/curriculum.json`, sau đó chạy:

```bash
python3 tools/build_docs.py
python3 -m unittest discover -s tests -v
```

Xem bài thực hành, tự viết lại các hàm trước khi đọc `production.py`. Khi làm được một bài, giải thích vì sao dùng cấu trúc dữ liệu đó và chỉ ra ít nhất một trường hợp lỗi.
