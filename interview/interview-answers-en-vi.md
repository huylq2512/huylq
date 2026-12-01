# Câu trả lời phỏng vấn tiếng Anh và tiếng Việt

Bộ 124 câu trả lời dành cho Lưu Quang Huy, dựa trên CV và dự án trong thư mục huylq, có phần chuẩn bị ứng tuyển LITE-ON Việt Nam và quản lý dự án với Scrum, Waterfall. Tiếng Anh dùng câu ngắn, từ thông dụng; các thuật ngữ cần thiết được giữ lại và giải thích qua ví dụ. Đọc từng ý, ngắt hơi ở dấu chấm và trình bày đủ phần giải thích thay vì chỉ học thuộc câu mở đầu.

Trọng tâm là Python backend, SQL, AI, giải quyết vấn đề, dẫn dắt nhóm và kinh nghiệm dự án. ERP là bối cảnh để giải thích nghiệp vụ; công nghệ cụ thể chỉ được nêu khi cần mô tả đúng hệ thống thực tế. Phần 2 dành ba câu cho ERP và bảy câu cho giải quyết vấn đề. Giữ số thứ tự 1–100 để tiện đối chiếu, nhưng một số câu hỏi đã được thay cho phù hợp vị trí ứng tuyển. Các câu về cách xử lý chưa được xác nhận trong code được viết theo dạng “I would” — tôi sẽ làm như vậy. Nội dung trong dấu [ ] cần điền theo trải nghiệm thật trước khi dùng, đặc biệt là vai trò cá nhân, quy mô nhóm, lý do chuyển việc và số liệu đo lường. Đoạn mô tả hệ thống AI giải thích code hiện có, không tự xác nhận toàn bộ code là do một người viết.

## Trọng tâm ôn tập cho vị trí Python backend

| Nhóm câu | Nội dung | Điều cần thể hiện |
|---|---|---|
| 1–6 | Giới thiệu và kinh nghiệm dự án | Nền tảng Python, trách nhiệm thực tế và khả năng chuyển sang hệ công nghệ khác. |
| 7–9 | ERP | Hiểu dữ liệu và quy trình giữa các bộ phận, giải thích bằng ví dụ đơn giản. |
| 10–16 | Giải quyết vấn đề | Làm rõ vấn đề, tìm nguyên nhân, so giải pháp, kiểm tra kết quả và giao tiếp. |
| 17–28 | AI và thiết kế backend | FastAPI, RAG, tool calling, quyền, validation, retry và giới hạn thực tế. |
| 29–53 | Dự án và tích hợp | Thiết bị, dữ liệu, giao dịch nghiệp vụ, đồng bộ API, tự động hóa và đo kết quả. |
| 54–60 | Lead và bàn giao | Chia việc, ước lượng, hỗ trợ thành viên, review, sự cố và phục hồi. |
| 61–80 | Python | Cấu trúc dữ liệu, OOP, xử lý file, async, hiệu năng và kiểm thử. |
| 81–100 | SQL | JOIN, tổng hợp, window function, index, giao dịch và xử lý đồng thời. |
| 101–112 | Ứng tuyển LITE-ON | Tìm hiểu công ty, động lực chuyển việc, kinh nghiệm phù hợp và câu hỏi cho nhà tuyển dụng. |
| 113–124 | Scrum và Waterfall | So sánh, điểm mạnh và yếu, lý do chuyển đổi, cách áp dụng và trách nhiệm của lead. |

Khi nói về dự án, bắt đầu bằng vấn đề và người sử dụng, sau đó giải thích phần mình làm, giải pháp, cách kiểm tra và kết quả. Tên framework chỉ cần xuất hiện khi người phỏng vấn cần hiểu kiến trúc hoặc hỏi sâu về cách triển khai. Giữ đúng bối cảnh ERP thực tế và nêu rõ kỹ năng có thể áp dụng cho hệ thống backend khác.

## 1 Giới thiệu và kinh nghiệm

### 1 Introduce yourself — Giới thiệu bản thân

**English:**

My name is Luu Quang Huy. I studied Information Technology at Hanoi Open University. I am a software engineer with over four years of experience, mainly working with Python and PostgreSQL. My work includes business software, API integration, data processing, and automated reports. I have also taken on Team Lead responsibilities while continuing to write code.

I started my career at Viindoo, where I worked on upgrading an existing ERP product and improving performance. This helped me learn how to read existing code, understand how different parts of a system work together, and check that changes do not break existing features.

After that, I joined Mate. I worked on projects in areas such as sales, accounting, and attendance. I developed business features, worked with APIs, and built an integration between attendance devices and the employee attendance system. I also worked with business analysts, testers, and project managers. Through these projects, I learned to ask clearer questions and turn business requirements into development tasks.

I now work at Bac Ha, where I am involved in development and team coordination. My work includes B2B sales integration, manufacturing and inventory features, and an AI business platform. The AI platform uses FastAPI, PostgreSQL, and document search. It helps users read invoices, find information, and prepare draft quotations, with permission checks and human approval for important actions. I have also built Python tools for comparing data, creating reports, and sending alerts.

As my role has grown, I have become more involved in planning work, supporting team members, and following delivery progress. I think about the full process: what the user needs, how the data moves, what can go wrong, and how we check the result. I enjoy both solving technical problems and helping the team move forward.

I previously worked in Hai Phong, and my long-term plan is to return and build my life there. I am looking for a role in manufacturing where I can use my Python, SQL, and system integration skills and continue learning. This is why I am interested in the opportunity at LITE-ON. I would like to help improve data flow, reduce manual work, and build reliable tools for daily operations. I hope to bring my experience in business systems and team coordination, learn the team's production processes, and grow with the company over the long term.

**Tiếng Việt:**

Tôi tên là Lưu Quang Huy. Tôi học chuyên ngành Công nghệ thông tin tại Đại học Mở Hà Nội. Tôi là kỹ sư phần mềm với hơn bốn năm kinh nghiệm, chủ yếu làm việc với Python và PostgreSQL. Công việc của tôi gồm phần mềm nghiệp vụ, tích hợp API, xử lý dữ liệu và báo cáo tự động. Tôi cũng đảm nhiệm trách nhiệm Team Lead đồng thời vẫn trực tiếp lập trình.

Tôi bắt đầu công việc tại Viindoo, nơi tôi tham gia nâng cấp sản phẩm ERP có sẵn và cải thiện hiệu năng. Công việc giúp tôi học cách đọc code hiện có, hiểu các phần của hệ thống phối hợp với nhau và kiểm tra để thay đổi không làm hỏng chức năng cũ.

Sau đó, tôi gia nhập Mate. Tôi tham gia các dự án trong những lĩnh vực như bán hàng, kế toán và chấm công. Tôi phát triển chức năng nghiệp vụ, làm việc với API và xây dựng tích hợp giữa máy chấm công với hệ thống chấm công nhân viên. Tôi cũng phối hợp với BA, kiểm thử viên và quản lý dự án. Qua các dự án, tôi học cách đặt câu hỏi rõ hơn và chuyển yêu cầu nghiệp vụ thành công việc phát triển.

Hiện tại, tôi làm việc tại Bắc Hà, tham gia phát triển phần mềm và điều phối nhóm. Công việc gồm tích hợp bán hàng B2B, chức năng sản xuất và kho, cùng nền tảng AI nghiệp vụ. Nền tảng AI dùng FastAPI, PostgreSQL và tìm kiếm tài liệu, giúp đọc hóa đơn, tìm thông tin và chuẩn bị báo giá nháp, có kiểm tra quyền và phê duyệt của con người cho các thao tác quan trọng. Tôi cũng đã xây dựng công cụ Python để đối soát dữ liệu, tạo báo cáo và gửi cảnh báo.

Khi vai trò phát triển, tôi tham gia nhiều hơn vào lập kế hoạch công việc, hỗ trợ thành viên và theo dõi tiến độ bàn giao. Tôi quan tâm đến toàn bộ quy trình: người dùng cần gì, dữ liệu đi qua đâu, có thể xảy ra lỗi gì và kiểm tra kết quả thế nào. Tôi thích cả giải quyết vấn đề kỹ thuật lẫn giúp nhóm tiến về phía trước.

Trước đây tôi từng làm việc tại Hải Phòng và kế hoạch lâu dài của tôi là quay lại, ổn định cuộc sống tại đây. Tôi đang tìm một vị trí trong môi trường sản xuất để vận dụng Python, SQL, kỹ năng tích hợp hệ thống và tiếp tục học hỏi. Đó là lý do tôi quan tâm cơ hội tại LITE-ON. Tôi muốn hỗ trợ cải thiện luồng dữ liệu, giảm việc thủ công và xây dựng công cụ đáng tin cậy cho vận hành hằng ngày. Tôi mong mang đến kinh nghiệm hệ thống nghiệp vụ và điều phối nhóm, học quy trình sản xuất của đội ngũ và phát triển lâu dài với công ty.

### 2 What are your main strengths — Điểm mạnh chính của bạn là gì

**English:** My main strengths are understanding business problems, working through technical issues step by step, and supporting the team. When a requirement is unclear, I ask for examples and check the expected result before coding. When something fails, I try to find the cause instead of only removing the visible error. My experience with APIs, data processing, and connected business systems helps me consider the full flow. In a lead role, I also try to make tasks and blockers clear so the team can act early. I would explain one real project example if you would like more detail.

**Tiếng Việt:** Điểm mạnh chính của tôi là hiểu vấn đề nghiệp vụ, xử lý vấn đề kỹ thuật theo từng bước và hỗ trợ nhóm. Khi yêu cầu chưa rõ, tôi hỏi ví dụ và kiểm tra kết quả mong đợi trước khi lập trình. Khi có lỗi, tôi tìm nguyên nhân thay vì chỉ bỏ biểu hiện lỗi. Kinh nghiệm API, xử lý dữ liệu và các hệ thống nghiệp vụ liên kết giúp tôi nhìn toàn bộ luồng. Trong vai trò lead, tôi cũng cố gắng làm rõ công việc và vướng mắc để nhóm xử lý sớm. Tôi có thể giải thích thêm bằng một ví dụ dự án thực tế.

### 3 Which project best shows your skills — Dự án thể hiện năng lực rõ nhất

**English:** I would choose the AI business platform. It combines Python APIs, PostgreSQL, document search, and a connection to an ERP system. A user can ask a business question, and the application uses controlled tools to get the right information. For actions such as preparing a quotation, it asks for approval before making the change. The main challenge is not only getting an answer from a model. It is making the whole process reliable: checking data, keeping permissions, handling failures, and showing the real result. This project lets me discuss backend design, AI integration, and practical problem solving together.

**Tiếng Việt:** Tôi sẽ chọn nền tảng AI nghiệp vụ. Dự án kết hợp API Python, PostgreSQL, tìm kiếm tài liệu và kết nối ERP. Người dùng đặt câu hỏi nghiệp vụ, ứng dụng dùng các tool được kiểm soát để lấy đúng thông tin. Với thao tác như chuẩn bị báo giá, hệ thống yêu cầu duyệt trước khi thay đổi. Thách thức chính không chỉ là nhận câu trả lời từ mô hình mà là làm toàn bộ quy trình đáng tin cậy: kiểm tra dữ liệu, giữ đúng quyền, xử lý lỗi và báo kết quả thực tế. Dự án giúp tôi trình bày đồng thời thiết kế backend, tích hợp AI và giải quyết vấn đề thực tế.

### 4 What did you personally do — Phần bạn trực tiếp thực hiện

**English:** My direct work was [name the modules or features you actually built]. I was responsible for [design, coding, testing, or integration]. For example, I can explain the request flow, the data checks, and the error handling in [one real feature]. Other team members handled [their actual work]. When I describe a project, I separate my own work from the result of the whole team. I can also explain a code change or a technical decision that I made, including why I chose it and how I checked it.

**Tiếng Việt:** Phần tôi trực tiếp thực hiện là [tên module hoặc chức năng thực sự làm]. Tôi chịu trách nhiệm [thiết kế, lập trình, kiểm thử hoặc tích hợp]. Ví dụ, tôi có thể giải thích luồng yêu cầu, kiểm tra dữ liệu và xử lý lỗi trong [một chức năng thực tế]. Các thành viên khác phụ trách [công việc thật của họ]. Khi mô tả dự án, tôi phân biệt công việc của mình với kết quả của cả nhóm. Tôi cũng có thể giải thích một thay đổi code hoặc quyết định kỹ thuật mình thực hiện, gồm lý do lựa chọn và cách kiểm tra.

### 5 How does your experience fit a different technology stack — Kinh nghiệm phù hợp hệ công nghệ khác thế nào

**English:** Much of my earlier work used an ERP framework, but the underlying work involved Python, PostgreSQL, APIs, debugging, and business rules. These skills apply to many backend systems. I understand that a new framework has its own request flow, data layer, and testing practices. I would learn those parts by reading the project structure, running a small feature locally, and following the team's patterns. My repository also includes a separate FastAPI service, so I can discuss code outside the ERP framework. I would be clear about what I have used deeply and what I am still learning, while showing how I solve the same kinds of engineering problems.

**Tiếng Việt:** Phần lớn công việc trước đây của tôi dùng framework ERP, nhưng nền tảng công việc là Python, PostgreSQL, API, gỡ lỗi và quy tắc nghiệp vụ. Các kỹ năng này áp dụng được cho nhiều hệ thống backend. Tôi hiểu framework mới có luồng yêu cầu, tầng dữ liệu và cách kiểm thử riêng. Tôi sẽ học bằng cách đọc cấu trúc dự án, chạy một chức năng nhỏ ở local và theo cách làm của nhóm. Repository cũng có dịch vụ FastAPI độc lập nên tôi có thể thảo luận code ngoài framework ERP. Tôi sẽ nói rõ phần đã dùng sâu và phần đang học, đồng thời thể hiện cách giải quyết những vấn đề kỹ thuật tương tự.

### 6 Why are you looking for a new role — Lý do tìm công việc mới

Lý do chính là kế hoạch quay lại Hải Phòng để ổn định cuộc sống lâu dài, kết hợp định hướng công việc phần mềm trong môi trường sản xuất. CV hiện ghi đang làm tại Bắc Hà; dùng “looking for a new role” khi chưa nghỉ. Thông tin dự án chuyển sang hỗ trợ là phần giải thích thêm về thời điểm chuyển việc, không thay thế trách nhiệm bàn giao.

**English:** The main reason is my long-term plan to live and work in Hai Phong. I worked there before, and I would like to return and build my life there. Professionally, I am looking for a role in manufacturing where I can use Python, SQL, and system integration to support daily operations. The opportunity at LITE-ON interests me because it connects that career direction with my long-term plans. I have learned a lot in my current company, and I value that experience. Before leaving, I would agree on a handover plan with my manager and make sure the next person has the information needed to continue the work.

**Tiếng Việt:** Lý do chính là kế hoạch sống và làm việc lâu dài tại Hải Phòng. Tôi từng làm việc ở đây và muốn quay lại ổn định cuộc sống. Về nghề nghiệp, tôi đang tìm vị trí trong môi trường sản xuất để vận dụng Python, SQL và tích hợp hệ thống hỗ trợ vận hành hằng ngày. Cơ hội tại LITE-ON thu hút tôi vì kết nối được định hướng công việc với kế hoạch lâu dài. Tôi đã học được nhiều tại công ty hiện tại và trân trọng kinh nghiệm đó. Trước khi nghỉ, tôi sẽ thống nhất kế hoạch bàn giao với quản lý, bảo đảm người tiếp nhận có thông tin cần thiết để tiếp tục công việc.

**Bổ sung nếu các dự án thực sự đã chuyển sang hỗ trợ:** Chèn đoạn dưới sau câu trân trọng kinh nghiệm hiện tại. Nếu chỉ một số dự án đã chuyển, nói “Some of the projects…” thay cho “The projects…”. Nếu còn triển khai hoặc nghiệm thu, mô tả đúng trạng thái đó; không nói mọi dự án đã hoàn tất.

**English:** The projects I am responsible for have moved into the support phase. I see this as a suitable time to discuss a planned transition, while making sure ongoing support is covered. I would hand over the current status, open issues, technical documents, and support tasks to the next person.

**Tiếng Việt:** Các dự án tôi phụ trách đã chuyển sang giai đoạn hỗ trợ. Tôi xem đây là thời điểm phù hợp để trao đổi về việc chuyển giao có kế hoạch, đồng thời bảo đảm công việc hỗ trợ vẫn có người tiếp tục. Tôi sẽ bàn giao trạng thái hiện tại, vấn đề còn mở, tài liệu kỹ thuật và các công việc hỗ trợ cho người tiếp nhận.

**Góp ý khi trình bày:** Không dùng “dự án xong nên tôi không còn việc” hoặc xem giai đoạn hỗ trợ là hết trách nhiệm. Nếu muốn chứng minh tinh thần trách nhiệm, chuẩn bị một ví dụ thật về tài liệu, danh sách vấn đề còn mở, buổi hướng dẫn người nhận hoặc kế hoạch chuyển giao đã thống nhất. Chỉ nói đã hoàn thành các việc này khi thực tế đã làm. Trong phần giới thiệu bản thân, chỉ cần nêu định hướng Hải Phòng và công việc mong muốn; để chi tiết bàn giao cho câu hỏi lý do chuyển việc.

## 2 ERP và khả năng giải quyết vấn đề

### 7 What is ERP — ERP là gì

**English:** ERP stands for Enterprise Resource Planning. In simple terms, it is a system that helps a company manage its daily business in one place. It connects areas such as sales, purchasing, inventory, accounting, and human resources. These teams can share the same data instead of keeping separate files. For example, a confirmed sales order can lead to a delivery and an invoice. ERP helps people follow the full process, reduce repeated data entry, and see what is happening across the company.

**Tiếng Việt:** ERP là viết tắt của Enterprise Resource Planning, thường được gọi là hệ thống hoạch định nguồn lực doanh nghiệp. Hiểu đơn giản, đây là hệ thống giúp công ty quản lý hoạt động hằng ngày tại một nơi. Hệ thống kết nối bán hàng, mua hàng, kho, kế toán và nhân sự. Các bộ phận dùng chung dữ liệu thay vì giữ các file riêng. Ví dụ, đơn bán đã xác nhận có thể dẫn đến phiếu giao hàng và hóa đơn. ERP giúp theo dõi toàn bộ quy trình, giảm nhập liệu lặp lại và nắm được hoạt động của công ty.

### 8 What ERP experience do you have — Bạn có kinh nghiệm ERP gì

**English:** I have worked on sales, accounting, inventory, manufacturing, and attendance processes. These projects used Odoo, which is a set of connected business applications. My main work was understanding the company's process, adding the required features, and connecting data between systems. For example, a sales order may affect delivery, stock, and invoicing, so a change must be checked across the full flow. This experience taught me to look beyond one screen or one function. A feature is complete when the data and business result are correct for the people who use it.

**Tiếng Việt:** Tôi đã làm các quy trình bán hàng, kế toán, kho, sản xuất và chấm công. Các dự án sử dụng Odoo, một bộ ứng dụng nghiệp vụ kết nối với nhau. Công việc chính của tôi là hiểu quy trình công ty, bổ sung chức năng cần thiết và liên kết dữ liệu giữa hệ thống. Ví dụ, đơn bán có thể ảnh hưởng giao hàng, kho và hóa đơn nên thay đổi cần được kiểm tra xuyên suốt. Kinh nghiệm giúp tôi nhìn rộng hơn một màn hình hoặc hàm. Chức năng hoàn thành khi dữ liệu và kết quả nghiệp vụ đúng với người sử dụng.

### 9 Explain an end-to-end ERP process — Giải thích một quy trình ERP xuyên suốt

**English:** A simple example starts with a customer quotation. After approval, it becomes a sales order. The warehouse prepares the delivery, and accounting creates the invoice according to the company's rules. These steps share customers, products, quantities, and references. If the same values are entered separately in each department, mistakes are more likely. An ERP connects these records so users can trace the full process. As a developer, I need to understand the state of each record and check how a change affects the next step, including cancellation and correction cases.

**Tiếng Việt:** Một ví dụ đơn giản bắt đầu từ báo giá khách hàng. Sau duyệt, nó thành đơn bán. Kho chuẩn bị giao và kế toán lập hóa đơn theo quy tắc công ty. Các bước chia sẻ khách hàng, sản phẩm, số lượng và tham chiếu. Nếu mỗi bộ phận nhập riêng cùng giá trị, dễ phát sinh sai sót. ERP liên kết các bản ghi để truy vết toàn quy trình. Là lập trình viên, tôi cần hiểu trạng thái mỗi bản ghi và ảnh hưởng thay đổi tới bước tiếp theo, gồm cả hủy và điều chỉnh.

### 10 How do you approach an unfamiliar problem — Tiếp cận vấn đề chưa quen thế nào

**English:** I first make sure I understand the expected result and the actual result. I ask for a concrete example, the input data, and the steps that caused the problem. Then I divide the flow into smaller parts and check where the result first becomes wrong. I use logs, tests, or small checks to confirm a possible cause rather than change several things at once. After fixing it, I repeat the original case and check related cases. Finally, I explain the cause and the result in simple terms so the team understands what happened and what needs to change.

**Tiếng Việt:** Trước hết tôi làm rõ kết quả mong đợi và thực tế, xin ví dụ cụ thể, dữ liệu đầu vào và bước gây lỗi. Tôi chia luồng thành phần nhỏ và kiểm tra nơi kết quả bắt đầu sai. Tôi dùng log, test hoặc kiểm tra nhỏ để xác nhận nguyên nhân thay vì đổi nhiều thứ cùng lúc. Sau sửa, tôi chạy lại ca gốc và các ca liên quan. Cuối cùng, tôi giải thích nguyên nhân và kết quả bằng ngôn ngữ dễ hiểu để nhóm biết điều gì xảy ra và cần thay đổi gì.

