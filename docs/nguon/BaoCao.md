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

OGK (OpenGuard Kids) là ứng dụng giúp cha mẹ quản lý việc dùng máy tính Windows của con từ 6 đến 11 tuổi. Nhóm làm theo hướng đồng hành, không theo dõi lén: trẻ luôn thấy phần mềm đang chạy, biết vì sao mình bị chặn, xem được cùng số liệu với cha mẹ và gửi được yêu cầu khi cần thêm giờ.

Hệ thống có ba phần: một dịch vụ Windows kèm biểu tượng khay trên máy của trẻ, một máy chủ FastAPI và một trang web cho cả gia đình. Trang web bị chặn ở tầng DNS bằng một proxy chạy ngay trên máy trẻ, ứng dụng được nhận ra bằng mã SHA-256, còn thời gian dùng máy được đếm bằng đồng hồ đơn điệu và đối chiếu với giờ máy chủ. Chính sách có số phiên bản, có mã xác thực HMAC và được lưu sẵn trên máy trẻ, nên mất mạng vẫn có hiệu lực.

Khi thử trên Windows 11, bộ lọc chặn đúng 50/50 tên miền cần chặn và không chặn nhầm trang nào trong 20 trang giáo dục. Proxy làm mỗi truy vấn DNS chậm thêm khoảng 0,5 ms. Cha mẹ đổi chính sách trên web thì 95% số lần máy trẻ áp dụng trong vòng 197 ms, trong khi đề cho phép 60 giây. Lùi đồng hồ Windows 3 giờ không giúp trẻ có thêm phút nào. Toàn bộ 508 test tự động đều đạt trên Windows 11.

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
Học sinh tiểu học bây giờ cần máy tính để học, nhưng cũng dễ dùng quá giờ hoặc vào những trang không hợp tuổi. Phần lớn công cụ dành cho cha mẹ có chung một điểm yếu. Loại chỉ chặn thì trẻ thấy trang không mở được mà không biết đó là quy định của gia đình hay máy bị lỗi. Loại âm thầm ghi lại mọi thứ thì xâm phạm sự riêng tư của trẻ, và nếu bị cài lên máy người lớn thì thành phần mềm theo dõi trái phép.

Nhóm muốn làm một công cụ khác: vẫn giữ được giờ giấc và chặn được nội dung không phù hợp, nhưng việc gì phần mềm làm trẻ cũng thấy và hiểu được lý do, và chỉ thu thập đúng phần dữ liệu cần dùng.

## 1.2. Mục tiêu
Đồ án có bốn mục tiêu:

1. Thiết kế một hệ thống client–server gồm tác tử (agent) trên máy trẻ, máy chủ (server) và trang web, cùng giao thức đồng bộ chính sách và sự kiện giữa chúng.
2. Kiểm soát truy cập ở hai tầng trên Windows: tầng phân giải tên miền và tầng tiến trình.
3. Giữ chính sách luôn có hiệu lực khi mất mạng, khi máy chủ ngừng và khi đồng hồ Windows bị chỉnh.
4. Đo và thử nghiệm để biết hệ thống lọc đúng tới đâu, nặng bao nhiêu, phục hồi nhanh chậm thế nào và chống lách ra sao.

Bảng 1.1 cho biết mỗi mục tiêu học tập của môn học được trình bày ở đâu.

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
OGK dùng cho máy Windows 10 và 11 (64 bit) của trẻ từ 6 đến 11 tuổi, trong gia đình hoặc phòng thí nghiệm. OGK lọc theo tên miền, không giải mã HTTPS, không đọc nội dung trang web, tài liệu hay tin nhắn ở ứng dụng khác.

## 1.4. Cách thực hiện
Nhóm đi theo năm bước. Đầu tiên là tách đề bài thành từng yêu cầu kèm cách nghiệm thu. Sau đó dựng giao diện bằng dữ liệu giả để xem luồng sử dụng có hợp lý không. Phần tính toán được viết trước và tách khỏi Windows để dễ kiểm thử, rồi mới tới phần gọi Windows. Bước bốn là viết test tự động và thử trên máy ảo. Cuối cùng là đo đạc. Công cụ AI được dùng trong quá trình này và được khai báo ở Mục 7.4.

## 1.5. Bố cục báo cáo
Chương 2 tóm tắt lý thuyết cần dùng. Chương 3 trình bày thiết kế, Chương 4 trình bày cách làm từng chức năng, Chương 5 nói về bảo mật và quyền riêng tư. Chương 6 là kết quả thử nghiệm, Chương 7 là kết luận. Phần kỹ thuật mạng từ M1 đến M6 nằm trong phụ lục `BaoCaoKyThuatMang.pdf`.

# Chương 2. Cơ sở lý thuyết

## 2.1. Phân giải tên miền và chặn web ở tầng DNS
Muốn mở một trang web, trình duyệt phải đổi tên miền thành địa chỉ IP trước. Câu hỏi này đi qua *stub resolver* của hệ điều hành rồi tới máy chủ DNS đã cấu hình ở cổng 53 [1], [2]. Nếu câu trả lời mang mã 3 (NXDOMAIN, "không có tên này") thì trình duyệt không có địa chỉ để kết nối, nên không có kết nối TCP hay TLS nào tới trang đó.

Vì vậy, nếu đặt máy chủ DNS là một proxy chạy ngay trên máy, proxy đó quyết định được từng tên miền: cho qua, chuyển tiếp hay từ chối. Trang HTTPS cũng chặn được, vì việc chặn xảy ra trước khi có kênh mã hóa. Đổi lại, proxy chỉ thấy tên miền, và kết nối nào không cần hỏi tên thì không đi qua nó.

DNS truyền thống không mã hóa. DNS over TLS dùng cổng riêng 853 [3] nên chặn được theo cổng. DNS over HTTPS thì đi lẫn trong HTTPS thông thường [4], nên phải dựa vào danh sách các máy chủ đã biết.

DNS còn dùng được để bật tìm kiếm an toàn. Google hướng dẫn trỏ các tên miền của mình về `forcesafesearch.google.com` để khóa SafeSearch cho cả mạng [5].

## 2.2. Các phương án chặn truy cập web
Bảng 2.1 so sánh bốn phương án mà đề bài nêu. Bản so sánh đầy đủ theo năm tiêu chí nằm ở phụ lục M2.

Bảng 2.1. So sánh các phương án chặn truy cập web

