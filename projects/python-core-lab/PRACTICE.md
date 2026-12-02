# Thực hành tổng hợp: báo cáo chất lượng sản xuất

Bối cảnh giả lập để ôn Python Core: phòng sản xuất gửi CSV, bạn cần kiểm tra từng lệnh, tổng hợp sản lượng theo mã sản phẩm và xuất JSON cho người phụ trách. Đây là bài học chạy cục bộ; không kết nối ERP thật.

## Hợp đồng dữ liệu

Mỗi bản ghi là một lệnh sản xuất, gồm:

| Cột | Kiểu sau parse | Quy tắc |
|---|---|---|
| order_id | str | Bắt buộc, strip khoảng trắng, duy nhất trong file, phân biệt hoa/thường |
| production_date | date | Ngày được `date.fromisoformat` chấp nhận; dữ liệu mẫu dùng YYYY-MM-DD |
| sku | str | Bắt buộc, strip rồi chuyển chữ hoa |
| produced | int | Từ 0 đến 10^9 |
| rejected | int | Từ 0 đến produced |
| unit_cost | Decimal | Hữu hạn, không âm, <= 10^12, tối đa hai chữ số thập phân có nghĩa |

Header bắt buộc đủ sáu cột và không trùng tên; cột bổ sung có tên được chấp nhận. File chỉ có header hợp lệ trả báo cáo rỗng. File không có header là lỗi. Ô trống, thiếu trường hoặc thừa số trường trong một bản ghi là lỗi.

Chi phí bằng **toàn bộ số lượng sản xuất × đơn giá**, gồm cả sản phẩm bị loại. Đơn vị tiền do người cung cấp dữ liệu thống nhất, bài tập không chuyển đổi tiền tệ. `rejected` là số sản phẩm bị loại, không phải số lượt lỗi, nên không vượt sản lượng.

## Tự viết theo tám bước

1. **Model:** tạo dataclass `ProductionRow`, có thuộc tính `accepted = produced - rejected`. Viết test cho một lệnh bình thường.
2. **Parse:** viết `parse_row(raw)` từ dict chuỗi sang model. Dùng Decimal từ chuỗi. Từ chối số âm, ngày sai, NaN, Infinity và giá nhiều hơn hai chữ số thập phân có nghĩa.
3. **CSV:** viết `load_rows(path)` bằng csv.DictReader, UTF-8 có thể có BOM. Không split bằng dấu phẩy. Yield mỗi model để xử lý theo dòng.
4. **Lỗi:** bổ sung ReportError có ngữ cảnh bản ghi và dòng CSV. Khi phát hiện dữ liệu sai, dừng ngay; không bỏ qua dòng lỗi rồi tạo báo cáo thiếu mà người dùng không biết.
5. **Lệnh trùng:** lưu set order_id và báo lỗi khi trùng. Phân biệt duplicate nghiệp vụ với hai lệnh khác nhau của cùng SKU.
6. **Tổng hợp:** viết `summarize(rows)` nhận iterable model đã validate. Nhóm theo SKU; cộng sản lượng, số bị loại và chi phí. Tính tỷ lệ trên tổng số lượng.
7. **CLI:** nhận input và output qua argparse. Khi có lỗi trả exit code 2. Không ghi đè file trừ khi có --force; không ghi vào chính file input.
8. **Test:** kiểm tra số liệu mẫu, đầu vào rỗng, lượng sản xuất bằng 0, mã trùng, CSV có quote, dữ liệu sai và lỗi qua CLI.

Sau mỗi bước, viết test rồi chạy lại toàn bộ. Xem lời giải tham khảo trong [production.py](python_core_lab/production.py) và [CLI](python_core_lab/__main__.py) sau khi tự thử.

## Kết quả đúng cho file mẫu

```bash
python3 -m python_core_lab report data/production.csv
```

| SKU | Sản xuất | Bị loại | Đạt | Tỷ lệ loại (%) | Chi phí |
|---|---:|---:|---:|---:|---:|
| SP-A | 150 | 6 | 144 | 4.00 | 1875.00 |
| SP-B | 80 | 2 | 78 | 2.50 | 1600.00 |
| SP-C | 0 | 0 | 0 | 0.00 | 0.00 |

JSON giữ số tiền và phần trăm dưới dạng chuỗi để bảo toàn cách biểu diễn hai chữ số thập phân. Làm tròn hiển thị dùng Decimal context mặc định (`ROUND_HALF_EVEN`); ứng dụng thực tế cần thống nhất quy tắc với nghiệp vụ. SKU được sắp tăng dần để output ổn định.

Hai lệnh có tỷ lệ 10% (1/10) và 1% (1/100) tạo tỷ lệ chung 2/110 ≈ **1.82%**, không phải (10% + 1%)/2 = 5.5%.

## Những điểm cần giải thích khi phỏng vấn

- Vì sao chọn Decimal thay float và dataclass thay dict thô cho model?
- Tại sao cùng SKU được lặp nhưng cùng order_id lại bị lỗi?
- Vì sao generator đọc file không đồng nghĩa bộ nhớ hằng số?
- Set kiểm tra trùng dùng O(số lệnh) bộ nhớ; dict tổng hợp dùng O(số SKU). Thời gian đọc/tổng hợp trung bình O(n), cộng O(k log k) khi sắp k SKU.
- Khi code consume hết generator hoặc có lỗi bên trong generator, with đóng file. Nếu caller dừng sớm rồi giữ generator còn sống, cần chủ động close; không dựa vào GC để dọn tài nguyên đúng lúc.
- summarize yêu cầu model đã hợp lệ. Dataclass không tự validate; gọi thẳng constructor có thể vượt invariant, nên biên input phải đi qua parse_row/load_rows.

## Bài nâng cấp để tự làm tiếp

1. Thêm bộ lọc khoảng ngày: viết test để xác định lệnh ngoài kỳ có tham gia kiểm tra trùng hay không.
2. Xuất thêm CSV lỗi: xác định rõ khi nào báo cáo được coi là đủ dữ liệu, tổng số lệnh hợp lệ và không hợp lệ.
3. Tổng hợp theo ngày và SKU, vẫn giữ tỷ lệ có trọng số.
4. Đọc input rất lớn: đo bằng tracemalloc; phân tích giới hạn của set ID. Thử SQLite có unique constraint nếu set quá lớn.
5. Thêm repository Protocol để thay CSV bằng nguồn khác mà không sửa hàm tính báo cáo.
6. Mô phỏng lấy nhiều file qua I/O: giới hạn worker, timeout, xử lý partial failure; không dùng thread chỉ để “cho code trông middle”.

Các mục nâng cấp là bài tự luyện chưa được triển khai sẵn; lời giải hoàn chỉnh của pipeline cơ bản đã có trong dự án.
