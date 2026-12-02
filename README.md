# Huylq · Các dự án AI và tài liệu cá nhân

Kho mã chứa các dự án độc lập trong `projects/`, gồm các dự án AI và tài liệu thực hành Python:

| Dự án | Mục đích | Bắt đầu |
|---|---|---|
| AI Business Management Platform | Tích hợp AI với Odoo 18: hóa đơn, tri thức, agent, MCP và chat Odoo AI trong Discuss | [README dự án](projects/ai-business-platform/README.md) |
| Hermes + DeepSeek | Chạy Hermes Agent với các model DeepSeek qua gateway GWAI | [README Hermes](projects/hermes-deepseek/README.md) |
| Python Core Lab | Ôn Python từ cơ bản đến middle: 24 bài học, 100 câu hỏi–trả lời, ví dụ và dự án báo cáo sản xuất | [Bắt đầu học Python](projects/python-core-lab/README.md) |

## AI trên Odoo

Odoo quản lý dữ liệu nghiệp vụ và phân quyền. Addon `ai_business_integration` kết nối tới dịch vụ FastAPI để gọi model AI, trích xuất hóa đơn và đồng bộ tài liệu. Backend dùng PostgreSQL/pgvector và Redis.

Người dùng có thể mở **Discuss → Odoo AI** hoặc menu chat góc phải để hỏi về sản phẩm, giá, tồn kho, khách hàng và đơn bán. Mỗi người có cuộc chat riêng; tra cứu chạy theo quyền tài khoản của người hỏi. Bản chat hiện tại chỉ đọc dữ liệu.

Các chức năng khác gồm **AI Extract → Review AI extraction → áp dụng vào hóa đơn nháp**, hỏi đáp tài liệu có dẫn nguồn, agent tạo đề xuất báo giá cần con người phê duyệt và MCP cho ứng dụng bên ngoài.

- [Hướng dẫn chạy và cấu trúc dự án](projects/ai-business-platform/README.md)
- [Cấu hình addon và sử dụng Odoo AI](projects/ai-business-platform/docs/odoo-addon.md)
- [Sơ đồ các luồng gọi Odoo ↔ AI](projects/ai-business-platform/docs/diagrams/README.md)
- [Nhật ký ngày 02/12/2026](projects/ai-business-platform/docs/worklogs/2026-12-02.md)

## Hermes + DeepSeek

Launcher cài phiên bản Hermes đã ghim và dùng cấu hình riêng của dự án. Gateway hiện tại là `https://1gw.gwai.cloud`, giao thức Anthropic Messages, provider `custom:gwai`. Model mặc định là `deepseek-v4-pro`; hai lựa chọn khác là `deepseek-v4.1-flash` và `deepseek-v4.1-flash-1017`.

```bash
cd projects/hermes-deepseek
python3 hermes.py install
# Điền DEEPSEEK_API_KEY vào .env cục bộ.
python3 hermes.py check
python3 hermes.py chat
```

Hai dự án có cấu hình provider độc lập. Cấu hình DeepSeek trong Hermes không tự đổi provider của backend Odoo AI.

## Cập nhật lúc 14:45 ngày 02/12/2026 (UTC+07:00)

**Chat Odoo AI đã tạm dùng DeepSeek qua GWAI và trả lời thành công trên UI cổng 8069.** Gemini giữ nguyên cho các luồng AI khác. Đặt `ODOO_CHAT_PROVIDER=inherit` và tạo lại backend để chat quay về Gemini; không mất lịch sử. Xem [hướng dẫn cấu hình](projects/ai-business-platform/docs/odoo-addon.md#temporary-deepseek-override-for-discuss).

## Trạng thái bàn giao trước khi chuyển provider ngày 02/12/2026

Odoo AI đã được cài vào Odoo local, nhận câu hỏi và trả thông báo qua chat native. Bộ test addon đạt **56 test, 0 lỗi**. Khi thử model thật, backend Gemini trả **HTTP 503 do quá tải**, nên chưa xác nhận được câu trả lời tra cứu thành công trên giao diện. Phần test sử dụng tiếp do người dùng thực hiện sau.

API key, `.env`, lịch sử hội thoại và bản sao lưu database chỉ lưu cục bộ. Các thư mục `cv/`, `docs/`, `interview/` chứa tài liệu khác của kho mã.