| Phương án | Ưu điểm | Nhược điểm |
|---|---|---|
| Tệp hosts | Đơn giản, gần như không tốn tài nguyên | Không chặn được cả nhóm tên miền con; DoH bỏ qua tệp này |
| **DNS proxy cục bộ** | Chặn được trang HTTPS mà không giải mã; chỉ thấy tên miền; nói được lý do chặn | Không lọc theo đường dẫn; không xét kết nối thẳng bằng IP |
| Proxy HTTP(S) | Lọc được theo đường dẫn | Phải cài CA riêng và giải mã nội dung, trái với nguyên tắc tối thiểu dữ liệu |
| Bộ lọc WFP [6] | Khó vượt nhất vì nằm trong nhân hệ điều hành | Tốn nhiều công sức; lọc theo IP dễ chặn nhầm trang dùng chung địa chỉ |

Nhóm chọn DNS proxy cục bộ làm phương án chính, vì nó chặn được trang HTTPS mà không phải đọc nội dung của trẻ. Windows Firewall được dùng thêm để chặn việc hỏi thẳng máy chủ DNS bên ngoài.

## 2.3. Dịch vụ Windows và sự cô lập phiên
Dịch vụ Windows chạy được bằng tài khoản SYSTEM, khởi động trước khi có người đăng nhập, và người dùng thường không tắt được. Nhưng từ Windows Vista, dịch vụ chạy trong phiên 0 và không vẽ được cửa sổ lên màn hình người dùng [7]. Phần mềm nào vừa cần quyền cao vừa cần giao diện thì phải tách thành hai tiến trình, nói chuyện với nhau qua một kênh như named pipe [8].

## 2.4. Toàn vẹn, bí mật và xác thực
HMAC giúp bên nhận phát hiện dữ liệu bị sửa, khi hai bên có chung một khóa bí mật [9]. TLS bảo vệ đường truyền và xác thực máy chủ qua chứng chỉ [10]; ghim chứng chỉ nghĩa là chỉ tin đúng một CA đã biết. AES-GCM vừa mã hóa vừa phát hiện sửa đổi [11]. Argon2id là hàm băm mật khẩu cố ý dùng nhiều bộ nhớ để việc dò mật khẩu trở nên tốn kém [12].

## 2.5. Đo thời gian khi đồng hồ có thể bị chỉnh
Đồng hồ hệ thống chỉnh được, nên không dùng để đếm giờ của trẻ. Đồng hồ đơn điệu thì chỉ tăng và không đổi khi chỉnh giờ, nhưng chỉ cho biết đã trôi qua bao lâu, không cho biết bây giờ là mấy giờ [13]. OGK dùng cả hai nguồn: hỏi máy chủ để biết giờ thật, và dùng đồng hồ đơn điệu để đo khoảng thời gian giữa hai lần hỏi.

# Chương 3. Phân tích và thiết kế hệ thống

## 3.1. Nguyên tắc thiết kế
Đề bài có sáu nguyên tắc bắt buộc. Bảng 3.1 cho thấy mỗi nguyên tắc trở thành thứ gì trong sản phẩm.

Bảng 3.1. Nguyên tắc thiết kế và cách thể hiện

| Nguyên tắc | Thể hiện trong OGK |
|---|---|
| **NT1. Trẻ biết mình đang được hỗ trợ** | Biểu tượng khay hiện ngay trên thanh tác vụ, có lời chào mỗi lần khởi động. Mục "Ứng dụng này ghi nhận gì về em" viết cho học sinh cấp 1. Ba lần liền không hiện được biểu tượng thì dịch vụ tự dừng |
| **NT2. Tối thiểu dữ liệu** | Sự kiện đúng 7 trường, 9 loại. Chỉ ghi tên miền cấp hai, ví dụ `wikipedia.org`, không ghi địa chỉ đầy đủ |
| **NT3. Trẻ có tiếng nói** | Xin thêm giờ và báo chặn nhầm từ khay, từ cửa sổ cảnh báo và từ web. Câu trả lời của cha mẹ hiện lại trên máy trẻ |
| **NT4. Giải thích được** | Khi chặn thì hiện cửa sổ nói lý do và người đặt quy tắc. Khóa máy cũng nói lý do |
| **NT5. Minh bạch hai chiều** | Web của trẻ và web của cha mẹ dùng chung hàm tính số liệu. Trẻ xem được lịch sử thay đổi chính sách |
| **NT6. An toàn ưu tiên tuyệt đối** | Danh sách luôn mở được xét trước mọi quy tắc khác. Khóa máy bằng màn hình khóa của Windows nên không che chức năng khẩn cấp |

Sáu nguyên tắc này ảnh hưởng tới cả những chi tiết nhỏ. Khi mất mạng, cửa sổ xin thêm giờ ghi "Đã lưu, sẽ gửi khi có mạng" chứ không ghi "Đã gửi", vì lúc đó cha mẹ chưa nhận được. Quản trị viên không đặt lại được mật khẩu của phụ huynh, vì làm được việc đó tức là xem được dữ liệu của trẻ; thay vào đó phụ huynh có một mã khôi phục hiện đúng một lần. OGK chỉ lọc và ghi khi trẻ đang dùng máy, để không ghi nhầm hoạt động của người khác.

![Hình 3.1. Cửa sổ xin thêm giờ và báo chặn nhầm trên máy của trẻ.](../anh/khay-xin-gio-bao-nham.png "5.6")

## 3.2. Yêu cầu hệ thống
Bảng 3.2 tóm tắt năm nhóm yêu cầu của đề. Kết quả đối chiếu từng tiêu chí nằm ở Mục 6.2.

Bảng 3.2. Tóm tắt yêu cầu chức năng

| Mã | Nội dung | Tiêu chí chính |
|---|---|---|
| F1 | Quản lý thời gian: hạn mức ngày, lịch tuần 7 × 48, cảnh báo, chống chỉnh đồng hồ | Khóa trong 5 giây khi ngoài lịch; sai số tối đa 30 giây mỗi giờ |
| F2 | Lọc ứng dụng theo SHA-256, lọc web theo tên miền, sáu nhóm phân loại, SafeSearch | Chặn từ 95% trên 50 tên miền; không chặn nhầm 20 trang giáo dục |
| F3 | Ghi sự kiện bảy trường, báo cáo cho cha mẹ và trẻ, xóa dữ liệu | Lưu tối đa 90 ngày |
| F4 | Cấu hình từ xa, chính sách có phiên bản và mã xác thực, nhật ký kiểm toán | Chính sách trong 60 giây; lệnh khẩn trong 5 giây |
| F5 | Xác thực, phân quyền, mã hóa, chống lạm dụng | Phiên 12 giờ; token truy cập 15 phút; khóa 15 phút sau 5 lần sai |