### 11 How do you find the root cause — Tìm nguyên nhân gốc thế nào

**English:** I separate the visible symptom from the cause. A failed API response, for example, may come from bad input, a database constraint, or an unavailable service. I build a short timeline and follow the request through the logs. Then I test one possible cause at a time. A useful explanation should show why the failure happened and why the change prevents it. I also check whether the same cause exists in other places. Restarting a service may restore access, but I would keep investigating if we still do not know why it stopped working.

**Tiếng Việt:** Tôi phân biệt biểu hiện với nguyên nhân. Ví dụ, API lỗi có thể do đầu vào sai, ràng buộc database hoặc dịch vụ không sẵn sàng. Tôi lập diễn biến ngắn và theo yêu cầu qua log, rồi kiểm tra từng giả thuyết. Giải thích tốt cần cho thấy vì sao lỗi xảy ra và vì sao thay đổi ngăn nó. Tôi cũng xét nguyên nhân tương tự có ở nơi khác không. Khởi động lại dịch vụ có thể khôi phục truy cập nhưng tôi vẫn điều tra nếu chưa biết vì sao dịch vụ ngừng hoạt động.

### 12 How do you compare possible solutions — So sánh giải pháp thế nào

**English:** I compare solutions against the real need. I look at correctness, development time, performance, maintenance, and how the team will operate the result. I prefer a simple solution when it meets the expected load and is easy to change later. If a decision is uncertain, I can build a small experiment to test the risky part. I explain the trade-offs to the team instead of calling one option best in every situation. I would also write down why we made an important decision so future developers understand the reason behind it.

**Tiếng Việt:** Tôi so giải pháp với nhu cầu thực tế, xét độ đúng, thời gian phát triển, hiệu năng, bảo trì và cách nhóm vận hành kết quả. Tôi ưu tiên giải pháp đơn giản khi đáp ứng tải dự kiến và dễ thay đổi sau này. Nếu còn chưa chắc, tôi làm thử nghiệm nhỏ kiểm tra phần rủi ro. Tôi giải thích điểm đánh đổi thay vì coi một lựa chọn tốt nhất mọi tình huống. Với quyết định quan trọng, tôi ghi lý do để người phát triển sau hiểu.

### 13 What do you do when a task is blocked — Làm gì khi công việc bị vướng

**English:** I first identify what is missing: information, access, another team's work, or a technical answer. I share the blocker early with the right person and explain its effect on delivery. I also say what I have already tried and what specific help I need. While waiting, I can work on an independent part, add tests, or prepare the integration. As a lead, I check whether another developer needs support or whether the plan should change. I want the team to see the risk while there is still time to respond.

**Tiếng Việt:** Tôi xác định đang thiếu thông tin, quyền truy cập, kết quả nhóm khác hay lời giải kỹ thuật. Tôi báo sớm đúng người và giải thích ảnh hưởng bàn giao, đồng thời nêu đã thử gì và cần hỗ trợ cụ thể gì. Trong lúc chờ, tôi có thể làm phần độc lập, bổ sung test hoặc chuẩn bị tích hợp. Là lead, tôi xem thành viên có cần hỗ trợ hay phải đổi kế hoạch không. Tôi muốn nhóm nhìn thấy rủi ro khi vẫn còn thời gian xử lý.

### 14 How do you balance delivery and code quality — Cân bằng tiến độ và chất lượng thế nào

**English:** I would first protect the parts that affect data, security, and the main business result. Under time pressure, we can reduce optional scope or use a simpler design, but we should still understand and test the important risks. If we take a shortcut, I explain what it means and create a clear follow-up task. I also avoid adding structure that the feature does not need. Good quality includes code that the next developer can understand. My goal is a useful release with known limits and a realistic plan for the remaining work.

**Tiếng Việt:** Tôi ưu tiên bảo vệ dữ liệu, bảo mật và kết quả nghiệp vụ chính. Khi gấp, có thể giảm phần tùy chọn hoặc dùng thiết kế đơn giản hơn nhưng vẫn cần hiểu và kiểm tra rủi ro quan trọng. Nếu chọn cách tạm, tôi giải thích ý nghĩa và tạo việc tiếp theo rõ ràng. Tôi cũng tránh thêm cấu trúc chức năng chưa cần. Chất lượng tốt gồm code mà người tiếp theo hiểu được. Mục tiêu là bản phát hành hữu ích, giới hạn đã biết và kế hoạch thực tế cho phần còn lại.

### 15 How do you know a fix is complete — Khi nào một lỗi được sửa xong

**English:** I would reproduce the original failure before changing the code when possible. After the fix, the same case must pass, and related cases must still behave correctly. I also check existing data because a code fix may stop future failures without repairing old records. If the issue involved a connection, I test timeouts and repeated requests as well as success. I would ask the relevant user or QA to check the business result. A useful regression test should cover the reason for the failure so we are less likely to introduce the same problem again.

**Tiếng Việt:** Khi có thể, tôi tái hiện lỗi trước khi sửa. Sau sửa, ca đó phải qua và ca liên quan vẫn đúng. Tôi kiểm tra cả dữ liệu cũ vì sửa code có thể chỉ ngăn lỗi mới mà chưa sửa bản ghi cũ. Nếu liên quan tích hợp, tôi kiểm tra timeout và yêu cầu lặp bên cạnh thành công. Tôi nhờ người dùng liên quan hoặc QA xác nhận nghiệp vụ. Test hồi quy hữu ích cần bao phủ nguyên nhân lỗi để giảm khả năng tái tạo vấn đề.

### 16 How do you explain a technical issue to business users — Giải thích vấn đề kỹ thuật với người dùng

**English:** I start with what the user sees and how it affects their work. Then I explain the cause using a short example, without asking them to understand the code. For example, I might say that the system received the same request twice after a connection problem, which caused a duplicate record. I explain the temporary workaround, the planned fix, and whether any data needs checking. I also make sure they know what they can safely do next. Clear communication helps us solve the business problem together and prevents users from making it worse by guessing.

**Tiếng Việt:** Tôi bắt đầu từ điều người dùng thấy và ảnh hưởng công việc, rồi giải thích nguyên nhân bằng ví dụ ngắn mà không bắt họ hiểu code. Ví dụ, tôi nói hệ thống nhận cùng yêu cầu hai lần sau lỗi kết nối nên tạo trùng. Tôi giải thích cách xử lý tạm, kế hoạch sửa và dữ liệu cần kiểm tra. Tôi bảo đảm người dùng biết bước tiếp theo có thể làm an toàn. Giao tiếp rõ giúp cùng giải quyết vấn đề nghiệp vụ và tránh người dùng đoán rồi làm lỗi nặng hơn.

## 3 Thiết kế backend và dự án AI

### 17 Explain the AI platform architecture — Giải thích kiến trúc nền tảng AI

**English:** The platform has a FastAPI backend, a separate PostgreSQL database with pgvector, Redis, and a connection to a business system. FastAPI handles document processing, search, and the chat agent. PostgreSQL stores platform data, while pgvector supports document search. Redis supports request limits and token revocation. The business system keeps the main operational records and rules. In this project, that system is Odoo 18. A gateway calls its API using the user's linked account. This separation lets us discuss and test the AI layer independently, while keeping business validation in the system responsible for it.

**Tiếng Việt:** Nền tảng gồm backend FastAPI, PostgreSQL riêng có pgvector, Redis và kết nối hệ thống nghiệp vụ. FastAPI xử lý tài liệu, tìm kiếm và trợ lý trò chuyện. PostgreSQL lưu dữ liệu nền tảng; pgvector hỗ trợ tìm tài liệu. Redis hỗ trợ giới hạn yêu cầu và thu hồi token. Hệ thống nghiệp vụ giữ dữ liệu vận hành và quy tắc chính; trong dự án này là Odoo 18. Gateway gọi API bằng tài khoản đã liên kết của người dùng. Phân tách này giúp thảo luận và kiểm thử lớp AI độc lập, giữ kiểm tra nghiệp vụ ở đúng hệ thống chịu trách nhiệm.

### 18 Why use a separate FastAPI service — Vì sao tách FastAPI

**English:** AI calls can take time and can fail because of network problems or provider limits. Keeping this work in a separate service makes it easier to manage AI providers, document search, and usage logs. The ERP can stay focused on business operations. The cost is that we now have two systems to run and keep connected. We need clear API contracts, timeouts, request IDs, and safe retry rules. In the current project, background extraction runs inside the FastAPI process. Moving long jobs to separate workers would be a useful improvement for larger use.

**Tiếng Việt:** Lời gọi AI có thể mất thời gian và lỗi do mạng hoặc giới hạn nhà cung cấp. Tách phần này thành dịch vụ riêng giúp quản lý nhà cung cấp AI, tìm kiếm tài liệu và log sử dụng dễ hơn. ERP tập trung vào nghiệp vụ. Đổi lại, cần vận hành và kết nối hai hệ thống, với hợp đồng API, timeout, mã yêu cầu và quy tắc thử lại an toàn. Trong code hiện tại, xử lý trích xuất nền chạy trong tiến trình FastAPI. Với quy mô lớn hơn, chuyển việc dài sang worker riêng là hướng cải thiện hữu ích.

### 19 Explain invoice extraction — Giải thích luồng đọc hóa đơn

**English:** First, the user uploads an invoice or starts extraction from the business application. The service reads the document and asks the AI to return data in a defined structure. The code then checks required fields, dates, and amounts. The result moves to a review state. A person can correct the values and must resolve blocking errors before confirmation. In the business application, the review screen also checks the vendor, possible duplicates, and line details before applying data to a draft bill. The bill stays in draft, so normal accounting review still applies.

**Tiếng Việt:** Người dùng tải hóa đơn lên hoặc bắt đầu trích xuất từ ứng dụng nghiệp vụ. Dịch vụ đọc tài liệu và yêu cầu AI trả dữ liệu theo cấu trúc xác định. Code kiểm tra trường bắt buộc, ngày và số tiền, rồi chuyển kết quả sang trạng thái chờ xem xét. Người dùng có thể sửa giá trị và phải xử lý lỗi chặn trước khi xác nhận. Trong ứng dụng nghiệp vụ, màn hình kiểm tra còn kiểm tra nhà cung cấp, khả năng trùng và chi tiết dòng trước khi áp dụng vào hóa đơn nháp. Hóa đơn vẫn ở trạng thái nháp để tiếp tục được kế toán kiểm tra.

### 20 What if AI reads the invoice incorrectly — Nếu AI đọc hóa đơn sai

**English:** I do not treat AI output as final business data. The code checks whether required values are present and whether the date format is valid. It also compares subtotal plus tax with the total. Fields can be marked as missing or uncertain, so users know what needs attention. Tax code checks in the current code mainly check the format; they do not prove that the tax code is real. The person reviewing the invoice must compare important values with the original document. Blocking errors prevent confirmation until they are corrected.

**Tiếng Việt:** Tôi không coi kết quả AI là dữ liệu nghiệp vụ cuối cùng. Code kiểm tra giá trị bắt buộc, định dạng ngày và đối chiếu tiền trước thuế cộng thuế với tổng tiền. Trường có thể được đánh dấu thiếu hoặc chưa chắc chắn để người dùng biết phần cần xem. Kiểm tra mã số thuế trong code hiện tại chủ yếu là định dạng, không chứng minh mã có thật. Người kiểm tra cần đối chiếu các giá trị quan trọng với tài liệu gốc. Lỗi chặn sẽ ngăn xác nhận cho đến khi được sửa.

### 21 How do you prevent duplicate invoices — Ngăn hóa đơn trùng thế nào

**English:** There are two different problems. Repeating the same extraction request is handled with an idempotency key, which means a repeated request returns the existing extraction. A unique database rule also helps when requests arrive together. For business duplicates, the review screen checks the commercial partner, invoice number, and total amount. This warns users about a possible duplicate bill. However, checking before saving alone does not fully prevent two separate users from creating the same bill at the same time. I would add a suitable database rule or lock after agreeing on the exact business key.

**Tiếng Việt:** Có hai vấn đề khác nhau. Việc gửi lại cùng yêu cầu trích xuất được xử lý bằng khóa idempotency: yêu cầu lặp trả về lần trích xuất đã có. Ràng buộc duy nhất trong database hỗ trợ khi yêu cầu đến đồng thời. Với trùng nghiệp vụ, màn hình kiểm tra đối chiếu đối tác thương mại của nhà cung cấp, số hóa đơn và tổng tiền để cảnh báo hóa đơn có thể trùng. Tuy nhiên, chỉ kiểm tra trước khi lưu chưa ngăn hoàn toàn hai người cùng tạo hóa đơn giống nhau. Tôi sẽ bổ sung ràng buộc hoặc khóa phù hợp sau khi thống nhất chính xác khóa nghiệp vụ.

### 22 How does the agent use tools — Agent sử dụng tool thế nào

**English:** A tool is a Python function with a clear name and a defined input structure. The model can ask to call it, but the server decides whether the call is allowed. For a quotation request, the agent can search for a customer, find products, check stock, and get prices from the business system. The code checks the tool arguments with Pydantic and checks the user's permissions. Creating or updating a draft quotation requires human approval. The business system calculates prices, taxes, and totals using its defined rules. The model should explain the returned values rather than invent them.

**Tiếng Việt:** Tool là hàm Python có tên và cấu trúc đầu vào rõ ràng. Mô hình có thể yêu cầu gọi nhưng máy chủ quyết định lời gọi có được phép hay không. Với yêu cầu báo giá, Agent có thể tìm khách hàng, sản phẩm, kiểm tra kho và lấy giá từ hệ thống nghiệp vụ. Code dùng Pydantic kiểm tra tham số và kiểm tra quyền người dùng. Tạo hoặc sửa báo giá nháp cần người dùng duyệt. Hệ thống nghiệp vụ tính giá, thuế và tổng tiền theo quy tắc đã xác định. Mô hình giải thích giá trị nhận được thay vì tự đặt ra.

### 23 How do you keep the correct user permissions — Giữ đúng quyền người dùng thế nào

**English:** I separate identity from permission. Signing in tells us who the user is, but each operation still needs an access check. The platform checks its own permission rules before a tool runs. For business data, the gateway uses the user's linked business account, so the source system applies its own access rules too. The model cannot choose a different user or bypass these checks. Credentials are protected and should not appear in logs. I would test both allowed and denied cases, including two users asking the same question but having different access to the records.

**Tiếng Việt:** Tôi phân biệt danh tính và quyền. Đăng nhập cho biết người dùng là ai nhưng từng thao tác vẫn cần kiểm tra truy cập. Nền tảng kiểm tra quyền riêng trước khi tool chạy. Với dữ liệu nghiệp vụ, gateway dùng tài khoản liên kết của người dùng để hệ thống nguồn cũng áp dụng quyền của nó. Mô hình không được chọn người khác hoặc bỏ qua kiểm tra. Thông tin đăng nhập được bảo vệ và không nên xuất hiện trong log. Tôi kiểm thử cả ca được phép, bị từ chối, gồm hai người hỏi cùng câu nhưng có quyền khác nhau.

### 24 How does RAG respect document permissions — RAG kiểm tra quyền tài liệu thế nào

**English:** RAG means finding useful document passages before asking the model to answer. The service splits documents into smaller parts and stores their search vectors in pgvector. For local documents, visibility rules are included in the SQL query that selects candidates. For documents from the ERP, the code also asks the source system whether the current user can read the related attachments. This check happens before the passages are returned to the model. If the source cannot confirm access, those passages are left out. The answer includes source references, and the service avoids asking the model when there is no useful evidence.

**Tiếng Việt:** RAG là tìm các đoạn tài liệu hữu ích trước khi yêu cầu mô hình trả lời. Dịch vụ chia tài liệu thành đoạn nhỏ và lưu vector tìm kiếm trong pgvector. Với tài liệu nội bộ nền tảng, điều kiện quyền nằm trong truy vấn SQL chọn ứng viên. Với tài liệu từ ERP, code còn hỏi hệ thống nguồn xem người dùng hiện tại được đọc tệp đính kèm liên quan không. Việc này diễn ra trước khi đưa đoạn văn cho mô hình. Nếu không xác nhận được quyền, đoạn đó bị loại. Câu trả lời có dẫn nguồn và dịch vụ không hỏi mô hình khi thiếu bằng chứng phù hợp.

### 25 How do you handle prompt injection — Xử lý chỉ dẫn xấu trong tài liệu thế nào

**English:** A document can contain text that looks like an instruction, such as asking the AI to ignore its rules. The application treats document content as data, not as permission to change the system's behavior. Tools come from a fixed list, and each call is checked by code. The model cannot add a new tool or send arbitrary SQL. Actions that change quotations need approval tied to the exact action. These checks reduce the risk even if the model follows a bad instruction. I would still test such cases because prompts alone cannot guarantee safety.

**Tiếng Việt:** Tài liệu có thể chứa nội dung giống chỉ dẫn, chẳng hạn yêu cầu AI bỏ qua quy tắc. Ứng dụng coi nội dung tài liệu là dữ liệu, không phải quyền thay đổi hành vi hệ thống. Tool nằm trong danh sách cố định và mỗi lời gọi được kiểm tra bằng code. Mô hình không thể thêm tool hoặc gửi SQL tùy ý. Thao tác thay đổi báo giá cần duyệt đúng hành động cụ thể. Những kiểm tra này giảm rủi ro ngay cả khi mô hình làm theo chỉ dẫn xấu. Tôi vẫn cần kiểm thử vì chỉ prompt không thể bảo đảm an toàn.

### 26 How does HMAC protect requests — HMAC bảo vệ yêu cầu thế nào

**English:** HMAC is a signature made with a shared secret. In this project, the signed data includes the timestamp, request ID, HTTP method, path, and a hash of the raw body. The receiver builds the same signature and compares it with the received value. Changed data will fail the check. Requests outside a five-minute time window are rejected. However, a timestamp window alone does not stop every replay inside that window. A sensitive operation also needs duplicate-request handling. HMAC checks the signature; HTTPS is still needed to protect data while it travels over the network.

**Tiếng Việt:** HMAC là chữ ký tạo bằng một khóa bí mật dùng chung. Dữ liệu được ký trong dự án gồm thời gian, mã yêu cầu, phương thức HTTP, đường dẫn và mã băm của body nguyên bản. Bên nhận tạo lại chữ ký và so sánh với giá trị nhận được. Dữ liệu bị sửa sẽ không qua kiểm tra. Yêu cầu lệch ngoài khoảng năm phút bị từ chối. Tuy nhiên, khoảng thời gian này không ngăn mọi lần phát lại bên trong nó. Thao tác quan trọng còn cần xử lý yêu cầu trùng. HMAC kiểm tra chữ ký; HTTPS vẫn cần để bảo vệ dữ liệu trên đường truyền.

### 27 What if quotation creation times out — Nếu tạo báo giá bị timeout

**English:** A timeout does not tell us whether the target system created the quotation. The project uses the approval ID to make a stable reference for the action. Before creating a draft, the gateway looks for an existing quotation with that reference. This helps recover from a lost response without blindly creating another quotation. The approval record also uses a database lock to stop two decisions from running the same pending approval together. I would still distinguish this protection from a full database guarantee: separate workers or a crash around a write need careful recovery and concurrency tests.

**Tiếng Việt:** Timeout không cho biết hệ thống đích đã tạo báo giá hay chưa. Dự án dùng mã phê duyệt tạo tham chiếu cố định cho hành động. Trước khi tạo bản nháp, gateway tìm báo giá đã có tham chiếu đó. Cách này hỗ trợ phục hồi khi mất phản hồi mà không tạo lại một cách mù quáng. Bản ghi duyệt cũng dùng khóa database để ngăn hai quyết định cùng chạy một yêu cầu đang chờ. Tôi vẫn phân biệt biện pháp này với bảo đảm tuyệt đối ở database: nhiều worker hoặc tiến trình chết quanh thời điểm ghi cần cơ chế phục hồi và kiểm thử đồng thời cẩn thận.

### 28 What tools and MCP features does the project provide — Dự án có tool và MCP gì

**English:** The internal agent has fifteen registered tools. They cover customer and product lookup, prices, stock, locations, low-stock products, stock movements, transfers, orders, draft quotations, and documents. The MCP server exposes nine tools through HTTP. It shares the same runtime checks instead of creating a separate path around permissions. For example, an MCP client can ask for stock or propose a draft quotation. Creating the quotation still needs approval in the platform. The repository includes protocol tests, but the README does not claim a completed connection test inside Claude Desktop or Cursor. I would describe that limit clearly.

**Tiếng Việt:** Agent nội bộ đăng ký mười lăm tool, bao gồm tìm khách hàng và sản phẩm, giá, tồn kho, vị trí, hàng sắp hết, biến động kho, phiếu chuyển, đơn bán, báo giá nháp và tài liệu. MCP Server mở chín tool qua HTTP. MCP dùng chung kiểm tra của runtime, không tạo đường đi bỏ qua quyền. Ví dụ, ứng dụng MCP có thể hỏi tồn kho hoặc đề xuất báo giá nháp. Việc tạo báo giá vẫn cần duyệt trong nền tảng. Repository có kiểm thử giao thức nhưng README không xác nhận đã kiểm tra kết nối hoàn chỉnh bên trong Claude Desktop hay Cursor. Tôi sẽ trình bày rõ giới hạn này.

## 4 Tích hợp máy chấm công ZKTeco

### 29 Explain the attendance flow — Giải thích luồng chấm công

**English:** The module connects to a ZKTeco device using its IP address and port through the pyzk library. A scheduled job downloads the attendance logs. The data is matched to employees, the time is converted to UTC, and duplicate records are removed. Valid punches are then used to create check-in and check-out information in the attendance system. The original device logs are useful for checking problems later. I would explain the matching and pairing rules separately because a device event is not always the same thing as a complete attendance record.

