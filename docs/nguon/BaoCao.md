Trường Đại học Khoa học Tự nhiên, ĐHQG-HCM
Khoa Công nghệ Thông tin
Môn học: Mạng máy tính
# OGK: ứng dụng hỗ trợ quản lý việc sử dụng máy tính của trẻ em
Công cụ đồng hành, không phải phần mềm theo dõi lén
BÁO CÁO ĐỒ ÁN
Giảng viên hướng dẫn: [ĐIỀN]
Sinh viên 1: [ĐIỀN họ tên, mã số sinh viên]
Sinh viên 2: [ĐIỀN họ tên, mã số sinh viên]
Sinh viên 3: [ĐIỀN họ tên, mã số sinh viên]
Sinh viên 4: [ĐIỀN họ tên, mã số sinh viên]
Thành phố Hồ Chí Minh, tháng 12 năm 2026

---

Đồ án trình bày việc thiết kế, hiện thực và đánh giá OGK (OpenGuard Kids), một hệ thống client–server hỗ trợ phụ huynh quản lý việc sử dụng máy tính Windows của trẻ từ 6 đến 11 tuổi. Khác với hướng tiếp cận giám sát ngầm, hệ thống lấy tính minh bạch với trẻ làm ràng buộc thiết kế: trẻ luôn biết phần mềm đang hoạt động, được giải thích khi bị chặn, xem được cùng số liệu với phụ huynh và có thể gửi yêu cầu.

Hệ thống gồm một dịch vụ Windows kèm chương trình khay trên máy của trẻ, một máy chủ FastAPI và một giao diện web. Truy cập mạng được kiểm soát bằng một DNS proxy cục bộ, ứng dụng được nhận diện bằng mã băm SHA-256, thời gian sử dụng được đo bằng đồng hồ đơn điệu và đối chiếu với giờ máy chủ. Chính sách được đánh số phiên bản, xác thực bằng HMAC và lưu trên máy trẻ để tiếp tục có hiệu lực khi mất kết nối.

Thực nghiệm trên máy ảo Windows 11 cho thấy bộ lọc chặn đúng 50/50 tên miền kiểm thử và không chặn nhầm tên miền nào trong 20 tên miền giáo dục. Trung vị độ trễ phân giải DNS tăng từ 0,37 ms lên 0,86 ms. Thay đổi chính sách có hiệu lực trên máy trẻ với phân vị 95 là 197 ms. Việc lùi đồng hồ hệ thống 3 giờ không làm tăng thời gian được phép. Hạn chế chính là hệ thống không ngăn được truy cập trực tiếp bằng địa chỉ IP, và sai số đếm thời gian chưa được đo đối chứng.

**Từ khóa:** kiểm soát của phụ huynh, DNS proxy, dịch vụ Windows, tối thiểu dữ liệu, đồng bộ chính sách.

---

| Viết tắt | Diễn giải |
|---|---|
| ACL | Access Control List, danh sách kiểm soát truy cập |
| AES-GCM | Advanced Encryption Standard, Galois/Counter Mode, chế độ mã hóa có xác thực |
| CA | Certificate Authority, tổ chức cấp chứng chỉ |
| CSRF | Cross-Site Request Forgery, giả mạo yêu cầu liên trang |
| DNS | Domain Name System, hệ thống phân giải tên miền |
| DoH, DoT | DNS over HTTPS, DNS over TLS |
| DPAPI | Data Protection API, giao diện bảo vệ dữ liệu của Windows |
| HMAC | Keyed-Hash Message Authentication Code, mã xác thực thông điệp dùng hàm băm có khóa |
| IDOR | Insecure Direct Object Reference, tham chiếu trực tiếp đối tượng thiếu kiểm soát |
| NXDOMAIN | Mã trả lời DNS cho biết tên miền không tồn tại |
| p50, p95 | Phân vị 50 (trung vị) và phân vị 95 |
| STRIDE | Mô hình phân loại sáu nhóm mối đe dọa |
| WFP | Windows Filtering Platform, nền tảng lọc gói tin của Windows |

---

# Chương 1. Giới thiệu

## 1.1. Đặt vấn đề
Máy tính là công cụ học tập cần thiết của học sinh tiểu học, đồng thời cũng là nguồn gây ra việc sử dụng quá thời lượng và tiếp cận nội dung không phù hợp lứa tuổi. Công cụ hỗ trợ phụ huynh thường đứng trước hai lựa chọn không thỏa đáng. Nếu chỉ chặn mà không giải thích, trẻ không phân biệt được một quy tắc của gia đình với một sự cố kỹ thuật. Nếu âm thầm ghi lại hoạt động, phần mềm xâm phạm sự riêng tư của trẻ, và khi được cài lên máy của người lớn thì trở thành công cụ theo dõi trái phép.

Bài toán đặt ra là xây dựng một hệ thống kiểm soát thời gian, ứng dụng và truy cập web trên máy của trẻ, trong đó mọi hành động của phần mềm đều hiển thị và giải thích được với chính trẻ, và lượng dữ liệu thu thập được giữ ở mức tối thiểu.

## 1.2. Mục tiêu
Đồ án hướng tới bốn mục tiêu cụ thể:

1. Thiết kế một kiến trúc phân tán gồm tác tử (agent) trên máy trẻ, máy chủ (server) điều phối và giao diện web, cùng giao thức đồng bộ chính sách và sự kiện giữa chúng.
2. Hiện thực cơ chế kiểm soát truy cập ở tầng phân giải tên miền và tầng tiến trình trên Windows.
3. Bảo đảm chính sách vẫn có hiệu lực khi mất kết nối, khi máy chủ ngừng hoạt động và khi đồng hồ hệ thống bị thay đổi.
4. Đánh giá hệ thống bằng thực nghiệm, gồm hiệu quả lọc, chi phí hiệu năng, khả năng phục hồi và khả năng chống lại các kỹ thuật vượt rào.

Bảng 1.1 liên hệ các mục tiêu học tập của môn học với nội dung báo cáo.

Bảng 1.1. Mục tiêu học tập và phần thể hiện trong báo cáo

| Mục tiêu học tập | Thể hiện ở |
|---|---|
| LO1. Kiến trúc client–server và giao thức đồng bộ | Mục 3.3, 3.5 |
| LO2. Kiểm soát truy cập ở tầng DNS và tầng tiến trình | Mục 2.1, 4.3; phụ lục M1, M2 |
| LO3. Phân tích đường vòng | Mục 6.4; phụ lục M3 |
| LO4. Bảo mật và tối thiểu dữ liệu | Chương 5 |
| LO5. Vận dụng khung pháp lý | Mục 5.4 |
| LO6. Đo lường, kiểm thử | Chương 6; phụ lục M4, M5, M6 |

## 1.3. Phạm vi
Đối tượng áp dụng là máy tính Windows 10 và 11 (64 bit) của trẻ từ 6 đến 11 tuổi, trong môi trường gia đình hoặc phòng thí nghiệm. Hệ thống không hỗ trợ điện thoại và máy tính bảng của trẻ, không giải mã HTTPS, không lọc theo đường dẫn và không đọc nội dung trang web, tin nhắn hay tài liệu.