## 3.3. Kiến trúc tổng thể
Hệ thống gồm bốn thành phần (Hình 3.2, Bảng 3.3). Máy trẻ luôn là bên chủ động kết nối tới máy chủ, nên không phải mở cổng nào ra mạng.

![Hình 3.2. Kiến trúc tổng thể của OGK.](../anh/so-do-kien-truc.png)

Bảng 3.3. Thành phần và trách nhiệm

| Thành phần | Trách nhiệm | Quyền |
|---|---|---|
| **Dịch vụ `OGKAgent`** | DNS proxy, đếm giờ, chặn ứng dụng, tường lửa, lưu tạm, nói chuyện với máy chủ | SYSTEM |
| **Khay** | Biểu tượng, cửa sổ, báo chuột phím có hoạt động không, khóa màn hình | Quyền của trẻ |
| **Máy chủ** | Tài khoản, thiết bị, chính sách, sự kiện, báo cáo, nhật ký kiểm toán | Người dùng thường |
| **Giao diện web** | Một trang đăng nhập, ba giao diện: phụ huynh, trẻ, quản trị | Trình duyệt |

Tác tử tách thành dịch vụ và khay vì lý do nêu ở Mục 2.3. Việc cần quyền cao (DNS, tường lửa, tắt tiến trình) do dịch vụ làm, việc cần màn hình do khay làm, hai bên nói chuyện qua named pipe. Nhóm có cân nhắc dùng HTTP trên `127.0.0.1` nhưng bỏ, vì phải mở thêm cổng và phải để token ở nơi trẻ đọc được. Pipe được bảo vệ ba lớp: tên có phần ngẫu nhiên, ACL chỉ cho SYSTEM, quản trị viên và tài khoản của trẻ, và dịch vụ chỉ nhận đúng tiến trình khay do nó mở.

Trong mã nguồn, phần tính toán (`agent/tinh_toan/`) không gọi hàm nào của Windows, nên các quy tắc về hạn mức, lịch, đồng hồ và lọc tên miền kiểm thử được riêng. Phần gọi Windows gom vào `agent/may_windows.py`. Bảng 3.4 liệt kê công nghệ đã chọn.

Bảng 3.4. Công nghệ sử dụng

| Phần | Công nghệ | Lý do chọn |
|---|---|---|
| Máy chủ | FastAPI, Uvicorn | Theo đề bài; phục vụ được HTML, JSON và WebSocket |
| Giao diện web | Jinja2, HTMX | Không cần công cụ dựng JavaScript. React bị loại vì chỉ một màn hình (lịch tuần) cần tương tác phức tạp |
| Cơ sở dữ liệu | SQLite (WAL), SQLAlchemy Core, Alembic | Theo đề bài; không cần máy chủ cơ sở dữ liệu |
| Khay và cửa sổ | pystray, CustomTkinter | Nhẹ. PySide6 bị loại vì tăng khoảng 82 MB |
| Tương tác Windows | pywin32, psutil | Theo đề bài |

## 3.4. Mô hình dữ liệu
Một phụ huynh có nhiều con, một con có nhiều máy (Hình 3.3). Mỗi con có một bộ chính sách, đổi lần nào thì số phiên bản tăng một. Hạn mức tính chung cho mọi máy của con, nếu tính riêng thì có hai máy là được gấp đôi giờ.

![Hình 3.3. Quan hệ giữa các bảng chính. Chữ nhỏ là tên bảng trong cơ sở dữ liệu.](../anh/so-do-du-lieu.png "4.2")

Có hai bảng ghi chép, dùng cho hai việc khác nhau (Bảng 3.5). Bảng `events` ghi việc dùng máy, đúng bảy trường và chín loại của đề. Bảng `audit` ghi ai đã đổi gì, và cả những việc không thuộc chín loại trên như chỉnh đồng hồ, tắt khay, gỡ cài đặt. Nhờ tách riêng, nhóm không phải thêm loại sự kiện ngoài đề. Vì `events` không có mã riêng cho từng dòng, khóa chống trùng được đặt theo lô gửi và lưu ở bảng `batches`.

Bảng 3.5. Hai bảng ghi chép

| Bảng | Ghi gì | Các trường |
|---|---|---|
| `events` | Mở, đóng ứng dụng; hỏi tên miền; bị chặn; cảnh báo; khóa máy; xin mở; được cộng giờ | `ts`, `device_id`, `child_id`, `type`, `subject`, `duration_sec`, `policy_id` |
| `audit` | Đổi chính sách, lệnh khẩn, giao nhiệm vụ, chỉnh đồng hồ, tắt khay, gỡ cài đặt | Người làm, thời điểm, địa chỉ IP, mục, giá trị cũ, giá trị mới |

Trường `subject` chỉ chứa tên ứng dụng hoặc tên miền cấp hai. Loại nào không có hai thứ đó, ví dụ khóa máy, thì để trống.

## 3.5. Giao thức giữa tác tử và máy chủ
Tác tử gọi máy chủ bằng JSON trên HTTPS, từ TLS 1.2 trở lên. Bảng 3.6 liệt kê các điểm cuối.

Bảng 3.6. Các điểm cuối dành cho tác tử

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

**Ghép máy.** Phụ huynh tạo trên web một mã 8 ký tự, dùng một lần trong 10 phút; máy chủ chỉ lưu giá trị băm. Tác tử gửi mã kèm dấu vân thiết bị (SHA-256 của mã cài đặt Windows), nhận về `device_id`, cặp token và khóa xác thực chính sách (Hình 3.4). Ở bước này phụ huynh phải xác nhận đồng ý, và máy chủ lưu lại thời điểm cùng địa chỉ IP. Tài khoản Windows có quyền quản trị thì không được chọn làm tài khoản của trẻ. Lần đầu kết nối, người cài so dấu vân CA ở hai máy để chắc là đúng máy chủ của mình.

![Hình 3.4. Trình tự ghép một thiết bị với một trẻ.](../anh/so-do-ghep-may.png "7.8")