**Tiếng Việt:** Module kết nối máy ZKTeco bằng địa chỉ IP và cổng qua thư viện pyzk. Tác vụ định kỳ tải log chấm công, ánh xạ nhân viên, đổi thời gian sang UTC và loại bản ghi trùng. Các lượt bấm hợp lệ được dùng tạo thông tin vào và ra trong hệ thống chấm công. Log gốc của thiết bị hữu ích để kiểm tra vấn đề sau này. Tôi sẽ giải thích riêng quy tắc ánh xạ và ghép cặp, vì một sự kiện trên thiết bị chưa chắc tương ứng với một bản ghi chấm công hoàn chỉnh.

### 30 How do you handle time zones — Xử lý múi giờ thế nào

**English:** I would first check what the device timestamp means. Some devices return a local time without a time-zone label. I would interpret it using the configured device time zone and then convert it to UTC. I would not simply label a local time as UTC, because that changes the actual meaning. The device clock also needs checking. For reports, I would convert UTC back to the business time zone. I would test punches near midnight because those errors can place an employee's attendance on the wrong day.

**Tiếng Việt:** Trước hết tôi kiểm tra ý nghĩa thời gian thiết bị trả về. Có thiết bị trả giờ địa phương không kèm múi giờ. Tôi sẽ gắn đúng múi giờ đã cấu hình cho thiết bị rồi chuyển sang UTC. Tôi không chỉ gắn nhãn UTC vào giờ địa phương vì sẽ làm sai thời điểm thực tế. Đồng hồ thiết bị cũng cần kiểm tra. Khi báo cáo, tôi chuyển UTC về múi giờ nghiệp vụ. Tôi sẽ kiểm thử lượt bấm gần nửa đêm vì lỗi có thể đưa chấm công sang nhầm ngày.

### 31 How do you remove duplicate punches — Loại lượt bấm trùng thế nào

**English:** I would use a stable event ID from the device if it provides one. Otherwise, I would define a key using the device, device user ID, timestamp, and event type where needed. The exact key must match what the device can actually produce. I would keep the device identity because different devices may use the same user ID. Two valid events in the same second should not be removed just because their times are equal. A database uniqueness rule would protect the key when jobs run together, while raw logs would help investigate unclear cases.

**Tiếng Việt:** Tôi ưu tiên mã sự kiện ổn định nếu thiết bị có cung cấp. Nếu không, tôi xác định khóa từ thiết bị, mã người dùng trên máy, thời gian và loại sự kiện khi cần. Khóa cụ thể phải phù hợp dữ liệu thiết bị thực sự tạo ra. Tôi giữ thông tin thiết bị vì các máy có thể dùng trùng mã người dùng. Hai sự kiện hợp lệ cùng giây không nên bị xóa chỉ vì bằng thời gian. Ràng buộc duy nhất ở database bảo vệ khi job chạy đồng thời; log gốc hỗ trợ kiểm tra trường hợp chưa rõ.

### 32 How do you handle night shifts and missing punches — Xử lý ca đêm và thiếu lượt bấm

**English:** I would use the employee's work schedule and the device event type when they are available. I would not assume that the first punch of every calendar day is check-in and the last is check-out. A night shift may start on one day and finish on the next. Missing check-outs and repeated punches need clear rules agreed with HR. If the system cannot safely build a pair, I would mark it for review instead of inventing a time. I would keep the original events so HR can see why a record needs correction.

**Tiếng Việt:** Tôi sẽ sử dụng lịch làm việc của nhân viên và loại sự kiện thiết bị khi có. Tôi không mặc định lượt đầu ngày là vào, lượt cuối ngày là ra vì ca đêm có thể bắt đầu hôm trước và kết thúc hôm sau. Thiếu giờ ra và bấm lặp cần quy tắc được nhân sự thống nhất. Nếu không thể ghép cặp đáng tin cậy, tôi đánh dấu cần kiểm tra thay vì tự đặt giờ. Tôi giữ sự kiện gốc để nhân sự biết lý do bản ghi cần sửa.

### 33 How do you map employees across devices — Ánh xạ nhân viên giữa nhiều máy

**English:** I would keep a mapping between the device, its user ID, and the employee record. A device user ID alone is not always unique across the company. If the company has a shared employee code, I would use it as a checked business identifier, while still keeping the device mapping. Unknown or conflicting mappings should be visible to an administrator. I would also consider company boundaries so an employee is not linked to the wrong company. This makes device replacement and employee changes easier to control.

**Tiếng Việt:** Tôi sẽ lưu ánh xạ giữa thiết bị, mã người dùng trên máy và bản ghi nhân viên. Mã trên thiết bị riêng lẻ chưa chắc duy nhất trong công ty. Nếu công ty có mã nhân viên dùng chung, tôi sử dụng làm định danh nghiệp vụ đã được kiểm tra nhưng vẫn giữ ánh xạ thiết bị. Trường hợp chưa rõ hoặc xung đột cần được quản trị viên thấy. Tôi cũng xét phạm vi công ty để tránh liên kết nhầm. Cách này hỗ trợ kiểm soát khi thay máy hoặc thay đổi nhân viên.

### 34 Is automatic employee creation safe — Tự tạo nhân viên có cần kiểm soát không

**English:** Automatic creation can help during setup, but an unknown device user is not always a new employee. It may be a wrong code or an old mapping. I would check for an existing mapping first and make automatic creation configurable. A safer option is to create a pending record for HR to review, with only the minimum required information. I would record the source device and the reason for creation. Before enabling this in production, I would agree with HR on who can approve the record and how duplicate employees are handled.

**Tiếng Việt:** Tự tạo giúp giai đoạn thiết lập nhưng người dùng chưa biết trên máy chưa chắc là nhân viên mới; có thể là sai mã hoặc ánh xạ cũ. Tôi kiểm tra ánh xạ trước và cho phép cấu hình việc tự tạo. Một lựa chọn an toàn hơn là tạo bản ghi chờ nhân sự kiểm tra với thông tin tối thiểu. Tôi lưu nguồn thiết bị và lý do tạo. Trước khi dùng production, tôi thống nhất với nhân sự ai được duyệt và cách xử lý nhân viên trùng.

### 35 How do you recover a failed sync — Phục hồi đồng bộ lỗi thế nào

**English:** I would separate downloading raw events from building attendance records. Events that are safely stored can be processed again without needing the device. I would use a reliable sync marker where the device supports it and read a small overlap to avoid missing late records. Duplicate protection makes that overlap safe. A failed job should record its error and leave enough information for the next run. Tests should cover repeated downloads, a connection failure halfway through, unknown employees, time-zone conversion, and a device returning old events. The CV mentions unit tests, but the exact cases should match the actual module.

**Tiếng Việt:** Tôi sẽ tách tải sự kiện gốc khỏi bước tạo chấm công. Sự kiện đã lưu an toàn có thể xử lý lại mà không cần kết nối máy. Nếu thiết bị hỗ trợ, tôi dùng mốc đồng bộ đáng tin cậy và đọc chồng một khoảng nhỏ để tránh sót bản ghi đến muộn. Chống trùng giúp khoảng đọc chồng an toàn. Job lỗi cần lưu lỗi và đủ thông tin cho lần tiếp theo. Các ca kiểm thử nên có tải lặp, mất kết nối giữa chừng, nhân viên chưa biết, đổi múi giờ và máy trả log cũ. CV có nêu unit test nhưng danh sách cụ thể cần đúng với module thực tế.

## 5 Sản xuất và kho cho công ty dược

### 36 Explain the business flow — Giải thích luồng nghiệp vụ

**English:** The process starts with understanding the customer's product needs and preparing a costing sheet. The sheet includes materials, packaging, other costs, profit, and tax. It goes through the required approval levels before a quotation is prepared. Sample development can have several rounds, with documents linked to the costing sheet. Production then uses manufacturing orders and warehouse movements. Lot information, certificates, and expiry dates help users follow the batch. I would explain which requirements use standard features and which need custom development in the actual project.

**Tiếng Việt:** Quy trình bắt đầu từ nhu cầu sản phẩm của khách hàng và chuẩn bị bảng tính giá. Bảng gồm nguyên liệu, bao bì, chi phí khác, lợi nhuận và thuế, qua các cấp duyệt trước khi chuẩn bị báo giá. Phát triển mẫu có thể gồm nhiều vòng với tài liệu liên kết bảng tính giá. Sản xuất sử dụng lệnh sản xuất và dịch chuyển kho. Thông tin lô, chứng nhận và hạn sử dụng giúp theo dõi lô hàng. Tôi sẽ giải thích yêu cầu nào dùng chức năng có sẵn và yêu cầu nào cần phát triển riêng của dự án.

### 37 What if material prices change — Nếu giá nguyên liệu thay đổi

**English:** I would keep the approved costing sheet as a record of the values used at approval time. A later material price change should not silently change that record or a quotation already sent to a customer. If a new cost calculation is needed, I would create a new version or return the sheet to a controlled review step. The user should be able to see what changed and who approved it. I would also separate estimated cost from actual production cost, because they answer different business questions.

**Tiếng Việt:** Tôi sẽ giữ bảng tính giá đã duyệt như bản ghi các giá trị tại thời điểm duyệt. Giá nguyên liệu thay đổi sau đó không nên âm thầm sửa bảng hoặc báo giá đã gửi khách. Nếu cần tính lại, tôi tạo phiên bản mới hoặc đưa về bước xem xét có kiểm soát. Người dùng phải thấy thay đổi và người duyệt. Tôi cũng phân biệt chi phí dự kiến với chi phí sản xuất thực tế vì chúng trả lời các câu hỏi nghiệp vụ khác nhau.

### 38 How do you enforce approval steps — Bảo đảm đúng bước duyệt thế nào

**English:** I would check approval rules on the server. Hiding a button in the interface is useful for users, but it does not stop an API call or an import. The server should check the current state, the user's role, and any value limits before changing the approval state. It should also record who approved and when. If important values change after approval, the system should require review again according to the agreed rules. I would test the same operation through the interface, API, and direct model calls.

**Tiếng Việt:** Tôi sẽ kiểm tra quy tắc duyệt ở máy chủ. Ẩn nút trên giao diện hữu ích nhưng không chặn lời gọi API hoặc import. Máy chủ cần kiểm tra trạng thái hiện tại, vai trò người dùng và giới hạn giá trị trước khi đổi trạng thái duyệt. Hệ thống cũng lưu ai duyệt và khi nào. Nếu giá trị quan trọng đổi sau duyệt, hệ thống yêu cầu xem xét lại theo quy tắc thống nhất. Tôi sẽ kiểm tra thao tác qua giao diện, API và lời gọi model trực tiếp.

### 39 What must be preserved when splitting manufacturing orders — Tách lệnh sản xuất cần giữ gì

**English:** I would preserve the links needed to explain where the production came from and where the materials went. These include the original order, product, bill of materials, quantities, and relevant lot information. The total planned quantity should stay consistent after the split. I would also check material reservations and completed work, because splitting an order that has already started is more difficult. For traceability, keeping one text field with a lot number is not enough. The links between production, material movements, and finished lots must remain correct.

**Tiếng Việt:** Tôi sẽ giữ các liên kết để giải thích nguồn gốc sản xuất và đường đi nguyên liệu, gồm lệnh gốc, sản phẩm, định mức, số lượng và thông tin lô liên quan. Tổng số lượng kế hoạch phải nhất quán sau tách. Tôi cũng kiểm tra lượng nguyên liệu đã giữ và công việc đã hoàn thành vì tách lệnh đã chạy phức tạp hơn. Để truy xuất nguồn gốc, chỉ giữ một trường chữ chứa số lô là chưa đủ; liên kết giữa sản xuất, dịch chuyển nguyên liệu và lô thành phẩm phải đúng.

### 40 Where do you check COA and expiry dates — Kiểm tra COA và hạn dùng ở đâu

**English:** I would agree with the business team on the exact control point, such as validating a receipt or releasing a lot for production. The check should happen on the server at that point. If the product requires a certificate of analysis or an expiry date and the information is missing, the relevant operation should stop with a clear message. I would not block every product in the same way, because the requirement can depend on the product type. The system should also record the document and the lot it belongs to.

**Tiếng Việt:** Tôi sẽ thống nhất với nghiệp vụ điểm kiểm soát cụ thể như xác nhận nhập kho hoặc cho phép sử dụng lô sản xuất. Kiểm tra cần diễn ra ở máy chủ tại điểm đó. Nếu sản phẩm bắt buộc có COA hoặc hạn dùng mà thiếu, thao tác liên quan phải dừng với thông báo rõ. Tôi không chặn mọi sản phẩm giống nhau vì yêu cầu có thể tùy loại hàng. Hệ thống cũng cần lưu tài liệu và lô mà tài liệu thuộc về.

### 41 What do you check before grouping purchases — Gom mua hàng cần kiểm tra gì

**English:** The supplier is only one condition. I would also check the company, currency, delivery destination, expected dates, and purchase terms. Product units and taxes need correct handling as well. Two lines for the same supplier may still need separate orders if their business conditions are different. I would keep links to the original demand so users can trace why each line was purchased. Before confirming the grouped order, I would compare quantities and totals with the source lines to make sure nothing was lost or counted twice.

**Tiếng Việt:** Nhà cung cấp chỉ là một điều kiện. Tôi còn kiểm tra công ty, tiền tệ, nơi nhận, ngày dự kiến và điều khoản mua. Đơn vị sản phẩm và thuế cũng cần xử lý đúng. Hai dòng cùng nhà cung cấp vẫn có thể cần tách đơn nếu điều kiện nghiệp vụ khác nhau. Tôi giữ liên kết đến nhu cầu gốc để truy nguyên lý do mua từng dòng. Trước xác nhận đơn đã gom, tôi đối chiếu số lượng và tổng tiền với dòng nguồn để tránh sót hoặc tính hai lần.

### 42 How do you route flammable goods — Chuyển hàng dễ cháy thế nào

**English:** I would use a clear product setting and a configured safe destination. The warehouse operation should use the normal stock movement process so quantities and movement history remain correct. If the destination is missing or invalid, the system should show a clear error and require the warehouse team to resolve it. It should not quietly choose a random location. I would test mixed receipts, returns, and company boundaries. The software follows the warehouse rules agreed with the business; the physical suitability of the location still needs the responsible team's approval.

**Tiếng Việt:** Tôi sẽ dùng thiết lập sản phẩm rõ ràng và vị trí an toàn đã cấu hình. Thao tác kho nên đi qua quy trình dịch chuyển chuẩn để số lượng và lịch sử đúng. Nếu vị trí thiếu hoặc không hợp lệ, hệ thống báo lỗi rõ và yêu cầu nhóm kho xử lý, không tự chọn vị trí bất kỳ. Tôi sẽ kiểm tra phiếu có nhiều loại hàng, hàng trả và phạm vi công ty. Phần mềm thực hiện quy tắc kho đã thống nhất; tính phù hợp thực tế của vị trí vẫn cần bộ phận chịu trách nhiệm xác nhận.

## 6 Corp và Salesforce

### 43 Which system owns the data — Hệ thống nào quản lý dữ liệu chính

**English:** The first step is to agree on ownership for each kind of data. For example, a design may use Salesforce for customer opportunities and the ERP for orders and invoices. That is an example, not a rule for every project. In Corp, I would describe the actual objects synchronized: [fill in the confirmed objects and direction]. Each mapping needs a clear source, target, and rule for updates. Without this agreement, both systems may keep overwriting each other. Ownership should be documented before implementing the synchronization logic.

**Tiếng Việt:** Bước đầu là thống nhất hệ thống sở hữu từng loại dữ liệu. Ví dụ, một thiết kế có thể dùng Salesforce cho cơ hội khách hàng và ERP cho đơn bán, hóa đơn. Đây là ví dụ, không phải quy tắc cho mọi dự án. Với Corp, tôi sẽ nêu đối tượng thực sự đồng bộ: [điền đối tượng và chiều đã xác nhận]. Mỗi ánh xạ cần nguồn, đích và quy tắc cập nhật rõ. Nếu thiếu thống nhất, hai hệ thống có thể ghi đè nhau liên tục. Quyền sở hữu nên được ghi rõ trước khi viết logic đồng bộ.

### 44 How do you match records — Ghép bản ghi giữa hai hệ thống thế nào

**English:** I would keep the external system's record ID in a mapping or a dedicated field. Names are not reliable keys because they can change or be repeated. For old data that exists in both systems, I would run a matching step using agreed business identifiers and review unclear matches. After that, updates should use the saved ID mapping. A unique rule can prevent one external record from being linked to several local records by mistake. I would keep an audit record of changes to important mappings.

**Tiếng Việt:** Tôi sẽ lưu ID của hệ thống ngoài trong bảng ánh xạ hoặc trường riêng. Tên không phải khóa tin cậy vì có thể đổi hoặc trùng. Với dữ liệu cũ đã có ở cả hai bên, tôi chạy bước đối chiếu bằng định danh nghiệp vụ đã thống nhất và kiểm tra các trường hợp không rõ. Sau đó cập nhật dùng ánh xạ ID đã lưu. Ràng buộc duy nhất có thể ngăn một bản ghi ngoài bị nối nhầm nhiều bản ghi nội bộ. Tôi cũng lưu lịch sử thay đổi ánh xạ quan trọng.

### 45 What if both systems update the same customer — Nếu hai bên cùng sửa khách hàng

**English:** I would use the agreed ownership rules first. Some fields may belong to Salesforce, while others belong to the ERP. If both sides are allowed to edit the same field, we need a conflict rule using versions or reliable update information. Simply taking the latest timestamp can lose a valid change and can be affected by clock differences. For important conflicts, I would keep both values and ask for review. I would also mark synchronization-origin changes so one update does not keep travelling back and forth forever.

**Tiếng Việt:** Tôi ưu tiên quy tắc sở hữu đã thống nhất. Một số trường có thể thuộc Salesforce, trường khác thuộc ERP. Nếu cả hai được sửa cùng trường, cần quy tắc xung đột dùng phiên bản hoặc thông tin cập nhật đáng tin cậy. Chỉ lấy thời gian mới nhất có thể mất thay đổi đúng và bị ảnh hưởng lệch đồng hồ. Với xung đột quan trọng, tôi giữ cả hai giá trị và yêu cầu kiểm tra. Tôi cũng đánh dấu thay đổi do đồng bộ để một cập nhật không chạy qua lại mãi.

### 46 How do you handle API limits and errors — Xử lý giới hạn và lỗi API

**English:** I would separate temporary errors from errors that need a data or configuration change. A temporary server error may be retried with a delay and a maximum number of attempts. An authentication problem needs attention to the credentials. Invalid data should be recorded for correction rather than retried forever. For rate limits, I would follow the provider's retry guidance and control the request rate. Each failed record needs an ID, a clear status, and a safe error message so users can find it and restart the work after the cause is fixed.

**Tiếng Việt:** Tôi phân biệt lỗi tạm thời với lỗi cần sửa dữ liệu hoặc cấu hình. Lỗi máy chủ tạm thời có thể thử lại với khoảng chờ và số lần tối đa. Lỗi xác thực cần xử lý thông tin đăng nhập. Dữ liệu không hợp lệ cần ghi nhận để sửa thay vì thử vô hạn. Với giới hạn tần suất, tôi theo hướng dẫn thử lại của nhà cung cấp và kiểm soát tốc độ gửi. Mỗi bản ghi lỗi cần ID, trạng thái rõ và thông báo an toàn để người dùng tìm và chạy lại sau khi sửa nguyên nhân.

### 47 How do you retry part of a failed batch — Chạy lại phần lỗi trong batch

**English:** I would store a result for each record rather than keeping only one status for the full batch. Successful records keep their external IDs and completion status. Failed records keep the reason and attempt count. If one hundred out of one thousand records fail, I can correct the problem and retry those one hundred records. The operation must also be safe if a response was lost after a successful write. I would use external IDs or another stable request key to check the target before creating a new record.

**Tiếng Việt:** Tôi lưu kết quả từng bản ghi thay vì chỉ có trạng thái cả batch. Bản ghi thành công giữ ID ngoài và trạng thái hoàn thành. Bản ghi lỗi giữ nguyên nhân và số lần thử. Nếu một trăm trên một nghìn bản ghi lỗi, tôi có thể sửa rồi chỉ chạy lại một trăm bản ghi đó. Thao tác cũng phải an toàn nếu phản hồi bị mất sau khi ghi thành công. Tôi dùng ID ngoài hoặc khóa yêu cầu ổn định để kiểm tra đích trước khi tạo bản ghi mới.

## 7 Công cụ Python và bot giám sát

### 48 How do you clean data from many files — Làm sạch dữ liệu nhiều file

**English:** I would first define the expected columns and data types. Each file is mapped to that common structure before comparison. Employee and customer codes should often stay as text so leading zeros are not lost. Dates need an agreed format, and amounts need clear decimal and currency rules. Invalid rows should be saved with a reason, while valid rows continue through the process. I would keep the source filename and row number so the team can trace a problem. Deduplication should use a business key, not simply compare every visible cell.

**Tiếng Việt:** Tôi xác định cột và kiểu dữ liệu mong đợi trước, rồi đưa từng file về cấu trúc chung. Mã nhân viên và khách hàng thường cần giữ dạng chữ để không mất số không đầu. Ngày cần định dạng thống nhất; số tiền cần quy tắc phần thập phân và tiền tệ rõ. Dòng không hợp lệ được lưu kèm lý do, còn dòng đúng tiếp tục xử lý. Tôi giữ tên file nguồn và số dòng để truy lỗi. Loại trùng cần khóa nghiệp vụ thay vì chỉ so mọi ô nhìn thấy.

### 49 How was the time saving measured — Đo thời gian tiết kiệm thế nào