## 1.4. Phương pháp thực hiện
Đồ án được thực hiện theo năm bước: (1) phân tích đề bài thành yêu cầu và tiêu chí nghiệm thu; (2) dựng giao diện với dữ liệu giả lập để kiểm tra luồng sử dụng; (3) hiện thực phần tính toán độc lập với hệ điều hành, sau đó hiện thực phần tương tác với Windows; (4) kiểm thử tự động và thử nghiệm trên máy ảo; (5) đo đạc và phân tích kết quả. Công cụ trí tuệ nhân tạo được sử dụng trong toàn bộ quá trình và được khai báo ở Mục 7.4.

## 1.5. Bố cục báo cáo
Chương 2 trình bày cơ sở lý thuyết. Chương 3 phân tích yêu cầu và thiết kế hệ thống. Chương 4 mô tả việc hiện thực các chức năng. Chương 5 trình bày bảo mật và quyền riêng tư. Chương 6 báo cáo thực nghiệm và thảo luận. Chương 7 kết luận. Phần phân tích sâu về kỹ thuật mạng (M1 đến M6) nằm trong phụ lục `BaoCaoKyThuatMang.pdf`.

# Chương 2. Cơ sở lý thuyết

## 2.1. Phân giải tên miền và kiểm soát truy cập ở tầng DNS
Trước khi mở kết nối tới một trang web, trình duyệt phải đổi tên miền thành địa chỉ IP. Yêu cầu này được chuyển tới *stub resolver* của hệ điều hành, thành phần gửi truy vấn tới máy chủ DNS đã cấu hình qua cổng 53 [1], [2]. Phản hồi mang một mã trạng thái, trong đó mã 3 (NXDOMAIN) cho biết tên không tồn tại. Khi nhận mã này, trình duyệt không có địa chỉ để kết nối, do đó không phát sinh kết nối TCP hay TLS nào tới trang đích.

Nếu máy chủ DNS được cấu hình là một proxy chạy ngay trên máy, proxy có thể quyết định trả lời, chuyển tiếp hoặc từ chối từng truy vấn. Cách này áp dụng được cho cả trang HTTPS, vì quyết định diễn ra trước khi kênh mã hóa được thiết lập. Giới hạn của nó là chỉ quan sát được tên miền, và không có tác dụng với kết nối không cần phân giải tên.

DNS truyền thống không mã hóa. DNS over TLS dùng cổng riêng 853 [3], nên có thể nhận diện và chặn theo cổng. DNS over HTTPS gửi truy vấn trong kết nối HTTPS thông thường [4], nên chỉ có thể xử lý bằng danh sách các máy chủ đã biết. Đây là đường vòng quan trọng đối với mọi giải pháp lọc ở tầng DNS.

Tầng DNS cũng cho phép cưỡng chế chế độ tìm kiếm an toàn. Google công bố cách ánh xạ các tên miền của mình sang `forcesafesearch.google.com` để khóa SafeSearch cho cả mạng [5].

## 2.2. Các phương án chặn truy cập web
Bảng 2.1 so sánh bốn phương án thường dùng trên Windows. Phần so sánh đầy đủ theo năm tiêu chí của đề bài nằm ở phụ lục M2.

Bảng 2.1. So sánh các phương án chặn truy cập web

| Phương án | Ưu điểm | Nhược điểm |
|---|---|---|
| Tệp hosts | Đơn giản, gần như không tốn tài nguyên | Không hỗ trợ tên miền con theo mẫu; DoH bỏ qua |
| **DNS proxy cục bộ** | Chặn được trang HTTPS mà không giải mã; chỉ thấy tên miền; ghi được lý do | Không lọc theo đường dẫn; không chặn được truy cập bằng IP |
| Proxy HTTP(S) | Lọc được theo đường dẫn | Phải cài CA riêng và giải mã nội dung, trái với nguyên tắc tối thiểu dữ liệu |
| Bộ lọc WFP [6] | Khó vượt nhất, nằm trong nhân hệ điều hành | Chi phí hiện thực cao; lọc theo IP dễ chặn nhầm trang dùng chung địa chỉ |

Đồ án chọn DNS proxy cục bộ làm phương án chính, kết hợp Windows Firewall để hạn chế việc truy vấn trực tiếp tới máy chủ DNS bên ngoài.

## 2.3. Dịch vụ Windows và sự cô lập phiên
Dịch vụ Windows có thể chạy bằng tài khoản SYSTEM, khởi động trước khi người dùng đăng nhập và không bị người dùng thường kết thúc. Từ Windows Vista, mọi dịch vụ chạy trong phiên 0 và không thể tương tác trực tiếp với màn hình của người dùng [7]. Một phần mềm vừa cần đặc quyền vừa cần giao diện vì thế phải tách thành hai tiến trình và trao đổi qua cơ chế liên tiến trình, chẳng hạn named pipe [8].

## 2.4. Toàn vẹn, bí mật và xác thực
Mã xác thực thông điệp HMAC cho phép bên nhận phát hiện dữ liệu bị sửa đổi khi hai bên dùng chung một khóa bí mật [9]. TLS bảo vệ kênh truyền và xác thực máy chủ qua chứng chỉ [10]; việc ghim chứng chỉ thu hẹp tập chứng chỉ được chấp nhận về đúng một CA đã biết. AES-GCM mã hóa đồng thời xác thực dữ liệu lưu trữ [11]. Argon2id là hàm băm mật khẩu đòi hỏi nhiều bộ nhớ, nhằm làm tăng chi phí dò mật khẩu [12].

## 2.5. Đo thời gian khi đồng hồ hệ thống không đáng tin cậy
Đồng hồ hệ thống có thể bị người có quyền quản trị thay đổi. Đồng hồ đơn điệu chỉ tăng và không chịu ảnh hưởng của việc chỉnh giờ, nhưng gốc của nó không xác định nên chỉ hiệu số giữa hai lần đọc có ý nghĩa [13]. Vì vậy cần kết hợp hai nguồn: giờ máy chủ để biết thời điểm tuyệt đối, và đồng hồ đơn điệu để đo khoảng thời gian trôi qua giữa các lần đồng bộ.

# Chương 3. Phân tích và thiết kế hệ thống

## 3.1. Nguyên tắc thiết kế
Đề bài đặt ra sáu nguyên tắc bắt buộc. Bảng 3.1 trình bày cách mỗi nguyên tắc được chuyển thành đặc điểm quan sát được của sản phẩm.

Bảng 3.1. Nguyên tắc thiết kế và cách thể hiện

| Nguyên tắc | Thể hiện trong OGK |
|---|---|
| **NT1. Trẻ biết mình đang được hỗ trợ** | Biểu tượng khay hiện ngay trên thanh tác vụ, có lời chào mỗi lần khởi động. Mục "Ứng dụng này ghi nhận gì về em" viết cho học sinh cấp 1. Ba lần liền không hiện được biểu tượng thì dịch vụ tự dừng |
| **NT2. Tối thiểu dữ liệu** | Sự kiện đúng 7 trường, 9 loại. Chỉ ghi tên miền cấp hai, ví dụ `wikipedia.org`, không ghi địa chỉ đầy đủ |
| **NT3. Trẻ có tiếng nói** | Xin thêm giờ và báo chặn nhầm từ khay, từ cửa sổ cảnh báo và từ web. Câu trả lời của phụ huynh hiện lại trên máy trẻ |
| **NT4. Giải thích được** | Khi chặn thì hiện cửa sổ nói lý do và người đặt quy tắc, mở lại thì có khung nhắc. Khóa máy cũng nói lý do |
| **NT5. Minh bạch hai chiều** | Web của trẻ dùng cùng hàm tính số liệu với web của phụ huynh, và có lịch sử thay đổi chính sách |
| **NT6. An toàn ưu tiên tuyệt đối** | Danh sách luôn mở được xét trước mọi quy tắc khác. Khóa máy dùng màn hình khóa của Windows nên không che chức năng khẩn cấp |