**Token và thu hồi.** Token truy cập sống 15 phút, gồm định danh thiết bị, thời điểm hết hạn và mã HMAC. Token làm mới là 32 byte ngẫu nhiên, máy chủ chỉ lưu giá trị băm. Mọi điểm cuối cần token đều đi qua cùng một hàm kiểm tra (`may_cua_token`, gắn vào FastAPI bằng `Depends`). Hàm này kiểm mã HMAC, kiểm hạn, rồi đọc cột `revoked_at` của thiết bị trong cơ sở dữ liệu. Máy đã gỡ nhận mã 410 ngay ở lời gọi kế tiếp, dù token còn hạn; xin token mới cũng bị từ chối. Nhận mã 410 thì tác tử tự xóa dữ liệu trên máy trẻ.

**Nhịp tim và lệnh khẩn.** Cứ 60 giây, tác tử báo trạng thái, số giây đã dùng và phiên bản chính sách. Máy chủ trả lời giờ hiện tại, phiên bản mới nhất và trạng thái mong muốn. Lệch phiên bản thì tác tử tải chính sách mới. Với lệnh khẩn, máy chủ báo qua WebSocket [14] để tác tử thực hiện nhịp tim ngay (Hình 3.5).

![Hình 3.5. Trình tự từ khi phụ huynh đổi chính sách đến khi máy trẻ áp dụng.](../anh/so-do-doi-luat.png "6.6")

WebSocket chỉ báo "có thay đổi", không mang nội dung lệnh. Nhờ vậy chỉ có một đường xử lý duy nhất, và khi WebSocket đứt thì nhịp tim vẫn chuyển được lệnh. Máy chủ cũng gửi trạng thái cần đạt chứ không gửi chuỗi lệnh, nên mất một nhịp hay nhận hai lần thì kết quả vẫn đúng.

**Chính sách có phiên bản và mã xác thực.** Chính sách là một chuỗi JSON kèm mã HMAC-SHA256, mỗi máy một khóa. Tác tử từ chối nếu mã sai, nếu là chính sách của máy khác, hoặc nếu phiên bản thấp hơn bản đang dùng. Điều kiện cuối chặn việc gửi lại một chính sách cũ dễ dãi hơn.

**Khi mất mạng.** Tác tử vẫn áp chính sách đã lưu, vẫn đếm giờ và xếp sự kiện vào hàng đợi. Có mạng lại thì gửi theo lô, mỗi lô tối đa 500 mục và có một khóa chống trùng. Khóa được ghi xuống đĩa trước khi gửi, nên gửi lại sau sự cố vẫn là khóa cũ và máy chủ không ghi hai lần.

**Khi mất liên lạc nhiều ngày.** Đề yêu cầu chọn giữa fail-open và fail-closed.

> **Lựa chọn của nhóm:** giữ chính sách cũ (fail-closed); riêng lệnh "Khóa ngay" tự hết hiệu lực sau 7 ngày.

Nếu mất mạng là hết quy tắc thì trẻ chỉ cần rút dây mạng. Còn nếu giữ cả lệnh "Khóa ngay" thì máy chủ hỏng sẽ làm máy của trẻ bị khóa mãi, trong khi hạn mức và lịch tuần vẫn cho dùng mỗi ngày.

# Chương 4. Hiện thực hệ thống

## 4.1. Đo thời gian sử dụng
Mỗi giây dịch vụ kiểm tra một lần. Gọi Δt là khoảng thời gian giữa hai lần kiểm tra, đo bằng đồng hồ đơn điệu. Δt được cộng vào thời gian đã dùng khi có đủ ba điều kiện: màn hình của trẻ không bị khóa, trẻ có chạm chuột hoặc bàn phím trong 5 phút gần nhất, và Δt không quá 5 giây. Điều kiện cuối để loại khoảng thời gian máy ngủ.

Để biết bây giờ là mấy giờ, OGK dùng *giờ tin cậy*: giờ máy chủ ở nhịp tim gần nhất cộng với thời gian đơn điệu đã trôi qua. Khi dịch vụ đang chạy thì đồng hồ Windows không được dùng tới; nếu nó lệch thêm quá 60 giây so với dự tính thì OGK ghi vào nhật ký. Giờ tin cậy và số giây đã dùng được ghi xuống đĩa mỗi 5 giây, nên tắt máy đột ngột cũng chỉ mất tối đa vài giây. Nếu bật máy lúc không có mạng, OGK lấy mốc muộn hơn giữa giờ đã lưu và giờ Windows. Phân tích chi tiết ở phụ lục M6.

## 4.2. Hạn mức, lịch tuần và cảnh báo
Phụ huynh đặt hạn mức riêng cho ngày thường và cuối tuần, cùng lịch tuần dạng ma trận 7 × 48, mỗi ô 30 phút (Hình 4.1). Mặc định cho trẻ 6 đến 11 tuổi là 60 phút ngày thường và 90 phút cuối tuần. Trẻ được báo trước khi còn 10, 5 và 1 phút. Phút cuối là 60 giây ân hạn có đồng hồ đếm ngược (Hình 4.2).

![Hình 4.1. Trang đặt hạn mức và lịch tuần. Dữ liệu mẫu: phụ huynh đã đổi hạn mức khác với mức mặc định.](../anh/web-gio-dung.png "7.2")

![Hình 4.2. Cảnh báo còn 10 phút, 5 phút và đếm ngược 60 giây trên Windows, ở chế độ xem thử.](../anh/khay-canh-bao-dem-nguoc.png "5.4")

Nếu trẻ đăng nhập lúc ngoài giờ, OGK tính 5 giây từ khi màn hình nền hiện ra. Biểu tượng khay lên kịp thì trẻ thấy lý do rồi máy khóa. Khay chưa lên kịp thì dịch vụ tự khóa, và lần đăng nhập sau trẻ sẽ thấy lý do.

Có lúc nhiều quy tắc cùng tác động, nên nhóm quy định rõ quy tắc nào thắng (Bảng 4.1). Ngoài hạn mức chung, mỗi nhóm nội dung có thể có hạn mức riêng, ví dụ trò chơi 45 phút mỗi ngày. Nhóm nào hết giờ thì ứng dụng của nhóm đó đóng sau 30 giây, và tên miền cùng nhóm bị chặn tới hết ngày.

Bảng 4.1. Thứ tự ưu tiên giữa các quy tắc

| Tình huống | Kết quả |
|---|---|
| Phụ huynh bấm Khóa ngay | Thắng mọi quy tắc khác, không có ân hạn |
| Phụ huynh bấm +15 phút khi đã hết giờ hoặc ngoài lịch | Tính từ lúc bấm, trẻ được đủ 15 phút |
| Bấm +15 phút lúc 20:25, giờ nghỉ 20:30 | Giờ nghỉ lùi tới 20:45 |
| Bấm +15 phút lúc 18:00 | Hạn mức tăng, giờ nghỉ vẫn 20:30 |

