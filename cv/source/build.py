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
.sk{margin:1px 0}.sk b{color:#14284a}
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
  ('Odoo &amp; Python Development · Team Lead','03/2026 - Hiện tại','Công ty Bắc Hà',[
   'Team Lead dự án AVB (bán hàng, kế toán) và Corp (bán hàng B2B, tích hợp Salesforce).',
   'Xây dựng nền tảng AI tích hợp Odoo 18 và hệ thống sản xuất, kho cho công ty dược (Odoo 19).',
   'Phát triển công cụ Python: đối soát dữ liệu, bot giám sát, chương trình kiểm thử bo mạch điện tử.']),
  ('Odoo Development','08/2023 - 03/2026','Công ty Cổ phần Công nghệ Mate JSC',[
   'Phát triển ERP Tân Phát, E-Contract, Quỹ Trò Nghèo Vùng Cao, E-learning: tùy chỉnh module, giao diện OWL, tích hợp API; phối hợp BA, QA, PM.']),
  ('Odoo Development · Freelancer','03/2025 - 07/2025','Dự án hồ sơ bệnh án điện tử, quản lý bệnh viện',[
   'Phát triển quản lý giường bệnh, điều trị nội trú, phân quyền hồ sơ bệnh án.']),
  ('Odoo Development','11/2022 - 07/2023','Công ty Cổ phần Công nghệ Viindoo',[
   'Nâng cấp sản phẩm từ Odoo 14 lên 15, tối ưu hiệu năng; tham gia triển khai Staging / Production.'])],
 role="Vai trò: Python Developer tại các dự án công cụ và tự động hóa; Odoo Development, Team Lead tại Corp và ERP Tân Phát.",
 proj=[
  ('Nền tảng AI tích hợp Odoo 18 (AI Business Management Platform)','Bắc Hà · Python, FastAPI, PostgreSQL, pgvector, Odoo 18, Docker',[
   '<b>Accounting Automation:</b> AI trích xuất hóa đơn đầu vào, đối chiếu Odoo, phát hiện trùng và kiểm tra hợp lệ trước khi tạo bút toán nháp.',
   '<b>Natural Language Operations:</b> AI Agent giúp nhân viên kinh doanh tra khách hàng, tồn kho và lập báo giá nháp bằng ngôn ngữ tự nhiên.',
   '<b>AI Guardrails:</b> Truy vấn theo quyền người dùng Odoo; RAG với pgvector chỉ trả về tài liệu người dùng được phép xem.',
   '<b>Integration &amp; Deployment:</b> Giao tiếp hai chiều Odoo – FastAPI (HMAC, retry an toàn); MCP Server; đóng gói Docker Compose.']),
  ('Chương trình kiểm thử bo mạch điện tử (ECB-100)','6 tháng · Python, Excel, DMM, Frequency Counter, Oscilloscope, Test Fixture/Jig',[
   '<b>Specification:</b> Phân tích Test Specification, xác định 8 Test Items và tiêu chuẩn PASS/FAIL theo LSL/USL.',
   '<b>Test Station:</b> Chương trình kiểm thử tự động bằng Python; lớp giao tiếp DMM, Frequency Counter, Oscilloscope; Test Fixture/Jig.',
   '<b>Test Sequence:</b> Test Limits, Test Parameters, tự động thử lại khi lỗi tiếp xúc hoặc thiết bị, ghi log để phân tích Test Failure.',
   '<b>Analysis &amp; Reporting:</b> Báo cáo Excel tự động (Summary, CPK, Pareto, GR&amp;R); công cụ GR&amp;R theo ANOVA; theo dõi CPK, FPY, UPH theo tiêu chí PVT.']),
  ('Công cụ tự động xử lý dữ liệu &amp; xuất báo cáo (Internal CLI Tool)','Python Developer · Python, Pandas, OpenPyXL, Regex, Schedule',[
   '<b>Data Processing:</b> CLI tổng hợp, chuẩn hóa và đối soát dữ liệu từ 15–20 file Excel, CSV, JSON; loại bản ghi trùng và dữ liệu lỗi.',
   '<b>Reporting:</b> Tự động xuất báo cáo Excel theo biểu mẫu công ty, đánh dấu dòng bất thường, chạy định kỳ cuối ngày.',
   '<b>Result:</b> Rút ngắn thời gian xử lý từ hơn 1 giờ xuống còn khoảng 10 phút, giảm sai sót thủ công.']),
  ('Bot giám sát hệ thống &amp; cảnh báo công việc','Python Developer · Python, REST API, Webhooks, Telegram API, Linux Cronjob, Redmine',[
   '<b>Monitoring:</b> Dịch vụ chạy ngầm (Cronjob) quét log, kiểm tra dịch vụ, API nội bộ và trạng thái công việc từ Redmine.',
   '<b>Alerting:</b> Phân loại mức ưu tiên (lỗi bất thường, review đình trệ, sắp quá hạn); gửi cảnh báo và báo cáo cuối ngày qua Telegram.',
   '<b>Result:</b> Phát hiện và xử lý sự cố sớm hơn 50%.']),
  ('Quản lý sản xuất và kho cho công ty dược','Bắc Hà · Odoo 19 Enterprise, Python, PostgreSQL, OWL',[
   '<b>Costing &amp; Quotation:</b> Costing Sheet (nguyên liệu, bao bì, chi phí chung, lợi nhuận, VAT), duyệt nhiều cấp, tạo báo giá và xuất Excel.',
   '<b>R&amp;D:</b> Quản lý các vòng làm mẫu, mẫu thử và tài liệu, liên kết với Costing Sheet.',
   '<b>Manufacturing &amp; Inventory:</b> Tách lệnh sản xuất giữ thông tin lô; chuyển nguyên liệu về kho sản xuất; gom đơn mua theo nhà cung cấp.',
   '<b>Quality Control:</b> Bắt buộc COA và hạn sử dụng theo lô; lưu phiếu kiểm nghiệm; tự chuyển hàng dễ cháy về vị trí an toàn.',
   '<b>Documents:</b> In hồ sơ lô sản xuất, mã vạch SKU/LOT, dashboard vận hành.']),
  ('Corp - Bán hàng B2B và tích hợp Salesforce','Bắc Hà · Team Lead · Odoo, Python, Salesforce API',[
   '<b>B2B Sales:</b> Tùy chỉnh quy trình báo giá, đơn bán và chính sách giá cho khách hàng doanh nghiệp.',
   '<b>Salesforce Integration:</b> API đồng bộ dữ liệu Odoo – Salesforce: ánh xạ dữ liệu, ghi nhận lỗi.']),
  ('ERP Tân Phát','Mate JSC · Team Lead · 11 tháng · 6 thành viên · Odoo, Python',[
   '<b>ERP:</b> Triển khai Mua hàng, Bán hàng, Loyalty, Website, CRM; nhận yêu cầu từ PM, phân công và review mã nguồn.']),
  ('Hợp đồng điện tử E-Contract','Mate JSC · 10 tháng · 9 thành viên · Odoo, OWL, Python',[
   '<b>E-Signing:</b> Quản lý và ký số hợp đồng PDF, DOCX, XML, USB Token; OWL kéo-thả đặt vị trí ký; Plugin USB Token.']),
  ('Hồ sơ bệnh án điện tử và quản lý bệnh viện','Freelancer · 03/2025 - 07/2025 · 6 thành viên · Odoo',[
   '<b>Hospital Management:</b> Phân tích quy trình khám chữa bệnh; quản lý giường bệnh, điều trị nội trú, phân quyền hồ sơ.']),
  ('Nâng cấp sản phẩm Viindoo','11/2022 - 07/2023 · 21 thành viên',[
   '<b>Upgrade:</b> Nâng cấp Odoo 14 lên 15, tối ưu hiệu năng; triển khai Staging / Production, cập nhật tài liệu kỹ thuật.'])],
 skills=[('Backend', 'Python, FastAPI, Odoo (module, ORM, OWL), REST API, JSON-RPC, Webhook, HMAC, Salesforce API'), ('SQL &amp; Database', 'SQL, PostgreSQL, pgvector, SQLAlchemy, Alembic, Redis'), ('AI', 'LLM API (Gemini), RAG, AI Agent / Function Calling, MCP Server'), ('Data &amp; Automation', 'Pandas, OpenPyXL, Regex, Schedule, Telegram API'), ('Công cụ', 'Git, Docker, Docker Compose, Linux (Cronjob), Redmine, JavaScript')],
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
  ('Odoo &amp; Python Development · Team Lead','03/2026 - Present','Bac Ha Company',[
   'Team Lead of AVB (sales, accounting) and Corp (B2B sales, Salesforce integration).',
   'Built an AI platform integrated with Odoo 18 and a production and warehouse system for a pharmaceutical company (Odoo 19).',
   'Built Python tools: data reconciliation, monitoring bot, electronic board test program.']),
  ('Odoo Development','08/2023 - 03/2026','Mate Technology JSC',[
   'Developed Tan Phat ERP, E-Contract, Quy Tro Ngheo Vung Cao and E-learning: module customization, OWL screens, API integration; worked with BAs, QA and PMs.']),
  ('Odoo Development · Freelancer','03/2025 - 07/2025','Electronic medical records and hospital management project',[
   'Built bed management, inpatient treatment and access control for medical records.']),
  ('Odoo Development','11/2022 - 07/2023','Viindoo Technology JSC',[
   'Upgraded the product from Odoo 14 to 15 and improved performance; took part in Staging / Production deployments.'])],
 role="Role: Python Developer on tooling and automation projects; Odoo Development, Team Lead on Corp and Tan Phat ERP.",
 proj=[
  ('AI Platform Integrated with Odoo 18 (AI Business Management Platform)','Bac Ha · Python, FastAPI, PostgreSQL, pgvector, Odoo 18, Docker',[
   '<b>Accounting Automation:</b> AI extracts vendor-bill data, checks it against Odoo, detects duplicates and validates before a draft entry is created.',
   '<b>Natural Language Operations:</b> AI Agent lets salespeople look up customers, check stock and create draft quotations in plain language.',
   '<b>AI Guardrails:</b> Queries run as the Odoo user; RAG on pgvector returns only documents the user may see.',
   '<b>Integration &amp; Deployment:</b> Two-way Odoo – FastAPI communication (HMAC, safe retries); MCP Server; Docker Compose packaging.']),
  ('Electronic Control Board Test Program (ECB-100)','6 months · Python, Excel, DMM, Frequency Counter, Oscilloscope, Test Fixture/Jig',[
   '<b>Specification:</b> Analyzed the Test Specification; defined 8 Test Items and PASS/FAIL criteria from LSL/USL.',
   '<b>Test Station:</b> Automated Python test program; drivers for DMM, Frequency Counter and Oscilloscope; Test Fixture/Jig.',
   '<b>Test Sequence:</b> Test Limits and Parameters; automatic retry on contact or instrument errors; logging for Test Failure analysis.',
   '<b>Analysis &amp; Reporting:</b> Automatic Excel reports (Summary, CPK, Pareto, GR&amp;R); ANOVA GR&amp;R tool; CPK, FPY, UPH tracking against PVT criteria.']),
  ('Data Processing &amp; Report Automation Tool (Internal CLI Tool)','Python Developer · Python, Pandas, OpenPyXL, Regex, Schedule',[
   '<b>Data Processing:</b> CLI that merges, cleans and reconciles data from 15–20 Excel, CSV and JSON files; removes duplicate and invalid records.',
   '<b>Reporting:</b> Exports Excel reports in the company template, highlights unusual rows, runs on a daily schedule.',
   '<b>Result:</b> Cut processing time from over 1 hour to about 10 minutes and reduced manual errors.']),
  ('System Monitoring &amp; Task Alert Bot','Python Developer · Python, REST API, Webhooks, Telegram API, Linux Cronjob, Redmine',[
   '<b>Monitoring:</b> Background service (Cronjob) that scans logs, checks internal services and APIs and reads task status from Redmine.',
   '<b>Alerting:</b> Priority filter (unusual errors, stuck reviews, near deadlines); alerts and an end-of-day summary via Telegram.',
   '<b>Result:</b> Incidents found and fixed 50% sooner.']),
  ('Manufacturing &amp; Warehouse Management for a Pharmaceutical Company','Bac Ha · Odoo 19 Enterprise, Python, PostgreSQL, OWL',[
   '<b>Costing &amp; Quotation:</b> Costing Sheet (materials, packaging, overhead, profit, VAT) with multi-level approval, quotation creation and Excel export.',
   '<b>R&amp;D:</b> Managed sample rounds, test samples and documents, linked to the Costing Sheet.',
   '<b>Manufacturing &amp; Inventory:</b> Split manufacturing orders while keeping lots; moved materials to the production warehouse; consolidated purchase orders per vendor.',
   '<b>Quality Control:</b> Required COA and expiry date per lot; stored inspection reports; moved flammable goods to a safe location automatically.',
   '<b>Documents:</b> Batch-record printing, SKU/LOT barcodes, operations dashboard.']),
  ('Corp - B2B Sales &amp; Salesforce Integration','Bac Ha · Team Lead · Odoo, Python, Salesforce API',[
   '<b>B2B Sales:</b> Customized quotation, sales order and pricing flows for business customers.',
   '<b>Salesforce Integration:</b> Odoo – Salesforce sync API with data mapping and error logging.']),
  ('Tan Phat ERP','Mate JSC · Team Lead · 11 months · 6 members · Odoo, Python',[
   '<b>ERP:</b> Delivered Purchase, Sales, Loyalty, Website and CRM; took requirements from the PM, assigned tasks and reviewed code.']),
  ('E-Contract','Mate JSC · 10 months · 9 members · Odoo, OWL, Python',[
   '<b>E-Signing:</b> Contract management and signing for PDF, DOCX, XML and USB Token; drag-and-drop OWL signature placement; USB Token plugin.']),
  ('Electronic Medical Records &amp; Hospital Management','Freelancer · 03/2025 - 07/2025 · 6 members · Odoo',[
   '<b>Hospital Management:</b> Analyzed the treatment process; built bed management, inpatient treatment and record access control.']),
  ('Viindoo Product Upgrade','11/2022 - 07/2023 · 21 members',[
   '<b>Upgrade:</b> Upgraded Odoo 14 to 15, improved performance; Staging / Production deployment and technical documentation.'])],
 skills=[('Backend', 'Python, FastAPI, Odoo (module, ORM, OWL), REST API, JSON-RPC, Webhook, HMAC, Salesforce API'), ('SQL &amp; Database', 'SQL, PostgreSQL, pgvector, SQLAlchemy, Alembic, Redis'), ('AI', 'LLM API (Gemini), RAG, AI Agent / Function Calling, MCP Server'), ('Data &amp; Automation', 'Pandas, OpenPyXL, Regex, Schedule, Telegram API'), ('Tools', 'Git, Docker, Docker Compose, Linux (Cronjob), Redmine, JavaScript')],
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
<h2>{d['h_skill']}</h2>{''.join(f'<div class="sk"><b>{k}:</b> {v}</div>' for k, v in d['skills'])}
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