Các nguyên tắc này chi phối trực tiếp một số quyết định kỹ thuật. Khi mất mạng, cửa sổ xin thêm giờ thông báo "Đã lưu, sẽ gửi khi có mạng" thay vì "Đã gửi", vì thông báo sau không đúng sự thật. Quản trị viên không có chức năng đặt lại mật khẩu phụ huynh, vì chức năng đó cho phép họ truy cập dữ liệu của trẻ; phụ huynh được cấp một mã khôi phục hiển thị một lần. Việc lọc và ghi nhận chỉ áp dụng khi trẻ đang dùng máy, để không thu thập hoạt động của người khác.

![Hình 3.1. Cửa sổ xin thêm giờ và báo chặn nhầm trên máy của trẻ.](../anh/khay-xin-gio-bao-nham.png "6.5")

## 3.2. Yêu cầu hệ thống
Yêu cầu chức năng được nhóm theo năm mục của đề bài (Bảng 3.2). Kết quả đối chiếu từng tiêu chí nghiệm thu được trình bày ở Mục 6.2.

Bảng 3.2. Tóm tắt yêu cầu chức năng

| Mã | Nội dung | Tiêu chí định lượng chính |
|---|---|---|
| F1 | Quản lý thời gian: hạn mức ngày, lịch tuần 7 × 48, cảnh báo, chống chỉnh đồng hồ | Khóa trong 5 giây khi ngoài lịch; sai số tối đa 30 giây mỗi giờ |
| F2 | Lọc ứng dụng theo SHA-256 và trang web theo tên miền, sáu nhóm phân loại, SafeSearch | Chặn từ 95% trên 50 tên miền; không chặn nhầm trên 20 tên miền giáo dục |
| F3 | Ghi nhận sự kiện bảy trường, báo cáo cho phụ huynh và trẻ, xóa dữ liệu | Lưu tối đa 90 ngày |
| F4 | Cấu hình từ xa, chính sách có phiên bản và mã xác thực, nhật ký kiểm toán | Chính sách trong 60 giây; lệnh khẩn trong 5 giây |
| F5 | Xác thực, phân quyền, mã hóa, chống lạm dụng | Phiên 12 giờ; token truy cập 15 phút; khóa 15 phút sau 5 lần sai |

## 3.3. Kiến trúc tổng thể
Hệ thống gồm bốn thành phần (Hình 3.2, Bảng 3.3). Tác tử trên máy trẻ luôn là bên khởi tạo kết nối, nên máy trẻ không phải mở cổng nào ra mạng.

![Hình 3.2. Kiến trúc tổng thể của OGK.](../anh/so-do-kien-truc.png)

Bảng 3.3. Thành phần và trách nhiệm

| Thành phần | Trách nhiệm | Quyền |
|---|---|---|
| **Dịch vụ `OGKAgent`** | DNS proxy, đếm giờ, chặn ứng dụng, tường lửa, lưu tạm, trao đổi với máy chủ | SYSTEM |
| **Khay** | Biểu tượng, cửa sổ, báo chuột phím có hoạt động không, khóa màn hình | Quyền của trẻ |
| **Máy chủ** | Tài khoản, thiết bị, chính sách, sự kiện, báo cáo, nhật ký kiểm toán | Người dùng thường |
| **Giao diện web** | Một trang đăng nhập, ba giao diện: phụ huynh, trẻ, quản trị | Trình duyệt |

Tác tử được tách thành dịch vụ và chương trình khay do sự cô lập phiên nêu ở Mục 2.3. Phần cần đặc quyền (DNS, tường lửa, kết thúc tiến trình) nằm trong dịch vụ; phần cần màn hình nằm trong khay. Hai phần trao đổi qua named pipe. Phương án HTTP trên `127.0.0.1` kèm token bị loại vì phải mở thêm cổng và phải đặt token ở nơi trẻ đọc được. Pipe được bảo vệ bằng ba lớp: tên có phần ngẫu nhiên; ACL chỉ cho SYSTEM, quản trị viên và tài khoản của trẻ; dịch vụ chỉ chấp nhận đúng tiến trình khay do nó khởi chạy.

Về mã nguồn, phần tính toán (`agent/tinh_toan/`) không gọi hàm của Windows, nên các quy tắc về hạn mức, lịch, đồng hồ và lọc tên miền kiểm thử được trên mọi hệ điều hành. Phần gọi Windows tập trung ở `agent/may_windows.py` và có một bản giả lập phục vụ kiểm thử. Bảng 3.4 tóm tắt công nghệ được chọn.

Bảng 3.4. Công nghệ sử dụng

| Phần | Công nghệ | Lý do lựa chọn |
|---|---|---|
| Máy chủ | FastAPI, Uvicorn | Theo đề bài; phục vụ được HTML, JSON và WebSocket |
| Giao diện web | Jinja2, HTMX | Không cần công cụ dựng JavaScript. React bị loại vì chỉ một màn hình (lịch tuần) cần tương tác phức tạp |
| Cơ sở dữ liệu | SQLite (WAL), SQLAlchemy Core, Alembic | Theo đề bài; không cần máy chủ cơ sở dữ liệu |
| Khay và cửa sổ | pystray, CustomTkinter | Nhẹ. PySide6 bị loại vì tăng khoảng 82 MB |
| Tương tác Windows | pywin32, psutil | Theo đề bài |

## 3.4. Mô hình dữ liệu
Mô hình hỗ trợ quan hệ một phụ huynh – nhiều trẻ – nhiều thiết bị (Hình 3.3). Mỗi trẻ có một bộ chính sách; số phiên bản tăng một sau mỗi thay đổi. Hạn mức tính chung cho mọi thiết bị của trẻ, vì nếu tính riêng thì trẻ có hai máy sẽ được gấp đôi thời gian.

![Hình 3.3. Quan hệ giữa các bảng chính. Chữ nhỏ là tên bảng trong cơ sở dữ liệu.](../anh/so-do-du-lieu.png "4.2")

Bảng `events` có đúng bảy trường theo đề bài: `ts`, `device_id`, `child_id`, `type`, `subject`, `duration_sec`, `policy_id`. Trường `subject` chỉ chứa tên ứng dụng hoặc tên miền cấp hai. Do không thêm trường định danh cho từng sự kiện, khóa chống trùng được đặt ở mức lô gửi và lưu trong bảng `batches`.

## 3.5. Giao thức giữa tác tử và máy chủ
Mọi lời gọi dùng JSON trên HTTPS với TLS 1.2 trở lên. Bảng 3.5 liệt kê các điểm cuối.

Bảng 3.5. Các điểm cuối dành cho tác tử

| Lời gọi | Cần có | Việc |
|---|---|---|
| `GET /api/ca` | | Lấy chứng chỉ CA để ghim |
| `POST /api/enroll/check` | Mã ghép | Tra trẻ tương ứng với mã |
| `POST /api/enroll` | Mã ghép | Ghép máy, nhận token và khóa xác thực chính sách |
| `POST /api/token` | Token làm mới | Lấy token truy cập mới |
| `POST /api/heartbeat` | Token truy cập | Nhịp tim: gửi trạng thái, số giây đã dùng, phiên bản chính sách |
| `GET /api/policy` | Token truy cập | Tải chính sách kèm mã xác thực |
| `POST /api/events` | Token truy cập | Gửi lô sự kiện, yêu cầu, nhật ký |
| `POST /api/ticket` | Token truy cập | Vé mở web của trẻ, dùng một lần, sống 60 giây |
| `POST /api/uninstall` | Token truy cập, mật khẩu phụ huynh | Gỡ cài đặt |
| `WS /api/ws` | Token truy cập | Báo có thay đổi |