**English:** My CV states that the process went from over one hour to about ten minutes. To explain this well, I need to define the same start and end points for both methods. The input size and report output should also be comparable. The tool removes repeated work such as collecting files, cleaning data, comparing records, and formatting the report. I would bring [the actual measurement period, number of runs, and file sizes]. If the numbers were approximate observations, I would say so instead of presenting them as a formal benchmark.

**Tiếng Việt:** CV nêu thời gian giảm từ hơn một giờ xuống khoảng mười phút. Để giải thích đúng, tôi cần xác định cùng điểm bắt đầu và kết thúc cho hai cách. Quy mô đầu vào và báo cáo đầu ra cũng phải tương đương. Công cụ giảm việc lặp như gom file, làm sạch, đối soát và định dạng báo cáo. Tôi sẽ chuẩn bị [giai đoạn đo, số lần chạy và kích thước file thực tế]. Nếu con số là quan sát gần đúng, tôi sẽ nói rõ thay vì trình bày như benchmark chính thức.

### 50 What if the data grows to millions of rows — Nếu dữ liệu tăng lên hàng triệu dòng

**English:** I would measure memory and time first. Then I would read only the required columns, use suitable data types, and process data in chunks where the operation allows it. For large joins or repeated queries, a database may be a better place to do the work. I would avoid loading every file into memory at once. Excel also has a worksheet row limit, so a very large result may need several sheets, separate files, or a different output format. The final design should keep reconciliation checks so faster processing does not hide missing data.

**Tiếng Việt:** Tôi đo bộ nhớ và thời gian trước, rồi chỉ đọc cột cần thiết, chọn kiểu dữ liệu phù hợp và xử lý theo phần khi thuật toán cho phép. Với join lớn hoặc truy vấn lặp, database có thể phù hợp hơn. Tôi tránh nạp mọi file vào RAM cùng lúc. Excel cũng giới hạn số dòng mỗi sheet nên kết quả lớn có thể cần nhiều sheet, nhiều file hoặc định dạng khác. Thiết kế vẫn cần đối soát để tăng tốc không che mất dữ liệu bị thiếu.

### 51 What if an input file is broken or changing — Nếu file lỗi hoặc đang bị ghi

**English:** I would validate the file before using it and report missing columns clearly. For a file that may still be changing, a good input contract is to write to a temporary name and rename it only when the write is complete. If I cannot control the producer, I would use a documented readiness check and handle read failures. I would not silently treat a broken file as an empty file. The report should show which sources were included and which failed so users know whether the result is complete.

**Tiếng Việt:** Tôi kiểm tra file trước khi dùng và báo rõ cột thiếu. Với file có thể đang ghi, cách giao nhận tốt là ghi dưới tên tạm rồi đổi tên khi hoàn thành. Nếu không kiểm soát bên tạo file, tôi dùng điều kiện sẵn sàng được thống nhất và xử lý lỗi đọc. Tôi không âm thầm coi file hỏng là file rỗng. Báo cáo cần thể hiện nguồn đã dùng và nguồn lỗi để người dùng biết kết quả đã đầy đủ chưa.

### 52 How do you avoid repeated alerts — Tránh cảnh báo lặp thế nào

**English:** I would give each issue a stable key based on the service, error type, and relevant task or resource. The bot can store the last state and the last notification time. It sends a message when the issue first appears, when the severity changes, or when a reminder is due. Repeated events can be grouped into one summary. I would also send a recovery message when useful. High-priority errors should remain visible, but the bot should not send the same message on every scan and make users ignore all alerts.

**Tiếng Việt:** Tôi tạo khóa ổn định cho vấn đề dựa trên dịch vụ, loại lỗi và công việc hoặc tài nguyên liên quan. Bot lưu trạng thái và thời gian báo gần nhất, gửi khi lỗi mới xuất hiện, đổi mức độ hoặc đến hạn nhắc. Sự kiện lặp có thể gom thành tóm tắt. Khi cần, tôi gửi thông báo đã phục hồi. Lỗi quan trọng phải được thấy nhưng bot không nên gửi cùng thông điệp ở mọi lần quét khiến người dùng bỏ qua toàn bộ cảnh báo.

### 53 Explain the fifty percent improvement — Giải thích cải thiện năm mươi phần trăm

**English:** I would first separate time to detect an issue from time to resolve it. They are different measures. My CV mentions an improvement of about fifty percent, so I need the actual start event, end event, and comparison period to explain it accurately. I would use [the real records and calculation] and state whether the value is an average, a median, or an estimate. If I cannot support that percentage, I would describe the practical benefit without claiming an exact measured result: the bot made important problems visible earlier and reduced manual checking.

**Tiếng Việt:** Tôi phân biệt thời gian phát hiện và thời gian xử lý xong sự cố vì đó là hai chỉ số khác nhau. CV nêu cải thiện khoảng năm mươi phần trăm, nên tôi cần mốc bắt đầu, kết thúc và giai đoạn so sánh thực tế. Tôi sử dụng [bản ghi và cách tính thật], nói rõ là trung bình, trung vị hay ước lượng. Nếu chưa có căn cứ cho tỷ lệ, tôi mô tả lợi ích thực tế mà không khẳng định con số đo chính xác: bot giúp thấy vấn đề quan trọng sớm hơn và giảm kiểm tra thủ công.

## 8 Team Lead và triển khai

### 54 What did you own as a Team Lead — Trách nhiệm Team Lead là gì

**English:** As a Team Lead, I help turn business requirements into development tasks and coordinate the work. I also support technical discussions, review code, and follow delivery risks. My CV lists six members for the Tan Phat project; I would clarify how many people I directly coordinated and whether that number includes BA and QA. On Corp, my direct team size was [actual number]. I would explain which decisions I could make myself and which needed the PM or customer. I still take part in development, so I need to balance my own tasks with helping others.

**Tiếng Việt:** Là Team Lead, tôi hỗ trợ chuyển yêu cầu nghiệp vụ thành việc phát triển và điều phối công việc. Tôi cũng tham gia thảo luận kỹ thuật, review code và theo dõi rủi ro bàn giao. CV ghi dự án Tân Phát có sáu thành viên; tôi cần làm rõ số người trực tiếp điều phối và có gồm BA, QA không. Ở Corp, số người trực tiếp là [số thực tế]. Tôi giải thích quyết định nào tự đưa ra, quyết định nào cần PM hoặc khách hàng. Tôi vẫn lập trình nên phải cân bằng việc cá nhân với hỗ trợ thành viên.

### 55 What if a requirement is unclear — Nếu yêu cầu chưa rõ

**English:** I would ask for a real business example and the expected result. Then I would check the normal case, error cases, user roles, and data affected. I work with the BA to make the rules clear, with QA to define acceptance cases, and with the PM to agree on scope and timing. If there are several possible solutions, I explain the cost and impact of each one in simple language. I would write down the agreed result before development so everyone has the same understanding and later changes can be discussed clearly.

**Tiếng Việt:** Tôi sẽ xin ví dụ nghiệp vụ thực tế và kết quả mong đợi, rồi kiểm tra ca thông thường, lỗi, vai trò và dữ liệu bị ảnh hưởng. Tôi cùng BA làm rõ quy tắc, cùng QA xác định ca nghiệm thu và cùng PM thống nhất phạm vi, thời gian. Nếu có nhiều giải pháp, tôi giải thích chi phí và ảnh hưởng bằng ngôn ngữ dễ hiểu. Tôi ghi lại kết quả thống nhất trước khi phát triển để mọi người cùng hiểu và có cơ sở trao đổi khi thay đổi.

### 56 How do you estimate cross-module work — Ước lượng việc liên quan nhiều phân hệ

**English:** I would draw the business flow and split it into smaller tasks for sales, stock, accounting, and integration. I would identify shared data and the order in which tasks depend on each other. The estimate should include development, review, tests, migration, and deployment work. For a high-risk part, I may do a small technical check before giving a firm estimate. I would explain assumptions and unknowns instead of presenting one number as certain. As the team learns more, I update the estimate and tell the PM early if the delivery date is at risk.

**Tiếng Việt:** Tôi vẽ luồng nghiệp vụ và chia nhỏ việc cho bán hàng, kho, kế toán và tích hợp, xác định dữ liệu chung cùng thứ tự phụ thuộc. Ước lượng phải gồm lập trình, review, kiểm thử, migration và triển khai. Với phần rủi ro cao, tôi có thể kiểm tra kỹ thuật nhỏ trước khi chốt. Tôi nêu giả định và điểm chưa rõ thay vì coi một con số là chắc chắn. Khi có thông tin mới, tôi cập nhật ước lượng và báo PM sớm nếu tiến độ có nguy cơ trễ.

### 57 Tell me about a missed deadline — Kể về một lần trễ hạn

**English:** In [a real project], a task was late because [the actual cause]. My first step was to understand the problem with the developer. Then I [describe the support, task split, or priority change you actually made]. I informed [the relevant person] about the impact and agreed on a new plan. The result was [the actual outcome]. What I learned was [the lesson]. In general, I would deal with blockers early and make work visible, rather than wait until the final day to discover that the task cannot be completed.

**Tiếng Việt:** Trong [dự án thật], một công việc trễ vì [nguyên nhân thực tế]. Tôi trao đổi với lập trình viên để hiểu vấn đề trước, rồi [nêu cách hỗ trợ, chia việc hoặc đổi ưu tiên đã thực hiện]. Tôi báo [người liên quan] về ảnh hưởng và thống nhất kế hoạch mới. Kết quả là [kết quả thật]. Bài học của tôi là [bài học]. Về nguyên tắc, tôi xử lý vướng mắc sớm và làm rõ tiến độ thay vì đợi ngày cuối mới biết không thể hoàn thành.

### 58 What do you check in a code review — Review code kiểm tra gì

**English:** I first check whether the change solves the agreed problem. Then I look at data correctness, permissions, error handling, and effects on other parts of the system. In Python backend code, I pay attention to repeated database calls in loops, transaction boundaries, blocking work in async code, and input validation. I also check whether the tests cover an important failure case, not only success. My comments should explain the risk and suggest a clear improvement. For naming and style, I follow the team's rules. I want code review to improve the result and help the developer understand the reason for the change.

**Tiếng Việt:** Tôi kiểm tra thay đổi có giải quyết đúng vấn đề đã thống nhất không, rồi xem độ đúng dữ liệu, quyền, xử lý lỗi và ảnh hưởng phần khác. Với backend Python, tôi chú ý truy vấn lặp trong vòng lặp, ranh giới giao dịch, tác vụ chặn trong code async và validation đầu vào. Tôi xem test có ca lỗi quan trọng ngoài thành công không. Nhận xét cần giải thích rủi ro và đề xuất sửa rõ. Với tên và phong cách, tôi theo quy tắc nhóm. Tôi muốn review cải thiện kết quả và giúp người viết hiểu lý do thay đổi.

### 59 Tell me about a production incident — Kể một sự cố production

**English:** A real example was [describe an incident you actually handled]. Users noticed [the visible problem], and the impact was [the confirmed impact]. I first [the action that reduced the impact]. Then I checked [logs, recent changes, or data] and found [the real cause]. We fixed it by [the actual fix] and verified [the important business result]. After that, we added [a real check, test, or process change]. If I have not caused a production incident myself, I would say that clearly and use an incident I helped investigate instead.

**Tiếng Việt:** Ví dụ thực tế là [sự cố đã xử lý]. Người dùng gặp [biểu hiện] và ảnh hưởng được xác nhận là [ảnh hưởng thật]. Trước hết tôi [hành động giảm ảnh hưởng], sau đó kiểm tra [log, thay đổi gần nhất hoặc dữ liệu] và tìm ra [nguyên nhân]. Nhóm sửa bằng [cách sửa thật] rồi xác nhận [kết quả nghiệp vụ quan trọng]. Sau đó bổ sung [kiểm tra, test hoặc quy trình thực tế]. Nếu chưa tự gây sự cố production, tôi sẽ nói rõ và lấy sự cố mình đã hỗ trợ điều tra.

### 60 When do you fix forward or roll back — Khi nào sửa tiếp hoặc rollback

**English:** I would consider user impact, data damage, and the time needed for a safe fix. A small, understood problem may be fixed forward. A wider failure may need the previous application version, but that is only safe if the database is still compatible. Rolling back code does not automatically undo a data migration. Before deployment, I would prepare a backup and a recovery plan, including what happens to new business data after the backup. After recovery, I would check the main workflows and affected records before saying the system is healthy.

**Tiếng Việt:** Tôi xét ảnh hưởng người dùng, nguy cơ hỏng dữ liệu và thời gian để sửa an toàn. Lỗi nhỏ đã hiểu rõ có thể sửa tiếp. Lỗi rộng có thể cần bản ứng dụng trước nhưng chỉ an toàn nếu database còn tương thích. Quay lại code không tự hoàn tác migration dữ liệu. Trước triển khai, tôi chuẩn bị backup và kế hoạch phục hồi, gồm cách xử lý dữ liệu nghiệp vụ phát sinh sau backup. Sau phục hồi, tôi kiểm tra luồng chính và bản ghi bị ảnh hưởng trước khi kết luận hệ thống ổn.

## 9 Kiến thức Python nền tảng

### 61 Compare list tuple set and dict — So sánh các cấu trúc dữ liệu

**English:** A list keeps items in order and allows changes and repeated values. A tuple also keeps order, but its item references cannot be changed after creation. A set keeps unique items and is useful for checking membership. A dictionary maps a key to a value and is useful for looking up data by an ID. For a data tool, I would use a list for input rows, a set for processed keys, and a dictionary for employee mappings. I choose the structure based on the operation I need, not only on how short the code looks.

**Tiếng Việt:** List giữ thứ tự, cho phép sửa và chứa giá trị lặp. Tuple cũng giữ thứ tự nhưng không cho thay các tham chiếu phần tử sau khi tạo. Set giữ phần tử duy nhất và hữu ích khi kiểm tra có thuộc tập không. Dictionary ánh xạ khóa sang giá trị, phù hợp tra dữ liệu bằng ID. Trong công cụ dữ liệu, tôi có thể dùng list cho dòng đầu vào, set cho khóa đã xử lý và dictionary cho ánh xạ nhân viên. Tôi chọn cấu trúc theo thao tác cần dùng, không chỉ theo độ ngắn của code.

### 62 What are mutable objects — Đối tượng mutable là gì

**English:** A mutable object can change after it is created. Lists and dictionaries are common examples. Strings and integers are immutable, so an operation creates or uses another value instead of changing the original object. A default argument is created when the function is defined. That is why a default list can be shared between calls. I would use `None` as the default and create a new list inside the function. This prevents one call from keeping unexpected data from a previous call.

**Tiếng Việt:** Đối tượng mutable có thể thay đổi sau khi tạo, ví dụ list và dictionary. Chuỗi và số nguyên là immutable, nên thao tác tạo hoặc sử dụng giá trị khác thay vì sửa đối tượng ban đầu. Tham số mặc định được tạo khi định nghĩa hàm. Vì vậy, list mặc định có thể bị dùng chung giữa các lần gọi. Tôi dùng `None` làm mặc định rồi tạo list mới trong hàm, tránh lần gọi sau nhận dữ liệu ngoài ý muốn từ lần trước.

```python
def process(records=None):
    if records is None:
        records = []
    return records
```

### 63 What is the difference between equality and identity — So sánh giá trị và danh tính

**English:** The equality operator, `==`, checks whether two values are equal according to their type. The identity operator, `is`, checks whether both names refer to the same object. Two separate lists can have equal values without being the same object. I use `is None` when checking for `None`, because `None` is a single special object. I do not use `is` to compare ordinary strings or numbers. It may appear to work in some cases because of internal reuse, but that is not the meaning I want in business code.

**Tiếng Việt:** `==` kiểm tra hai giá trị bằng nhau theo quy tắc của kiểu dữ liệu. `is` kiểm tra hai tên có trỏ cùng một đối tượng không. Hai list riêng có thể bằng giá trị nhưng không cùng đối tượng. Tôi dùng `is None` để kiểm tra `None` vì đây là một đối tượng đặc biệt duy nhất. Tôi không dùng `is` so sánh chuỗi hoặc số thông thường. Nó có thể có vẻ đúng ở vài trường hợp do cơ chế dùng lại nội bộ, nhưng không diễn đạt đúng ý định trong code nghiệp vụ.

### 64 Explain shallow and deep copy — Giải thích sao chép nông và sâu

**English:** A shallow copy creates a new outer container but keeps references to the objects inside it. If I copy a dictionary containing a list, both dictionaries may still point to the same inner list. Changing that list will be visible through both dictionaries. A deep copy also copies nested objects, so ordinary nested data can be changed more independently. However, a deep copy can cost more memory and time. I would first decide which values should be shared and which should be separate, especially for large data structures or objects such as database sessions.

**Tiếng Việt:** Shallow copy tạo container ngoài mới nhưng giữ tham chiếu đến đối tượng bên trong. Nếu sao chép dictionary chứa list, hai dictionary có thể vẫn cùng trỏ vào list đó. Sửa list sẽ thấy ở cả hai. Deep copy sao chép cả đối tượng lồng nhau, giúp dữ liệu lồng thông thường thay đổi độc lập hơn. Tuy nhiên, cách này tốn bộ nhớ và thời gian hơn. Tôi xác định trước giá trị nào cần dùng chung, giá trị nào cần tách, đặc biệt với dữ liệu lớn hoặc đối tượng như session database.

### 65 Explain iterators and generators — Giải thích iterator và generator

**English:** An iterator returns items one at a time and keeps track of its current position. A generator is a convenient way to create an iterator using `yield`. It can produce the next value only when the caller asks for it. This is useful for reading a large file because I do not need to build a list of every row first. It does not automatically make every operation memory efficient, though. If I turn the generator into a list, or if the next step stores all rows, the memory cost comes back. Most generators are also used up after one pass.

**Tiếng Việt:** Iterator trả từng phần tử và giữ vị trí hiện tại. Generator là cách tiện để tạo iterator bằng `yield`, sinh giá trị tiếp theo khi bên gọi yêu cầu. Nó hữu ích khi đọc file lớn vì không cần tạo list tất cả dòng trước. Tuy nhiên, không phải mọi thao tác tự nhiên đều tiết kiệm RAM. Nếu chuyển generator thành list hoặc bước sau lưu toàn bộ dòng thì bộ nhớ lại tăng. Đa số generator cũng sẽ hết sau một lượt duyệt.

### 66 How does a decorator work — Decorator hoạt động thế nào

**English:** A decorator takes a function and returns a function, often adding behavior before or after the original call. For timing, the wrapper records a start time, calls the original function, and records the duration in a `finally` block. This also measures calls that fail. I would use `functools.wraps` to keep the original function's name and other information. The wrapper should accept and forward arguments and return the original result. For an async function, the wrapper also needs to be async and await the original call.

**Tiếng Việt:** Decorator nhận hàm và trả hàm, thường thêm hành vi trước hoặc sau lời gọi gốc. Khi đo thời gian, wrapper ghi mốc bắt đầu, gọi hàm gốc và tính thời lượng trong khối `finally`, nên đo cả lời gọi lỗi. Tôi dùng `functools.wraps` để giữ tên và thông tin hàm gốc. Wrapper cần nhận, chuyển tiếp tham số và trả kết quả gốc. Nếu hàm gốc bất đồng bộ, wrapper cũng cần async và await lời gọi gốc.

### 67 Why use a context manager — Vì sao dùng context manager

**English:** A context manager defines what happens when entering and leaving a block. With `with open(...)`, the file is closed when the block ends, even if an error occurs. The same idea is useful for locks, connections, and database transactions, depending on the manager. I should still understand its exact behavior: closing a session does not always mean committing a transaction. In the AI code, `async with` is used with database sessions and usage monitoring. This makes the lifetime of those resources clearer and helps avoid leaving them open after a failure.

**Tiếng Việt:** Context manager xác định việc diễn ra khi vào và rời một khối. Với `with open(...)`, file được đóng khi hết khối kể cả có lỗi. Ý tưởng này hữu ích cho khóa, kết nối và giao dịch database tùy manager. Tôi vẫn phải hiểu hành vi cụ thể: đóng session không phải lúc nào cũng đồng nghĩa commit. Trong code AI, `async with` được dùng cho session database và theo dõi sử dụng. Cách này làm rõ vòng đời tài nguyên và tránh để mở sau khi lỗi.

### 68 How does super work — super hoạt động thế nào

**English:** The `super()` function calls the next implementation in Python's method resolution order. In multiple inheritance, this is not always just the class we think of as the direct parent. It allows classes in a cooperative inheritance chain to each do their part. I should keep compatible arguments and understand which result the next method returns. Skipping the call can remove behavior that another class provides. I would use inheritance where there is a clear shared relationship. For an API integration, passing a client or service as a dependency can sometimes be easier to understand and test than adding more inheritance.

**Tiếng Việt:** `super()` gọi phần triển khai tiếp theo theo thứ tự phân giải phương thức Python. Với đa kế thừa, đó không phải lúc nào cũng là lớp cha trực tiếp đang nghĩ đến. Nó cho từng lớp trong chuỗi kế thừa phối hợp thực hiện phần việc của mình. Tôi cần giữ tham số tương thích và hiểu kết quả phương thức tiếp theo. Bỏ lời gọi có thể làm mất hành vi lớp khác. Tôi dùng kế thừa khi có quan hệ chung rõ ràng. Với tích hợp API, truyền client hoặc service làm phụ thuộc đôi khi dễ hiểu và kiểm thử hơn thêm nhiều lớp kế thừa.

### 69 Do type hints validate data — Type hint có kiểm tra dữ liệu không

**English:** Type hints describe expected types, but ordinary Python does not automatically enforce them at runtime. They help readers, editors, and static checking tools. Input validation is a separate step. In the AI project, Pydantic checks the structure and allowed values of tool arguments. For example, a quantity can be required to be greater than zero. Even after that, business checks are still needed: the product must exist, the user must have access, and the action must be valid in the current state. A correct type does not always mean a correct business value.

