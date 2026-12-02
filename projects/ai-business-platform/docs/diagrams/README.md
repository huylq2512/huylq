# Sơ đồ các action Odoo gọi AI

Các sơ đồ tạo ngày **02/12/2026, khoảng 11:44–11:46 (UTC+07:00)**, trước khi bổ sung chat Discuss. Chúng mô tả các luồng đã có tại thời điểm đó; `agent-odoo` là agent backend/API, chưa mô tả chat Odoo AI mới.

Tải file HTML và mở bằng trình duyệt để xem tương tác. File JSON đi kèm giữ cấu trúc nguồn; báo cáo kiểm tra và ảnh tạm nằm ngoài bản bàn giao Git.

| Luồng | Sơ đồ |
|---|---|
| Đính kèm hóa đơn → AI Extract → dịch vụ AI → nhận kết quả | [AI Extract](ai-extract.html) |
| Review AI extraction → kiểm tra → áp dụng hóa đơn nháp | [Review và áp dụng](review-apply.html) |
| Đồng bộ attachment từ Odoo sang kho tri thức | [Đồng bộ tài liệu](document-sync.html) |
| Settings → AI Integration → Test connection | [Kiểm tra kết nối](test-connection.html) |
| Agent backend tra cứu/tạo đề xuất báo giá qua Odoo | [Agent gọi Odoo](agent-odoo.html) |

Luồng chat mới: Discuss → hàng đợi `ai.chat.request` → cron → FastAPI `/chat/turn` → model chọn công cụ → ORM Odoo theo quyền người hỏi → model soạn câu trả lời → tin nhắn Odoo AI. Chi tiết tại [hướng dẫn addon](../odoo-addon.md) và [nhật ký ngày 02/12/2026](../worklogs/2026-12-02.md).
