# Lộ trình ôn trong 4 tuần

Dành 60–90 phút mỗi buổi, 6 buổi/tuần. Nếu một chủ đề chưa vững, thêm một buổi thực hành trước khi chuyển tiếp. Tốc độ học không phải tiêu chí đánh giá năng lực.

| Tuần | Buổi | Nội dung | Kết quả cần tự làm được |
|---|---|---|---|
| 1 | 1–6 | Bài 01–06 | Đọc code cơ bản, chọn collection, phân biệt mutation/rebind, xử lý chuỗi |
| 2 | 7–12 | Bài 07–12 | Viết hàm, giải thích scope/copy, bắt lỗi cụ thể, đọc CSV theo dòng |
| 3 | 13–18 | Bài 13–18 | Thiết kế dataclass, đọc property/MRO, dùng generator/decorator/type hints |
| 4 | 19–24 | Bài 19–24 và dự án thực hành | Viết test, giải thích thread/async, tìm nút thắt, hoàn thiện báo cáo |

## Một buổi học

1. 10 phút: trả lời lại 3 câu đã học hôm trước, chưa xem đáp án.
2. 20 phút: đọc một bài trong HANDBOOK; tự dự đoán output rồi chạy ví dụ.
3. 20 phút: gõ lại bài tập trong file mới, thay dữ liệu và thử trường hợp lỗi.
4. 15 phút: chạy quiz theo chủ đề; giải thích thành tiếng bằng lời của mình.
5. 10 phút: ghi lại lỗi hiểu nhầm, ví dụ default list dùng chung hoặc generator đã cạn.

## Bài kiểm tra đầu vào

Tự giải thích các câu trong QUESTIONS: mutable/immutable, list/set/dict, default argument, shallow copy, generator, exception và async. Câu nào chưa giải thích được thì quay lại bài tương ứng. Không cần bắt đầu lại từ đầu nếu bạn đã làm chắc phần cơ bản.

## Mốc tự đánh giá

- Sau tuần 1: tự viết lọc, nhóm, đếm và sắp dữ liệu mà không cần copy lời giải.
- Sau tuần 2: đọc CSV có quote, giữ nguyên dữ liệu đầu vào, thông báo lỗi đúng dòng và không nuốt lỗi.
- Sau tuần 3: giải thích closure, decorator, generator một lượt, type hint không validate runtime và super đi theo MRO.
- Sau tuần 4: tự xây lại bài báo cáo, viết test cho dữ liệu lỗi, giải thích độ phức tạp và chọn thread/process/async theo công việc.

## Ôn phỏng vấn

Chọn 10 câu ngẫu nhiên, trả lời mỗi câu trong 30–90 giây theo thứ tự: khái niệm → ví dụ nhỏ → khi dùng → lỗi hay gặp. Với bài tình huống, nói rõ giả định trước khi chọn giải pháp. Nếu muốn luyện tiếng Anh, tự nói lại câu ngắn sau khi đã hiểu nội dung tiếng Việt; bộ câu trả lời hiện tại viết bằng tiếng Việt.

Một người đạt mức middle không cần thuộc toàn bộ standard library, nhưng cần tự tra tài liệu, viết test, giải thích tradeoff và xử lý dữ liệu sai có chủ đích.
