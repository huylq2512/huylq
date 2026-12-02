# 100 câu hỏi và trả lời Python Core

Trả lời bằng lời của bạn trước khi xem đáp án. Với câu hỏi tình huống, giải thích cả lựa chọn và giới hạn.

[Lộ trình](README.md) · [Bài học](HANDBOOK.md) · [Luyện bằng CLI](README.md#chạy-ngay)


## 01. Môi trường, cú pháp và cách chạy


### 001. Python có cần biên dịch không?

CPython biên dịch nguồn thành bytecode trước khi thực thi. File .pyc có thể lưu bytecode để giảm thời gian nạp module; điều đó không có nghĩa mã nghiệp vụ chạy nhanh hơn như mã máy đã tối ưu.


### 002. Vì sao dùng môi trường ảo?

Mỗi dự án có bộ dependency riêng để tránh xung đột phiên bản. Môi trường ảo không phải sandbox bảo mật và vẫn dùng tài nguyên của máy.


### 003. python -m khác chạy file ra sao?

-m tìm module theo cơ chế import rồi chạy nó như chương trình chính. Cách này giữ ngữ cảnh package; ví dụ python3 -m unittest và python3 -m python_core_lab.


### 004. PEP 8 là gì?

Quy ước viết mã Python: tên hàm snake_case, tên lớp PascalCase, thụt lề bốn dấu cách. Ưu tiên nhất quán với dự án và khả năng đọc, không chỉ đạt định dạng.


## 02. Biến, object, mutable và tham chiếu


### 005. Mutable và immutable khác nhau thế nào?

Object mutable thay đổi được nội dung tại chỗ. Object immutable không đổi nội dung sau khi tạo; phép tính tạo object khác rồi có thể gán lại tên.


### 006. Python truyền tham số theo kiểu gì?

Tên tham số được liên kết với cùng object mà caller truyền vào, thường gọi là truyền bằng chia sẻ object. Mutation có thể thấy từ caller; rebind tham số chỉ đổi tên cục bộ.


### 007. is và == khác nhau ra sao?

is kiểm tra cùng một object, == kiểm tra bằng nhau và có thể gọi __eq__. Dùng is None, còn chuỗi và số thường dùng ==.


### 008. Tuple chứa list có immutable không?

Tuple không đổi được các tham chiếu phần tử, nhưng list bên trong vẫn sửa được. Tuple chứa list cũng không hash được, nên không dùng làm khóa dict.


## 03. Số, boolean, None và toán tử


### 009. Tại sao 0.1 + 0.2 không bằng 0.3?

Float lưu số nhị phân hữu hạn nên có sai số biểu diễn. So sánh bằng math.isclose khi phù hợp hoặc dùng Decimal từ chuỗi cho nghiệp vụ thập phân.


### 010. and và or trả gì?

Chúng short-circuit và trả toán hạng được chọn. Ví dụ [] or [1] trả [1]; "a" and 5 trả 5.


### 011. None và chuỗi rỗng khác gì?

None thường thể hiện không có dữ liệu; chuỗi rỗng là dữ liệu kiểu str có độ dài 0. Quy tắc nghiệp vụ quyết định có coi chúng tương đương hay không.


### 012. // với số âm hoạt động thế nào?

Nó lấy floor, không cắt phần thập phân về 0. Vì thế -7 // 3 bằng -3 và -7 % 3 bằng 2.


## 04. Chuỗi, Unicode, bytes và định dạng


### 013. str khác bytes thế nào?

str biểu diễn văn bản Unicode, bytes biểu diễn byte. Chọn encoding rõ ràng khi chuyển qua lại; không ghép trực tiếp hai kiểu.


### 014. Vì sao dùng join thay nối chuỗi trong vòng lặp?

join diễn đạt việc ghép một tập chuỗi rõ ràng và thường tránh tạo nhiều chuỗi trung gian. Hiệu năng cụ thể còn phụ thuộc interpreter và dữ liệu.


### 015. Slicing có sửa list hoặc chuỗi gốc không?

Một phép lấy slice thông thường tạo kết quả mới. Với list đó là bản sao nông; chuỗi vẫn immutable. Gán vào slice của list là thao tác sửa list.


### 016. f-string có dùng để ghép SQL được không?

Không ghép dữ liệu người dùng vào câu SQL bằng f-string. Dùng placeholder/parameter của driver để dữ liệu được truyền tách khỏi cú pháp SQL.


## 05. List, tuple, set, dict và độ phức tạp


### 017. Khi nào chọn list, tuple, set, dict?

List cho chuỗi có thể sửa; tuple cho nhóm cố định; set cho duy nhất và kiểm tra thành viên; dict cho tra cứu theo khóa. Chọn theo thao tác chính và ngữ nghĩa.


### 018. Khóa dict phải thỏa điều kiện gì?

Khóa phải hashable, có hash ổn định suốt vòng đời và các object bằng nhau phải có cùng hash. List không dùng được; tuple chỉ dùng được nếu mọi phần tử đều hashable.


### 019. Dict giữ thứ tự không?

Có, thứ tự chèn là bảo đảm ngôn ngữ từ Python 3.7. Tuy nhiên so sánh bằng nhau giữa hai dict thông thường dựa vào cặp khóa–giá trị, không theo thứ tự.


### 020. Tra cứu bằng set luôn O(1) không?

Trung bình là O(1) với giả định hash và so sánh hợp lý. Va chạm nặng có thể làm suy giảm; không nên phát biểu luôn luôn O(1).


## 06. Điều kiện, vòng lặp và comprehension


### 021. for...else dùng làm gì?

Để xử lý trường hợp không có break, chẳng hạn tìm không thấy phần tử. Nó vẫn chạy khi iterable rỗng; không có nghĩa else của điều kiện trong vòng lặp.


### 022. enumerate tốt hơn range(len(...)) ở đâu?

Nó cho cả chỉ số và giá trị trực tiếp, giảm truy cập lặp lại và diễn đạt ý định rõ hơn. Khi chỉ cần phần tử thì lặp trực tiếp.


### 023. List comprehension khác generator expression thế nào?

List comprehension tạo toàn bộ list ngay. Generator expression tạo iterator lười, chỉ tính phần tử khi được yêu cầu và thường dùng một lượt.


### 024. zip có phát hiện lệch số lượng không?

Mặc định không, nó dừng theo iterable ngắn nhất. zip(..., strict=True) phát sinh ValueError khi độ dài lệch, hữu ích khi ghép dữ liệu cần khớp.


## 07. Hàm, tham số và giá trị trả về


### 025. Vì sao default list gây lỗi khó thấy?

Object list default được tạo một lần khi định nghĩa hàm và dùng lại giữa các lần gọi. Dùng None rồi tạo mới để mỗi lần gọi độc lập.


### 026. Positional-only và keyword-only có ích gì?

Positional-only cho phép API không ràng buộc caller vào tên tham số; keyword-only khiến tùy chọn như timeout rõ nghĩa, tránh nhầm thứ tự.


### 027. *args và **kwargs là gì?

Trong định nghĩa hàm chúng gom đối số; ở lời gọi, * và ** mở iterable và mapping thành đối số. Tên args/kwargs là quy ước, dấu * mới quyết định hành vi.


### 028. Hàm có thể trả nhiều giá trị không?

Có, cú pháp return a, b tạo tuple. Caller có thể unpack x, y = function(); cần thỏa số lượng tương ứng hoặc dùng starred target.


## 08. Scope, closure và late binding


### 029. LEGB là gì?

Thứ tự tìm tên phổ biến là local, enclosing function scopes, global của module, rồi builtins. Một số scope như class có quy tắc riêng; LEGB là mô hình thực hành cho hàm.


### 030. global và nonlocal khác nhau?

global dùng binding cấp module; nonlocal dùng binding đã tồn tại trong hàm bao ngoài gần nhất phù hợp. Không khai báo để chỉ đọc một biến bên ngoài.


### 031. Late binding là gì?

Closure đọc giá trị của binding khi được gọi. Các lambda trong vòng lặp có thể cùng đọc giá trị cuối; default argument hoặc factory giúp giữ giá trị mỗi lượt.


### 032. Closure có ứng dụng gì?

Tạo hàm có cấu hình, decorator và state nhỏ gọn. Nếu state nhiều hoặc cần nhiều thao tác, một class thường dễ quản lý hơn.


## 09. Copy, hash và quản lý bộ nhớ


### 033. Shallow copy khác deep copy thế nào?

Shallow copy chỉ tạo container ngoài mới; deep copy thường sao chép cả đồ thị object con. Cần chọn theo quyền sở hữu dữ liệu, không dùng deep copy chỉ vì nghĩ an toàn hơn.


### 034. del có giải phóng bộ nhớ ngay không?

del x xóa binding x. Object có thể còn tham chiếu khác; thời điểm thu hồi tùy implementation và chu kỳ. Bộ nhớ được giải phóng cũng không luôn trả ngay cho hệ điều hành.


### 035. Reference counting có xử lý mọi chu kỳ không?

Không tự nó xử lý được chu kỳ còn tham chiếu lẫn nhau. CPython có thêm cyclic GC cho các object được theo dõi.


### 036. Object hashable có bắt buộc immutable không?

Điều kiện là hash ổn định và tương thích với equality. Object người dùng mutable vẫn có thể dùng identity hash mặc định; nhưng thay đổi trường dùng để tính hash khi đang làm khóa là nguy hiểm.


## 10. Ngoại lệ và thiết kế thông báo lỗi


### 037. except Exception có bắt mọi thứ không?

Không. Nó không bắt một số BaseException như KeyboardInterrupt và SystemExit. Dù vậy bắt Exception quá rộng trong logic bên trong vẫn dễ che lỗi lập trình.


### 038. raise và raise exc khác nhau ra sao?

Bare raise trong except phát lại exception đang xử lý mà giữ ngữ cảnh traceback phù hợp. raise exc có thể thêm vị trí raise mới; thường dùng bare raise để phát lại.


### 039. Khi nào tạo custom exception?

Khi caller cần nhận diện và xử lý một nhóm thất bại nghiệp vụ, ví dụ InvalidReport. Không cần class riêng cho mọi thông báo nếu ValueError đã đủ rõ.


### 040. Exception chaining giúp gì?

raise ... from exc cho thấy lỗi cấp ứng dụng được gây ra bởi lỗi gốc nào. Nó giúp debug mà vẫn cho caller thông điệp đúng ngữ cảnh.


## 11. File, pathlib, CSV, JSON và context manager


### 041. Vì sao dùng with thay vì open rồi close?

with gom vòng đời tài nguyên vào một khối và bảo đảm gọi cleanup khi rời khối, kể cả khi có exception. Nó thể hiện quyền sở hữu tài nguyên rõ hơn.


### 042. Tại sao không tách CSV bằng split(",")?

CSV hỗ trợ quote, delimiter trong dữ liệu và newline trong trường. split không hiểu định dạng này; csv.reader hoặc DictReader xử lý đúng hơn.


### 043. Generator đọc file có luôn tiết kiệm bộ nhớ không?

Có thể xử lý từng dòng nếu file còn mở và downstream không gom toàn bộ. Nếu list(generator) hoặc giữ mọi dòng, lợi ích streaming bị mất.


### 044. JSON khác pickle thế nào?

JSON là định dạng trao đổi dữ liệu giới hạn kiểu và liên ngôn ngữ. Pickle có thể khôi phục object Python phức tạp nhưng không an toàn với nguồn không tin cậy.


## 12. Module, package, import và cấu hình


### 045. Code cấp module chạy lúc nào?

Nó chạy khi module được nạp lần đầu trong process thông thường. Cache sys.modules giúp import sau tái sử dụng; reload là một thao tác khác và có tác dụng phụ riêng.


### 046. Circular import gây vấn đề gì?

Một module có thể truy cập module còn đang khởi tạo nên tên cần dùng chưa tồn tại. Tách dependency chung hoặc thay đổi hướng phụ thuộc thường giải quyết tận gốc.


### 047. Module khác package thế nào?

Module là đơn vị import, thường là một file .py. Package có đường dẫn tìm module con; package thường dùng thư mục với __init__.py, còn namespace package có thể không có file này.


### 048. Nên đặt cấu hình ở đâu?

Đọc biến môi trường hoặc file cấu hình tại entry point rồi truyền giá trị vào logic. Không hardcode secret, không in secret ra log và không phụ thuộc ngầm vào cwd.


## 13. Class, dataclass và thiết kế object


### 049. Class attribute khác instance attribute thế nào?

Class attribute được tra qua lớp và dùng chung; instance attribute nằm ở từng instance. Gán self.x thường tạo hoặc thay thuộc tính instance, có thể che class attribute cùng tên.


### 050. Dataclass có tự kiểm tra type không?

Không. Nó sinh các method theo field; annotation hỗ trợ công cụ kiểm tra tĩnh. Validation runtime cần được viết rõ, ví dụ trong __post_init__ hoặc tại biên input.


### 051. Khi nào dùng composition thay inheritance?

Dùng composition khi object cần cộng tác với thành phần có thể thay thế, như service dùng repository. Dùng inheritance khi subtype giữ được hợp đồng hành vi của base class.


### 052. frozen=True có immutable hoàn toàn không?

Không, nó ngăn gán lại field theo cơ chế thông thường. Field chứa list vẫn có thể bị sửa; hashability cũng phụ thuộc cấu hình và các field.


## 14. Data model, property, MRO và descriptor


### 053. __str__ và __repr__ khác nhau?

__str__ hướng tới người dùng; __repr__ hướng tới debug và nên rõ kiểu/trạng thái. Nếu không có __str__, biểu diễn thường dùng __repr__.


### 054. classmethod và staticmethod khác nhau?

classmethod nhận cls, tôn trọng subclass và hữu ích cho constructor thay thế. staticmethod chỉ nhóm hàm vào namespace lớp; không tự nhận instance hay class.


### 055. super() gọi lớp nào?

Nó tiếp tục tra method theo MRO từ vị trí hiện tại. Với đa kế thừa, các class cần hợp tác về chữ ký và gọi super nhất quán.


### 056. Descriptor là gì?

Object định nghĩa giao thức __get__, __set__ hoặc __delete__ để can thiệp truy cập thuộc tính trên lớp sở hữu. Property và function descriptor là ví dụ có sẵn thường gặp.


## 15. Iterable, iterator, generator và itertools


### 057. Iterable và iterator khác nhau?

Iterable là nguồn có thể lấy iterator. Iterator giữ trạng thái duyệt và cung cấp next; một list tạo được nhiều iterator độc lập, còn generator thường chính là iterator một lượt.


### 058. yield khác return thế nào?

yield trả một giá trị và tạm dừng để tiếp tục sau đó. return kết thúc hàm; trong generator nó kết thúc quá trình sinh.


### 059. Generator có luôn nhanh hơn list không?

Không. Nó thường giảm bộ nhớ và độ trễ phần tử đầu, nhưng có overhead từng lần next. Khi cần truy cập nhiều lần hoặc random access, list có thể phù hợp hơn.


### 060. groupby có tự gom mọi key giống nhau không?

Không, itertools.groupby nhóm các phần tử liên tiếp có cùng key. Muốn gom toàn cục phải sort theo key trước hoặc dùng dict/defaultdict để tích lũy.


## 16. Hàm bậc cao, decorator và cache


### 061. Decorator là gì?

Một callable biến đổi hoặc bọc callable khác, thường để thêm log, đo thời gian hay kiểm tra quyền. Cần giữ hợp đồng đầu vào, đầu ra và lỗi của hàm gốc.


### 062. functools.wraps để làm gì?

Nó giữ metadata như tên, docstring và liên kết __wrapped__. Nhờ đó debug, introspection và công cụ khác hiểu hàm được bọc tốt hơn.


### 063. Thứ tự nhiều decorator ra sao?

@outer phía trên @inner tương đương outer(inner(function)). Khi gọi, wrapper ngoài được đi vào trước; việc khởi tạo decorator xảy ra khi định nghĩa.


### 064. Khi nào không nên dùng cache?

Khi kết quả phụ thuộc trạng thái thay đổi, dữ liệu nhạy cảm theo người dùng mà key không chứa ngữ cảnh, đối số không hashable hoặc kết quả mutable bị caller sửa. Cần chiến lược invalidation.


## 17. Type hints, union, TypedDict và Protocol


### 065. Type hint có chặn sai kiểu lúc chạy không?

Không tự động. Cần static checker cho kiểm tra trước khi chạy và validation runtime ở biên dữ liệu. Dự án này không cài checker ngoài nên test không đồng nghĩa đã kiểm tra kiểu tĩnh.


### 066. Any khác object thế nào?

object nhận mọi object nhưng chỉ cho phép thao tác hợp lệ với object cho đến khi narrowing. Any cho phép phần lớn thao tác mà checker không bắt, nên dễ che lỗi.


### 067. Protocol khác kế thừa base class ra sao?

Protocol chủ yếu mô tả structural typing: object đáp ứng các thành viên cần có là phù hợp về mặt tĩnh. Không nhất thiết kế thừa Protocol để sử dụng.


### 068. TypedDict có validate JSON không?

Không, nó chỉ mô tả kiểu dict cho checker. Dữ liệu JSON bên ngoài vẫn cần xác thực khóa, kiểu, miền giá trị và quy tắc nghiệp vụ.


## 18. Collections, sorting và công cụ chuẩn


### 069. sorted khác list.sort như thế nào?

sorted nhận iterable và tạo list mới. list.sort chỉ dùng cho list, sửa tại chỗ và trả None. Cả hai hỗ trợ key, reverse và giữ tính ổn định.


### 070. Khi nào chọn deque thay list?

Khi thường xuyên thêm/xóa cả hai đầu như hàng đợi. pop(0) trên list phải dịch phần tử; deque.popleft phù hợp hơn. List tốt hơn cho truy cập chỉ số ngẫu nhiên.


### 071. Counter có dùng cho lượng tồn kho không?

Có thể cộng trừ số đếm, nhưng một số phép toán Counter bỏ count không dương. Nếu số âm có ý nghĩa nghiệp vụ, cần hiểu hành vi và cân nhắc dict rõ ràng.


### 072. Bisect chèn vào list có O(log n) không?

Tìm vị trí bằng bisect là O(log n) lần so sánh. Chèn vào list thường cần dịch phần tử O(n), nên tổng thao tác chèn không thành O(log n).


## 19. Ngày giờ, regex và chuẩn hóa dữ liệu


### 073. Naive và aware datetime khác nhau?

Naive thiếu ngữ cảnh múi giờ; aware có thông tin giúp xác định thời điểm. Nên thống nhất UTC cho timestamp lưu trữ và chuyển múi giờ khi hiển thị.


### 074. Tại sao dùng date thay datetime cho ngày sản xuất?

Nếu nghiệp vụ chỉ cần ngày, date tránh ngụ ý một thời điểm và tránh dịch ngày khi chuyển múi giờ. Chỉ dùng datetime khi giờ và thời điểm có ý nghĩa.


### 075. re.match, search, fullmatch khác nhau?

match khớp từ đầu; search tìm vị trí bất kỳ; fullmatch yêu cầu cả chuỗi khớp. Validation mã thường dùng fullmatch.


### 076. Có nên parse ngày bằng split không?

Nên dùng date.fromisoformat hoặc datetime.strptime theo định dạng đã biết để kiểm tra tính hợp lệ, như ngày 30/02. Sau đó áp dụng thêm quy tắc nghiệp vụ.


## 20. Unit test, mock, logging và debug


### 077. Unit test và integration test khác nhau?

Unit test kiểm tra phần logic nhỏ với dependency được kiểm soát. Integration test kiểm tra nhiều phần phối hợp như parser đọc file thật. Cần cả hai theo rủi ro của hành vi.


### 078. Patch ở đâu cho đúng?

Patch tên trong namespace nơi code đang tra cứu. Nếu service đã from module import client thì thường patch service.client, không chỉ module.client.


### 079. Log exception thế nào?

Trong except, dùng logger.exception với thông điệp có ngữ cảnh để kèm traceback. Không log mật khẩu, token hoặc toàn bộ payload nhạy cảm.


### 080. Test code coverage cao có đủ không?

Không. Coverage cho biết mã đã được chạy, không chứng minh assertions đúng hoặc các tình huống nghiệp vụ quan trọng đã được kiểm tra.


## 21. Thread, process, GIL và chia sẻ trạng thái


### 081. Thread khác process thế nào?

Thread trong cùng process chia sẻ bộ nhớ và cần đồng bộ khi cập nhật state. Process có không gian bộ nhớ riêng, thường tốn chi phí truyền dữ liệu và khởi tạo hơn.


### 082. GIL có ngăn race condition không?

Không. Chuỗi thao tác nghiệp vụ vẫn có thể xen kẽ. Trong build có GIL, bytecode Python bị giới hạn nhưng không tạo bảo đảm transaction cho logic ứng dụng.


### 083. Deadlock là gì?

Các tác vụ chờ tài nguyên mà bên khác đang giữ theo vòng chờ, khiến không ai tiến lên. Giảm lock, thống nhất thứ tự lấy lock và tránh chờ Future cần cùng pool đang cạn worker.


### 084. Tăng worker có luôn nhanh hơn không?

Không. Có overhead, giới hạn CPU, rate limit, băng thông và contention. Đo throughput/latency trên dữ liệu thật rồi chọn mức giới hạn phù hợp.


## 22. Async, await, timeout và cancellation


### 085. Async có làm CPU-bound nhanh hơn không?

Không tự động. Nó phù hợp nhiều công việc có thời gian chờ I/O và thư viện hỗ trợ await. CPU-bound lâu vẫn chặn event loop nếu không được chuyển ra ngoài.


### 086. await f(); await g() có chạy đồng thời không?

Không, g chỉ bắt đầu sau khi f xong trong cách viết đó. Tạo task cho cả hai bằng TaskGroup hoặc công cụ điều phối phù hợp để chúng tiến triển chồng lấp.


### 087. TaskGroup khác gather ở điểm nào quan trọng?

TaskGroup quản lý vòng đời có cấu trúc và khi một task thất bại thường hủy các task anh em rồi chờ cleanup. gather mặc định truyền lỗi đầu tiên nhưng không tự hủy tất cả task khác chỉ vì lỗi đó.


### 088. Xử lý cancellation thế nào?

Dọn tài nguyên trong finally và để CancelledError tiếp tục lan truyền, trừ khi có chủ đích rất rõ. Nuốt cancellation có thể phá timeout hoặc TaskGroup.


## 23. Hiệu năng, độ phức tạp và chất lượng thiết kế


### 089. Tối ưu code chậm theo thứ tự nào?

Tái hiện với dữ liệu đại diện, đo và profile, xác định nút thắt, đổi thuật toán/cách I/O, rồi đo lại và chạy regression test. Tránh sửa nhiều yếu tố cùng lúc.


### 090. O(n) có luôn nhanh hơn O(n log n) không?

Không trên mọi kích thước dữ liệu vì còn hằng số, implementation và cấu trúc truy cập. Big-O hữu ích khi đánh giá xu hướng tăng và khả năng mở rộng.


### 091. Generator giải quyết mọi vấn đề bộ nhớ không?

Không. Nếu downstream gom list, sort tất cả hoặc giữ dict với hàng triệu key, bộ nhớ vẫn tăng. Phải đánh giá toàn bộ pipeline.


### 092. Mức middle cần thể hiện gì ngoài cú pháp?

Giải thích lựa chọn cấu trúc dữ liệu, xử lý lỗi và tài nguyên, viết test hành vi, đọc code hiện có, đo hiệu năng và hiểu giới hạn concurrency. Biết nêu tradeoff thay vì chỉ kể tên tính năng.


### 093. File CSV 5 GB, bạn xử lý thế nào?

Đọc theo dòng/generator, validate từng bản ghi, tổng hợp bằng cấu trúc phù hợp và ghi kết quả có giới hạn. Bộ nhớ vẫn tăng theo số key hoặc ID cần giữ; nếu quá lớn thì dùng external sort, SQLite hoặc xử lý theo batch. Đo bộ nhớ thực tế và quyết định chính sách dòng lỗi trước.


### 094. API tạo lệnh bị timeout, có retry ngay không?

Timeout không cho biết server chưa tạo lệnh. Cần idempotency key hoặc kiểm tra trạng thái theo mã duy nhất trước khi retry. Chỉ retry lỗi tạm thời có giới hạn, timeout và backoff; không lặp thao tác gây trùng nghiệp vụ.


### 095. Tỷ lệ lỗi trung bình của hai lệnh tính thế nào?

Lấy tổng sản phẩm lỗi chia tổng sản phẩm sản xuất, không lấy trung bình hai tỷ lệ nếu số lượng khác nhau. Ví dụ 1/10 và 1/100 cho 2/110, khoảng 1.82%, không phải 5.5%.


### 096. Một bài refactor có thể làm hỏng dữ liệu dù test pass không?

Có, nếu test thiếu invariant, dữ liệu biên hoặc tương tác giữa module. Chọn test hồi quy từ lỗi thật, thêm integration test cho pipeline quan trọng và so sánh đầu ra trước/sau trên dữ liệu đại diện, thay vì chỉ kiểm tra số test pass.


## 24. Biên dữ liệu, bảo mật và thực hành code an toàn


### 097. Vì sao không dùng eval để đọc dữ liệu?

eval thực thi biểu thức Python nên input có thể gọi mã tùy ý. Dùng parser theo định dạng dữ liệu như json, rồi kiểm tra schema và miền giá trị.


### 098. Truyền list cho subprocess đã đủ an toàn chưa?

Nó tránh shell interpretation khi shell=False, nhưng chương trình đích vẫn hiểu option của nó. Cần kiểm soát executable, validate đối số và cân nhắc dấu -- nếu chương trình hỗ trợ.


### 099. Hash checksum có dùng để lưu mật khẩu không?

Không dùng hash nhanh thông thường đơn lẻ để lưu mật khẩu. Cần thuật toán password hashing/KDF phù hợp, salt và chi phí tính toán; secrets dùng cho sinh token khó đoán.


### 100. Validation nên đặt ở đâu?

Ở biên nhận dữ liệu để chuyển dữ liệu thô thành model có hợp đồng rõ. Logic nghiệp vụ vẫn cần giữ invariant của nó; tránh mỗi hàm tự đoán và sửa dữ liệu sai theo cách khác nhau.