**Ghép đôi.** Phụ huynh tạo một mã 8 ký tự, có hiệu lực 10 phút và dùng một lần; máy chủ chỉ lưu giá trị băm của mã. Tác tử gửi mã kèm dấu vân thiết bị (SHA-256 của mã cài đặt Windows) và nhận về `device_id`, cặp token cùng khóa xác thực chính sách (Hình 3.4). Bước xác nhận trong cửa sổ ghép là thời điểm ghi nhận sự đồng ý của phụ huynh, được lưu kèm thời gian và địa chỉ IP. Tài khoản Windows thuộc nhóm quản trị bị từ chối. Ở lần kết nối đầu, tác tử chưa có cơ sở để kiểm tra CA, nên người cài đặt phải so sánh dấu vân CA hiển thị ở hai phía.

![Hình 3.4. Trình tự ghép đôi một thiết bị với một trẻ.](../anh/so-do-ghep-may.png "9")

**Token.** Token truy cập có hạn 15 phút, chứa định danh thiết bị, thời điểm hết hạn và mã HMAC. Token làm mới là 32 byte ngẫu nhiên, máy chủ chỉ lưu giá trị băm. Máy chủ kiểm tra trạng thái thu hồi ở mỗi lời gọi, nên việc gỡ thiết bị có hiệu lực ngay.

**Nhịp tim và lệnh khẩn.** Mỗi 60 giây, tác tử gửi trạng thái, số giây đã dùng và phiên bản chính sách đang áp dụng; máy chủ trả về giờ hiện tại, phiên bản mới nhất và trạng thái mong muốn. Nếu phiên bản lệch, tác tử tải chính sách mới. Đối với lệnh khẩn, máy chủ gửi tín hiệu qua WebSocket [14] để tác tử thực hiện nhịp tim ngay (Hình 3.5).

![Hình 3.5. Trình tự từ khi phụ huynh thay đổi chính sách đến khi máy trẻ áp dụng.](../anh/so-do-doi-luat.png "7.5")

Thiết kế này có hai đặc điểm. Thứ nhất, WebSocket chỉ báo có thay đổi mà không mang nội dung lệnh, nên chỉ tồn tại một đường xử lý trạng thái; khi WebSocket gián đoạn, nhịp tim định kỳ vẫn chuyển được lệnh. Thứ hai, máy chủ gửi trạng thái đích thay vì chuỗi lệnh, nên thao tác có tính lũy đẳng: mất một nhịp hoặc nhận lặp lại không làm sai kết quả.

**Chính sách có phiên bản và mã xác thực.** Chính sách được tuần tự hóa thành JSON kèm mã HMAC-SHA256 với khóa riêng cho từng thiết bị. Tác tử từ chối chính sách khi mã không khớp, sai định danh thiết bị, hoặc có phiên bản thấp hơn bản đang áp dụng. Điều kiện cuối ngăn việc phát lại một chính sách cũ dễ dãi hơn. So với chữ ký số, HMAC đơn giản hơn nhưng yêu cầu thiết bị giữ khóa bí mật; rủi ro này được chấp nhận vì người đọc được khóa đã có quyền quản trị, tức là đã có thể vô hiệu hóa tác tử.

**Chế độ ngoại tuyến.** Khi mất kết nối, tác tử tiếp tục áp dụng chính sách đã lưu, đếm thời gian và xếp sự kiện vào hàng đợi. Khi có mạng trở lại, sự kiện được gửi theo lô tối đa 500 mục, mỗi lô có một khóa chống trùng ngẫu nhiên. Khóa và ranh giới lô được ghi xuống đĩa trước khi gửi, nên lần gửi lại sau sự cố mang cùng khóa và không bị ghi hai lần.

**Chính sách hết hạn.** Đề bài yêu cầu lựa chọn giữa fail-open và fail-closed sau N ngày mất kết nối.

> **Lựa chọn của nhóm:** duy trì chính sách cũ vô thời hạn (fail-closed); riêng lệnh "Khóa ngay" tự hết hiệu lực sau 7 ngày.

Nếu chọn fail-open, trẻ chỉ cần ngắt mạng đủ lâu để thoát khỏi mọi quy tắc. Ngược lại, nếu giữ cả lệnh "Khóa ngay", một sự cố máy chủ sẽ khóa máy của trẻ vĩnh viễn, trong khi hạn mức và lịch tuần vẫn cho phép sử dụng mỗi ngày.

# Chương 4. Hiện thực hệ thống

## 4.1. Đo thời gian sử dụng
Dịch vụ lấy mẫu mỗi giây một lần. Gọi Δt là khoảng thời gian giữa hai lần lấy mẫu theo đồng hồ đơn điệu. Khoảng này được cộng vào thời gian sử dụng khi thỏa đồng thời ba điều kiện: phiên của trẻ không bị khóa; thao tác chuột hoặc bàn phím gần nhất cách không quá 5 phút; và Δt không quá 5 giây. Điều kiện thứ ba loại bỏ khoảng thời gian máy ở trạng thái ngủ.

Thời điểm tuyệt đối được xác định bằng *giờ tin cậy*, tính bằng giờ máy chủ ở nhịp tim gần nhất cộng với khoảng đơn điệu đã trôi qua kể từ nhịp đó. Đồng hồ Windows không được sử dụng khi dịch vụ đang chạy; nếu nó lệch thêm quá 60 giây so với dự tính, sự việc được ghi vào nhật ký. Vì đồng hồ đơn điệu về 0 khi khởi động lại, giờ tin cậy và số giây đã dùng được ghi xuống đĩa mỗi 5 giây. Khi khởi động trong tình trạng mất mạng, hệ thống chọn mốc muộn hơn giữa giờ đã lưu và giờ Windows. Phân tích chi tiết nằm ở phụ lục M6.

## 4.2. Hạn mức, lịch tuần và cảnh báo
Phụ huynh cấu hình hạn mức riêng cho ngày thường và cuối tuần, cùng lịch tuần dạng ma trận 7 × 48 với độ phân giải 30 phút (Hình 4.1). Giá trị mặc định cho nhóm 6 đến 11 tuổi là 60 phút ngày thường và 90 phút cuối tuần. Trẻ được cảnh báo khi còn 10, 5 và 1 phút; phút cuối là khoảng ân hạn 60 giây có đồng hồ đếm ngược (Hình 4.2).

![Hình 4.1. Trang cấu hình hạn mức và lịch tuần.](../anh/web-gio-dung.png "7.5")

![Hình 4.2. Cảnh báo còn 10 phút, 5 phút và đếm ngược 60 giây, ở chế độ xem thử trên Windows.](../anh/khay-canh-bao-dem-nguoc.png "5.6")

Khi nhiều quy tắc cùng tác động, thứ tự ưu tiên được quy định tường minh (Bảng 4.1). Ngoài hạn mức chung, mỗi nhóm nội dung có thể có hạn mức riêng, ví dụ trò chơi 45 phút mỗi ngày. Khi một nhóm hết thời gian, ứng dụng thuộc nhóm được đóng sau 30 giây và tên miền cùng nhóm bị chặn đến hết ngày.

