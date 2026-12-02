# Hermes Agent + DeepSeek API

Project chạy **Hermes Agent chính thức của Nous Research**, sử dụng trực tiếp
**DeepSeek API**. Mặc định trợ lý trả lời bằng tiếng Việt. Hermes cung cấp chat,
tool calling, thao tác file/terminal, bộ nhớ và lịch sử hội thoại.

Phiên bản ghim: `v0.23.5`, commit `a428f5344f777ccafe389c79d5b09384abef1437`.
Model mặc định: `deepseek-v4-pro`. Provider `deepseek` gọi `https://api.deepseek.com`.

## Chạy trên Linux / macOS / WSL

Cần Git và Python 3.11 trở lên để bootstrap. Package manager của Hermes tự tải
Python và các dependency đúng phiên bản; không cần cài chúng vào Python hệ thống.
Lần đầu cần mạng và vài GB dung lượng. Project không yêu cầu Docker.

```bash
cd /home/huylq/bhsoft/huylq/projects/hermes-deepseek
python3 hermes.py install
```

Lệnh cài tự tạo `.env` nếu chưa có. Mở file này bằng editor và điền:

```dotenv
DEEPSEEK_API_KEY=your-api-key
```

Lấy key từ [DeepSeek Platform](https://platform.deepseek.com/api_keys).
Key và tài khoản cần có quyền sử dụng model được cấu hình.

```bash
# Kiểm tra CLI và key cục bộ.
python3 hermes.py check

# Kiểm tra xác thực thật qua GET /models, chưa gửi prompt sinh nội dung.
python3 hermes.py check --live

# Chat tương tác.
python3 hermes.py chat

# Một câu hỏi rồi thoát.
python3 hermes.py chat -q "Giải thích ngắn gọn bạn có thể giúp tôi việc gì" --oneshot

# Chat không bật công cụ.
python3 hermes.py chat -t ""
```

Các lệnh `chat` dùng DeepSeek thật và tính phí theo tài khoản API.
Terminal chạy trên máy hiện tại với quyền của người dùng. Thư mục làm việc ban
đầu là `workspace/`; đây là thư mục làm việc, không phải sandbox bảo mật.
Các cơ chế hỏi duyệt của Hermes được giữ theo mặc định upstream.

## Cấu hình và dữ liệu

| Đường dẫn | Nội dung |
| --- | --- |
| `.env` | `DEEPSEEK_API_KEY`, không đưa lên Git |
| `config.yaml` | Provider, model, terminal và giới hạn vòng lặp |
| `SOUL.md` | Cách trợ lý trả lời và làm việc |
| `workspace/` | Nơi agent bắt đầu đọc/ghi file |
| `.hermes/` | Bộ nhớ, lịch sử, log và trạng thái runtime; không đưa lên Git |
| `.runtime/` | Source Hermes và công cụ được cài; không đưa lên Git |

`.hermes/config.yaml`, `.hermes/SOUL.md` và `.hermes/.env` là symlink đến các file
của project. Khởi tạo lại không ghi đè file đã có. Không dùng chung dữ liệu với
`~/.hermes`. Source upstream nằm trong `.runtime/hermes-agent`; mã launcher và
cấu hình của project nằm trong repository hiện tại.

Đổi model bằng cách sửa `model.default` trong `config.yaml` theo danh sách từ
`check --live`, hoặc ghi đè cho một phiên:

```bash
python3 hermes.py chat -m MODEL_ID
```

Compression, tiêu đề hội thoại, tìm lịch sử và tóm tắt web dùng provider chính.
Những tính năng khác như xử lý ảnh, tìm kiếm web, Telegram hay Discord có thể
cần cấu hình hoặc dịch vụ bổ sung. Bản cài này bỏ tải Chromium và computer-use
driver; có thể cài riêng khi cần.

Truy cập CLI gốc và kiểm tra cấu hình đã nạp:

```bash
python3 hermes.py run --help
python3 hermes.py run config get model
python3 hermes.py run doctor
```

`run` chuyển tiếp nguyên lệnh sang Hermes; các lệnh cài gateway, update hay
uninstall sẽ thực hiện hành động upstream tương ứng. Project chỉ tự cài runtime,
không tự bật dịch vụ nền. Nếu nâng cấp Hermes, cập nhật đồng thời `VERSION` và
`COMMIT` trong `hermes.py`; `install` từ chối checkout khác phiên bản đã ghim.

## Kiểm tra tích hợp không cần key

```bash
python3 scripts/smoke_test.py
```

Kiểm tra chạy CLI Hermes thật với provider DeepSeek và HTTP server giả lập cục
bộ: xác minh header xác thực, model, đường dẫn chat completions và câu trả lời.
Dữ liệu kiểm tra nằm trong thư mục tạm. Kiểm tra này không chứng minh key thật,
số dư hay phản hồi model thật; dùng `check --live` và một câu chat để xác minh.

## Tài liệu chính thức

- [Hermes tích hợp DeepSeek](https://api-docs.deepseek.com/quick_start/agent_integrations/hermes/)
- [Source Hermes Agent](https://github.com/NousResearch/hermes-agent)
- [Hermes providers](https://hermes-agent.nousresearch.com/docs/integrations/providers)
- [Hermes configuration](https://hermes-agent.nousresearch.com/docs/user-guide/configuration)