## 4.3. Kiểm soát ứng dụng và truy cập web
**Ứng dụng.** Mỗi giây dịch vụ xem các tiến trình của trẻ, tính SHA-256 của tệp chạy và so với danh sách. Mã băm không phụ thuộc tên tệp, nên đổi tên ứng dụng không giúp nó thoát khỏi danh sách chặn. Ngược lại, ứng dụng tự cập nhật thì mã băm đổi nhưng tên tệp còn trùng, khi đó quy tắc cũ được giữ. Ứng dụng bị chặn từ trước sẽ đóng ngay khi mở. Ứng dụng đang mở mà vừa bị chặn thì trẻ có 30 giây để lưu bài.

**Tên miền.** DNS proxy nghe ở `127.0.0.1:53` và `[::1]:53`, cả UDP lẫn TCP. Chặn một tên miền là chặn luôn các tên miền con. Danh sách luôn mở (cổng thông tin trường học, Tổng đài 111, dịch vụ khẩn cấp) được xét trước mọi quy tắc khác. Tên bị chặn thì proxy trả NXDOMAIN, tên hợp lệ thì hỏi tiếp máy chủ DNS sẵn có của mạng (Hình 4.3).

![Hình 4.3. Đường đi của một truy vấn DNS khi trẻ mở trang web.](../anh/so-do-goi-tin.png "6.4")

Trình duyệt gặp NXDOMAIN thì báo như lỗi mạng, trẻ nhìn vào không hiểu vì sao. Muốn chèn trang thông báo vào kết nối HTTPS thì phải cài CA riêng lên máy trẻ, việc này nhóm không muốn làm. Vì vậy lý do chặn được hiện bằng một cửa sổ riêng của OGK (Hình 4.4).

![Hình 4.4. Trẻ mở trang bị chặn: cửa sổ ở góc phải nêu lý do và người đặt quy tắc.](../anh/khay-trang-bi-chan.png "6")

**Phân loại.** Bảng `phan_loai.csv` có 224 mục thuộc năm nhóm. Tên miền không có trong bảng được xếp vào nhóm thứ sáu, "chưa phân loại" (Bảng 4.2). Nhóm này được cho qua và ghi lại để phụ huynh xem, vì nếu chặn hết những trang chưa biết thì trẻ gần như không dùng web được. Phụ huynh có thể tự thêm hoặc bỏ trang trong từng nhóm.

Bảng 4.2. Bảng phân loại và chính sách mặc định

| Nhóm | Số mục | Mặc định cho trẻ 6 đến 11 tuổi |
|---|---|---|
| Giáo dục | 91 | Cho phép |
| Giải trí | 42 | Cho phép |
| Trò chơi | 40 | Cho phép |
| Mạng xã hội | 41 | Chặn |
| Không phù hợp lứa tuổi | 10 | Chặn |
| Chưa phân loại | Mọi tên miền còn lại | Cho qua, có ghi lại để phụ huynh thấy |

**SafeSearch và DNS mã hóa.** Khi trẻ hỏi tên miền của Google, Bing, YouTube hoặc DuckDuckGo, proxy trả về địa chỉ của bản tìm kiếm an toàn. Để trẻ không hỏi thẳng DNS bên ngoài, OGK đặt bốn luật Windows Firewall chỉ áp cho tài khoản của trẻ: chặn cổng 53 và 853 ra ngoài, và chặn HTTPS tới 26 địa chỉ DNS công cộng. Bốn luật này do dịch vụ (quyền SYSTEM) đặt và chỉ được gỡ khi chính dịch vụ dừng. Trẻ dùng tài khoản thường nên không xóa được luật, cũng không dừng được dịch vụ. Nếu luật bị mất vì lý do khác, dịch vụ kiểm tra mỗi phút và đặt lại.

## 4.4. Giao diện web và báo cáo
Phụ huynh xem được biểu đồ thời gian theo ngày và tuần, mười ứng dụng và mười trang web dùng nhiều nhất, số lần bị chặn và các yêu cầu của con. Báo cáo bảy ngày xuất được ra CSV. Trang "Hôm nay" của trẻ dùng chung hàm tính với trang của phụ huynh nhưng viết bằng câu ngắn, có hình (Hình 4.5), nên số liệu hai bên luôn khớp nhau. Giao diện dùng được trên màn hình điện thoại (Hình 4.6).

![Hình 4.5. Trang Báo cáo của phụ huynh (trái) và trang Hôm nay của trẻ (phải). Dữ liệu mẫu.](../anh/web-hai-ben-cung-so-lieu.png "8")

![Hình 4.6. Giao diện ở khổ điện thoại 390 điểm ảnh. Từ trái: Hôm nay của trẻ, Tổng quan và Báo cáo của phụ huynh. Dữ liệu mẫu.](../anh/web-dien-thoai.png "7.8")

Dữ liệu tự xóa sau 90 ngày, cả trên máy chủ lẫn trên máy trẻ. Nút "Xóa toàn bộ dữ liệu của con tôi" xóa lịch sử đồng thời ở hai nơi. Có một ngoại lệ nhóm cố ý giữ: số giây đã dùng trong ngày còn lại tới hết ngày. Nếu xóa cả số này thì xóa dữ liệu sẽ thành cách để có thêm giờ. Sang ngày mới thì số này cũng bị xóa.

## 4.5. Nhắn tin, nhiệm vụ và nghỉ mắt
Các chức năng này nhằm để cha mẹ và con nói chuyện với nhau, thay vì chỉ có khóa và mở.

- **Nhắn tin hai chiều.** Cha mẹ và con nhắn cho nhau ngay trong OGK, gửi được ảnh có sẵn, ảnh chụp và giọng nói tối đa một phút. OGK chỉ giữ những gì hai bên tự gửi. Nơi chụp và máy chụp ghi trong ảnh bị xóa trước khi lưu.
- **Nhiệm vụ thưởng giờ.** Cha mẹ giao việc, con làm xong thì báo và có thể kèm ảnh. Cha mẹ xem rồi mới cộng giờ. Việc giao và thưởng đều vào nhật ký.
- **Nghỉ mắt.** Dùng máy liền 20 phút thì OGK nhắc nhìn xa 20 giây.
- **Tạm nghỉ kiểm soát.** Cha mẹ cho con dùng tự do trong hai giờ, hết giờ thì quy tắc tự có lại.