Bảng 4.1. Thứ tự ưu tiên giữa các quy tắc

| Tình huống | Kết quả |
|---|---|
| Phụ huynh bấm Khóa ngay | Ưu tiên hơn mọi quy tắc khác, không có ân hạn |
| Phụ huynh bấm +15 phút khi đã hết giờ hoặc ngoài lịch | Từ lúc bấm, trẻ chắc chắn được đủ 15 phút |
| Bấm +15 phút lúc 20:25, giờ nghỉ 20:30 | Giờ nghỉ lùi tới 20:45 |
| Bấm +15 phút lúc 18:00 | Hạn mức tăng, giờ nghỉ vẫn 20:30 |

## 4.3. Kiểm soát ứng dụng và truy cập web
**Ứng dụng.** Dịch vụ quét tiến trình của trẻ mỗi giây, tính SHA-256 của tệp thực thi và đối chiếu với danh sách. Vì mã băm không phụ thuộc tên tệp, việc đổi tên không giúp ứng dụng thoát khỏi danh sách chặn. Trường hợp ngược lại, khi ứng dụng tự cập nhật làm mã băm thay đổi nhưng tên tệp còn trùng, quy tắc cũ được giữ. Ứng dụng bị chặn từ trước sẽ bị đóng ngay khi mở; ứng dụng đang chạy mà vừa bị chặn được đóng sau 30 giây.

**Tên miền.** DNS proxy lắng nghe tại `127.0.0.1:53` và `[::1]:53` trên cả UDP và TCP. Quy tắc áp dụng cho một tên miền có hiệu lực với mọi tên miền con. Danh sách miễn chặn (cổng thông tin trường học, Tổng đài 111, dịch vụ khẩn cấp) được xét trước mọi quy tắc khác. Truy vấn bị chặn nhận mã NXDOMAIN; truy vấn hợp lệ được chuyển tiếp tới máy chủ DNS của mạng (Hình 4.3).

![Hình 4.3. Đường đi của một truy vấn DNS khi trẻ mở trang web.](../anh/so-do-goi-tin.png "6.6")

Trình duyệt hiển thị NXDOMAIN như một lỗi mạng, điều này không thỏa nguyên tắc NT4. Chèn trang thông báo vào kết nối HTTPS đòi hỏi cài CA riêng lên máy trẻ, nên lý do chặn được hiển thị bằng một cửa sổ riêng của chương trình khay (Hình 4.4).

![Hình 4.4. Trẻ mở trang bị chặn: cửa sổ ở góc phải nêu lý do và người đặt quy tắc.](../anh/khay-trang-bi-chan.png "7")

**Phân loại.** Bảng `phan_loai.csv` gồm 224 mục thuộc năm nhóm; tên miền không có trong bảng thuộc nhóm thứ sáu, "chưa phân loại" (Bảng 4.2). Nhóm chưa phân loại được cho qua và ghi nhận, vì chặn mặc định sẽ khiến trẻ gần như không sử dụng được web. Hệ quả là trang không phù hợp nhưng chưa có trong bảng vẫn truy cập được.

Bảng 4.2. Bảng phân loại và chính sách mặc định

| Nhóm | Số mục | Mặc định cho trẻ 6 đến 11 tuổi |
|---|---|---|
| Giáo dục | 91 | Cho phép |
| Giải trí | 42 | Cho phép |
| Trò chơi | 40 | Cho phép |
| Mạng xã hội | 41 | Chặn |
| Không phù hợp lứa tuổi | 10 | Chặn |
| Chưa phân loại | | Cho qua, có ghi lại để phụ huynh thấy |

**SafeSearch và DNS mã hóa.** Truy vấn tới Google, Bing, YouTube và DuckDuckGo được ánh xạ sang tên miền tìm kiếm an toàn tương ứng. Để hạn chế việc bỏ qua proxy, bốn quy tắc Windows Firewall áp dụng riêng cho tài khoản của trẻ chặn cổng 53 và 853 ra ngoài, đồng thời chặn HTTPS tới 26 địa chỉ DNS công cộng. Các quy tắc này được gỡ khi dịch vụ dừng.

## 4.4. Giao diện web và báo cáo
Phụ huynh xem được biểu đồ thời lượng theo ngày và tuần, mười ứng dụng và mười tên miền dùng nhiều nhất, số lần bị chặn và các yêu cầu của trẻ; báo cáo bảy ngày có thể xuất ra CSV. Trang "Hôm nay" của trẻ sử dụng cùng hàm tính số liệu nhưng trình bày bằng câu ngắn và hình minh họa (Hình 4.5). Cách dùng chung này bảo đảm hai phía không thể thấy số liệu khác nhau. Giao diện thích ứng với màn hình điện thoại (Hình 4.6).

![Hình 4.5. Trang Báo cáo của phụ huynh (trái) và trang Hôm nay của trẻ (phải). Số liệu trong hình là dữ liệu mẫu, không phải số đo.](../anh/web-hai-ben-cung-so-lieu.png "9")

![Hình 4.6. Giao diện ở khổ điện thoại 390 điểm ảnh. Từ trái: Hôm nay của trẻ, Tổng quan và Báo cáo của phụ huynh; số liệu là dữ liệu mẫu.](../anh/web-dien-thoai.png "9")

Dữ liệu được tự động xóa sau 90 ngày. Chức năng "Xóa toàn bộ dữ liệu của con tôi" xóa đồng thời trên máy chủ và trong bộ đệm của tác tử. Riêng số giây đã dùng trong ngày được giữ đến hết ngày, để việc xóa dữ liệu không trở thành cách gia tăng thời gian.

## 4.5. Kiểm toán và gỡ cài đặt
Mọi thay đổi chính sách được ghi vào nhật ký kiểm toán gồm người thực hiện, thời điểm, địa chỉ IP, giá trị cũ và mới; trẻ xem được nhật ký này. Việc chỉnh đồng hồ, tắt khay và gỡ cài đặt cũng được ghi tại đây, vì chín loại sự kiện của đề bài không có loại tương ứng.

Gỡ cài đặt yêu cầu mật khẩu phụ huynh, được máy chủ kiểm tra qua TLS. Giá trị băm của mật khẩu không được lưu trên máy trẻ, vì người lấy được tệp đó có thể dò mật khẩu ngoại tuyến. Khi máy chủ không còn hoạt động, người có quyền quản trị Windows vẫn gỡ được bằng một tùy chọn riêng.

# Chương 5. Bảo mật và quyền riêng tư

## 5.1. Biện pháp bảo mật
Bảng 5.1 đối chiếu các hạng mục của yêu cầu F5 với cách hiện thực. Checklist theo OWASP ASVS [15] do nhóm tự đánh giá nằm trong `THREATMODEL.md`.

Bảng 5.1. Biện pháp bảo mật theo yêu cầu F5

