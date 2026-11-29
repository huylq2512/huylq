# Phase 7: Odoo ERP Integration (đã thêm vào lộ trình)

> Trạng thái: **đã triển khai (Phase 2–7)**; xem `README.md` và `docs/03`–`05`. Tài liệu này giữ lại các quyết định thiết kế gốc.
> Khác biệt thực tế: quyền `customer:*`, `product:*`, `inventory:*`, `order:*` đã bị gỡ khỏi RBAC (migration 0003); thêm `document:*`, `odoo:*`, `ai:*`.
> Xác thực FastAPI→Odoo dùng thông tin đăng nhập Odoo riêng của từng người dùng (mã hóa Fernet), không dùng tài khoản dịch vụ siêu quyền.

## 0. Quyết định đã chốt

- **Odoo 18** (Community; mã nguồn tham chiếu: `D:\Odoo\Base\CE 18`).
- **Phase 2 được định nghĩa lại** thành *Document Management & Business Gateway*. Odoo là nguồn dữ liệu gốc; FastAPI **không** làm CRM, sản phẩm, kho hay đơn hàng riêng.

### Phase 2 (mới): Document Management & Business Gateway

FastAPI chịu trách nhiệm: (1) quản lý tài liệu (upload, lưu, lấy, quản lý), (2) Business Gateway: lớp dịch vụ tập trung nói chuyện với Odoo, (3) Odoo API Client (xác thực, request, timeout, retry, ánh xạ lỗi), (4) nhật ký tích hợp (request, response, trạng thái, correlation id), (5) chuẩn bị lưu trữ cho kết quả trích xuất, metadata tài liệu, embedding, bản ghi thực thi AI.

Odoo chịu trách nhiệm: CRM/khách hàng, sản phẩm/bảng giá, đơn bán/báo giá, kho, kế toán/hóa đơn.

Yêu cầu: giao diện rõ ràng giữa FastAPI và Odoo; không bao giờ đọc/ghi trực tiếp PostgreSQL của Odoo; idempotency cho thao tác có thể retry; xác thực và phân quyền tối thiểu; kiểm tra nghiệp vụ nằm trong Odoo; test tích hợp với môi trường Odoo thật.

Kết quả bàn giao: API quản lý tài liệu chạy được, Odoo API Client tái sử dụng được, Business Gateway, nhật ký tích hợp + xử lý lỗi, test kết nối Odoo ban đầu, unit test và integration test.

Tác động lên thiết kế Phase 1: các bảng `customers`, `products`, `product_categories`, `warehouses`, `stock_movements`, `sales_orders`, `sales_order_items` trong schema đề xuất ban đầu **bị loại**; các quyền `customer:*`, `product:*`, `inventory:*`, `order:*` trong ma trận RBAC hiện tại sẽ được xem lại (quyền nghiệp vụ thuộc Odoo).

## 1. Tóm tắt yêu cầu

Odoo (18/19) là hệ thống nghiệp vụ chính và là nguồn dữ liệu gốc (khách hàng, sản phẩm, kho, bán hàng, mua hàng, kế toán, tài liệu, phân quyền). FastAPI chỉ là hệ thống AI bên ngoài (trích xuất, RAG, agent, MCP, theo dõi chi phí AI).

Ràng buộc bắt buộc:
- FastAPI **không** ghi trực tiếp vào bảng PostgreSQL của Odoo; mọi thay đổi đi qua API/ORM của Odoo.
- Không nhân bản logic nghiệp vụ của Odoo trong FastAPI.
- Không dùng `sudo()` tràn lan; khi cần quyền cao phải xác thực người khởi tạo.
- Không tự động post bút toán chỉ dựa trên kết quả AI.
- Mọi tính toán tài chính và kiểm tra nghiệp vụ do Odoo thực hiện.

Năm module: (1) trích xuất hóa đơn trong `account.move`, (2) AI Sales Agent (báo giá nháp), (3) AI Inventory Assistant (on-hand / forecast / free / reserved là bốn đại lượng khác nhau), (4) Knowledge Base từ `ir.attachment`, (5) MCP cho Odoo. Addon: `ai_business_integration`.