## 4.6. Kiểm toán và gỡ cài đặt
Mỗi lần đổi chính sách, bảng `audit` ghi người đổi, thời điểm, địa chỉ IP, giá trị cũ và mới. Trẻ xem được phần của mình.

Gỡ cài đặt cần mật khẩu phụ huynh, do máy chủ kiểm tra qua TLS. Nhóm không lưu giá trị băm của mật khẩu trên máy trẻ, vì ai lấy được tệp đó có thể ngồi dò mật khẩu mà không cần mạng. Trường hợp máy chủ không còn nữa, người có quyền quản trị Windows vẫn gỡ được bằng một tùy chọn riêng.

# Chương 5. Bảo mật và quyền riêng tư

## 5.1. Biện pháp bảo mật
Bảng 5.1 đối chiếu yêu cầu F5 với cách nhóm làm. Checklist theo OWASP ASVS [15] nằm trong `THREATMODEL.md`.

Bảng 5.1. Biện pháp bảo mật theo yêu cầu F5

| Hạng mục | Cách làm |
|---|---|
| Mật khẩu | Argon2id, tối thiểu 10 ký tự. Sai 5 lần thì khóa 15 phút, khởi động lại máy chủ vẫn còn khóa. Mỗi IP tối đa 30 lần gõ trong 5 phút |
| Xác thực hai yếu tố | TOTP cho phụ huynh, tự chọn bật. Một mã không dùng được hai lần |
| Phiên | Cookie HttpOnly, Secure, SameSite=Lax, tên có tiền tố `__Host-`, sống 12 giờ. Đăng xuất hủy phiên ở máy chủ. Mã CSRF ở mọi thao tác ghi |
| Kênh truyền | TLS 1.2 trở lên, có HSTS. Tác tử ghim CA, không dùng kho chứng chỉ của Windows |
| Máy | Token truy cập 15 phút, token làm mới; kiểm tra thu hồi ở mọi lời gọi |
| Dữ liệu | AES-256-GCM cho trường nhạy cảm, kể cả tin nhắn và ảnh. Khóa sinh ngẫu nhiên ở lần chạy đầu, nằm trong `.env` ngoài thư mục dự án. Token trên máy trẻ được bảo vệ bằng DPAPI |
| Phân quyền | Ba vai `parent`, `child-view`, `admin` |
| Máy trẻ | Thư mục dữ liệu chỉ SYSTEM và Administrators mở được; không nhận tài khoản quản trị làm tài khoản của trẻ |

## 5.2. Phân quyền và chống IDOR
Lỗi IDOR xảy ra khi hệ thống chỉ ẩn nút trên giao diện mà không kiểm tra dữ liệu là của ai. Trong OGK, câu truy vấn nào liên quan tới một trẻ cũng kèm điều kiện `parent_id` là người đang đăng nhập. Nếu không phải con mình, máy chủ trả lời y như khi trẻ đó không tồn tại, nên người thử không đoán được định danh nào có thật. Test tự động gọi tất cả đường dẫn có định danh bằng tài khoản của phụ huynh khác, của trẻ và của quản trị viên.

Quản trị viên chỉ khóa, mở được tài khoản và xem nhật ký quản trị, không có trang nào xem dữ liệu của trẻ. Máy chủ nên do chính gia đình giữ, vì khóa mã hóa nằm ở đó.

## 5.3. Mô hình mối đe dọa
`THREATMODEL.md` phân tích 17 mối đe dọa theo STRIDE [16]. Hai kịch bản đề bắt buộc phải có được xử lý như sau.

- **Trẻ là người tấn công.** Trẻ có tài khoản Windows thường và ngồi trước máy. Việc nào cần quyền quản trị thì trẻ không làm được: dừng dịch vụ, đổi DNS, xóa luật tường lửa, sửa dữ liệu, chỉnh đồng hồ. Kết quả thử từng cách ở Mục 6.4.
- **Phần mềm bị lạm dụng để theo dõi người lớn.** OGK không có chế độ ẩn, không thu thập nội dung, cho người dùng máy xem cùng số liệu, và tự dừng nếu không hiện được biểu tượng. Ai cài OGK lên máy người khác cũng không giấu được.

## 5.4. Khung pháp lý
Đề bài dẫn Nghị định 13/2023/NĐ-CP. Từ ngày 01/01/2026, Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 có hiệu lực [17] và Nghị định 356/2025/NĐ-CP thay thế Nghị định 13/2023/NĐ-CP [18]. Nhóm theo quy định mới và vẫn giữ bước ghi nhận sự đồng ý như đề yêu cầu. Bảng 5.2 cho thấy mỗi quy định dẫn tới quyết định nào trong mã nguồn.

Bảng 5.2. Quy định pháp lý và quyết định thiết kế

| Quy định | Quyết định trong mã nguồn |
|---|---|
| Chỉ thu thập đúng phạm vi, mục đích cụ thể [17] | Hàm `cap_hai` rút tên miền về cấp hai trước khi ghi; bảng `events` chỉ có 7 cột |
| Lưu trong khoảng thời gian phù hợp với mục đích [17] | Hàm `don_cu` xóa dữ liệu quá 90 ngày, chạy lúc khởi động và mỗi 6 giờ, ở cả hai phía |
| Người đại diện theo pháp luật thay trẻ thực hiện quyền của chủ thể dữ liệu [17] | Trường `dong_y` bắt buộc khi ghép máy; nút xóa dữ liệu của con |
| Ngừng xử lý khi rút lại sự đồng ý [17] | Gỡ máy thì máy chủ trả mã 410, tác tử xóa sạch bộ đệm và thôi ghi |
| Công bố đời sống riêng tư của trẻ từ đủ 07 tuổi cần cả trẻ và người đại diện đồng ý [17] | Không có chức năng chia sẻ; người ngoài gia đình không xem được |
| Trẻ em có quyền bí mật đời sống riêng tư (Điều 21), được bảo vệ trên môi trường mạng (Điều 54) [19] | Không đọc nội dung; Tổng đài 111 không bao giờ bị chặn |
| Luật An ninh mạng số 116/2025/QH15, hiệu lực 01/07/2026, có quy định phòng, chống xâm hại trẻ em trên mạng [20] | Lọc theo độ tuổi, SafeSearch, để cha mẹ đồng hành thay vì cấm hẳn |