| Hạng mục | Cách hiện thực |
|---|---|
| Mật khẩu | Argon2id, tối thiểu 10 ký tự. Sai 5 lần khóa 15 phút, lưu trong cơ sở dữ liệu nên tắt máy chủ mở lại vẫn còn khóa. Mỗi IP tối đa 30 lần gõ trong 5 phút |
| Phiên | Cookie HttpOnly, Secure, SameSite=Lax, sống 12 giờ. Đăng xuất hủy phiên ở máy chủ. Mã CSRF ở mọi thao tác ghi |
| Kênh truyền | TLS 1.2 trở lên. Tác tử ghim CA, không tin kho chứng chỉ của Windows |
| Máy | Token truy cập 15 phút, token làm mới, thu hồi khi gỡ |
| Dữ liệu | AES-256-GCM cho trường nhạy cảm. Khóa sinh ngẫu nhiên lần chạy đầu, nằm trong `.env` ngoài thư mục dự án (trên Windows). Token trên máy trẻ bảo vệ bằng DPAPI |
| Phân quyền | Ba vai `parent`, `child-view`, `admin` |
| Máy trẻ | Thư mục dữ liệu chỉ SYSTEM và Administrators mở được; từ chối tài khoản quản trị làm tài khoản của trẻ |

## 5.2. Phân quyền và chống truy cập trái phép đối tượng
Lỗi IDOR xảy ra khi hệ thống chỉ ẩn chức năng trên giao diện mà không kiểm tra quyền sở hữu. Trong OGK, mọi câu truy vấn liên quan đến một trẻ đều kèm điều kiện `parent_id` bằng định danh của người đang đăng nhập. Khi đối tượng không thuộc quyền sở hữu, máy chủ trả lời giống trường hợp đối tượng không tồn tại, nên người truy cập không suy ra được định danh nào hợp lệ. Kiểm thử tự động gọi toàn bộ đường dẫn có tham số định danh bằng tài khoản của phụ huynh khác, của trẻ và của quản trị viên.

Vai trò quản trị chỉ có chức năng khóa, mở tài khoản và xem nhật ký quản trị. Tuy nhiên, người vận hành máy chủ nắm cả cơ sở dữ liệu lẫn khóa mã hóa vẫn có khả năng đọc dữ liệu. Do đó mô hình triển khai phù hợp là gia đình tự vận hành máy chủ.

## 5.3. Mô hình mối đe dọa
Tài liệu `THREATMODEL.md` phân tích 17 mối đe dọa theo mô hình STRIDE [16]. Hai kịch bản đề bài yêu cầu được xử lý như sau.

- **Trẻ là người tấn công.** Giả định trẻ có tài khoản Windows thường và tiếp cận vật lý với máy. Hệ thống ngăn được các kỹ thuật cần quyền quản trị, không ngăn được truy cập trực tiếp bằng địa chỉ IP. VPN có sẵn và tài khoản Windows khác được dự đoán là vượt qua được nhưng chưa thử nghiệm.
- **Phần mềm bị lạm dụng để theo dõi người lớn.** Hệ thống không có chế độ ẩn, không thu thập nội dung, cho người dùng máy xem cùng số liệu và tự dừng khi không hiển thị được biểu tượng. Người có quyền quản trị vẫn có thể cài đặt trái ý người dùng, nhưng không thể che giấu việc đó.

## 5.4. Khung pháp lý
Đề bài dẫn Nghị định 13/2023/NĐ-CP. Từ ngày 01/01/2026, Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 có hiệu lực [17] và Nghị định 356/2025/NĐ-CP thay thế Nghị định 13/2023/NĐ-CP [18]. Đồ án áp dụng quy định mới và giữ bước ghi nhận sự đồng ý theo đề bài. Bảng 5.2 liên hệ từng quy định với quyết định trong mã nguồn.

Bảng 5.2. Quy định pháp lý và quyết định thiết kế

| Quy định | Quyết định trong mã nguồn |
|---|---|
| Chỉ thu thập đúng phạm vi, mục đích cụ thể [17] | Hàm `cap_hai` rút tên miền về cấp hai trước khi ghi; bảng `events` chỉ có 7 cột |
| Lưu trong khoảng thời gian phù hợp với mục đích [17] | Hàm `don_cu` xóa dữ liệu quá 90 ngày mỗi khi máy chủ bật và mỗi 6 giờ |
| Người đại diện theo pháp luật thay trẻ thực hiện quyền của chủ thể dữ liệu [17] | Trường `dong_y` bắt buộc khi ghép máy; nút xóa dữ liệu của con |
| Ngừng xử lý khi rút lại sự đồng ý [17] | Gỡ máy thì máy chủ trả mã 410, tác tử xóa sạch bộ đệm và thôi ghi |
| Công bố đời sống riêng tư của trẻ từ đủ 07 tuổi cần cả trẻ và người đại diện đồng ý [17] | Không có chức năng chia sẻ; người ngoài gia đình không xem được |
| Trẻ em có quyền bí mật đời sống riêng tư (Điều 21), được bảo vệ trên môi trường mạng (Điều 54) [19] | Không đọc nội dung; Tổng đài 111 không bao giờ bị chặn |
| Luật An ninh mạng số 116/2025/QH15, hiệu lực 01/07/2026, có quy định phòng, chống xâm hại trẻ em trên mạng [20] | Lọc theo độ tuổi, SafeSearch, để phụ huynh đồng hành thay vì cấm hẳn |

Nội dung trên dựa vào tài liệu giới thiệu và bài tóm tắt; nhóm chưa đối chiếu từng điều khoản với bản công báo.

# Chương 6. Thực nghiệm và đánh giá

## 6.1. Môi trường và phương pháp
Thực nghiệm được tiến hành trên máy ảo Windows 11 Enterprise LTSC (bản 26100) với 4 nhân ảo của i7-8750H và 7,9 GB RAM. Máy chủ OGK chạy trên máy vật lý chứa máy ảo. Các phép thử vượt rào dùng tài khoản của trẻ, không có quyền quản trị. Độ trễ được báo cáo bằng trung vị (p50) và phân vị 95 (p95) thay cho trung bình, vì phân bố độ trễ thường lệch phải. Số liệu thô nằm trong `docs/so-lieu/`.

Kiểm thử phần mềm được tổ chức thành năm lớp (Bảng 6.1). Mười kịch bản tích hợp chạy máy chủ TLS thật với tác tử thật, bao gồm lệnh khẩn, duyệt yêu cầu, mất mạng và gửi bù, khởi động lại máy chủ, gỡ thiết bị, chứng chỉ giả, token hết hạn, chặn ứng dụng và gỡ cài đặt.

Bảng 6.1. Các lớp kiểm thử

| Lớp | Cách thực hiện | Nội dung |
|---|---|---|
| Đơn vị | Gọi trực tiếp hàm tính toán với đồng hồ giả lập | Hạn mức, lịch, lọc tên miền, đếm thời gian |
| Web | Gọi máy chủ bằng trình khách kiểm thử, cơ sở dữ liệu tạm | Đăng nhập, CSRF, quyền sở hữu |
| Tích hợp | Máy chủ TLS và tác tử thật, phần Windows giả lập | Mười kịch bản |
| Hệ thống | Cài vào máy ảo, thử trong phiên của trẻ | DNS, khóa máy, khay, tường lửa |
| Thủ công | Sinh viên thao tác trên máy ảo | Khóa ngay, tự khóa lúc 20:30, khởi động lại |

Trên Windows 11, 434 trường hợp kiểm thử đều đạt, gồm 330 trường hợp phần chung và 104 trường hợp giao diện chạy trong phiên của trẻ (Hình 6.1). Trên Linux, nơi phần gọi Windows được giả lập, 431 trường hợp đạt và 3 trường hợp được bỏ qua.

![Hình 6.1. Kết quả kiểm thử trên Windows 11 ngày 25/12/2026. Dựng từ tệp docs/so-lieu/ket_qua_test_windows.txt.](../anh/ket-qua-test-windows.png "7.5")