**Tiếng Việt:** Type hint mô tả kiểu mong đợi nhưng Python thông thường không tự bắt buộc lúc chạy. Nó hỗ trợ người đọc, trình soạn thảo và công cụ kiểm tra tĩnh. Validation đầu vào là bước riêng. Trong dự án AI, Pydantic kiểm tra cấu trúc và giá trị cho phép của tham số tool, ví dụ số lượng phải lớn hơn không. Sau đó vẫn cần kiểm tra nghiệp vụ: sản phẩm tồn tại, người dùng có quyền và trạng thái cho phép thao tác. Đúng kiểu chưa chắc đúng giá trị nghiệp vụ.

### 70 Compare method types — So sánh các loại phương thức

**English:** An instance method receives `self` and works with a particular object's data. A class method receives `cls` and is useful for creating an instance in another way, such as from a configuration object. A static method receives neither automatically and can hold a helper that belongs logically to the class. In an API client, sending a request is usually an instance method because it needs the client's URL and connection. Building a client from settings could be a class method. I would keep a helper as a normal module function if putting it in the class adds no value.

**Tiếng Việt:** Instance method nhận `self`, làm việc với dữ liệu đối tượng cụ thể. Class method nhận `cls`, hữu ích khi tạo đối tượng bằng cách khác, ví dụ từ cấu hình. Static method không tự nhận hai tham số này, có thể chứa hàm hỗ trợ thuộc về lớp về mặt ý nghĩa. Trong API client, gửi yêu cầu thường là instance method vì cần URL và kết nối của client. Tạo client từ cấu hình có thể là class method. Nếu đưa vào lớp không có lợi, tôi giữ hàm hỗ trợ ở cấp module.

## 10 Python cho dữ liệu API và hiệu năng

### 71 How do you find a slow part — Tìm phần Python chậm thế nào

**English:** I would first run the script with a typical input and record total time and memory use. Then I would measure separate stages, such as reading files, cleaning data, joining, and writing the report. A profiler can help identify expensive function calls, while a memory tool can show where large objects are created. I would not assume that the longest-looking loop is the real problem. After changing one important part, I would compare the result on the same input and check row counts and totals. A faster script is only useful if it still gives the correct report.

**Tiếng Việt:** Tôi chạy script với đầu vào đại diện, ghi tổng thời gian và bộ nhớ. Sau đó đo riêng đọc file, làm sạch, join và ghi báo cáo. Profiler hỗ trợ tìm lời gọi tốn thời gian; công cụ bộ nhớ cho biết nơi tạo đối tượng lớn. Tôi không mặc định vòng lặp nhìn dài nhất là nguyên nhân. Sau khi sửa một phần quan trọng, tôi so trên cùng đầu vào, kiểm tra số dòng và tổng tiền. Script nhanh hơn chỉ có ích khi vẫn cho báo cáo đúng.

### 72 When do you use vectorized Pandas operations — Khi nào dùng xử lý theo cột

**English:** I prefer built-in column operations when they clearly express the rule, because they often avoid the cost of calling Python once for every row. `apply()` can be useful for a custom operation, but it is not automatically fast. A loop may be reasonable for a small input or work that calls an outside service. I would also check data types. Codes with leading zeros should stay as text, and invalid dates should not disappear without a report. I choose the approach using both readability and measurements on representative data.

**Tiếng Việt:** Tôi ưu tiên phép toán có sẵn trên cột khi thể hiện rõ quy tắc vì thường tránh chi phí gọi Python từng dòng. `apply()` hữu ích với thao tác riêng nhưng không tự nhiên nhanh. Vòng lặp có thể phù hợp với dữ liệu nhỏ hoặc công việc gọi dịch vụ ngoài. Tôi cũng kiểm tra kiểu dữ liệu. Mã có số không đầu cần giữ chữ và ngày lỗi không nên biến mất mà không được báo. Tôi lựa chọn dựa trên độ dễ đọc và đo đạc với dữ liệu đại diện.

### 73 Why does a merge create extra rows — Vì sao merge tăng số dòng

**English:** A merge can create many combinations when the join key appears several times on both sides. For example, two rows on one side and three matching rows on the other can produce six rows. I would check key counts and the expected relationship before merging. Pandas can validate a relationship such as many-to-one during the merge. I would also compare the row count and important totals before and after it. If repeated keys are valid, I may need to group the data first or include another part of the business key.

**Tiếng Việt:** Merge tạo nhiều tổ hợp khi khóa join xuất hiện nhiều lần ở cả hai bên. Ví dụ hai dòng ở một bên và ba dòng khớp ở bên kia có thể thành sáu dòng. Tôi kiểm tra số lần xuất hiện khóa và quan hệ mong đợi trước khi merge. Pandas có thể xác thực quan hệ như nhiều-một trong lúc merge. Tôi so số dòng và tổng quan trọng trước, sau. Nếu khóa lặp là hợp lệ, có thể cần tổng hợp trước hoặc bổ sung thành phần khóa nghiệp vụ.

### 74 Choose threads processes or asyncio — Chọn luồng tiến trình hay asyncio

**English:** For many network calls, I would consider `asyncio` with an async client, or threads if the library is blocking. For heavy Python calculations, separate processes can use several CPU cores in a normal GIL-enabled CPython build. For Excel work, I would first check whether the main cost is reading, formatting, or calculation. More workers can increase memory use and file conflicts, so they are not always better. I would limit concurrency and keep each output file under clear ownership. The best choice depends on the library and the measured bottleneck.

**Tiếng Việt:** Với nhiều lời gọi mạng, tôi cân nhắc `asyncio` với client bất đồng bộ hoặc thread nếu thư viện chặn. Với tính toán Python nặng, nhiều process có thể dùng nhiều lõi CPU trên bản CPython thông thường bật GIL. Với Excel, tôi kiểm tra chi phí chính là đọc, định dạng hay tính toán. Nhiều worker có thể tăng RAM và xung đột file nên không phải luôn tốt hơn. Tôi giới hạn mức đồng thời và quy định bên ghi từng file. Lựa chọn phụ thuộc thư viện và điểm nghẽn đo được.

### 75 What is the GIL — GIL là gì

**English:** In a GIL-enabled CPython build, the Global Interpreter Lock means only one thread at a time normally runs Python bytecode in a process. So adding threads usually does not speed up pure Python CPU work across several cores. Threads can still help with network or disk waits, and some native libraries release the GIL during their work. Separate processes are another option for CPU-heavy tasks. I would check the Python build and the library before making a general claim. The presence of the GIL also does not remove the need to protect shared application data from races.

**Tiếng Việt:** Trong bản CPython bật GIL, Global Interpreter Lock khiến thông thường chỉ một thread chạy bytecode Python tại một thời điểm trong một process. Thêm thread vì vậy thường không tăng tốc tính toán Python thuần trên nhiều lõi. Thread vẫn giúp khi chờ mạng hoặc đĩa; một số thư viện native giải phóng GIL lúc xử lý. Process riêng là lựa chọn khác cho tác vụ nặng CPU. Tôi kiểm tra bản Python và thư viện trước khi kết luận chung. Có GIL cũng không loại bỏ nhu cầu bảo vệ dữ liệu dùng chung khỏi lỗi tranh chấp.

### 76 What blocks an async endpoint — Điều gì làm chặn endpoint async

**English:** An async endpoint can still block the event loop if it directly calls a blocking library or runs a long calculation. Other requests on that loop may then wait. For network work, I would prefer an async client and await it. For suitable blocking work, I can move it to a thread. For heavy CPU work or long jobs, I would consider a process or a job worker. In this project, document content reading uses `asyncio.to_thread`. Declaring a function with `async def` alone does not make the work inside it non-blocking.

**Tiếng Việt:** Endpoint async vẫn có thể chặn event loop nếu trực tiếp gọi thư viện đồng bộ hoặc chạy tính toán dài, khiến yêu cầu khác trên loop phải chờ. Với mạng, tôi ưu tiên client async và await. Với công việc chặn phù hợp, tôi có thể chuyển sang thread. Với CPU nặng hoặc job dài, tôi cân nhắc process hoặc worker. Trong dự án, việc đọc nội dung tài liệu dùng `asyncio.to_thread`. Chỉ khai báo `async def` không biến công việc bên trong thành không chặn.

### 77 How do you design timeout and retry — Thiết kế timeout và retry thế nào

**English:** Every outside call needs a time limit. I would retry only errors that may be temporary, with a delay and a maximum number of attempts. In the project's API client, reads can retry network failures and selected server errors with increasing delays. Invalid business data and access errors should not be retried unchanged. A write needs extra care because a timeout can happen after the write succeeded. I would only retry it with a safe request key or a way to check the result. I would also limit the total waiting time for the whole operation.

**Tiếng Việt:** Mỗi lời gọi ngoài cần giới hạn thời gian. Tôi chỉ thử lại lỗi có thể tạm thời, có khoảng chờ và số lần tối đa. API client của dự án có thể thử lại thao tác đọc khi lỗi mạng và một số lỗi máy chủ với thời gian chờ tăng dần. Dữ liệu nghiệp vụ sai và lỗi quyền không nên thử nguyên trạng. Ghi dữ liệu cần cẩn thận vì timeout có thể xảy ra sau ghi thành công. Tôi chỉ thử lại với khóa yêu cầu an toàn hoặc cách kiểm tra kết quả, đồng thời giới hạn tổng thời gian chờ cả thao tác.

### 78 How do you handle errors in a batch — Xử lý lỗi trong batch thế nào

**English:** I would catch expected record-level errors close to the record being processed. Each result includes the source ID, status, and reason for failure. Whether the batch continues depends on the business rule: some jobs allow partial success, while others need one all-or-nothing transaction. I would not catch every exception and label the whole batch successful. Unexpected failures should keep a useful internal trace and a safe user message. For retries, I need to know which records completed and whether repeating them can cause duplicate writes.

**Tiếng Việt:** Tôi bắt lỗi dự kiến của từng bản ghi gần nơi xử lý. Mỗi kết quả có ID nguồn, trạng thái và lý do lỗi. Tiếp tục batch hay không tùy nghiệp vụ: có job cho thành công một phần, có job cần giao dịch tất cả hoặc không gì cả. Tôi không bắt mọi exception rồi báo cả batch thành công. Lỗi bất ngờ cần trace nội bộ hữu ích và thông báo an toàn cho người dùng. Khi chạy lại, tôi cần biết bản ghi đã xong và lặp có gây ghi trùng không.

### 79 How do you log across services — Ghi log xuyên dịch vụ thế nào

**English:** I would pass a request ID through FastAPI, the business gateway, and the outgoing API call. Logs can then show the same operation across several components. Useful fields include the operation, status, duration, attempt count, and a safe error code. I would avoid recording passwords, tokens, full invoice content, or complete request bodies by default. Detailed internal errors should not be sent directly to users. The AI project's integration client already has a call recorder with a correlation ID, which gives a concrete example of this approach.

**Tiếng Việt:** Tôi truyền mã yêu cầu qua FastAPI, gateway và lời gọi API ra ngoài để ghép cùng thao tác giữa nhiều thành phần. Trường hữu ích gồm thao tác, trạng thái, thời lượng, số lần thử và mã lỗi an toàn. Tôi tránh mặc định ghi mật khẩu, token, toàn bộ hóa đơn hoặc body yêu cầu. Lỗi nội bộ chi tiết không gửi trực tiếp người dùng. Client tích hợp trong dự án AI đã có bộ ghi lời gọi kèm correlation ID, là ví dụ cụ thể cho cách này.

### 80 How do you test without a real device — Kiểm thử khi không có máy thật

**English:** I would put device communication behind a small interface so tests can use a fake client. The fake can return known events or raise a timeout. Then I can test time conversion, duplicate handling, employee mapping, and attendance rules with repeatable data. Database behavior needs integration tests, especially unique constraints and transactions. A real device test is still needed for connection details, clock behavior, and the actual format returned by the library. A mock proves that my code handles the data I supplied; it does not prove that the hardware always behaves that way.

**Tiếng Việt:** Tôi đặt giao tiếp thiết bị sau một interface nhỏ để test dùng client giả, trả sự kiện đã biết hoặc ném timeout. Nhờ vậy có thể kiểm tra đổi giờ, chống trùng, ánh xạ nhân viên và quy tắc chấm công bằng dữ liệu lặp lại được. Hành vi database cần integration test, nhất là ràng buộc duy nhất và giao dịch. Máy thật vẫn cần để kiểm tra kết nối, đồng hồ và định dạng thư viện thực sự trả. Mock chứng minh code xử lý dữ liệu đã cung cấp, không chứng minh thiết bị luôn hoạt động như vậy.

## 11 SQL và mô hình dữ liệu

### 81 Compare INNER JOIN and LEFT JOIN — So sánh hai loại JOIN

**English:** An inner join returns matching rows from both sides. A left join also keeps rows from the left table when there is no match on the right. The missing right-side values become NULL. A condition in `WHERE` that requires a right-side value can remove those unmatched rows. For example, filtering `orders.state = 'sale'` there will remove customers without a matching order. If I want all customers and only their confirmed orders, I put that condition in the join's `ON` clause. I would first define whether customers with no orders should appear in the result.

**Tiếng Việt:** Inner join trả dòng khớp hai bên. Left join giữ thêm dòng bên trái không có dòng khớp bên phải; giá trị bên phải thành NULL. Điều kiện trong `WHERE` bắt buộc giá trị bên phải có thể loại các dòng không khớp. Ví dụ lọc `orders.state = 'sale'` tại đó sẽ bỏ khách hàng không có đơn tương ứng. Nếu muốn giữ mọi khách và chỉ lấy đơn đã xác nhận, tôi đặt điều kiện này vào `ON`. Tôi xác định trước khách chưa có đơn có cần xuất hiện không.

```sql
SELECT c.id, c.name, o.id AS order_id
FROM customers AS c
LEFT JOIN orders AS o
  ON o.customer_id = c.id
 AND o.state = 'sale';
```

### 82 Compare WHERE and HAVING — So sánh WHERE và HAVING

**English:** `WHERE` filters individual rows before grouping. `HAVING` filters groups after the aggregate values are calculated. For customer sales, I might use `WHERE` to keep confirmed orders in a date range. Then I group by customer and use `HAVING` to keep customers whose total is above a threshold. This order matters because the total should be based only on the intended input rows. I would also define whether cancelled orders, refunds, taxes, and different currencies belong in that total before writing the report.

**Tiếng Việt:** `WHERE` lọc từng dòng trước khi nhóm. `HAVING` lọc nhóm sau khi tính giá trị tổng hợp. Với doanh số khách hàng, tôi có thể dùng `WHERE` giữ đơn xác nhận trong khoảng ngày, sau đó nhóm theo khách và dùng `HAVING` giữ khách có tổng vượt ngưỡng. Thứ tự quan trọng vì tổng chỉ nên tính từ đầu vào mong muốn. Trước khi viết báo cáo, tôi cũng làm rõ cách xử lý đơn hủy, hoàn tiền, thuế và tiền tệ khác nhau.

```sql
SELECT customer_id, SUM(amount_total) AS total
FROM orders
WHERE state = 'sale'
GROUP BY customer_id
HAVING SUM(amount_total) > 10000000;
```

### 83 Compare COUNT variants — So sánh các cách COUNT

**English:** `COUNT(*)` counts rows. `COUNT(column)` counts rows where that column is not NULL. `COUNT(DISTINCT column)` counts different non-NULL values. This difference matters after a left join. A customer with no order still has one result row, so `COUNT(*)` can return one. If I want the number of orders, I would count a non-NULL order key such as `orders.id`. I would also check whether another join repeats each order. In that case, I may need a different query shape or a distinct count, depending on the business question.

**Tiếng Việt:** `COUNT(*)` đếm dòng, `COUNT(column)` đếm dòng mà cột không NULL, `COUNT(DISTINCT column)` đếm giá trị khác nhau không NULL. Khác biệt quan trọng sau left join. Khách chưa có đơn vẫn có một dòng kết quả nên `COUNT(*)` có thể ra một. Nếu cần số đơn, tôi đếm khóa đơn không NULL như `orders.id`. Tôi còn kiểm tra join khác có làm lặp đơn không. Khi đó có thể cần đổi cấu trúc truy vấn hoặc đếm distinct tùy câu hỏi nghiệp vụ.

### 84 How does NULL affect a query — NULL ảnh hưởng truy vấn thế nào

**English:** NULL means a missing or unknown value. Ordinary comparisons with NULL do not return true; they produce an unknown result. I use `IS NULL` or `IS NOT NULL` to check it. Arithmetic with a NULL value normally produces NULL, so I use `COALESCE` only when the replacement matches the business meaning. `NOT IN` can give a surprising result if its list or subquery contains NULL. For finding records with no match, I often use `NOT EXISTS` with a clear matching condition. I also check how nullable keys should be treated.

**Tiếng Việt:** NULL biểu thị giá trị thiếu hoặc chưa biết. So sánh thông thường với NULL không trả đúng mà cho kết quả chưa biết. Tôi dùng `IS NULL` hoặc `IS NOT NULL` để kiểm tra. Phép tính với NULL thường cho NULL nên chỉ dùng `COALESCE` khi giá trị thay thế đúng nghĩa nghiệp vụ. `NOT IN` có thể gây kết quả bất ngờ nếu danh sách hoặc truy vấn con có NULL. Khi tìm bản ghi không có đối ứng, tôi thường dùng `NOT EXISTS` với điều kiện khớp rõ và kiểm tra ý nghĩa khóa có thể NULL.

### 85 Why can a join make totals wrong — Vì sao JOIN làm sai tổng tiền

**English:** An order has one header total but may have many lines. After joining the order to its lines, the header total appears once for each line. Summing that repeated total counts the same order several times. I would calculate from the order table when I need header totals, or aggregate the lines to one row per order before joining other data. `SUM(DISTINCT amount_total)` is not a general fix because different orders can have the same total. I would test with two orders that have equal totals and different numbers of lines.

**Tiếng Việt:** Một đơn có một tổng tiền nhưng nhiều dòng. Sau join đơn với dòng, tổng đầu đơn xuất hiện lại ở mỗi dòng, cộng sẽ tính cùng đơn nhiều lần. Tôi tính từ bảng đơn khi cần tổng đầu đơn hoặc tổng hợp dòng thành một dòng mỗi đơn trước khi join thêm. `SUM(DISTINCT amount_total)` không phải cách sửa tổng quát vì nhiều đơn có thể bằng tiền. Tôi sẽ kiểm thử hai đơn bằng tổng tiền nhưng khác số dòng.

### 86 Compare window ranking functions — So sánh các hàm xếp hạng

**English:** `ROW_NUMBER()` gives a separate number to every row in the window order. `RANK()` gives equal values the same rank and leaves a gap after a tie. `DENSE_RANK()` also keeps ties together but leaves no gap. To choose one latest punch per employee, I would use `ROW_NUMBER()` ordered by time descending and then by a unique ID. The extra ID makes the result stable when timestamps are equal. If I wanted every punch tied at the latest time, I would use a different rule rather than arbitrarily select one.

**Tiếng Việt:** `ROW_NUMBER()` đánh số riêng từng dòng theo thứ tự trong cửa sổ. `RANK()` cho giá trị bằng nhau cùng hạng và để khoảng trống sau đồng hạng. `DENSE_RANK()` cũng giữ đồng hạng nhưng không nhảy số. Để lấy một lượt bấm mới nhất mỗi nhân viên, tôi dùng `ROW_NUMBER()` theo thời gian giảm dần rồi ID duy nhất, giúp kết quả ổn định nếu bằng giờ. Nếu cần mọi lượt cùng thời điểm mới nhất, tôi dùng quy tắc khác thay vì tùy ý lấy một dòng.

```sql
WITH ranked AS (
    SELECT id, employee_id, check_time,
           ROW_NUMBER() OVER (
               PARTITION BY employee_id
               ORDER BY check_time DESC, id DESC
           ) AS rn
    FROM attendance_logs
)
SELECT id, employee_id, check_time
FROM ranked
WHERE rn = 1;
```

### 87 When do you use CTEs and temporary tables — Khi nào dùng CTE và bảng tạm

**English:** I use a CTE to name a step and make a complex query easier to read. A subquery can express the same kind of intermediate result inside another query. A temporary table is useful when I need to reuse stored intermediate data, add indexes to it, or inspect it across several statements. A CTE is not automatically faster. The planner's treatment depends on the query and PostgreSQL version. I would choose a clear query first and then inspect the execution plan. For a temporary table, I would also consider the cost of creating and filling it.

**Tiếng Việt:** Tôi dùng CTE để đặt tên bước và làm truy vấn phức tạp dễ đọc hơn. Subquery cũng diễn đạt kết quả trung gian bên trong truy vấn khác. Bảng tạm hữu ích khi cần tái sử dụng dữ liệu trung gian đã lưu, thêm index hoặc kiểm tra qua nhiều câu lệnh. CTE không tự động nhanh hơn; cách planner xử lý tùy truy vấn và phiên bản PostgreSQL. Tôi chọn truy vấn rõ trước rồi xem kế hoạch chạy. Với bảng tạm còn phải tính chi phí tạo và nạp dữ liệu.

### 88 Compare UNION and UNION ALL — So sánh UNION và UNION ALL

**English:** `UNION ALL` combines the result rows and keeps duplicates. `UNION` also removes duplicate result rows, which adds work. For logs from several sources, I would normally keep the source identity and use `UNION ALL` first. Two events that look similar may still be different real events. If duplicates need removal, I would use the agreed event key rather than assume every equal-looking row is a duplicate. Both sides also need compatible columns and types. The choice should follow the meaning of the records and not only the expected query speed.