Nhóm tra cứu các quy định này qua những nguồn ghi ở [17] đến [20].

# Chương 6. Thực nghiệm và đánh giá

## 6.1. Môi trường và phương pháp
Nhóm thử trên máy ảo Windows 11 Enterprise LTSC (bản 26100), 4 nhân ảo của i7-8750H, 7,9 GB RAM. Máy chủ OGK chạy trên máy vật lý chứa máy ảo này. Các phép thử vượt rào dùng tài khoản của trẻ, không có quyền quản trị. Độ trễ được ghi bằng trung vị (p50) và phân vị 95 (p95), vì chỉ cần vài mẫu chậm bất thường là số trung bình đã sai lệch. Số liệu gốc nằm trong `docs/so-lieu/`.

Bộ tên miền thử nghiệm gồm 50 tên phải chặn: 30 tên miền mạng xã hội, 10 điểm cuối DoH công khai và 10 tên mô phỏng dạng `.example`. Nhóm **không dùng, không truy cập và không đính kèm bất kỳ tên miền nào có nội dung người lớn**, đúng quy định của đề. 37 tên còn lại phải mở được, trong đó có 20 trang giáo dục.

Test tự động chia thành năm lớp (Bảng 6.1). Mười kịch bản tích hợp chạy máy chủ TLS thật với tác tử thật: lệnh khẩn, duyệt yêu cầu, mất mạng rồi gửi bù, khởi động lại máy chủ, gỡ thiết bị, chứng chỉ giả, token hết hạn, chặn ứng dụng, gỡ cài đặt và nhắn tin.

Bảng 6.1. Các lớp kiểm thử

| Lớp | Cách làm | Nội dung |
|---|---|---|
| Đơn vị | Gọi thẳng hàm tính toán, dùng đồng hồ giả lập | Hạn mức, lịch, lọc tên miền, đếm thời gian |
| Web | Gọi máy chủ bằng trình khách kiểm thử, cơ sở dữ liệu tạm | Đăng nhập, CSRF, quyền sở hữu, ảnh và tin nhắn |
| Tích hợp | Máy chủ TLS và tác tử thật, phần Windows giả lập | Mười kịch bản |
| Cửa sổ | Mở cửa sổ thật trong phiên của trẻ trên Windows 11 | Lý do chặn, cảnh báo, xin giờ, ghép máy |
| Thủ công | Thao tác trên máy ảo | Khóa ngay, tự khóa lúc 20:30, khởi động lại |

Kết quả ngày 29/12/2026 trên Windows 11: **508 test đều đạt**, gồm 396 test phần chung và 112 test cửa sổ (Hình 6.1).

![Hình 6.1. Kết quả kiểm thử trên Windows 11 ngày 29/12/2026.](../anh/ket-qua-test-windows.png "6.8")

## 6.2. Mức độ đáp ứng tiêu chí nghiệm thu
Bảng 6.2. Đối chiếu tiêu chí nghiệm thu của đề bài

| Tiêu chí của đề | Kết quả |
|---|---|
| Đặt hạn mức, khóa đúng hạn | Đạt: cảnh báo, đếm ngược 60 giây rồi khóa |
| Ngoài khung giờ, khóa trong 5 giây | Đạt: lịch nghỉ 20:30, nhật ký ghi khóa lúc 20:30:01 |
| Sai số đếm giờ tối đa 30 giây mỗi giờ | Đạt ở phép đo tự động trên Windows 11: chạy 10 phút theo đồng hồ thật, lệch 1 giây |
| Lùi đồng hồ 3 giờ không được thêm giờ | Đạt: đã dùng vẫn 102 phút, còn lại vẫn 48 phút |
| Đổi tên tệp vẫn bị nhận diện | Đạt |
| Chặn từ 95% trong 50 tên miền | Đạt: 50/50 |
| Không chặn nhầm 20 trang giáo dục | Đạt: 0/20 |
| SafeSearch kiểm bằng DNS và trình duyệt | Đạt: tên miền của Google và Bing trỏ đúng về `forcesafesearch.google.com` và `strict.bing.com`; trang kiểm tra của Google và YouTube báo đang lọc |
| Đổi chính sách trong 60 giây | Đạt: p95 là 197 ms |
| Lệnh khẩn trong 5 giây | Đạt: test tự động và thử trực tiếp trên máy ảo |
| Bảng phân loại từ 200 mục | Đạt: 224 mục |
| Từ 15 unit test, 5 kịch bản tích hợp | Đạt: 508 test, 10 kịch bản tích hợp |
| Hai bộ đếm độc lập theo nhóm | Đạt ở test tự động |
| Dùng được trên trình duyệt điện thoại | Đạt ở khổ 390 × 844, đã xem 12 trang |

Các yêu cầu "Nên có" đã làm: hạn mức theo nhóm, xử lý DNS over HTTPS, chống đổi DNS, xuất CSV, gỡ cài đặt bằng mật khẩu phụ huynh. Nhóm làm thêm bốn mục "Có thì tốt": xác thực hai yếu tố, nhiệm vụ thưởng giờ, nhắc nghỉ mắt và tạm nghỉ kiểm soát.

## 6.3. Hiệu năng
Bảng 6.3 và Hình 6.2 là kết quả đo. Có OGK thì trung vị độ trễ DNS tăng 0,49 ms, rất nhỏ so với thời gian tải một trang web. Tên bị chặn được trả lời nhanh hơn tên hợp lệ vì không phải hỏi tiếp ra ngoài.

Bảng 6.3. Kết quả đo hiệu năng

| Đại lượng | Điều kiện | p50 | p95 | Số mẫu |
|---|---|---|---|---|
| Độ trễ DNS (ms) | Không qua OGK | 0,37 | 0,47 | 200 |
| Độ trễ DNS (ms) | Qua OGK, được phép | 0,86 | 1,06 | 200 |
| Độ trễ DNS (ms) | Qua OGK, bị chặn | 0,36 | 0,43 | 120 |
| Độ trễ áp dụng chính sách (ms) | Từ web tới máy trẻ | 160 | 197 | 30 |

![Hình 6.2. Phân bố độ trễ DNS. Chấm mờ là từng mẫu, chấm đậm là p50, vạch đứng là p95.](../anh/bieu-do-dns.png "4.8")

Dịch vụ dùng trung bình 0,47% CPU lúc rảnh và 2,13% lúc cao điểm (60 mẫu mỗi trạng thái), bộ nhớ lớn nhất 49,5 MB. Khay dùng tối đa 77,8 MB. Cách đo được mô tả ở phụ lục M4.