## 6.2. Mức độ đáp ứng tiêu chí nghiệm thu
Bảng 6.2. Đối chiếu tiêu chí nghiệm thu của đề bài

| Tiêu chí của đề | Kết quả |
|---|---|
| Đặt hạn mức, khóa đúng hạn | Đạt trên Windows: cảnh báo, đếm ngược 60 giây rồi khóa |
| Ngoài khung giờ, khóa trong 5 giây | Đạt: lịch nghỉ 20:30, nhật ký ghi khóa lúc 20:30:01. Sinh viên đã kiểm |
| Sai số đếm giờ tối đa 30 giây mỗi giờ | **CHƯA ĐO** với đồng hồ bấm tay |
| Lùi đồng hồ 3 giờ | Đạt |
| Đổi tên tệp vẫn bị nhận diện | Đạt trên Windows |
| Chặn từ 95% trong 50 tên miền; 0 nhầm trên 20 trang giáo dục | Đạt: 50/50 và 0/20 |
| SafeSearch kiểm bằng DNS và trình duyệt | Đạt với Google, YouTube. Bing báo đang lọc nhưng ghi lý do là quốc gia, nên chưa chắc nhờ OGK |
| Đổi chính sách trong 60 giây, lệnh khẩn trong 5 giây | Đổi chính sách: p95 197 ms. Khóa ngay: test tự động dưới 5 giây, sinh viên đã thử trên máy ảo |
| Bảng phân loại từ 200 mục | Đạt: 224 mục |
| Từ 15 unit test, 5 kịch bản tích hợp | Đạt |
| Hai bộ đếm độc lập theo nhóm | Test tự động đạt. **CHƯA THỬ** với trò chơi thật trên Windows |
| Dùng được trên điện thoại | Đã xem 12 trang ở khổ 390 × 844 bằng trình duyệt. **CHƯA THỬ** trên điện thoại thật |

Các yêu cầu mức "Nên có" đã hiện thực gồm hạn mức theo nhóm, đối phó DNS over HTTPS, chống đổi DNS, xuất báo cáo CSV và gỡ cài đặt bằng mật khẩu phụ huynh.

## 6.3. Hiệu năng
Bảng 6.3 và Hình 6.2 trình bày kết quả đo. Tác tử làm trung vị độ trễ DNS tăng 0,49 ms, nhỏ so với thời gian tải một trang web. Truy vấn bị chặn được trả lời nhanh hơn truy vấn hợp lệ vì không phải chuyển tiếp ra ngoài. Độ trễ áp dụng chính sách thấp hơn nhiều so với ngưỡng 60 giây của đề bài.

Bảng 6.3. Kết quả đo hiệu năng

| Đại lượng | Điều kiện | p50 | p95 | Số mẫu |
|---|---|---|---|---|
| Độ trễ DNS (ms) | Không qua OGK | 0,37 | 0,47 | 200 |
| Độ trễ DNS (ms) | Qua OGK, được phép | 0,86 | 1,06 | 200 |
| Độ trễ DNS (ms) | Qua OGK, bị chặn | 0,36 | 0,43 | 120 |
| Độ trễ áp dụng chính sách (ms) | Từ web tới máy trẻ | 160 | 197 | 30 |

![Hình 6.2. Phân bố độ trễ DNS. Chấm mờ là từng mẫu, chấm đậm là p50, vạch đứng là p95.](../anh/bieu-do-dns.png "5")

Về tài nguyên, dịch vụ dùng trung bình 0,47% CPU lúc rảnh và 2,13% lúc cao điểm (60 mẫu mỗi trạng thái), với bộ nhớ lớn nhất 49,5 MB. Chương trình khay dùng tối đa 77,8 MB. Phương pháp đo được mô tả ở phụ lục M4.

## 6.4. Khả năng chống vượt rào
Mười kỹ thuật vượt rào đã được thử nghiệm và bốn kỹ thuật chưa thử (Bảng 6.4). Các kỹ thuật cần quyền quản trị đều thất bại với điều kiện trẻ dùng tài khoản thường. Kỹ thuật thành công duy nhất trong số đã thử là truy cập trực tiếp bằng địa chỉ IP, phù hợp với giới hạn lý thuyết nêu ở Mục 2.1.

Bảng 6.4. Kết quả thử nghiệm các kỹ thuật vượt rào

| Kết quả | Kỹ thuật |
|---|---|
| Chặn được, đã thử thật | Đổi DNS, hỏi DNS ngoài, DoT, DoH của Cloudflare, Google, Quad9; dừng hoặc giết dịch vụ; tắt khay; xóa luật tường lửa; sửa hosts; chỉnh đồng hồ; đổi tên ứng dụng |
| **Lách được**, đã thử thật | Vào bằng địa chỉ IP |
| **Chưa thử** | VPN và proxy công cộng, Safe Mode, USB khởi động, tài khoản Windows khác |

## 6.5. Khả năng chịu lỗi
Bảng 6.5 cho thấy chính sách tiếp tục có hiệu lực trong cả ba kịch bản sự cố. Trong thời gian dịch vụ bị kết thúc và chưa khởi động lại, máy không phân giải được tên miền mới, vì DNS của máy trỏ về dịch vụ.

Bảng 6.5. Hành vi và thời gian phục hồi khi có sự cố

| Kịch bản | Số lần | Hành vi quan sát được | Thời gian phục hồi |
|---|---|---|---|
| Tác tử bị kết thúc | 5 | Windows khởi động lại dịch vụ, bộ lọc hoạt động trở lại | 1,58 đến 5,43 giây |
| Mất mạng 20 giây | 3 | Tên miền bị cấm vẫn bị chặn | 0,55 đến 0,60 giây |
| Máy chủ ngừng | 3 | Bộ lọc vẫn hoạt động, tự kết nối lại | 5,07 đến 9,19 giây |
| Lùi đồng hồ 3 giờ | – | Thời gian đã dùng giữ nguyên 102 phút, còn lại 48 phút; có ghi nhật ký | Không áp dụng |

## 6.6. Thảo luận
**Lỗi chỉ phát hiện trên hệ thống thật.** Một số lỗi không bộc lộ qua kiểm thử tự động ban đầu mà chỉ xuất hiện khi chạy trên Windows (Bảng 6.6). Điều này cho thấy lớp giả lập hữu ích cho phần tính toán nhưng không thay thế được thử nghiệm hệ thống.

Bảng 6.6. Một số lỗi tiêu biểu và cách khắc phục

| Hiện tượng | Nguyên nhân | Khắc phục |
|---|---|---|
| Trang bị chặn nhưng không hiện lý do, sau đó khay ngừng hoạt động | Trùng tên tham số khi mở cửa sổ; một cửa sổ lỗi làm dừng vòng xử lý | Cô lập lỗi từng cửa sổ; bổ sung kiểm thử theo đúng đường từ dịch vụ tới cửa sổ |
| Cửa sổ lý do chiếm bàn phím khi trẻ đang gõ | Trang hợp lệ có nhúng tên miền bị chặn | Cửa sổ tự bật không nhận tiêu điểm; tỉ lệ chiếm bàn phím giảm từ 8/8 xuống 0/8 |
| Bộ nhớ khay tăng khoảng 2,3 MB mỗi cửa sổ | Thư viện giao diện giữ tham chiếu tới cửa sổ đã đóng | Giải phóng tham chiếu; phát hiện khi đo qua 60 cửa sổ |
| Trang hợp lệ thỉnh thoảng báo lỗi mạng | Mất một gói UDP là báo lỗi ngay | Gửi lại truy vấn một lần |