**Tiếng Việt:** `UNION ALL` ghép kết quả và giữ dòng lặp. `UNION` còn loại dòng kết quả trùng nên cần thêm xử lý. Khi gom log nhiều nguồn, tôi thường giữ định danh nguồn và dùng `UNION ALL` trước. Hai sự kiện nhìn giống vẫn có thể là hai sự kiện thật. Nếu cần loại trùng, tôi dùng khóa sự kiện đã thống nhất, không mặc định mọi dòng bằng nhau đều là trùng. Hai bên cũng phải tương thích cột và kiểu. Lựa chọn dựa trên ý nghĩa dữ liệu, không chỉ tốc độ.

### 89 How do you design a unique constraint — Thiết kế ràng buộc duy nhất thế nào

**English:** I would first define what makes an event unique in the real system. A possible key is device ID, device user ID, event time, and event type, but it must match the actual device behavior. A database constraint protects this rule even when two jobs insert together. In PostgreSQL, ordinary unique constraints normally allow multiple NULL values, so a nullable key may not prevent the duplicates I expect. I would prefer required key fields when that matches the data. Other options depend on the database version and the exact meaning of NULL, and need explicit tests.

**Tiếng Việt:** Tôi xác định trước yếu tố làm sự kiện duy nhất trong thực tế. Khóa có thể gồm ID thiết bị, mã người dùng, thời gian và loại sự kiện nhưng phải đúng hành vi máy. Ràng buộc database bảo vệ quy tắc khi hai job cùng insert. Trong PostgreSQL, ràng buộc unique thông thường vẫn cho nhiều giá trị NULL, nên khóa có trường NULL có thể không chặn trùng như mong đợi. Tôi ưu tiên trường khóa bắt buộc khi phù hợp dữ liệu. Cách khác tùy phiên bản và ý nghĩa NULL, cần kiểm thử rõ.

### 90 Which data type do you use for money — Dùng kiểu gì cho số tiền

**English:** For a new standalone database design, I would usually consider `NUMERIC` for exact decimal amounts and Python `Decimal` for matching calculations. Binary floating-point cannot represent every decimal value exactly, so careless calculations can create rounding differences. I also need a currency and a clear rounding rule; choosing a type alone does not solve money handling. In an existing business system, I would follow its established money and rounding rules instead of creating conflicting calculations. In the AI project, the model reads and explains business amounts; the business application remains responsible for calculating them.

**Tiếng Việt:** Với database độc lập thiết kế mới, tôi thường cân nhắc `NUMERIC` cho số thập phân chính xác và Python `Decimal` cho phép tính tương ứng. Số thực nhị phân không biểu diễn chính xác mọi số thập phân nên tính thiếu cẩn thận có thể lệch làm tròn. Cần cả tiền tệ và quy tắc làm tròn; chỉ chọn kiểu chưa giải quyết hết. Với hệ thống nghiệp vụ có sẵn, tôi theo quy tắc tiền và làm tròn đã thiết lập thay vì tạo phép tính mâu thuẫn. Trong dự án AI, mô hình đọc và giải thích số tiền; ứng dụng nghiệp vụ vẫn chịu trách nhiệm tính toán.

## 12 PostgreSQL hiệu năng và giao dịch

### 91 How do you investigate a slow report — Điều tra báo cáo SQL chậm thế nào

**English:** I would get the actual query and representative parameters first. With `EXPLAIN ANALYZE`, I compare estimated rows with actual rows and inspect scans, joins, sorts, and repeated loops. Buffer information can help show the amount of data read. A large difference between estimated and actual rows may point to poor statistics or data patterns. I would also check waiting on locks, because a delay is not always a slow query plan. `ANALYZE` executes the statement, so I use care with writes. After a change, I compare both runtime and the correctness of the report.

**Tiếng Việt:** Tôi lấy truy vấn thật và tham số đại diện trước. Với `EXPLAIN ANALYZE`, tôi so số dòng ước lượng với thực tế, xem scan, join, sort và số lượt lặp. Thông tin buffer giúp biết lượng đọc. Chênh lệch lớn giữa dự tính và thực tế có thể liên quan thống kê hoặc đặc điểm dữ liệu. Tôi cũng kiểm tra chờ khóa vì chậm không luôn do kế hoạch truy vấn. `ANALYZE` thực thi câu lệnh nên cần cẩn thận với thao tác ghi. Sau sửa, tôi so cả thời gian và độ đúng báo cáo.

### 92 Why might PostgreSQL ignore an index — Vì sao không dùng index

**English:** An index helps find a useful part of a table, but it costs space and must be maintained when data changes. PostgreSQL may choose a table scan when the table is small or the query needs a large part of its rows. It may also lack good statistics, or the query expression may not match the index. I would inspect the plan before adding more indexes. Too many indexes can make inserts and updates slower. A useful index should support a real filter, join, or ordering pattern and be checked against the application's write load.

**Tiếng Việt:** Index giúp tìm phần dữ liệu cần nhưng tốn dung lượng và cần cập nhật khi dữ liệu đổi. PostgreSQL có thể quét bảng khi bảng nhỏ hoặc truy vấn cần phần lớn dòng. Thống kê chưa tốt hoặc biểu thức không khớp index cũng là nguyên nhân. Tôi xem kế hoạch trước khi thêm index. Quá nhiều index làm insert và update chậm. Index hữu ích cần phục vụ bộ lọc, join hoặc thứ tự thực tế và được đánh giá cùng tải ghi của ứng dụng.

### 93 How do you order columns in a composite index — Sắp cột index ghép thế nào

**English:** For a query that checks one employee and then a time range, a B-tree index on `(employee_id, check_time)` is a useful starting point. The equality condition narrows the employee first, and the range condition then finds that employee's events. However, a report across all employees in one time range has a different access pattern and may need another choice. I would use the real workload and execution plans to decide. I would not add both possible indexes without checking whether their benefit is worth their storage and write cost.

**Tiếng Việt:** Với truy vấn lọc một nhân viên rồi khoảng giờ, B-tree `(employee_id, check_time)` là điểm bắt đầu phù hợp. Điều kiện bằng thu hẹp nhân viên trước, rồi điều kiện khoảng tìm sự kiện của người đó. Tuy nhiên, báo cáo mọi nhân viên trong một khoảng giờ có cách truy cập khác và có thể cần lựa chọn khác. Tôi dựa trên tải thật và kế hoạch chạy. Tôi không thêm cả hai index khi chưa xét lợi ích có đáng dung lượng và chi phí ghi không.

### 94 Why avoid DATE on an indexed timestamp — Vì sao tránh bọc DATE ở cột lọc

**English:** A normal index on a timestamp column stores timestamp values. A filter on `DATE(check_time)` uses a different expression and may not use that index for the intended lookup. I would usually calculate the day's start and next day's start, then compare the original column with those boundaries. I use a half-open range: greater than or equal to the start, and less than the next start. That avoids guessing the last fraction of a second. The boundary calculation must use the report's time zone, not just the database session's default zone.

**Tiếng Việt:** Index thông thường trên timestamp lưu giá trị timestamp. Lọc theo `DATE(check_time)` dùng biểu thức khác nên có thể không dùng index như mong muốn. Tôi thường tính đầu ngày và đầu ngày kế tiếp rồi so trực tiếp cột gốc. Khoảng dùng gồm đầu và không gồm cuối: lớn hơn hoặc bằng đầu, nhỏ hơn đầu ngày sau. Cách này tránh đoán phần giây cuối ngày. Mốc phải tính theo múi giờ báo cáo, không chỉ theo múi giờ mặc định của session database.

### 95 What are transactions and ACID — Giao dịch và ACID là gì

**English:** A transaction groups operations into one unit. Atomicity means the unit succeeds or is rolled back. Consistency means the data follows the rules defined for the database and application. Isolation controls how concurrent transactions affect each other. Durability means a successful commit is kept according to the database's durability settings. For an invoice header and its lines, I would create them in one transaction so a failure does not leave an incomplete invoice. A local database transaction cannot undo a successful HTTP call in another system, so external effects need a separate recovery design.

**Tiếng Việt:** Transaction gom thao tác thành một đơn vị. Atomicity là toàn bộ thành công hoặc hoàn tác. Consistency là dữ liệu tuân thủ quy tắc database và ứng dụng. Isolation kiểm soát ảnh hưởng giữa giao dịch đồng thời. Durability là commit thành công được giữ theo cấu hình lưu bền của database. Tôi tạo đầu hóa đơn và các dòng trong cùng giao dịch để lỗi không để lại hóa đơn thiếu. Giao dịch database cục bộ không thể hoàn tác lời gọi HTTP đã thành công ở hệ thống khác, nên tác động bên ngoài cần thiết kế phục hồi riêng.

### 96 Why is checking before insert not enough — Vì sao kiểm tra rồi insert vẫn trùng

**English:** Two transactions can both check and find that a record does not exist. Each one may then insert it. The check was true when it ran, but it did not reserve the missing value. I would enforce the business key with a unique constraint and handle the conflict. Depending on the operation, I can use `ON CONFLICT` or recover from a unique violation in a savepoint or after rollback. I would not continue using an aborted PostgreSQL transaction without recovery. The application check is useful for a friendly message; the database rule protects concurrent writes.

**Tiếng Việt:** Hai giao dịch có thể cùng kiểm tra và đều thấy bản ghi chưa tồn tại, rồi cùng insert. Kiểm tra đúng lúc chạy nhưng không giữ chỗ cho giá trị chưa có. Tôi bảo vệ khóa nghiệp vụ bằng unique constraint và xử lý xung đột. Tùy thao tác, có thể dùng `ON CONFLICT` hoặc phục hồi lỗi unique bằng savepoint hay sau rollback. Tôi không tiếp tục dùng transaction PostgreSQL đã lỗi mà chưa phục hồi. Kiểm tra ứng dụng giúp báo thân thiện; quy tắc database bảo vệ khi ghi đồng thời.

### 97 When do you use row locks — Khi nào dùng khóa dòng

**English:** `SELECT ... FOR UPDATE` locks selected existing rows until the transaction ends. It is useful when I must read a state and then update it without another transaction changing it in between. For a job queue, workers can select pending rows with `FOR UPDATE SKIP LOCKED`, mark them as processing, and commit quickly. The slow work happens after claiming the job. I would also design recovery for a worker that crashes after the claim. A row lock does not automatically protect a business key that has no row yet; unique constraints may still be needed.

**Tiếng Việt:** `SELECT ... FOR UPDATE` khóa các dòng hiện có được chọn đến hết giao dịch. Nó hữu ích khi cần đọc trạng thái rồi cập nhật mà không cho giao dịch khác chen vào sửa. Với hàng đợi, worker có thể chọn việc chờ bằng `FOR UPDATE SKIP LOCKED`, đổi sang đang xử lý rồi commit nhanh. Việc dài chạy sau khi nhận việc. Tôi cũng thiết kế phục hồi nếu worker chết sau khi nhận. Khóa dòng không tự bảo vệ khóa nghiệp vụ chưa có dòng nào; vẫn có thể cần unique constraint.

### 98 What is a deadlock — Deadlock là gì

**English:** A deadlock happens when transactions wait for each other's locks in a cycle. For example, one transaction locks row A and waits for B, while another locks B and waits for A. PostgreSQL detects the deadlock and aborts one transaction. I would reduce the risk by locking shared resources in a consistent order and keeping transactions short. I would avoid waiting for a slow external service while holding locks where possible. If a deadlock still occurs, the application may retry the whole transaction with a limit, as long as external effects and repeated work are handled safely.

**Tiếng Việt:** Deadlock xảy ra khi giao dịch chờ khóa nhau thành vòng. Ví dụ một bên khóa A chờ B, bên kia khóa B chờ A. PostgreSQL phát hiện và hủy một giao dịch. Tôi giảm nguy cơ bằng cách khóa tài nguyên theo thứ tự nhất quán và giữ giao dịch ngắn. Khi có thể, tôi tránh chờ dịch vụ ngoài chậm trong lúc giữ khóa. Nếu vẫn deadlock, ứng dụng có thể thử lại toàn giao dịch có giới hạn, miễn là xử lý an toàn tác động bên ngoài và công việc lặp.

### 99 How do you use ON CONFLICT — Dùng ON CONFLICT thế nào

**English:** `INSERT ... ON CONFLICT` uses a database uniqueness rule to handle a competing or repeated insert. `DO NOTHING` is useful when an existing event should remain unchanged. `DO UPDATE` can be useful when a source record is allowed to refresh selected fields. I would choose the update fields carefully so an older retry does not overwrite newer data or erase a manual correction. An external ID, source version, or update condition can help. This is an atomic database operation, but it does not make a whole multi-system workflow automatically safe to repeat.

**Tiếng Việt:** `INSERT ... ON CONFLICT` dùng quy tắc duy nhất của database để xử lý insert cạnh tranh hoặc lặp. `DO NOTHING` phù hợp khi sự kiện đã có cần giữ nguyên. `DO UPDATE` hữu ích khi bản ghi nguồn được phép cập nhật một số trường. Tôi chọn trường cẩn thận để lần thử lại cũ không ghi đè dữ liệu mới hoặc xóa sửa tay. ID ngoài, phiên bản nguồn hoặc điều kiện cập nhật có thể hỗ trợ. Đây là thao tác nguyên tử trong database nhưng không tự làm cả luồng nhiều hệ thống an toàn khi lặp.

### 100 How do you report a Vietnamese day from UTC — Báo cáo ngày Việt Nam từ UTC

**English:** I would first check the column type. With `timestamptz`, I can turn local midnight and the next local midnight in `Asia/Ho_Chi_Minh` into exact time boundaries. Then I filter the original column using a half-open range. With a plain timestamp that stores UTC by convention, I need UTC boundaries without a time-zone label for a matching comparison. I would test events just before and after midnight. For attendance, grouping by calendar day is only a raw-event summary; a night shift may need a separate work-date rule to calculate paid time correctly.

**Tiếng Việt:** Tôi kiểm tra kiểu cột trước. Với `timestamptz`, tôi chuyển đầu ngày địa phương và đầu ngày sau ở `Asia/Ho_Chi_Minh` thành mốc thời gian chính xác rồi lọc trực tiếp cột gốc theo khoảng gồm đầu, không gồm cuối. Với timestamp thường được quy ước lưu UTC, cần mốc UTC không kèm nhãn múi giờ để so tương ứng. Tôi kiểm thử sát hai phía nửa đêm. Với chấm công, nhóm theo ngày lịch chỉ là tóm tắt sự kiện gốc; ca đêm có thể cần quy tắc ngày công riêng để tính thời gian trả lương đúng.

Ví dụ PostgreSQL bên dưới giả định `check_time` là `timestamptz`. Chuỗi ngày chỉ là ngày báo cáo minh họa.

```sql
SELECT employee_id, MIN(check_time) AS first_punch,
       MAX(check_time) AS last_punch, COUNT(*) AS punch_count
FROM attendance_logs
WHERE check_time >= (
    TIMESTAMP '2026-12-01 00:00:00' AT TIME ZONE 'Asia/Ho_Chi_Minh'
)
  AND check_time < (
    TIMESTAMP '2026-12-02 00:00:00' AT TIME ZONE 'Asia/Ho_Chi_Minh'
)
GROUP BY employee_id;
```

## 13 Tìm hiểu và ứng tuyển LITE-ON Việt Nam

Phần này hướng đến công việc phần mềm và dữ liệu trong môi trường sản xuất. Chức danh và JD cụ thể cần được đối chiếu khi có. Các câu nói về mong muốn, cam kết và cách làm là mẫu để điều chỉnh theo hoàn cảnh thật. Chưa xác nhận bộ phận đang dùng SAP, MES, ngôn ngữ lập trình nào hoặc có lịch trực; hỏi nhà tuyển dụng thay vì khẳng định.