## 2. Xung đột với kiến trúc Phase 1–6 đã duyệt

Phase 2 ban đầu xây **customers, products, inventory, orders ngay trong PostgreSQL của FastAPI**. Với Phase 7, đó chính là dữ liệu mà Odoo sở hữu, nên nếu làm cả hai sẽ có hai nguồn dữ liệu gốc (đúng điều Phase 7 cấm).

| Thành phần trong Phase 1–6 | Ảnh hưởng của Phase 7 |
|---|---|
| Bảng `customers`, `products`, `stock_movements`, `sales_orders`, `sales_order_items`, `warehouses`, `product_categories` | Trùng với Odoo. Không nên tạo song song. |
| Auth/RBAC (`users`, `roles`, `permissions`) đã làm | Giữ lại cho định danh nền tảng AI, nhưng quyền **nghiệp vụ** phải do Odoo quyết định (ACL + record rules theo user Odoo). |
| `documents`, `document_chunks` + pgvector, `conversations`, `ai_*`, `approval_requests` | Giữ nguyên: đây là phần của FastAPI. `documents` cần thêm khóa nguồn Odoo (model, id, phiên bản, checksum). |
| Tool registry của Agent (Phase 5) và MCP (Phase 6) | Phải gọi qua một lớp "business gateway" (cổng nghiệp vụ). Phase 7 cung cấp bản cài đặt gọi Odoo. |
| Frontend React (Phase 2) | Nhỏ đi nhiều: giao diện nghiệp vụ nằm trong Odoo; React chủ yếu còn là chat AI và quản trị. |

## 3. Việc cần chốt trước khi tiến hành

1. ~~Số phận của Phase 2~~ → **đã chốt** (mục 0).
2. ~~Phiên bản Odoo~~ → **Odoo 18 đã chốt.** Cơ chế API ngoài phải được xác minh trong mã nguồn `D:\Odoo\Base\CE 18` (ví dụ `/jsonrpc`, `/xmlrpc/2`, API key theo user, hay controller tùy biến) thay vì giả định; không dùng tính năng chỉ có ở Odoo 19.
3. **Edition.** Bản local là Community. "Odoo Documents" và OCR hóa đơn gốc là tính năng Enterprise, nên với CE phần Knowledge Base dùng `ir.attachment` (và Knowledge/Documents nếu có Enterprise).
4. **Mô hình xác thực hai chiều** (thiết kế sau khi chốt phiên bản):
   - Odoo → FastAPI: khóa dịch vụ/ký request + ngữ cảnh người dùng Odoo đang thao tác.
   - FastAPI → Odoo: chạy **với quyền của chính người dùng đó** (API key theo user hoặc controller tùy biến xác minh token đã ký), không dùng một tài khoản siêu quyền.
5. **Nơi đặt mã addon** trong repo (đề xuất `odoo-addons/ai_business_integration/`) và cách chạy test Odoo (cần một instance + database Odoo).

## 4. Thứ tự làm đề xuất

1. Phase 2 (mới): quản lý tài liệu + Odoo API Client + Business Gateway + nhật ký tích hợp (không dựng CRM/kho/đơn hàng riêng).
2. Addon khung `ai_business_integration` + kênh xác thực + các tool chỉ-đọc (tìm khách, sản phẩm, tồn kho), dùng cho test kết nối Odoo ban đầu của Phase 2.
3. Phase 3 (trích xuất hóa đơn) → Phase 4 (RAG) → Phase 5 (Agent) → Phase 6 (MCP, giám sát), mỗi phase nối thẳng vào Odoo.
4. Phase 7 hoàn thiện: wizard review, báo giá nháp, đồng bộ tài liệu/quyền, test tích hợp, tài liệu Docker.

## 5. Cảnh báo thực tế

- Phase 7 là phần lớn nhất của dự án (addon Odoo + hai hướng tích hợp + test ở cả hai phía); nên tách thành các bước nhỏ như Phase 1.
- Cần chạy Odoo thật trong Docker (hoặc dùng bản local) để kiểm chứng; "chưa chạy" thì không được coi là "đã test".
- Phần AI (Phase 3 trở đi) cần `OPENAI_API_KEY` của bạn.