**Giới hạn của thực nghiệm.** Kết quả cần được diễn giải cùng bốn giới hạn. (1) Phần lớn tên miền kiểm thử đã có trong bảng phân loại, nên tỉ lệ 50/50 xác nhận bộ lọc hoạt động đúng chứ không phản ánh độ bao phủ ngoài thực tế. (2) Máy chủ và máy ảo nằm trên cùng một máy vật lý, nên độ trễ áp dụng chính sách qua mạng thật sẽ lớn hơn. (3) Các công cụ phát triển chạy trên máy vật lý trong khi đo, và ở các lần đo khác nhau trung vị độ trễ DNS qua OGK dao động từ 0,86 đến 1,30 ms. (4) Hệ thống chỉ được thử trên một cấu hình Windows 11.

# Chương 7. Kết luận

## 7.1. Kết quả đạt được
Đồ án đã xây dựng một hệ thống hoàn chỉnh gồm tác tử, máy chủ và giao diện web, đáp ứng phần lớn yêu cầu bắt buộc của đề bài. Kết quả cho thấy có thể quản lý thời gian sử dụng máy của trẻ mà không cần giám sát ngầm: lọc ở tầng DNS chặn được các trang theo danh sách mà không đọc nội dung, và việc đặt quyết định trên máy trẻ giúp chính sách duy trì hiệu lực khi mất kết nối. Hệ thống không chống được mọi kỹ thuật vượt rào. Giới hạn này được chấp nhận và công bố rõ ràng, vì mục đích của công cụ là hỗ trợ sự thống nhất giữa phụ huynh và trẻ.

## 7.2. Hạn chế và hướng phát triển
Bảng 7.1. Hạn chế và hướng phát triển

| Hạn chế | Hướng phát triển |
|---|---|
| Không chặn được truy cập bằng địa chỉ IP | Bộ lọc WFP kiểm tra tên miền trong gói mở đầu TLS (SNI) |
| Không chặn được VPN và máy chủ DoH ngoài danh sách | Chặn ứng dụng VPN theo mã băm; cập nhật danh sách DoH |
| Bảng phân loại nhỏ (224 mục), do AI phân loại và chưa được rà soát thủ công | Rà soát thủ công; tiếp nhận góp ý của phụ huynh |
| Trò chơi trên web không tính vào hạn mức của nhóm | Tiện ích trình duyệt, cần cân nhắc quyền riêng tư |
| Khi tắt máy, Windows từ chối lệnh khôi phục DNS | Tác vụ kiểm tra lúc khởi động, độc lập với dịch vụ |
| Chưa có xác thực hai yếu tố và chức năng xóa tài khoản | Bổ sung TOTP và chức năng xóa tài khoản |
| Chưa đo sai số đếm thời gian; chưa thử VPN, Safe Mode, USB, tài khoản khác, điện thoại thật | Hoàn thành các phép thử còn thiếu |

## 7.3. Phân công và tự đánh giá đóng góp
Bảng 7.2. Phân công công việc và tỉ lệ đóng góp

| Thành viên | Công việc | Đóng góp |
|---|---|---|
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |

## 7.4. Khai báo sử dụng trí tuệ nhân tạo
Nhóm sử dụng Claude Code trong toàn bộ quá trình. AI viết phần lớn mã nguồn, kiểm thử và bản nháp các tài liệu, bao gồm báo cáo này. Sinh viên lựa chọn hướng thực hiện, chốt hoặc duyệt các quyết định và kiểm tra sản phẩm trên máy ảo. Một số quyết định kỹ thuật vẫn là lựa chọn tạm thời của AI và chờ sinh viên xác nhận. Tệp `AI_USAGE.md` ghi chi tiết từng phần, gồm cả các lỗi do AI gây ra và cách kiểm chứng; tệp `QUYET_DINH.md` ghi người chốt từng quyết định.

# Tài liệu tham khảo
1. P. Mockapetris, "Domain names - Concepts and facilities," RFC 1034, IETF, Nov. 1987.
2. P. Mockapetris, "Domain names - Implementation and specification," RFC 1035, IETF, Nov. 1987.
3. Z. Hu, L. Zhu, J. Heidemann, A. Mankin, D. Wessels, and P. Hoffman, "Specification for DNS over Transport Layer Security (TLS)," RFC 7858, IETF, May 2016.
4. P. Hoffman and P. McManus, "DNS queries over HTTPS (DoH)," RFC 8484, IETF, Oct. 2018.
5. Google, "Lock SafeSearch for accounts, devices & networks you manage." [Trực tuyến]. https://support.google.com/websearch/answer/186669. Truy cập: 25/12/2026.
6. Microsoft, "Windows Filtering Platform." [Trực tuyến]. https://learn.microsoft.com/en-us/windows/win32/fwp/windows-filtering-platform-start-page. Truy cập: 25/12/2026.
7. Microsoft, "Interactive services." [Trực tuyến]. https://learn.microsoft.com/en-us/windows/win32/services/interactive-services. Truy cập: 25/12/2026.
8. Microsoft, "Named pipes." [Trực tuyến]. https://learn.microsoft.com/en-us/windows/win32/ipc/named-pipes. Truy cập: 25/12/2026.
9. H. Krawczyk, M. Bellare, and R. Canetti, "HMAC: Keyed-hashing for message authentication," RFC 2104, IETF, Feb. 1997.
10. E. Rescorla, "The Transport Layer Security (TLS) protocol version 1.3," RFC 8446, IETF, Aug. 2018.
11. M. Dworkin, "Recommendation for block cipher modes of operation: Galois/Counter Mode (GCM) and GMAC," NIST SP 800-38D, Nov. 2007.
12. A. Biryukov, D. Dinu, D. Khovratovich, and S. Josefsson, "Argon2 memory-hard function for password hashing and proof-of-work applications," RFC 9106, IETF, Sep. 2021.
13. Python Software Foundation, "time - Time access and conversions." [Trực tuyến]. https://docs.python.org/3/library/time.html. Truy cập: 25/12/2026.
14. I. Fette and A. Melnikov, "The WebSocket protocol," RFC 6455, IETF, Dec. 2011.
15. OWASP, "Application Security Verification Standard 4.0.3." [Trực tuyến]. https://owasp.org/www-project-application-security-verification-standard/.
16. A. Shostack, *Threat Modeling: Designing for Security*. Indianapolis, IN, USA: Wiley, 2014.
17. Trường Đại học Tiền Giang, "Tài liệu quán triệt nội dung cơ bản của Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15." [Trực tuyến]. https://www.tgu.edu.vn/upload/files/Tailieu-gioithieu-LuatBaovedulieucanhan.pdf.
18. PwC Việt Nam, "Quy định mới về bảo vệ dữ liệu cá nhân (Nghị định 356/2025/NĐ-CP)," 28/01/2026. [Trực tuyến]. https://www.pwc.com/vn/vn/publications/legal-news-brief/20260128-new-rules-personal-data-protection.html.
19. Quốc hội, "Luật Trẻ em," số 102/2016/QH13, 2016. [Trực tuyến]. https://hoatieu.vn/phap-luat/luat-tre-em-so-102-2016-qh13-110797.
20. Quốc hội, "Luật An ninh mạng," số 116/2025/QH15, 2025. [Trực tuyến]. https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Luat-An-ninh-mang-2025-so-116-2025-QH15-666020.aspx.