Thông tin nền được đối chiếu với [trang tuyển dụng quốc tế của LITE-ON](https://www.liteon.com/en/project/project-7), mô tả hoạt động sản xuất điện tử tại Việt Nam, và [thông cáo chính thức về cơ sở Hải Phòng](https://www.liteon.com/en/news/press-center/content/680), đề cập chuyển đổi nhà máy thông minh. Không cần học thuộc số nhân viên, vốn đầu tư hoặc phúc lợi để trả lời những câu dưới đây.

### 101 What do you know about our company — Bạn biết gì về công ty chúng tôi

**English:** From what I have read, LITE-ON is an electronics technology group with manufacturing operations in Vietnam, including Hai Phong. The company works with electronic products and components and has been developing smart manufacturing. What interests me is the link between software, data, and factory operations. I would like to understand how this team uses software to support users, connect systems, and improve daily work. I have looked into the company background, but I would like to learn more about the specific responsibilities of this position and the systems I would work with.

**Tiếng Việt:** Theo thông tin tôi đã đọc, LITE-ON là tập đoàn công nghệ điện tử có hoạt động sản xuất tại Việt Nam, trong đó có Hải Phòng. Công ty làm sản phẩm, linh kiện điện tử và phát triển sản xuất thông minh. Tôi quan tâm mối liên hệ giữa phần mềm, dữ liệu và vận hành nhà máy. Tôi muốn hiểu nhóm sử dụng phần mềm hỗ trợ người dùng, kết nối hệ thống và cải thiện công việc hằng ngày như thế nào. Tôi đã tìm hiểu tổng quan, nhưng muốn biết thêm trách nhiệm cụ thể của vị trí và những hệ thống sẽ làm việc.

### 102 Why do you want to join LITE-ON — Vì sao muốn gia nhập LITE-ON

**English:** I am interested in this opportunity because I want to work closer to the people who use the software every day. My previous projects helped me understand business processes, data flow, and system integration. I would like to apply that experience to manufacturing, where software can help reduce repeated work and make information easier to check. I also want to learn how the team builds, tests, and supports its systems. For me, a good next step is a role where I can contribute through coding and problem solving while building deeper knowledge of the business. I would like to understand how those goals match your expectations for this position.

**Tiếng Việt:** Tôi quan tâm cơ hội này vì muốn làm gần hơn với những người dùng phần mềm hằng ngày. Dự án trước giúp tôi hiểu quy trình nghiệp vụ, luồng dữ liệu và tích hợp hệ thống. Tôi muốn áp dụng kinh nghiệm vào sản xuất, nơi phần mềm giúp giảm thao tác lặp và làm thông tin dễ kiểm tra hơn. Tôi cũng muốn học cách nhóm xây dựng, kiểm thử và hỗ trợ hệ thống. Bước tiếp theo phù hợp với tôi là vị trí có thể đóng góp bằng lập trình, giải quyết vấn đề và hiểu sâu nghiệp vụ. Tôi muốn biết mục tiêu đó phù hợp kỳ vọng của công ty thế nào.

### 103 What can you contribute — Bạn có thể đóng góp gì

**English:** I can bring experience in Python, SQL, APIs, and connected business processes. For example, I can help build data checks, automate repeated reports, or investigate a failed integration, depending on the team's needs. My attendance device project taught me to think about timestamps, duplicate events, and recovery after a connection failure. My AI project gives me experience discussing document processing, tool calling, and permission checks. I can also support task planning and code review. I would first understand the current systems and priorities, then agree on a useful problem I can take responsibility for and deliver with the team.

**Tiếng Việt:** Tôi mang đến kinh nghiệm Python, SQL, API và quy trình nghiệp vụ liên kết. Tùy nhu cầu nhóm, tôi có thể hỗ trợ kiểm tra dữ liệu, tự động hóa báo cáo lặp hoặc điều tra tích hợp lỗi. Dự án máy chấm công giúp tôi chú ý thời gian, sự kiện trùng và phục hồi sau mất kết nối. Dự án AI cho tôi kinh nghiệm trao đổi về xử lý tài liệu, gọi tool và kiểm tra quyền. Tôi cũng hỗ trợ lập kế hoạch và review code. Trước hết, tôi sẽ hiểu hệ thống cùng ưu tiên hiện tại rồi thống nhất vấn đề hữu ích để nhận trách nhiệm và bàn giao cùng nhóm.

### 104 Why move after a relatively short time — Vì sao chuyển việc sau thời gian chưa dài

Liên hệ câu trả lời với kế hoạch Hải Phòng thực tế. Nếu được hỏi vì sao trước đây chưa chuyển, cần nêu đúng diễn biến và thời điểm cá nhân đã quyết định; không tự thêm hoàn cảnh gia đình hoặc cam kết chưa có.

**English:** I understand the concern about the length of my current role. My reason for considering a move is a long-term plan to live and work in Hai Phong, where I have worked before. I also want to build my career in software that supports manufacturing. I am checking both the responsibilities and the location carefully, because I want my next role to fit those plans over time. I would like to understand the team's expectations before making a decision. If we agree to move forward, I would arrange a clear handover with my current company rather than leave ongoing work without an owner.

**Tiếng Việt:** Tôi hiểu băn khoăn về thời gian tại vị trí hiện tại. Lý do cân nhắc chuyển là kế hoạch sống và làm việc lâu dài ở Hải Phòng, nơi tôi từng làm việc. Tôi cũng muốn phát triển nghề nghiệp trong phần mềm phục vụ sản xuất. Tôi đang xem kỹ cả trách nhiệm và địa điểm vì muốn vị trí tiếp theo phù hợp các kế hoạch đó lâu dài. Tôi muốn hiểu kỳ vọng của nhóm trước khi quyết định. Nếu hai bên thống nhất, tôi sẽ sắp xếp bàn giao rõ với công ty hiện tại, bảo đảm công việc đang tiếp tục có người phụ trách.

### 105 Have you left your current job and when can you start — Đã nghỉ chưa và khi nào đi làm được

Điền tình trạng và thời gian thật. Không dùng một lịch bắt đầu chưa đối chiếu với trách nhiệm hiện tại.

**English:** I am currently [still working at Bac Ha / no longer working at Bac Ha]. My notice period or remaining handover time is [the actual period]. If we decide to move forward, my earliest realistic start date would be [date]. Before starting, I need to complete [the actual remaining responsibilities]. I want to be clear about the timing so both teams can plan properly. If you need an earlier start, I can discuss what is possible, but I would confirm the date only after checking my current responsibilities.

**Tiếng Việt:** Hiện tôi [vẫn làm tại Bắc Hà / đã nghỉ ở Bắc Hà]. Thời gian báo trước hoặc bàn giao còn lại là [thời gian thật]. Nếu hai bên thống nhất, ngày sớm nhất thực tế tôi có thể bắt đầu là [ngày]. Trước đó, tôi cần hoàn thành [trách nhiệm còn lại]. Tôi muốn nói rõ lịch để hai bên lập kế hoạch. Nếu công ty cần sớm hơn, tôi có thể trao đổi khả năng nhưng chỉ xác nhận sau khi kiểm tra trách nhiệm hiện tại.

### 106 What if our team uses a different stack — Nếu nhóm dùng công nghệ khác

**English:** I would first clarify which technologies are required for the main work and which ones I can learn after joining. My strongest practical experience is Python and PostgreSQL, together with APIs and business software. I would not claim that I already have the same depth in SAP, MES development, or another programming language. However, I can bring experience in data validation, integration, debugging, and testing. To learn the new stack, I would set up the project, follow an existing feature through the system, and complete a small task with review. I would also agree with the team on the expected learning progress.

**Tiếng Việt:** Tôi làm rõ công nghệ nào bắt buộc cho việc chính và công nghệ nào có thể học sau khi vào. Kinh nghiệm thực tế mạnh nhất là Python, PostgreSQL, API và phần mềm nghiệp vụ. Tôi không khẳng định đã có cùng độ sâu về SAP, phát triển MES hoặc ngôn ngữ khác. Tuy nhiên, tôi mang đến kinh nghiệm validation, tích hợp, gỡ lỗi và kiểm thử. Để học hệ công nghệ mới, tôi cài dự án, theo luồng một chức năng có sẵn và hoàn thành việc nhỏ có review. Tôi cũng thống nhất tiến độ học mong đợi với nhóm.

### 107 How does your experience relate to a factory — Kinh nghiệm liên quan nhà máy thế nào

**English:** I have worked on manufacturing and inventory software, including costing, production orders, material movements, and lot information. This gives me a starting point for understanding factory data and the links between departments. I have also worked on attendance device integration and automated reporting. However, electronics production has processes and equipment that I still need to learn. My production test practice project uses simulated measurements, so I would not present it as experience running a real test station. I would learn the actual process from production users and engineers, then check how the software supports each step.

**Tiếng Việt:** Tôi đã làm phần mềm sản xuất và kho, gồm tính giá, lệnh sản xuất, dịch chuyển nguyên liệu và thông tin lô. Đây là nền tảng để hiểu dữ liệu nhà máy và liên kết giữa bộ phận. Tôi cũng làm tích hợp máy chấm công và báo cáo tự động. Tuy nhiên, sản xuất điện tử có quy trình, thiết bị tôi cần học thêm. Dự án thực hành kiểm thử sản xuất dùng số đo mô phỏng nên tôi không trình bày như kinh nghiệm vận hành trạm kiểm thử thật. Tôi sẽ học quy trình từ người dùng và kỹ sư sản xuất rồi kiểm tra phần mềm hỗ trợ từng bước thế nào.

### 108 What if a software issue affects production — Nếu lỗi phần mềm ảnh hưởng sản xuất

**English:** I would first confirm the impact with the responsible production or support team. We need to know which process is affected, when it started, and whether there is an approved workaround. I would follow the incident process and coordinate changes with the responsible people. I would check recent changes, logs, and the affected data, while keeping the team informed. A temporary fix must not hide missing records or create duplicate operations. After service is restored, I would help reconcile the data and investigate the cause. Then we can add a useful check or test to reduce the chance of the same failure.

**Tiếng Việt:** Tôi xác nhận ảnh hưởng với bộ phận sản xuất hoặc hỗ trợ chịu trách nhiệm: quy trình nào bị ảnh hưởng, bắt đầu lúc nào và có cách làm tạm đã được duyệt không. Tôi theo quy trình sự cố và phối hợp thay đổi với đúng người. Tôi kiểm tra thay đổi gần nhất, log và dữ liệu, đồng thời cập nhật nhóm. Cách sửa tạm không được che bản ghi thiếu hoặc tạo thao tác trùng. Sau khôi phục, tôi hỗ trợ đối soát dữ liệu và điều tra nguyên nhân, rồi bổ sung kiểm tra hoặc test để giảm tái diễn.

### 109 What would you do in your first three months — Bạn sẽ làm gì trong ba tháng đầu

**English:** In the first month, I would focus on learning the business process, the system structure, and the team's working rules. I would set up the development environment and complete a small task to learn the full delivery process. In the second month, I would aim to handle a useful feature or issue with review, including tests and documentation. By the third month, I would like to take responsibility for a clearly defined area and suggest an improvement based on real observations. This is an initial plan. I would adjust it with my manager based on the role, current priorities, and access to the required systems.

**Tiếng Việt:** Tháng đầu, tôi học nghiệp vụ, cấu trúc hệ thống và quy tắc làm việc của nhóm, thiết lập môi trường và hoàn thành việc nhỏ để hiểu toàn bộ quy trình bàn giao. Tháng hai, tôi hướng đến xử lý chức năng hoặc vấn đề hữu ích có review, gồm test và tài liệu. Đến tháng ba, tôi muốn nhận trách nhiệm phạm vi rõ và đề xuất cải tiến dựa trên quan sát thực tế. Đây là kế hoạch ban đầu, cần điều chỉnh cùng quản lý theo vai trò, ưu tiên và quyền truy cập hệ thống.

### 110 How comfortable are you working in English — Bạn làm việc bằng tiếng Anh thế nào

**English:** My spoken English is still at a basic level, and I am working to improve it. I am preparing to explain my projects and technical decisions in simple, clear sentences. If I do not understand a question or an instruction, I will ask for clarification instead of guessing. For important requirements, I can write down my understanding and confirm it with the other person. I would like to understand how much English is used in this team, especially in meetings, technical documents, and daily support. That will also help me focus my learning on the communication the job needs.

**Tiếng Việt:** Tiếng Anh giao tiếp của tôi vẫn ở mức cơ bản và tôi đang cải thiện. Tôi luyện giải thích dự án, quyết định kỹ thuật bằng câu đơn giản, rõ ràng. Nếu chưa hiểu câu hỏi hoặc hướng dẫn, tôi sẽ hỏi lại thay vì đoán. Với yêu cầu quan trọng, tôi có thể viết lại cách hiểu và xác nhận với người trao đổi. Tôi muốn biết nhóm sử dụng tiếng Anh đến mức nào trong cuộc họp, tài liệu và hỗ trợ hằng ngày để tập trung học đúng nhu cầu công việc.

### 111 Are you willing to work as a developer after being a lead — Đã làm lead có sẵn sàng làm developer không

**English:** Yes, I am open to a hands-on developer role if the work and expectations are a good fit. I still enjoy writing code, investigating problems, and building useful features. My lead experience can also help me communicate with other roles, estimate work, and support teammates. I do not need a lead title to contribute those skills. I would like to understand the technical responsibilities, the level of ownership, and how the team works together. My main goal is to contribute well in a role where I can continue to grow, rather than choose a position based only on its title.

**Tiếng Việt:** Có, tôi sẵn sàng với vị trí trực tiếp phát triển nếu công việc và kỳ vọng phù hợp. Tôi vẫn thích viết code, điều tra vấn đề và xây chức năng hữu ích. Kinh nghiệm lead giúp trao đổi với vai trò khác, ước lượng và hỗ trợ đồng đội; không cần chức danh lead mới đóng góp được. Tôi muốn hiểu trách nhiệm kỹ thuật, phạm vi chủ động và cách nhóm phối hợp. Mục tiêu chính là đóng góp tốt trong vai trò tiếp tục phát triển, thay vì chỉ chọn theo chức danh.

### 112 Do you have any questions for us — Bạn có câu hỏi gì cho công ty

**English:** Yes, thank you. I would like to understand the role more clearly. What are the main problems you would like the new engineer to help solve? Which systems, programming languages, and databases would I work with? I would also like to know what you expect from this person in the first three months. These details would help me understand where I can contribute early and what I should prepare to learn.

**Tiếng Việt:** Có, cảm ơn anh/chị. Tôi muốn hiểu rõ hơn vị trí. Những vấn đề chính công ty muốn kỹ sư mới hỗ trợ giải quyết là gì? Tôi sẽ làm với hệ thống, ngôn ngữ lập trình và database nào? Tôi cũng muốn biết kỳ vọng trong ba tháng đầu. Những thông tin đó giúp tôi hiểu phần có thể đóng góp sớm và phần cần chuẩn bị học.

Chọn ba đến năm câu phù hợp thời gian, không cần hỏi hết trong cùng buổi:

| English question | Bản dịch tiếng Việt |
|---|---|
| What would be my main responsibility: development, integration, or system support? | Trách nhiệm chính là phát triển, tích hợp hay hỗ trợ hệ thống? |
| Which systems would I work with, and how do they exchange data? | Tôi sẽ làm với hệ thống nào và chúng trao đổi dữ liệu thế nào? |
| How much of the work uses Python and SQL? | Python và SQL chiếm phần nào trong công việc? |
| Does this position work with ERP, MES, or production testing systems? | Vị trí có làm với ERP, MES hoặc hệ thống kiểm thử sản xuất không? |
| What are the main problems the team wants to improve now? | Nhóm đang muốn cải thiện vấn đề chính nào? |
| How do developers work with production, quality, and equipment teams? | Lập trình viên phối hợp với sản xuất, chất lượng và thiết bị ra sao? |
| How are software changes tested and released without disrupting production? | Thay đổi phần mềm được kiểm thử và phát hành thế nào để tránh gián đoạn sản xuất? |
| Is there support work outside normal hours, and how is it arranged? | Có hỗ trợ ngoài giờ không và được sắp xếp thế nào? |
| What would good performance look like in the first three months? | Kết quả tốt trong ba tháng đầu được đánh giá thế nào? |
| What language is used in daily meetings and technical discussions? | Cuộc họp hằng ngày và thảo luận kỹ thuật dùng ngôn ngữ nào? |
| How will a new engineer learn the factory process and existing systems? | Kỹ sư mới được học quy trình nhà máy và hệ thống hiện có thế nào? |
| Is AI part of this position's current work, or a possible future direction? | AI là công việc hiện tại của vị trí hay hướng có thể phát triển sau? |

### Nếu bị hỏi thêm về lý do chuyển việc

Đây là câu bổ sung theo hoàn cảnh, không dùng nếu không đúng. Nếu nguyên nhân thực tế là lương, nơi ở hoặc thay đổi dự án, nói rõ phần đó thay vì thay hoàn toàn bằng “muốn học hỏi”.

**Nếu thu nhập là một yếu tố:** “Compensation is one factor in my decision, but I am also looking closely at the actual work, responsibilities, and long-term fit.” — Thu nhập là một yếu tố nhưng tôi cũng xem kỹ công việc, trách nhiệm và mức độ phù hợp lâu dài.

**Nếu vị trí địa lý là một yếu tố:** “Location is also part of my decision because [your actual reason]. I want to find a role that fits both my career direction and my long-term living plans.” — Vị trí địa lý cũng là một yếu tố vì [lý do thật]. Tôi muốn công việc phù hợp cả định hướng nghề nghiệp và kế hoạch sinh sống lâu dài.

**Nếu được hỏi có vấn đề gì với công ty cũ:** “The specific reason is [state the real issue briefly]. That experience helped me understand what I need in my next role. I would like to discuss how this position matches that direction.” — Lý do cụ thể là [nêu ngắn gọn vấn đề thật]. Kinh nghiệm đó giúp tôi hiểu điều cần ở vị trí tiếp theo và muốn trao đổi công việc này phù hợp ra sao.

## 14 Scrum Waterfall và lựa chọn cách quản lý dự án

Các câu về lựa chọn và chuyển đổi là cách tiếp cận đề xuất, không xác nhận bạn từng dẫn dắt chuyển đổi. Chỉ đổi sang quá khứ “we changed” khi có trải nghiệm thực tế. Dùng tên chuẩn “Waterfall”, không dùng “Water”. Các ví dụ nhà máy và dự án AI dưới đây là tình huống minh họa.

### 113 What is Waterfall — Waterfall là gì

**English:** Waterfall organizes work into planned stages, such as requirements, design, development, testing, and delivery. The team agrees on much of the scope early and follows the stages in sequence. This can suit work that is well understood and unlikely to change much. Changes are still possible, but they need review because they may affect the agreed plan. I would consider it when clear milestones and dependencies matter, rather than choose it only because the team has always worked that way.

**Tiếng Việt:** Waterfall tổ chức công việc thành các giai đoạn có kế hoạch như yêu cầu, thiết kế, phát triển, kiểm thử và bàn giao. Nhóm thống nhất phần lớn phạm vi từ đầu rồi thực hiện theo trình tự. Cách này có thể phù hợp khi công việc đã rõ và ít thay đổi. Vẫn có thể đổi yêu cầu nhưng cần xem xét ảnh hưởng kế hoạch. Tôi cân nhắc khi mốc và phụ thuộc rõ ràng có vai trò quan trọng, thay vì chỉ vì nhóm quen làm vậy.

Tham khảo định nghĩa và phạm vi phù hợp: [PMI về các vòng đời phát triển](https://www.pmi.org/learning/library/matching-software-development-life-cycles-environment-7961).

### 114 What is Scrum — Scrum là gì

**English:** Scrum is a framework for working on complex problems and learning from results. Work happens in fixed-length Sprints of one month or less. Each Sprint has a goal and should produce a usable result that meets the team's Definition of Done. That means the agreed quality conditions for completed work. The team inspects the result and adjusts what to do next. A Sprint can be two weeks, but two weeks is not a required length for every team. The important point is delivering useful work and learning regularly, rather than only dividing a long plan into smaller dates.

**Tiếng Việt:** Scrum là khung làm việc để giải quyết vấn đề phức tạp và học từ kết quả. Công việc diễn ra trong Sprint có độ dài cố định, tối đa một tháng. Mỗi Sprint có mục tiêu và cần tạo kết quả dùng được, đáp ứng Definition of Done — các điều kiện chất lượng đã thống nhất cho việc hoàn thành. Nhóm xem kết quả rồi điều chỉnh bước tiếp. Sprint có thể dài hai tuần nhưng không bắt buộc mọi nhóm đều vậy. Điều quan trọng là thường xuyên tạo kết quả hữu ích và học hỏi, không chỉ chia kế hoạch dài thành các ngày nhỏ.

Tham khảo: [Scrum Guide chính thức](https://scrumguides.org/scrum-guide.html).

### 115 Are Agile and Scrum the same — Agile và Scrum có giống nhau không

**English:** Agile and Scrum are related, but they are not the same thing. Agile describes values that emphasize people working together, working software, customer collaboration, and responding to change. Scrum gives a specific framework that can support that way of working. Agile does not mean we stop planning or writing documents. It means we keep those activities useful and adjust based on what we learn. I would also not call a team a Scrum team just because it uses a task board and has a daily meeting. We need to understand how it actually works.

**Tiếng Việt:** Agile và Scrum có liên quan nhưng không giống nhau. Agile nêu các giá trị chú trọng con người phối hợp, phần mềm hoạt động được, hợp tác khách hàng và phản ứng với thay đổi. Scrum cung cấp khung cụ thể có thể hỗ trợ cách làm đó. Agile không có nghĩa bỏ kế hoạch hoặc tài liệu mà là làm chúng hữu ích, điều chỉnh theo điều học được. Tôi cũng không gọi nhóm là Scrum chỉ vì có bảng việc và họp hằng ngày; cần hiểu cách làm thực tế.

Tham khảo: [Agile Manifesto](https://agilemanifesto.org/).

### 116 How do you compare Waterfall and Scrum — So sánh Waterfall và Scrum thế nào

**English:** I would compare them using the actual project. How stable are the requirements? Can we deliver useful parts separately? How often can users give feedback? Which approvals and outside dependencies do we have? For a report with fixed rules and a clear delivery date, I might use a simple staged plan. For an AI assistant where we need to test answer quality with users, I would consider short learning cycles. I would explain the choice using these needs rather than say that one approach is always better.

**Tiếng Việt:** Tôi so sánh dựa trên dự án thực tế: yêu cầu ổn định đến đâu, có giao từng phần hữu ích được không, người dùng phản hồi thường xuyên không, có phê duyệt và phụ thuộc ngoài nào. Với báo cáo có quy tắc cố định và ngày giao rõ, tôi có thể dùng kế hoạch theo giai đoạn đơn giản. Với trợ lý AI cần thử chất lượng cùng người dùng, tôi cân nhắc chu kỳ học ngắn. Tôi giải thích lựa chọn theo nhu cầu thay vì nói cách nào luôn tốt hơn.

Bảng dưới tóm tắt khác biệt để ôn tập; các rủi ro là điều cần cân nhắc, không phải kết quả chắc chắn của mọi dự án.

| Tiêu chí | Waterfall | Scrum |
|---|---|---|
| Tổ chức công việc | Các giai đoạn theo kế hoạch từ sớm. | Các Sprint hướng đến mục tiêu và kết quả dùng được. |
| Mức độ yêu cầu | Thường phù hợp khi yêu cầu rõ, tương đối ổn định. | Phù hợp khi cần khám phá và điều chỉnh qua phản hồi. |
| Phản hồi | Nếu chỉ nghiệm thu cuối, có nguy cơ phát hiện hiểu sai muộn. | Có nhịp kiểm tra kết quả và điều chỉnh thường xuyên. |
| Thay đổi | Xem tác động tới phạm vi, lịch và chi phí đã thống nhất. | Điều chỉnh ưu tiên; trong Sprint vẫn phải bảo vệ Sprint Goal. |
| Điểm mạnh | Mốc, đầu ra và phụ thuộc dễ trình bày khi công việc đã rõ. | Tạo cơ hội phát hiện lệch nhu cầu sớm và xem lại ưu tiên. |
| Điểm yếu hoặc rủi ro | Đổi muộn có thể phải làm lại nhiều phần. | Cần hợp tác thực chất, mục tiêu rõ và khả năng hoàn thành từng phần. |
| Kiểm thử và tài liệu | Cần kế hoạch và đầu ra phù hợp từng giai đoạn. | Vẫn cần kiểm thử, tài liệu và điều kiện hoàn thành rõ. |
| Phát hành | Theo kế hoạch dự án. | Không bắt buộc đưa production ở cuối mỗi Sprint; có thể phát hành trước Review hoặc theo kiểm soát vận hành. |

Nền tảng so sánh: [PMI về predictive, adaptive và hybrid](https://www.pmi.org/about/what-is-project-management). Quy tắc Sprint và phát hành: [Scrum Guide](https://scrumguides.org/scrum-guide.html).

### 117 What are the strengths and weaknesses of Waterfall — Điểm mạnh và yếu của Waterfall

**English:** Its strength is a clear plan when the work is well understood. We can discuss stage outputs, dependencies, and approval points early. The risk I would watch is late feedback. If users only see the full result near the end, we may discover that we understood a requirement incorrectly after much work is done. I would reduce that risk with early examples, design reviews, and agreed checks. I would also make changes visible instead of pretending that the original plan still holds. A detailed plan is useful only when we keep checking its assumptions.

**Tiếng Việt:** Điểm mạnh là kế hoạch rõ khi công việc đã được hiểu. Có thể trao đổi sớm đầu ra, phụ thuộc và điểm duyệt. Rủi ro tôi chú ý là phản hồi muộn: nếu người dùng chỉ xem kết quả gần cuối, có thể phát hiện hiểu sai sau khi làm nhiều. Tôi giảm rủi ro bằng ví dụ sớm, review thiết kế và kiểm tra đã thống nhất. Tôi cũng làm rõ thay đổi thay vì coi kế hoạch ban đầu vẫn đúng. Kế hoạch chi tiết chỉ hữu ích khi tiếp tục kiểm tra các giả định của nó.

Phần đánh giá dựa trên đặc điểm mô hình, có tham khảo [PMI về Waterfall](https://www.pmi.org/learning/library/matching-software-development-life-cycles-environment-7961).

### 118 What are the strengths and challenges of Scrum — Điểm mạnh và khó khăn của Scrum

**English:** I see the main benefit as a regular chance to check whether we are solving the right problem. A usable result makes feedback more concrete. The challenge is that meetings alone do not create this benefit. I would watch for unclear priorities, unavailable users, tasks that are too large, and testing left until later. These problems can make a team look busy without finishing useful work. I would keep the Sprint Goal clear, split work into small useful results, and agree on quality conditions. I would not promise that adopting Scrum will automatically make the team faster.

**Tiếng Việt:** Tôi thấy lợi ích chính là có cơ hội thường xuyên kiểm tra nhóm đang giải đúng vấn đề chưa. Kết quả dùng được làm phản hồi cụ thể hơn. Khó khăn là chỉ họp không tạo ra lợi ích này. Tôi chú ý ưu tiên mơ hồ, người dùng không tham gia, việc quá lớn và kiểm thử bị đẩy lại sau. Các vấn đề khiến nhóm có vẻ bận nhưng chưa hoàn thành kết quả hữu ích. Tôi giữ mục tiêu Sprint rõ, chia việc thành kết quả nhỏ và thống nhất chất lượng. Tôi không hứa áp dụng Scrum sẽ tự làm nhóm nhanh hơn.

### 119 Why would you move from Waterfall to Scrum — Vì sao chuyển từ Waterfall sang Scrum

**English:** I would consider the change if requirements were changing often and we were getting useful feedback too late. For example, users might only understand what they need after trying a working feature. In that situation, following one detailed plan for a long time can lead to repeated rework. I would propose shorter cycles so we can deliver a useful part, review it with users, and adjust priorities earlier. The reason is to reduce the risk of building the wrong thing. I would still keep documentation, testing, and release controls. I would first check whether the team and users can support this way of working.

**Tiếng Việt:** Tôi cân nhắc chuyển nếu yêu cầu thay đổi thường xuyên và phản hồi hữu ích đến quá muộn. Ví dụ, người dùng chỉ hiểu rõ nhu cầu sau khi thử chức năng chạy được. Khi đó, theo một kế hoạch chi tiết suốt thời gian dài có thể gây làm lại nhiều lần. Tôi đề xuất chu kỳ ngắn hơn để giao phần hữu ích, xem cùng người dùng và đổi ưu tiên sớm. Lý do là giảm nguy cơ xây sai nhu cầu. Tôi vẫn giữ tài liệu, kiểm thử và kiểm soát phát hành, đồng thời kiểm tra nhóm và người dùng có hỗ trợ cách làm này được không.

Đây là câu trả lời giả định. Nếu đã thực hiện chuyển đổi, thay ví dụ bằng vấn đề thật, vai trò của bạn, thay đổi đã làm và kết quả có căn cứ. Không tự thêm tỷ lệ tăng năng suất.

### 120 How would you manage the transition — Bạn tổ chức chuyển đổi thế nào

**English:** I would start with the problem we want to improve, such as late feedback or repeated changes after delivery. Then I would choose a suitable pilot team or project. We would agree on responsibilities, priorities, a clear Sprint Goal, and what completed work means. I would involve the people who can give business feedback and help the team split large work into useful parts. After several cycles, I would check rework, quality issues, time to get feedback, and delivery reliability. I would use those results to adjust the process. More meetings or more story points would not prove that the change worked.

**Tiếng Việt:** Tôi bắt đầu từ vấn đề muốn cải thiện như phản hồi muộn hoặc sửa nhiều sau giao, rồi chọn nhóm hoặc dự án phù hợp để thử. Chúng tôi thống nhất trách nhiệm, ưu tiên, mục tiêu Sprint rõ và tiêu chí hoàn thành, mời người có thể phản hồi nghiệp vụ và hỗ trợ chia việc lớn thành phần hữu ích. Sau vài chu kỳ, tôi xem việc phải làm lại, lỗi chất lượng, thời gian nhận phản hồi và độ tin cậy bàn giao, rồi điều chỉnh. Nhiều cuộc họp hoặc nhiều story point không chứng minh chuyển đổi thành công.

### 121 What are the Scrum responsibilities and events — Scrum có trách nhiệm và hoạt động gì

**English:** The Product Owner is accountable for product value and effective Product Backlog management. Developers create the usable result and manage their work. The Scrum Master helps establish Scrum and improve team effectiveness. A Team Lead is not a separate Scrum accountability. In Sprint Planning, the team sets direction and plans the work. The Daily Scrum helps Developers inspect progress toward the Sprint Goal and adapt the plan. The Sprint Review looks at the result with stakeholders. The Retrospective focuses on improving how the team works. I would describe the purpose of each event rather than treat every meeting as a report to a manager.

**Tiếng Việt:** Product Owner chịu trách nhiệm giá trị sản phẩm và quản lý Product Backlog hiệu quả. Developers tạo kết quả dùng được và tự quản lý công việc. Scrum Master hỗ trợ thiết lập Scrum và nâng hiệu quả nhóm. Team Lead không phải trách nhiệm riêng trong Scrum. Sprint Planning xác định hướng và kế hoạch; Daily Scrum giúp Developers xem tiến độ tới mục tiêu Sprint và điều chỉnh. Sprint Review xem kết quả cùng bên liên quan; Retrospective tập trung cải thiện cách làm. Tôi giải thích mục đích thay vì coi mọi cuộc họp là báo cáo quản lý.

Tham khảo: [Scrum Team](https://www.scrum.org/resources/scrum-team), [các sự kiện Scrum](https://www.scrum.org/resources/introduction-scrum-events), [Sprint Review](https://www.scrum.org/resources/introduction-sprint-review) và [Retrospective](https://www.scrum.org/resources/what-is-a-sprint-retrospective).

### 122 What if an urgent change arrives during a Sprint — Nếu có yêu cầu gấp giữa Sprint

**English:** I would first check the impact and urgency instead of immediately adding it to everyone's work. A production incident needs a clear response and an owner. For a product change, the Developers and Product Owner can discuss scope while keeping the Sprint Goal in view. I would make any displaced work and delivery risk visible. I would not quietly extend the Sprint or lower the quality conditions to make the plan look successful. If the Sprint Goal becomes obsolete, the Product Owner can cancel the Sprint. For repeated support interruptions, I would review capacity and the support process with the team.

**Tiếng Việt:** Tôi kiểm tra ảnh hưởng và độ gấp trước, không lập tức thêm vào việc của mọi người. Sự cố production cần cách phản ứng và người phụ trách rõ. Với thay đổi sản phẩm, Developers và Product Owner trao đổi phạm vi, giữ mục tiêu Sprint làm trọng tâm. Tôi làm rõ việc bị đẩy lại và rủi ro bàn giao, không âm thầm kéo dài Sprint hoặc hạ chất lượng để trông như thành công. Nếu mục tiêu Sprint không còn phù hợp, Product Owner có thể hủy Sprint. Nếu hỗ trợ liên tục chen ngang, tôi cùng nhóm xem lại năng lực và quy trình hỗ trợ.

Quy tắc điều chỉnh và hủy Sprint: [Introduction to the Sprint](https://www.scrum.org/resources/introduction-sprint). Phần ứng phó sự cố và sắp xếp hỗ trợ là cách tiếp cận đề xuất cho tình huống phỏng vấn.

### 123 Which approach would you use in manufacturing — Chọn cách nào trong môi trường sản xuất

**English:** I would not choose one approach for the whole factory without looking at the work. Equipment installation, interface agreements, and release windows may need planned milestones. A user dashboard or AI feature may benefit from small steps and frequent feedback. I would consider a hybrid approach: keep the necessary overall controls and use short learning cycles for uncertain software features. A completed Sprint does not mean we must change the live production system immediately. We still follow agreed testing and release rules. I would ask how this company manages those dependencies before proposing a change.

**Tiếng Việt:** Tôi không chọn một cách cho cả nhà máy khi chưa xem công việc. Lắp đặt thiết bị, thống nhất giao tiếp và lịch triển khai có thể cần mốc kế hoạch. Dashboard hoặc tính năng AI có thể hưởng lợi từ bước nhỏ và phản hồi thường xuyên. Tôi cân nhắc kết hợp: giữ kiểm soát tổng thể cần thiết và dùng chu kỳ học ngắn cho phần mềm chưa rõ. Hoàn thành Sprint không có nghĩa phải sửa production ngay; vẫn theo kiểm thử và phát hành đã thống nhất. Tôi sẽ hỏi cách công ty quản lý phụ thuộc trước khi đề xuất thay đổi.

### 124 Have you actually used Scrum or changed the process — Bạn thực sự áp dụng hoặc chuyển đổi chưa

Chọn bản đúng trải nghiệm. Không coi họp hằng ngày, dùng Redmine hoặc chia việc theo tuần là bằng chứng đủ để nói đã dùng Scrum đầy đủ.

**English — if you have not led a transition:** I have experience coordinating development work, clarifying requirements, and following delivery. However, I have not led a full transition from Waterfall to Scrum. I understand the basic framework and can explain how I would evaluate it for a project. I would also be clear about the practices my previous team actually used. For example, we used [the real planning and review practices]. I would learn the new team's process first, then suggest improvements based on the problems we can observe.

**Tiếng Việt — nếu chưa dẫn dắt chuyển đổi:** Tôi có kinh nghiệm điều phối phát triển, làm rõ yêu cầu và theo dõi bàn giao. Tuy nhiên, tôi chưa dẫn dắt chuyển đổi đầy đủ từ Waterfall sang Scrum. Tôi hiểu khung cơ bản và có thể giải thích cách đánh giá cho dự án. Tôi cũng nói rõ thực hành nhóm trước thực sự dùng, ví dụ [cách lập kế hoạch và review thật]. Tôi sẽ học quy trình nhóm mới trước rồi đề xuất cải tiến dựa trên vấn đề quan sát được.

**English — if you have real experience:** In [project], our original process was [the actual process]. The main problem was [the observed problem]. My responsibility was [your role]. We changed [the actual planning, feedback, and delivery practices]. We checked the result using [real observations or measures]. The main lesson was [what you learned]. We still had to improve [the remaining issue]. I would call it Scrum only if the team actually followed that framework; otherwise, I would describe it as an iterative or hybrid process.

**Tiếng Việt — nếu có trải nghiệm thật:** Trong [dự án], quy trình ban đầu là [cách làm thực tế]. Vấn đề chính là [vấn đề quan sát]. Trách nhiệm tôi là [vai trò]. Nhóm thay đổi [cách lập kế hoạch, phản hồi và bàn giao đã thực hiện]. Chúng tôi kiểm tra kết quả bằng [quan sát hoặc đo lường thật]. Bài học chính là [điều học được] và vẫn cần cải thiện [vấn đề còn lại]. Tôi chỉ gọi là Scrum nếu nhóm thực sự theo khung đó; nếu không, tôi mô tả là quy trình lặp hoặc kết hợp.

## Giải thích thêm các tool trong dự án AI

### Tool là gì và hoạt động ra sao

**English:** A tool gives the AI a limited way to ask the application to do something. The model returns a tool name and arguments. The server checks that the name exists, validates the arguments, checks permissions, and then calls the handler. The handler uses the business gateway or document service. The result comes back to the agent for its answer. This means the model does not directly control the database. For a sensitive action, the first result is an approval request. Only the approved action can be executed.

**Tiếng Việt:** Tool cho AI một cách có giới hạn để yêu cầu ứng dụng thực hiện việc cụ thể. Mô hình trả tên tool và tham số. Máy chủ kiểm tra tên tồn tại, xác thực tham số, kiểm tra quyền rồi gọi hàm xử lý. Hàm dùng gateway nghiệp vụ hoặc dịch vụ tài liệu, trả kết quả cho Agent tạo câu trả lời. Mô hình vì vậy không điều khiển trực tiếp database. Với hành động quan trọng, kết quả đầu tiên là yêu cầu duyệt; chỉ hành động được duyệt mới được thực hiện.

### Danh sách 15 tool của Agent nội bộ

| Tool trong code | English explanation | Giải thích tiếng Việt |
|---|---|---|
| `search_customers` | Find customers by name, email, or tax code. | Tìm khách theo tên, email hoặc mã số thuế. |
| `get_customer` | Read one customer by their business record ID. | Đọc một khách theo ID bản ghi nghiệp vụ. |
| `search_products` | Find products by name or internal reference. | Tìm sản phẩm theo tên hoặc mã nội bộ. |
| `get_product_price` | Ask the business system for a price using the customer and quantity when provided. | Lấy giá từ hệ thống nghiệp vụ theo khách và số lượng nếu được cung cấp. |
| `check_stock` | Read on-hand, reserved, free, and forecasted stock. | Đọc lượng thực có, đã giữ, còn tự do và dự báo. |
| `search_locations` | Find internal warehouse locations. | Tìm vị trí kho nội bộ. |
| `find_low_stock` | Find products using a threshold or reordering minimum. | Tìm hàng ít theo ngưỡng hoặc mức tối thiểu bổ sung hàng. |
| `get_stock_movements` | Read recent completed movements of a product. | Đọc các dịch chuyển đã hoàn thành gần đây của sản phẩm. |
| `search_transfers` | Find warehouse transfers by search text and state. | Tìm phiếu kho theo nội dung và trạng thái. |
| `search_orders` | Find quotations or sales orders. | Tìm báo giá hoặc đơn bán. |
| `get_order` | Read an order, its lines, and totals calculated by the business system. | Đọc đơn, dòng và tổng tiền do hệ thống nghiệp vụ tính. |
| `create_draft_quotation` | Propose a new draft quotation; approval is required. | Đề xuất báo giá nháp mới; bắt buộc duyệt. |
| `update_draft_quotation` | Propose replacement of all lines in a draft quotation; approval is required. | Đề xuất thay toàn bộ dòng báo giá nháp; bắt buộc duyệt. |
| `search_documents` | Find document passages available to the user. | Tìm đoạn tài liệu người dùng có quyền đọc. |
| `get_document_information` | Read allowed document metadata, such as its name and size. | Đọc thông tin tài liệu được phép như tên và kích thước. |

### Chín tool được mở qua MCP

MCP dùng chung runtime nhưng không mở toàn bộ mười lăm tool của Agent thành MCP tool. Chín tên được đăng ký trong `backend/app/mcp/tools.py` là:

1. `odoo_search_customers`
2. `odoo_get_customer`
3. `odoo_search_products`
4. `odoo_get_product_price`
5. `odoo_check_inventory`
6. `odoo_search_orders`
7. `odoo_get_order`
8. `odoo_create_draft_quotation`
9. `search_documents`

MCP còn có bốn resource để đọc thông tin khách hàng, tồn kho sản phẩm, đơn hàng và thông tin tài liệu. Tool đề xuất báo giá trả yêu cầu duyệt, không tự tạo ngay.

### Ví dụ giải thích một yêu cầu có nhiều bước

**English:** A user says, “Find customer ABC and prepare a quotation for ten units of product X.” The agent first finds the customer and product. If the names match several records, it should ask the user which one they mean. It can check stock and get the price from the business system. Then it proposes the exact customer and quotation lines for approval. After approval, the application creates a draft in the business system. The reply should only say the quotation was created after the tool confirms success. If a later AI call fails, the system should still report the actual business result accurately.

**Tiếng Việt:** Người dùng nói: “Tìm khách ABC và chuẩn bị báo giá mười đơn vị sản phẩm X.” Agent tìm khách và sản phẩm trước. Nếu tên khớp nhiều bản ghi, cần hỏi người dùng chọn đúng bản ghi. Agent có thể kiểm tra tồn và lấy giá từ hệ thống nghiệp vụ, rồi đề xuất đúng khách và dòng báo giá để duyệt. Sau duyệt, ứng dụng tạo bản nháp trong hệ thống nghiệp vụ. Câu trả lời chỉ được nói đã tạo khi tool xác nhận thành công. Nếu lời gọi AI sau đó lỗi, hệ thống vẫn phải báo đúng kết quả nghiệp vụ thực tế.

## Công cụ khác tìm thấy trong repository

Dự án `projects/npi-test-process` là chương trình thực hành kiểm thử sản xuất bo mạch. README xác định rõ thiết bị và số đo là mô phỏng. Code có trình tự kiểm tra, giới hạn PASS/FAIL, xử lý dữ liệu, báo cáo Excel và công cụ GR&R độc lập. Không đồng nhất dự án mô phỏng này với công cụ đối soát 15–20 file hoặc bot Telegram trong CV; chưa thấy mã nguồn riêng của hai công cụ đó trong các thư mục đã kiểm tra.

**English:** There is also a Python practice project for production testing in this repository. It reads a test specification, runs a test sequence with simulated instruments, records results, and creates an Excel report. It includes measures for first-pass yield, process capability, and measurement variation. It also has a separate GR&R calculator for CSV input. The important limit is that the board measurements and cycle times are simulated. I would describe it as a practice project and explain the real code, without claiming that the measurements came from physical production equipment.

**Tiếng Việt:** Repository còn có dự án Python thực hành kiểm thử sản xuất. Nó đọc đặc tả, chạy trình tự kiểm tra với thiết bị mô phỏng, lưu kết quả và tạo báo cáo Excel. Dự án có chỉ số tỷ lệ đạt lần đầu, năng lực quá trình và độ biến thiên đo, cùng công cụ GR&R riêng nhận CSV. Giới hạn quan trọng là số đo bo mạch và thời gian chu kỳ đều mô phỏng. Tôi sẽ gọi đúng là dự án thực hành và giải thích code thực tế, không khẳng định số đo đến từ thiết bị sản xuất thật.

## Bài SQL mở rộng để luyện giải thích

### Tìm ba khách có doanh thu cao nhất mỗi tháng

Giả định bảng minh họa `orders(id, customer_id, order_date, state, amount_total)`; `order_date` là ngày giờ nghiệp vụ đã thống nhất; mọi số tiền đã cùng tiền tệ. Tính từ đầu đơn nên không cần join dòng đơn. Đây là doanh số đơn đã xác nhận, chưa đại diện đầy đủ doanh thu kế toán có hoàn tiền và quy tắc ghi nhận.

```sql
WITH monthly AS (
    SELECT DATE_TRUNC('month', order_date) AS month,
           customer_id, SUM(amount_total) AS total
    FROM orders
    WHERE state = 'sale'
    GROUP BY DATE_TRUNC('month', order_date), customer_id
), ranked AS (
    SELECT month, customer_id, total,
           ROW_NUMBER() OVER (
               PARTITION BY month
               ORDER BY total DESC, customer_id
           ) AS rn
    FROM monthly
)
SELECT month, customer_id, total
FROM ranked
WHERE rn <= 3
ORDER BY month, rn;
```

**English:** I calculate each customer's monthly total first. Then I number customers inside each month, ordered by the total from highest to lowest. I keep the first three rows. The customer ID makes ties deterministic. If the business wants to include all customers tied at the third rank, I would change the ranking rule. I also need to agree on currency, time zone, refunds, and which date defines the reporting month.

**Tiếng Việt:** Tôi tính tổng theo khách và tháng trước, rồi đánh số khách trong từng tháng theo tổng giảm dần và giữ ba dòng đầu. ID khách giúp ổn định khi bằng tiền. Nếu nghiệp vụ cần lấy mọi khách đồng hạng ba, tôi đổi quy tắc xếp hạng. Tôi cũng cần thống nhất tiền tệ, múi giờ, hoàn tiền và ngày dùng xác định tháng báo cáo.

### Tìm nhóm log có thể trùng

Giả định bảng có thêm `device_id`, `device_user_id`, `event_type`; các cột khóa đều bắt buộc. Chỉ xem nhóm, chưa xóa dữ liệu. Phải xác nhận khóa phản ánh đúng sự kiện thiết bị trước khi dùng làm unique constraint.

```sql
SELECT device_id, device_user_id, check_time, event_type,
       COUNT(*) AS occurrences
FROM attendance_logs
GROUP BY device_id, device_user_id, check_time, event_type
HAVING COUNT(*) > 1;
```

**English:** This query shows groups with the same proposed event key. I would review them before deleting anything. To keep one row, I could number rows within each group and choose a stable rule such as the lowest ID. However, I must first check references to those rows and decide whether their data needs merging. Once the existing duplicates are resolved, I can add the correct unique constraint. Cleaning old data without preventing new duplicates would leave the problem unfinished.

**Tiếng Việt:** Truy vấn chỉ ra nhóm cùng khóa sự kiện dự kiến. Tôi kiểm tra trước khi xóa. Để giữ một dòng, có thể đánh số trong nhóm và dùng quy tắc ổn định như ID nhỏ nhất. Tuy nhiên, cần xét liên kết tới các dòng và có phải gộp thông tin không. Sau khi xử lý trùng cũ, tôi thêm ràng buộc đúng. Chỉ dọn dữ liệu cũ mà không ngăn trùng mới thì chưa giải quyết xong vấn đề.

## Cách luyện nói đầy đủ với tiếng Anh cơ bản

Với mỗi câu, nói câu trả lời chính trước, giải thích cách làm, đưa ví dụ rồi nêu điểm cần lưu ý. Không cần giới hạn số giây hoặc bỏ phần giải thích để nói nhanh. Dừng ngắn giữa các câu, giữ nhịp dễ hiểu và dùng đúng thuật ngữ quen thuộc. Với câu hành vi, thay mọi chỗ [ ] bằng trải nghiệm thật rồi mới học và ghi âm.

Các câu nối dễ dùng:

- “Let me explain the main steps.” — Để tôi giải thích các bước chính.
- “For example, in this project…” — Ví dụ, trong dự án này…
- “The reason is…” — Lý do là…
- “One thing I need to check is…” — Một điều tôi cần kiểm tra là…
- “The current code does this. My next improvement would be…” — Code hiện tại làm như vậy. Cải thiện tiếp theo tôi đề xuất là…
- “I have not used that in a real project yet, but I understand the basic idea.” — Tôi chưa dùng trong dự án thực tế nhưng hiểu ý tưởng cơ bản.
- “Could you explain what you mean by that?” — Anh/chị có thể giải thích rõ ý đó không?

## Nguồn trong workspace

- CV: `cv/LuuQuangHuy_CV_VI.pdf` và nội dung tạo CV trong `cv/source/build.py`.
- Kiến trúc và trạng thái AI: `projects/ai-business-platform/README.md`.
- Tool Agent: `projects/ai-business-platform/backend/app/ai/tools/definitions.py` và `registry.py`.
- Tool MCP: `projects/ai-business-platform/backend/app/mcp/tools.py`.
- Luồng Agent và duyệt: `projects/ai-business-platform/backend/app/ai/agents/runtime.py`.
- Trích xuất: `projects/ai-business-platform/backend/app/ai/extraction/service.py` và `validation.py`.
- Quyền tài liệu: `projects/ai-business-platform/backend/app/ai/rag/retrieval.py`.
- Kết nối Odoo: `projects/ai-business-platform/backend/app/integrations/odoo/client.py`, `gateway.py` và `signing.py`.
- Kiểm tra hóa đơn: `projects/ai-business-platform/odoo-addons/ai_business_integration/wizard/ai_extraction_wizard.py`.
- Phạm vi kiểm thử và hạn chế: `projects/ai-business-platform/docs/05-security-and-quality.md`.
- Công cụ thực hành mô phỏng: `projects/npi-test-process/README.md`.

Các nguồn trên dùng để chuẩn bị nội dung; bộ trả lời không khẳng định đã chạy lại các bài test hoặc xác nhận production trong lần soạn này.
