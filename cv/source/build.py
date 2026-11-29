"""Build the VI/EN CV PDFs: python3 build.py (needs google-chrome)."""
import html, shutil, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Merriweather:wght@400;700&family=Source+Sans+3:ital,wght@0,400;0,600;0,700;1,400&display=swap');
@page{size:A4;margin:26px 0 20px}@page :first{margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:'Source Sans 3','Segoe UI',sans-serif;font-size:9.4pt;line-height:1.30;color:#1a1a1a}
.contact{background:#f4f7fb;text-align:center;font-size:8.2pt;padding:7px 0;color:#333;border-bottom:1px solid #e0e6ee}
.contact span{margin:0 12px}
.head{background:#f4f7fb;text-align:center;padding:14px 0 10px;border-bottom:2px solid #1f3a5f;position:relative;min-height:112px}
.head img{position:absolute;left:34px;top:10px;width:72px;height:96px;object-fit:cover;border:1.5px solid #1f3a5f}
.head .t{padding-top:22px}
.head h1{font-family:'Merriweather',serif;font-size:17pt;margin:0;color:#14284a}
.head div{font-size:9pt;font-weight:600;color:#1f3a5f;margin-top:4px}
.page{padding:0 34px}
h2{font-family:'Merriweather',serif;font-size:10.3pt;letter-spacing:.3px;text-transform:uppercase;color:#14284a;border-bottom:1.6px solid #1f3a5f;padding-bottom:3px;margin:12px 0 6px}
.job{margin-bottom:9px}
.row{display:flex;justify-content:space-between;font-weight:700;color:#14284a}
.row .d{font-weight:400;color:#333;font-size:8.6pt}
.co{font-style:italic;color:#555;margin:1px 0 3px}
ul{margin:0;padding-left:15px}
li{margin:1.5px 0}
.role{font-style:italic;font-size:8.4pt;color:#555;margin-bottom:6px}
.proj{margin-bottom:5px}.proj li{break-inside:avoid}
.pt{font-weight:700;color:#14284a;break-after:avoid}
.pt span{font-weight:400;color:#444;font-size:8.6pt}
.edu b{color:#14284a}
.edus{display:flex;gap:40px}.edus .edu{flex:1}
.oth{margin:0 0 3px;font-weight:700;color:#14284a}.oth span{font-weight:400;color:#444;font-size:8.6pt}
"""

def li(items): return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"
def jobs(items):
    return "".join(
        f'<div class="job"><div class="row"><span>{t}</span><span class="d">{d}</span></div>'
        f'<div class="co">{c}</div>{li(b)}</div>' for t, d, c, b in items)
def projs(items):
    out = []
    for n, (t, meta, b) in enumerate(items):
        out.append(f'<div class="proj{" first" if n == 0 else ""}"><div class="pt">{t} <span>· {meta}</span></div>{li(b)}</div>')
    return "".join(out)

VI = dict(
 lang="vi", contact_loc="Ngã Ba Kim - Mù Cang Chải - Lào Cai", title="Software Engineer",
 h_sum="Tóm tắt", h_skill="Kỹ năng", h_exp="Kinh nghiệm làm việc", h_proj="Dự án tiêu biểu", h_edu="Học vấn",
 summary="Lập trình viên Odoo và Python với hơn 4 năm kinh nghiệm phát triển, tùy chỉnh hệ thống ERP trên các phiên bản 15.0–19.0. Có kinh nghiệm xây dựng công cụ tự động hóa bằng Python: xử lý dữ liệu và xuất báo cáo, bot giám sát hệ thống và cảnh báo công việc, chương trình kiểm thử cho các công ty sản xuất. Có kinh nghiệm làm việc với nhiều nghiệp vụ như CRM, Bán hàng, Kế toán, Nhân sự, Sản xuất, Kho, Mua hàng, Kiểm soát chất lượng và Thương mại điện tử. Bên cạnh chuyên môn lập trình hiện đã và đang đảm nhiệm vai trò Team Lead, phối hợp cùng các thành viên và điều phối công việc để đáp ứng yêu cầu dự án.",
 exp=[
  ("Odoo &amp; Python Development · Team Lead","03/2026 - Hiện tại","Công ty Bắc Hà",[
   "Tham gia dự án AVB về bán hàng, kế toán và dự án Corp về bán hàng B2B, tích hợp Salesforce.",
   "Đảm nhiệm vai trò Team Lead cho hai dự án AVB và Corp.",
   "Thực hiện dự án quản lý sản xuất và kho cho công ty dược (Odoo 19 Enterprise), trong đó có phiếu tính giá thành (Costing Sheet).",
   "Xây dựng từ xa chương trình kiểm thử cho khách hàng sản xuất bo mạch điện tử: phân tích Test Specification, cấu hình Test Station và Test Sequence, thực hiện GR&R và xây dựng công cụ tính GR&R, theo dõi CPK/FPY/UPH, xác nhận PVT.",
   "Xây dựng công cụ CLI bằng Python (Pandas, OpenPyXL, Schedule) tự động gom, chuẩn hóa và đối soát số liệu từ 15–20 file, xuất báo cáo Excel; rút thời gian xử lý hằng ngày từ hơn 1 tiếng xuống còn khoảng 10 phút.",
   "Xây dựng bot Python (Redmine, Telegram) giám sát log, dịch vụ và tiến độ công việc, gửi cảnh báo tức thời; giúp phát hiện sự cố sớm hơn 50%."]),
  ("Odoo Development","08/2023 - 03/2026","Công ty Cổ phần Công nghệ Mate JSC",[
   "Phát triển các dự án ERP Tân Phát, E-Contract, Quỹ Trò Nghèo Vùng Cao và E-learning.",
   "Phối hợp BA phân tích nghiệp vụ; tùy chỉnh module, phát triển giao diện OWL, tích hợp API, kiểm thử và hỗ trợ vận hành."]),
  ("Odoo Development · Freelancer","03/2025 - 07/2025","Dự án quản lý hồ sơ bệnh án điện tử, quản lý bệnh viện",[
   "Phân tích quy trình khám chữa bệnh; phát triển quản lý giường bệnh, điều trị nội trú và phân quyền hồ sơ bệnh án điện tử."]),
  ("Odoo Development","11/2022 - 07/2023","Công ty Cổ phần Công nghệ Viindoo",[
   "Nâng cấp sản phẩm từ Odoo 14 lên 15, tối ưu hiệu năng và điều chỉnh tính năng theo yêu cầu nghiệp vụ.",
   "Tham gia triển khai Staging / Production; cập nhật tài liệu kỹ thuật và lịch sử thay đổi."])],
 role="Vai trò: Python Developer tại các dự án công cụ và tự động hóa; Odoo Development, Team Lead tại Corp và ERP Tân Phát.",
 proj=[
  ('Nền tảng AI tích hợp Odoo 18 (AI Business Management Platform)','Bắc Hà · Python, FastAPI, PostgreSQL, pgvector, Odoo 18, Docker',[
   '<b>AI-powered Accounting Automation:</b> Phát triển quy trình xử lý hóa đơn đầu vào, tích hợp AI để tự động trích xuất thông tin, đối chiếu dữ liệu với Odoo, phát hiện hóa đơn trùng lặp và kiểm tra tính hợp lệ trước khi tạo bút toán nháp.',
   '<b>Natural Language Business Operations:</b> Xây dựng AI Agent cho phép nhân viên kinh doanh truy vấn khách hàng, kiểm tra tồn kho và lập báo giá bằng ngôn ngữ tự nhiên; tích hợp với Odoo để truy xuất dữ liệu thực tế và tạo báo giá nháp, hỗ trợ kiểm soát giá bán và hàng hóa giữ chỗ.',
   '<b>AI Guardrails &amp; Data Security:</b> Thiết kế cơ chế kiểm soát quyền truy cập dữ liệu cho AI, thực thi truy vấn theo danh tính người dùng Odoo; triển khai RAG với pgvector, kiểm soát nguồn dữ liệu và truy xuất tài liệu phù hợp với quyền hạn người dùng.',
   '<b>System Integration &amp; Deployment:</b> Thiết kế cơ chế giao tiếp hai chiều giữa Odoo và FastAPI, triển khai xác thực HMAC, xử lý lỗi và cơ chế retry an toàn; xây dựng MCP Server để mở rộng khả năng tích hợp công cụ AI bên ngoài và đóng gói hệ thống bằng Docker Compose.']),
  ('Chương trình kiểm thử bo mạch điện tử (ECB-100)','6 tháng · Python, Excel, DMM, Frequency Counter, Oscilloscope, Test Fixture/Jig',[
   '<b>Test Engineering &amp; Specification Analysis:</b> Phân tích Test Specification, xác định 8 Test Items, Test Points và xây dựng tiêu chuẩn PASS/FAIL dựa trên LSL/USL, bao gồm giới hạn một phía và hai phía.',
   '<b>Automated Test Station Development:</b> Phát triển chương trình kiểm thử tự động bằng Python cho model bo mạch ECB-100, xây dựng lớp giao tiếp thiết bị đo DMM, Frequency Counter và Oscilloscope; thiết kế Test Fixture/Jig để kiểm tra tiếp xúc và mô phỏng sai số kẹp.',
   '<b>Test Sequence &amp; Troubleshooting:</b> Xây dựng Test Sequence với Test Limits và Test Parameters; triển khai cơ chế tự động thử lại khi xảy ra lỗi tiếp xúc hoặc thiết bị, ghi log và debug để phục vụ phân tích nguyên nhân Test Failure.',
   '<b>Test Data Analysis &amp; Reporting:</b> Sử dụng Python và OpenPyXL xử lý dữ liệu kiểm thử, phân tích lỗi bằng Pareto và tự động xuất báo cáo Excel gồm Summary, CPK, Pareto, GR&amp;R và dữ liệu gốc.',
   '<b>Measurement System Analysis (GR&amp;R):</b> Xây dựng công cụ tính GR&amp;R theo phương pháp ANOVA với mô hình 10 boards × 3 operators × 3 trials; đánh giá độ lặp lại, độ tái lập và phát hiện các hạng mục không đạt yêu cầu.',
   '<b>Production Performance Monitoring:</b> Theo dõi và phân tích CPK, FPY và UPH theo tiêu chí PVT (FPY ≥ 95%, CPK ≥ 1.33, UPH ≥ 90); xây dựng unit test cho logic kiểm thử và thống kê dữ liệu.']),
  ('Công cụ tự động xử lý dữ liệu &amp; xuất báo cáo (Internal CLI Tool)','Python Developer · Python, Pandas, OpenPyXL, Regex, Schedule',[
   '<b>Data Processing Automation:</b> Phát triển công cụ CLI tự động tổng hợp và đối soát dữ liệu cuối ngày từ 15–20 file Excel, CSV và JSON của nhiều bộ phận vận hành, thay thế quy trình thao tác thủ công và copy-paste.',
   '<b>Data Normalization &amp; Validation:</b> Xây dựng pipeline xử lý dữ liệu đa nguồn bằng Pandas và Regex, chuẩn hóa định dạng ngày tháng, số điện thoại, mã giao dịch và loại bỏ bản ghi trùng lặp hoặc dữ liệu không hợp lệ.',
   '<b>Reconciliation &amp; Exception Detection:</b> Phát triển module đối soát chéo giữa các nguồn dữ liệu, phát hiện sai lệch số liệu và tính toán các chỉ số tổng hợp theo từng nhóm nghiệp vụ.',
   '<b>Automated Reporting:</b> Sử dụng OpenPyXL tự động tạo báo cáo Excel theo biểu mẫu chuẩn của công ty, định dạng và đánh dấu các dòng dữ liệu bất thường; tích hợp Schedule để thực thi tác vụ định kỳ cuối ngày.',
   '<b>Performance Improvement:</b> Tối ưu quy trình tổng hợp và xuất báo cáo, rút ngắn thời gian xử lý từ hơn 1 giờ xuống còn khoảng 10 phút, giảm sai sót do thao tác thủ công.']),
  ('Bot tự động giám sát hệ thống &amp; cảnh báo công việc','Python Developer · Python, Requests, REST API, Webhooks, Telegram API, Linux Cronjob, Redmine',[
   '<b>System Monitoring Automation:</b> Phát triển dịch vụ chạy ngầm định kỳ trên server Linux bằng Cronjob, quét log hệ thống, kiểm tra trạng thái dịch vụ và API nội bộ, thay thế việc kiểm tra thủ công trên nhiều nền tảng.',
   '<b>Task Tracking Integration:</b> Tích hợp Redmine qua REST API để thu thập trạng thái công việc của team phân tán.',
   '<b>Alert Prioritization:</b> Xây dựng bộ lọc phân loại mức ưu tiên để nhận diện lỗi bất thường, tiến độ review code đình trệ và đầu việc sắp quá hạn.',
   '<b>Real-time Notification:</b> Tích hợp Webhooks và Telegram API để đẩy cảnh báo tức thời và báo cáo tóm tắt cuối ngày về nhóm chat của team.',
   '<b>Performance Improvement:</b> Giúp đội kỹ thuật phát hiện và xử lý sự cố sớm hơn 50%, giảm thời gian kiểm tra thủ công mỗi ngày.']),
  ('Quản lý sản xuất và kho cho công ty dược','Bắc Hà · Odoo 19 Enterprise, Python, PostgreSQL, OWL',[
   '<b>Costing &amp; Quotation Management:</b> Xây dựng Costing Sheet gồm nguyên liệu, vật tư tiêu hao, bao bì cấp 1 và cấp 2 theo từng quy cách đóng gói, chi phí sản xuất chung, lợi nhuận và VAT; thiết kế quy trình duyệt nhiều cấp (chuyên môn, kinh doanh, người duyệt cuối), tạo báo giá và xuất Excel.',
   '<b>R&amp;D Sample Management:</b> Phát triển luồng nghiên cứu phát triển mẫu, quản lý các vòng làm mẫu, mẫu thử và tài liệu, liên kết với Costing Sheet.',
   '<b>Manufacturing &amp; Inventory Customization:</b> Tùy chỉnh tách lệnh sản xuất vẫn giữ thông tin lô, chuyển nguyên liệu từ các kho theo nhóm về kho nguyên liệu sản xuất, gom đơn mua nguyên liệu và bao bì theo nhà cung cấp từ các lệnh sản xuất thuộc cùng một đơn bán.',
   '<b>Quality Control Rules:</b> Thiết lập quy tắc bắt buộc COA và hạn sử dụng theo lô khi nhập kho, lưu phiếu kiểm nghiệm ở bước QC, tự động chuyển hàng dễ cháy về vị trí kho an toàn sau khi QC đạt.',
   '<b>Documents &amp; Dashboard:</b> Phát triển in hồ sơ lô sản xuất (4 tài liệu Word, tải ZIP nhiều lệnh), mã vạch lô theo SKU/LOT và dashboard vận hành; nghiệm thu theo yêu cầu nghiệp vụ và sửa lỗi.']),
  ('Corp - Bán hàng B2B và tích hợp Salesforce','Bắc Hà · Team Lead · Odoo, Python, Salesforce API',[
   '<b>B2B Sales Process:</b> Phát triển hệ thống bán hàng B2B trên Odoo, tùy chỉnh quy trình báo giá, đơn bán và chính sách giá cho khách hàng doanh nghiệp.',
   '<b>Salesforce Integration:</b> Phát triển API tích hợp Odoo và Salesforce để đồng bộ dữ liệu khách hàng và hoạt động kinh doanh, xử lý ánh xạ dữ liệu và ghi nhận lỗi.',
   '<b>Team Leadership:</b> Điều phối công việc và phối hợp với các thành viên trong nhóm để đáp ứng yêu cầu dự án.']),
  ('ERP Tân Phát','Mate JSC · Team Lead · 11 tháng · 6 thành viên (1 PM, 1 Team Lead, 3 Dev, 1 BA) · Odoo, Python',[
   '<b>ERP Implementation:</b> Triển khai ERP cho công ty bán hàng và thương mại điện tử, gồm các phân hệ Mua hàng, Bán hàng, Loyalty, Website và CRM.',
   '<b>Team Leadership:</b> Tiếp nhận yêu cầu từ PM, lập kế hoạch, phân công nhiệm vụ, review giải pháp và mã nguồn.']),
  ('Hợp đồng điện tử E-Contract','Mate JSC · 10 tháng · 9 thành viên (1 PM, 2 BA, 2 QA, 4 Dev) · Odoo, OWL, Python',[
   '<b>E-Signing Solution:</b> Xây dựng giải pháp quản lý và ký số hợp đồng trên Odoo, hỗ trợ PDF, DOCX, XML và ký qua USB Token.',
   '<b>Signature Placement UI:</b> Phát triển OWL Components giao diện kéo-thả để cấu hình vị trí ký, quản lý vòng đời tài liệu đến khi ký xong.',
   '<b>Digital Certificate Integration:</b> Phát triển Plugin kết nối USB Token và ký số XML bằng chứng thư số; tham gia Code Review.']),
  ('Hồ sơ bệnh án điện tử và quản lý bệnh viện','Freelancer · 03/2025 - 07/2025 · 6 thành viên (1 PM, 5 Dev) · Odoo',[
   '<b>Business Analysis:</b> Phân tích quy trình khám chữa bệnh.',
   '<b>Hospital Management Development:</b> Phát triển quản lý giường bệnh, điều trị nội trú và phân quyền hồ sơ bệnh án điện tử.']),
  ('Nâng cấp sản phẩm Viindoo','11/2022 - 07/2023 · 21 thành viên (2 PM, 8 QA, 11 Dev)',[
   '<b>Version Upgrade:</b> Nâng cấp sản phẩm từ Odoo 14 lên 15, điều chỉnh tính năng theo yêu cầu nghiệp vụ.',
   '<b>Performance Optimization:</b> Tối ưu hiệu năng sản phẩm.',
   '<b>Deployment &amp; Documentation:</b> Tham gia triển khai Staging / Production; cập nhật tài liệu kỹ thuật và lịch sử thay đổi.'])],
 h_other="Dự án khác",
 other=[
  ("AVB - Quản lý bán hàng và kế toán","Bắc Hà · Team Lead"),
  ("Quỹ Trò Nghèo Vùng Cao","Mate JSC · 4 tháng · 5 thành viên (1 PM, 1 BA, 1 QA, 2 Dev)"),
  ("E-learning","Mate JSC · 4 tháng · 9 thành viên (1 PM, 2 BA, 2 QA, 4 Dev)")],
 edu=[("Chuyên ngành Công nghệ thông tin","Trường Đại học Mở Hà Nội","GPA 3.5")],
 out="LuuQuangHuy_CV_VI.pdf")

EN = dict(
 lang="en", contact_loc="Nga Ba Kim - Mu Cang Chai - Lao Cai", title="Software Engineer",
 h_sum="Summary", h_skill="Skills", h_exp="Work Experience", h_proj="Key Projects", h_edu="Education",
 summary="Odoo and Python developer with over 4 years of experience building and customizing ERP systems on Odoo 15.0–19.0. Built Python tools for data processing and reports, a bot that monitors systems and tasks, and test programs for manufacturing companies. Worked on many business areas: CRM, Sales, Accounting, HR, Manufacturing, Inventory, Purchase, Quality Control and E-commerce. Also works as a Team Lead, working with team members and organizing tasks to meet project needs.",
 exp=[
  ("Odoo &amp; Python Development · Team Lead","03/2026 - Present","Bac Ha Company",[
   "Worked on the AVB project (sales and accounting) and the Corp project (B2B sales with Salesforce integration).",
   "Served as Team Lead for both AVB and Corp.",
   "Worked on a manufacturing and warehouse project for a pharmaceutical company (Odoo 19 Enterprise), including the Costing Sheet.",
   "Built a test program remotely for a client that makes electronic control boards: read the Test Specification, set up the Test Station and Test Sequence, did GR&amp;R and built a GR&amp;R calculation tool, tracked CPK/FPY/UPH and checked PVT.",
   "Built a Python CLI tool (Pandas, OpenPyXL, Schedule) that collects, cleans and compares data from 15–20 files and exports Excel reports; cut daily work from over 1 hour to about 10 minutes.",
   "Built a Python bot (Redmine, Telegram) that checks logs, services and task progress and sends alerts right away; the team found problems 50% sooner."]),
  ("Odoo Development","08/2023 - 03/2026","Mate Technology JSC",[
   "Developed the Tan Phat ERP, E-Contract, Quy Tro Ngheo Vung Cao (charity fund) and E-learning projects.",
   "Worked with BAs to understand requirements; customized modules, built OWL screens, connected APIs, tested and supported operations."]),
  ("Odoo Development · Freelancer","03/2025 - 07/2025","Electronic medical records and hospital management project",[
   "Analyzed the medical examination process; built bed management, inpatient treatment and access control for electronic medical records."]),
  ("Odoo Development","11/2022 - 07/2023","Viindoo Technology JSC",[
   "Upgraded the product from Odoo 14 to 15, improved performance and changed features to fit business needs.",
   "Helped deploy to Staging / Production; updated technical documents and change logs."])],
 role="Role: Python Developer on tooling and automation projects; Odoo Development, Team Lead on Corp and Tan Phat ERP.",
 proj=[
  ('AI Platform Integrated with Odoo 18 (AI Business Management Platform)','Bac Ha · Python, FastAPI, PostgreSQL, pgvector, Odoo 18, Docker',[
   '<b>AI-powered Accounting Automation:</b> Built a vendor-bill process that uses AI to extract data automatically, check it against Odoo, detect duplicate bills and validate them before a draft entry is created.',
   '<b>Natural Language Business Operations:</b> Built an AI Agent that lets salespeople look up customers, check stock and create quotations in plain language; it reads real data from Odoo and creates draft quotations, with control over selling prices and reserved stock.',
   '<b>AI Guardrails &amp; Data Security:</b> Designed access control for AI that runs every query as the Odoo user; implemented RAG with pgvector that controls data sources and only retrieves documents the user is allowed to see.',
   '<b>System Integration &amp; Deployment:</b> Designed two-way communication between Odoo and FastAPI with HMAC authentication, error handling and safe retries; built an MCP Server so outside AI tools can connect, and packaged the system with Docker Compose.']),
  ('Electronic Control Board Test Program (ECB-100)','6 months · Python, Excel, DMM, Frequency Counter, Oscilloscope, Test Fixture/Jig',[
   '<b>Test Engineering &amp; Specification Analysis:</b> Analyzed the Test Specification, defined 8 Test Items and Test Points, and set PASS/FAIL criteria from LSL/USL, including one-sided and two-sided limits.',
   '<b>Automated Test Station Development:</b> Built an automated Python test program for the ECB-100 board with a communication layer for DMM, Frequency Counter and Oscilloscope; designed the Test Fixture/Jig to check contact and simulate clamping error.',
   '<b>Test Sequence &amp; Troubleshooting:</b> Built the Test Sequence with Test Limits and Test Parameters; added automatic retry on contact or instrument errors, plus logging and debugging to find the cause of Test Failures.',
   '<b>Test Data Analysis &amp; Reporting:</b> Used Python and OpenPyXL to process test data, analyze failures with Pareto charts and export Excel reports (Summary, CPK, Pareto, GR&amp;R, raw data).',
   '<b>Measurement System Analysis (GR&amp;R):</b> Built a GR&amp;R tool using ANOVA (10 boards × 3 operators × 3 trials) to evaluate repeatability and reproducibility and find items that do not meet requirements.',
   '<b>Production Performance Monitoring:</b> Tracked and analyzed CPK, FPY and UPH against PVT criteria (FPY ≥ 95%, CPK ≥ 1.33, UPH ≥ 90); wrote unit tests for the test and statistics logic.']),
  ('Data Processing &amp; Report Automation Tool (Internal CLI Tool)','Python Developer · Python, Pandas, OpenPyXL, Regex, Schedule',[
   '<b>Data Processing Automation:</b> Built a CLI tool that automatically merges and reconciles end-of-day data from 15–20 Excel, CSV and JSON files from several operations teams, replacing manual work and copy-paste.',
   '<b>Data Normalization &amp; Validation:</b> Built a multi-source pipeline with Pandas and Regex that standardizes dates, phone numbers and transaction IDs and removes duplicate or invalid records.',
   '<b>Reconciliation &amp; Exception Detection:</b> Built a cross-source reconciliation module that finds data differences and calculates summary figures for each business group.',
   '<b>Automated Reporting:</b> Used OpenPyXL to create Excel reports in the company template, highlighting unusual rows; used Schedule to run the job every day.',
   '<b>Performance Improvement:</b> Optimized the reporting process, cutting processing time from over 1 hour to about 10 minutes and reducing manual errors.']),
  ('System Monitoring &amp; Task Alert Bot','Python Developer · Python, Requests, REST API, Webhooks, Telegram API, Linux Cronjob, Redmine',[
   '<b>System Monitoring Automation:</b> Built a background service on a Linux server (Cronjob) that scans system logs and checks internal services and APIs, replacing manual checks across several platforms.',
   '<b>Task Tracking Integration:</b> Integrated Redmine through its REST API to collect task status for a distributed team.',
   '<b>Alert Prioritization:</b> Built a priority filter to flag unusual errors, stuck code reviews and tasks close to their deadline.',
   '<b>Real-time Notification:</b> Used Webhooks and the Telegram API to send instant alerts and an end-of-day summary to the team chat.',
   '<b>Performance Improvement:</b> Helped the engineering team find and fix incidents 50% sooner and cut daily manual checking time.']),
  ('Manufacturing &amp; Warehouse Management for a Pharmaceutical Company','Bac Ha · Odoo 19 Enterprise, Python, PostgreSQL, OWL',[
   '<b>Costing &amp; Quotation Management:</b> Built the Costing Sheet (materials, consumables, primary and secondary packaging per pack size, general manufacturing cost, profit and VAT) with multi-level approval (technical, sales, final approver), quotation creation and Excel export.',
   '<b>R&amp;D Sample Management:</b> Built the R&amp;D flow that manages sample rounds, test samples and documents, linked to the Costing Sheet.',
   '<b>Manufacturing &amp; Inventory Customization:</b> Customized manufacturing orders to split while keeping lot information, to move materials from category warehouses to the production material warehouse, and to consolidate purchase orders per vendor across manufacturing orders of one sales order.',
   '<b>Quality Control Rules:</b> Set rules that require COA and expiry date per lot at receipt, store the inspection report at the QC step, and automatically move flammable goods to a safe location after QC passes.',
   '<b>Documents &amp; Dashboard:</b> Built batch-record printing (4 Word documents, ZIP download for many orders), SKU/LOT lot barcodes and an operations dashboard; handled acceptance against business requirements and fixes.']),
  ('Corp - B2B Sales &amp; Salesforce Integration','Bac Ha · Team Lead · Odoo, Python, Salesforce API',[
   '<b>B2B Sales Process:</b> Built a B2B sales system on Odoo, customizing quotation, sales order and pricing flows for business customers.',
   '<b>Salesforce Integration:</b> Built the Odoo – Salesforce API to sync customer and business data, with data mapping and error logging.',
   '<b>Team Leadership:</b> Coordinated work and collaborated with team members to meet project requirements.']),
  ('Tan Phat ERP','Mate JSC · Team Lead · 11 months · 6 members (1 PM, 1 Team Lead, 3 Dev, 1 BA) · Odoo, Python',[
   '<b>ERP Implementation:</b> Delivered an ERP for a sales and e-commerce company, covering Purchase, Sales, Loyalty, Website and CRM.',
   '<b>Team Leadership:</b> Took requirements from the PM, planned and assigned tasks, and reviewed solutions and code.']),
  ('E-Contract','Mate JSC · 10 months · 9 members (1 PM, 2 BA, 2 QA, 4 Dev) · Odoo, OWL, Python',[
   '<b>E-Signing Solution:</b> Built a contract management and e-signing solution on Odoo supporting PDF, DOCX, XML and USB Token signing.',
   '<b>Signature Placement UI:</b> Built drag-and-drop OWL components to set signature positions and managed the document lifecycle until signing is complete.',
   '<b>Digital Certificate Integration:</b> Built the USB Token plugin and XML signing with digital certificates; took part in code reviews.']),
  ('Electronic Medical Records &amp; Hospital Management','Freelancer · 03/2025 - 07/2025 · 6 members (1 PM, 5 Dev) · Odoo',[
   '<b>Business Analysis:</b> Analyzed the medical examination and treatment process.',
   '<b>Hospital Management Development:</b> Built bed management, inpatient treatment and role-based access to electronic medical records.']),
  ('Viindoo Product Upgrade','11/2022 - 07/2023 · 21 members (2 PM, 8 QA, 11 Dev)',[
   '<b>Version Upgrade:</b> Upgraded the product from Odoo 14 to 15 and adjusted features to business requirements.',
   '<b>Performance Optimization:</b> Optimized product performance.',
   '<b>Deployment &amp; Documentation:</b> Took part in Staging / Production deployments; kept technical documents and change logs up to date.'])],
 h_other="Other Projects",
 other=[
  ("AVB - Sales &amp; Accounting Management","Bac Ha · Team Lead"),
  ("Quy Tro Ngheo Vung Cao (charity fund)","Mate JSC · 4 months · 5 members (1 PM, 1 BA, 1 QA, 2 Dev)"),
  ("E-learning","Mate JSC · 4 months · 9 members (1 PM, 2 BA, 2 QA, 4 Dev)")],
 edu=[("Major: Information Technology","Hanoi Open University","GPA 3.5")],
 out="LuuQuangHuy_CV_EN.pdf")

def render(d):
    body = f"""<!doctype html><html lang="{d['lang']}"><head><meta charset="utf-8"><title>Luu Quang Huy CV</title><style>{CSS}</style></head><body>
<div class="contact"><span>✉ huylq25122000@gmail.com</span><span>☎ 0983.840.617</span><span>⌖ {d['contact_loc']}</span></div>
<div class="head"><img src="photo.jpg" alt=""><div class="t"><h1>Lưu Quang Huy</h1><div>{d['title']}</div></div></div><div class="page">
<h2>{d['h_sum']}</h2><div>{d['summary']}</div>
<h2>{d['h_skill']}</h2><div>Python · SQL · JavaScript · Git · Docker · Linux · API &amp; Webhook · REST API · FastAPI · LLM API · RAG · Pandas · OpenPyXL</div>
<h2>{d['h_exp']}</h2>{jobs(d['exp'])}
<h2>{d['h_proj']}</h2><div class="role">{d['role']}</div>{projs(d['proj'])}
<h2>{d['h_other']}</h2>{"".join(f'<div class="oth">{t} <span>· {m}</span></div>' for t, m in d['other'])}
<h2>{d['h_edu']}</h2><div class="edus">{"".join(f'<div class="edu"><b>{a}</b><br><span class="co">{b}</span><br>{c}</div>' for a, b, c in d['edu'])}</div>
</div></body></html>"""
    src = HERE / f"cv_{d['lang']}.html"
    src.write_text(body, encoding="utf-8")
    subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    "--virtual-time-budget=8000", f"--print-to-pdf={OUT / d['out']}", src.as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

for d in (VI, EN): render(d)
shutil.copy(OUT / EN['out'], OUT / 'LuuQuangHuy-SoftwareEngineering.pdf')