## 6.4. Khả năng chống vượt rào
Đề yêu cầu phân tích ít nhất 7 kỹ thuật, nhóm phân tích 14 và đã thử thật 10 (Bảng 6.4). Mọi phép thử đều chạy bằng tài khoản thường của trẻ. Kỹ thuật nào cần quyền quản trị đều bị Windows từ chối.

Bảng 6.4. Kết quả phân tích các kỹ thuật vượt rào

| Kết quả | Kỹ thuật | Cách xử lý |
|---|---|---|
| Chặn được, đã thử | Đổi DNS thủ công; dừng hoặc tắt dịch vụ; xóa luật tường lửa; sửa tệp hosts; chỉnh đồng hồ | Tài khoản của trẻ không có quyền. Dịch vụ và luật tường lửa thuộc SYSTEM |
| Chặn được, đã thử | Hỏi thẳng DNS ngoài, DNS over TLS, DNS over HTTPS của Cloudflare, Google, Quad9 | Luật tường lửa theo cổng và theo 26 địa chỉ |
| Chặn được, đã thử | Tắt khay; đổi tên ứng dụng bị chặn | Khay được mở lại sau 3,4 giây; ứng dụng nhận theo SHA-256 |
| Chấp nhận rủi ro, đã thử | Vào thẳng bằng địa chỉ IP | Kết nối được, nhưng trình duyệt báo sai chứng chỉ và phần lớn trang không chạy. Chặn theo IP sẽ chặn nhầm trang dùng chung địa chỉ |
| Phân tích, chưa thử | VPN và proxy công cộng | Phụ huynh chặn ứng dụng VPN theo SHA-256 |
| Phân tích, chưa thử | Safe Mode, khởi động từ USB | Đặt mật khẩu BIOS, tắt khởi động từ USB, bật BitLocker |
| Phân tích, chưa thử | Tài khoản Windows khác | Đặt mật khẩu cho các tài khoản còn lại |

## 6.5. Khả năng chịu lỗi
Trong cả ba kịch bản sự cố, chính sách vẫn có hiệu lực (Bảng 6.5).

Bảng 6.5. Hành vi và thời gian phục hồi khi có sự cố

| Kịch bản | Số lần | Hành vi quan sát được | Thời gian phục hồi |
|---|---|---|---|
| Tác tử bị kết thúc | 5 | Windows tự chạy lại dịch vụ, bộ lọc hoạt động trở lại | 1,58 đến 5,43 giây |
| Mất mạng 20 giây | 3 | Tên miền bị cấm vẫn bị chặn | 0,55 đến 0,60 giây |
| Máy chủ ngừng | 3 | Bộ lọc vẫn hoạt động, tự kết nối lại | 5,07 đến 9,19 giây |

## 6.6. Những lỗi rút ra từ thử nghiệm
Một số lỗi chỉ lộ ra khi chạy trên Windows thật, test tự động ban đầu không bắt được (Bảng 6.6). Sau mỗi lỗi, nhóm viết thêm test để nó không quay lại.

Bảng 6.6. Một số lỗi tiêu biểu và cách khắc phục

| Hiện tượng | Nguyên nhân | Cách sửa |
|---|---|---|
| Trang bị chặn nhưng không hiện lý do, sau đó khay ngừng hoạt động | Trùng tên tham số khi mở cửa sổ; một cửa sổ lỗi làm dừng cả vòng xử lý | Cô lập lỗi từng cửa sổ; thêm test đi hết đường từ dịch vụ tới cửa sổ |
| Cửa sổ lý do giành bàn phím khi trẻ đang gõ | Trang hợp lệ có nhúng tên miền bị chặn | Cửa sổ tự bật không nhận bàn phím; số lần bị giành giảm từ 8/8 xuống 0/8 |
| Bộ nhớ của khay tăng khoảng 2,3 MB mỗi cửa sổ | Thư viện giao diện còn giữ cửa sổ đã đóng | Giải phóng tham chiếu; phát hiện khi đo qua 60 cửa sổ |
| Trang hợp lệ thỉnh thoảng báo lỗi mạng | Mất một gói UDP là báo lỗi ngay | Hỏi lại một lần |

# Chương 7. Kết luận

## 7.1. Kết quả đạt được
Nhóm đã làm được một hệ thống chạy thật gồm tác tử Windows, máy chủ và trang web, bám theo các yêu cầu bắt buộc của đề. Qua đồ án, nhóm thấy có thể quản lý giờ dùng máy của trẻ mà không cần theo dõi lén. Lọc ở tầng DNS chặn được trang theo danh sách mà không phải đọc nội dung, còn đặt phần quyết định ngay trên máy trẻ thì mất mạng vẫn giữ được quy tắc.

Điều nhóm học được nhiều nhất là phần nối giữa các tầng: DNS, tường lửa, dịch vụ hệ thống, TLS và đồng hồ. Từng phần riêng lẻ thì không khó, nhưng lỗi thường nằm ở chỗ chúng gặp nhau.

## 7.2. Hướng phát triển
Nếu làm tiếp, nhóm sẽ ưu tiên ba việc:

- **Lọc sâu hơn DNS.** Viết bộ lọc WFP đọc tên miền trong gói mở đầu TLS (SNI), để xử lý cả kết nối đi thẳng bằng IP.
- **Mở rộng bảng phân loại.** Thêm tên miền và nhận góp ý của phụ huynh.
- **Tính giờ trò chơi trên web.** Dùng tiện ích trình duyệt, với điều kiện không thu thập thêm dữ liệu của trẻ.

## 7.3. Phân công và tự đánh giá đóng góp
Bảng 7.1. Phân công công việc và tỉ lệ đóng góp

| Thành viên | Công việc | Đóng góp |
|---|---|---|
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |

## 7.4. Khai báo sử dụng trí tuệ nhân tạo
Nhóm dùng Claude Code trong suốt quá trình làm. AI viết phần lớn mã nguồn, test và bản nháp tài liệu, kể cả báo cáo này. Sinh viên chọn hướng làm, góp ý giao diện, báo lỗi gặp phải và kiểm tra sản phẩm trên máy ảo. Tệp `AI_USAGE.md` ghi từng phần AI đã làm, lỗi do AI gây ra và cách kiểm chứng. Tệp `QUYET_DINH.md` ghi các phương án đã cân nhắc và ai là người chốt.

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

