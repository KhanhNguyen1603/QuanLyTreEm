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

OGK (OpenGuard Kids) là ứng dụng hỗ trợ cha mẹ quản lý việc dùng máy tính Windows của trẻ từ 6 đến 11 tuổi. Sản phẩm là công cụ đồng hành, không phải phần mềm theo dõi lén: trẻ luôn biết OGK đang chạy, biết vì sao mình bị chặn, xem được cùng báo cáo với cha mẹ và gửi được yêu cầu.

Hệ thống theo kiến trúc client–server gồm tác tử trên máy trẻ (dịch vụ Windows và biểu tượng khay), máy chủ FastAPI và bảng điều khiển web. Tác tử lọc web bằng DNS proxy tại 127.0.0.1:53, nhận diện ứng dụng bằng SHA-256, đếm giờ bằng đồng hồ đơn điệu và khóa máy theo hạn mức, lịch tuần. Chính sách có số phiên bản và mã HMAC, vẫn có hiệu lực khi mất mạng.

Kết quả trên Windows 11: chặn đúng 50/50 tên miền kiểm thử, không chặn nhầm trang nào trong 20 trang giáo dục; độ trễ DNS tăng 0,49 ms ở trung vị; đổi chính sách có hiệu lực với p95 là 197 ms; lùi đồng hồ 3 giờ không làm tăng hạn mức; 508 test tự động đều đạt.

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

# Chương 1. Mục tiêu học tập

## 1.1. Bài toán
Trẻ tiểu học cần máy tính để học nhưng dễ dùng quá giờ hoặc vào nội dung không hợp tuổi. Đồ án xây dựng một công cụ giúp cha mẹ đặt giờ dùng máy, lọc ứng dụng và trang web, đồng thời để trẻ thấy và hiểu mọi việc công cụ làm.

## 1.2. Các mục tiêu LO1 đến LO6
Bảng 1.1 cho biết mỗi mục tiêu học tập của đề được đáp ứng ở đâu.

Bảng 1.1. Mục tiêu học tập và phần đáp ứng

| Mục tiêu | Nội dung | Đáp ứng ở |
|---|---|---|
| LO1 | Kiến trúc client–server, đặc tả giao thức đồng bộ cấu hình và sự kiện | Chương 4 |
| LO2 | Kiểm soát truy cập ở tầng DNS và tầng tiến trình trên Windows | Mục 5.2, 6.1, 6.2 |
| LO3 | Phân tích đường vòng, biện pháp đối phó và giới hạn | Mục 6.3 |
| LO4 | Xác thực, mã hóa, phân quyền, kiểm toán, tối thiểu dữ liệu | Mục 5.3, 5.4, 5.5 |
| LO5 | Khung pháp lý Việt Nam trong quyết định thiết kế | Mục 5.6 |
| LO6 | Đo lường, kiểm thử, bảo vệ lựa chọn kỹ thuật | Mục 6.4, 6.5, Chương 7 |

## 1.3. Phạm vi sử dụng
OGK chạy trên Windows 10/11 (x64), dành cho cha mẹ hoặc người giám hộ dùng với con dưới 16 tuổi, trên máy của gia đình và có cho trẻ biết trước. OGK không được dùng để theo dõi người lớn hay cài lên máy của người khác khi chưa có sự đồng ý.

# Chương 2. Triết lý thiết kế bắt buộc: minh bạch với trẻ

## 2.1. Sáu nguyên tắc
Bảng 2.1 trình bày biểu hiện của sáu nguyên tắc bắt buộc trong sản phẩm. Hình 2.1 minh họa NT1 và NT3, Hình 2.2 là màn hình minh bạch của NT1.

Bảng 2.1. Sáu nguyên tắc và biểu hiện trong OGK

| Nguyên tắc | Biểu hiện trong sản phẩm |
|---|---|
| **NT1. Trẻ biết mình đang được hỗ trợ** | Biểu tượng khay luôn hiện khi tác tử chạy. Có thông báo mỗi lần khởi động. Màn hình "Ứng dụng này ghi nhận gì về em" viết cho học sinh cấp 1 |
| **NT2. Tối thiểu dữ liệu** | Chỉ ghi tên ứng dụng, tên miền cấp hai, thời lượng và dấu thời gian. Không lưu URL đầy đủ, tiêu đề cửa sổ, phím gõ, ảnh màn hình |
| **NT3. Trẻ có tiếng nói** | Nút "Xin thêm giờ" và "Báo chặn nhầm" gửi yêu cầu tới phụ huynh. Mọi yêu cầu được ghi nhận, câu trả lời hiện lại trên máy trẻ |
| **NT4. Mọi hành động phải giải thích được** | Khi chặn ứng dụng hoặc trang web, cửa sổ OGK nêu lý do và người đặt ra luật. Khóa máy cũng nêu lý do |
| **NT5. Minh bạch hai chiều** | Trẻ xem cùng bộ báo cáo với phụ huynh và xem được nhật ký thay đổi luật |
| **NT6. An toàn có ưu tiên tuyệt đối** | Cổng thông tin trường học, Tổng đài 111 và dịch vụ khẩn cấp luôn mở, được xét trước mọi luật. Khóa máy dùng màn hình khóa của Windows nên không chặn chức năng khẩn cấp |

![Hình 2.1. Cửa sổ xin thêm giờ và báo chặn nhầm trên máy của trẻ.](../anh/man-xin-gio-bao-nham.jpg "6.7")

![Hình 2.2. Màn hình "Ứng dụng này ghi nhận gì về em".](../anh/man-ghi-nhan.jpg "6.7")

## 2.2. Tuân thủ danh mục cấm
Bảng 2.2. Danh mục cấm của đề và cách tuân thủ

| Điều cấm | Cách OGK tuân thủ |
|---|---|
| Đọc nội dung tin nhắn, email, tài liệu | Không có chức năng này. DNS proxy chỉ thấy tên miền, không giải mã HTTPS |
| Ẩn tiến trình, ẩn dịch vụ, chống gỡ kiểu mã độc | Không có chế độ ẩn. Không hiện được biểu tượng ba lần liền thì tác tử tự dừng. Phụ huynh gỡ được bằng mật khẩu |
| Gửi dữ liệu tới bên thứ ba | Dữ liệu chỉ đi giữa máy trẻ và máy chủ của gia đình. Thư viện và phông chữ của web nằm trong dự án |
| Thử nghiệm trên trẻ em thật hoặc máy người khác | Chỉ thử trên máy của nhóm với tài khoản giả lập |

# Chương 3. Cơ sở lý thuyết

## 3.1. Phân giải tên miền
Trước khi mở một trang web, trình duyệt phải đổi tên miền thành địa chỉ IP. Câu hỏi đi từ trình duyệt tới *stub resolver* của hệ điều hành, rồi tới máy chủ DNS đã cấu hình qua cổng 53 [1], [2]. Phản hồi mang mã 3 (NXDOMAIN) nghĩa là tên không tồn tại; khi đó trình duyệt không có địa chỉ để kết nối. Nếu máy chủ DNS là một proxy chạy ngay trên máy, proxy quyết định được từng tên miền, kể cả với trang HTTPS, vì việc chặn diễn ra trước khi có kênh mã hóa.

DNS over TLS dùng cổng riêng 853 [3] nên chặn được theo cổng. DNS over HTTPS đi lẫn trong lưu lượng HTTPS [4] nên phải chặn theo danh sách máy chủ. DNS cũng dùng được để bật tìm kiếm an toàn, bằng cách trỏ tên miền của Google về `forcesafesearch.google.com` [5].

## 3.2. Dịch vụ Windows và sự cô lập phiên
Dịch vụ chạy bằng tài khoản SYSTEM khởi động trước khi có người đăng nhập và người dùng thường không tắt được. Từ Windows Vista, dịch vụ chạy ở phiên 0 và không hiển thị được cửa sổ cho người dùng [7]. Phần mềm vừa cần đặc quyền vừa cần giao diện phải tách thành hai tiến trình, trao đổi qua một kênh như named pipe [8].

## 3.3. Toàn vẹn, bí mật và xác thực
HMAC cho phép phát hiện dữ liệu bị sửa khi hai bên có chung khóa bí mật [9]. TLS bảo vệ kênh truyền và xác thực máy chủ qua chứng chỉ [10]. AES-GCM vừa mã hóa vừa phát hiện sửa đổi [11]. Argon2id là hàm băm mật khẩu dùng nhiều bộ nhớ để làm chậm việc dò mật khẩu [12].

## 3.4. Đồng hồ đơn điệu
Đồng hồ hệ thống có thể bị chỉnh. Đồng hồ đơn điệu chỉ tăng, không đổi khi chỉnh giờ, nhưng chỉ đo được khoảng thời gian trôi qua chứ không cho biết giờ hiện tại [13]. Vì vậy OGK kết hợp đồng hồ đơn điệu với giờ của máy chủ.

# Chương 4. Kiến trúc hệ thống

## 4.1. Sơ đồ tổng thể
Hình 4.1 là sơ đồ tổng thể. Tác tử luôn là bên khởi tạo kết nối tới máy chủ, nên máy trẻ không mở cổng nào ra mạng.

![Hình 4.1. Kiến trúc tổng thể của OGK.](../anh/so-do-kien-truc.png)

## 4.2. Thành phần và trách nhiệm
Bảng 4.1. Thành phần, trách nhiệm và công nghệ

| Thành phần | Trách nhiệm | Công nghệ |
|---|---|---|
| **Dịch vụ `OGKAgent`** | Áp chính sách, đếm giờ, kiểm soát ứng dụng, DNS proxy, tường lửa, đồng bộ | Python, pywin32, psutil; tài khoản LocalSystem; Windows tự chạy lại khi bị tắt |
| **Khay** | Đồng hồ còn lại, xin thêm giờ, báo chặn nhầm, màn hình minh bạch | pystray, CustomTkinter; quyền của trẻ; nói chuyện với dịch vụ qua named pipe |
| **OGK-Server** | Xác thực, quản lý trẻ và thiết bị, phát hành chính sách, nhận sự kiện, báo cáo, nhật ký kiểm toán | FastAPI, Uvicorn, TLS; SQLite WAL, SQLAlchemy, Alembic; có phân trang và giới hạn tần suất |
| **Dashboard** | Cấu hình từ xa, duyệt yêu cầu, xem báo cáo; trang riêng cho trẻ | Jinja2, HTMX; dùng được trên trình duyệt điện thoại |
| **Kho cục bộ** | Lưu chính sách, bộ đếm, sự kiện chờ gửi | SQLite trong `%ProgramData%\OGKAgent`; chỉ SYSTEM và Administrators truy cập |

## 4.3. Vòng đời và giao thức
Tác tử gọi máy chủ bằng JSON trên HTTPS. Bảng 4.2 liệt kê các điểm cuối.

Bảng 4.2. Các điểm cuối dành cho tác tử

| Lời gọi | Xác thực | Chức năng |
|---|---|---|
| `GET /api/ca` | Không | Lấy chứng chỉ CA để ghim |
| `POST /api/enroll/check` | Mã ghép | Tra trẻ ứng với mã |
| `POST /api/enroll` | Mã ghép | Ghép máy, nhận `device_id`, cặp token và khóa HMAC |
| `POST /api/token` | Refresh token | Lấy access token mới |
| `POST /api/heartbeat` | Access token | Nhịp tim |
| `GET /api/policy` | Access token | Tải chính sách kèm mã HMAC |
| `POST /api/events` | Access token | Gửi lô sự kiện |
| `POST /api/ticket` | Access token | Vé mở web của trẻ, dùng một lần trong 60 giây |
| `POST /api/uninstall` | Access token, mật khẩu phụ huynh | Gỡ cài đặt |
| `WS /api/ws` | Access token | Nhận tín hiệu lệnh khẩn |

**Ghép đôi (enrollment).** Phụ huynh tạo trên dashboard một mã 8 ký tự, có hạn 10 phút, dùng một lần. Tác tử gửi mã kèm dấu vân thiết bị (device fingerprint). Máy chủ trả `device_id` và cặp token (Hình 4.2). Phụ huynh phải bấm xác nhận ở bước này; máy chủ lưu thời điểm và địa chỉ IP làm bằng chứng đồng ý của cha mẹ.

![Hình 4.2. Trình tự ghép đôi một thiết bị với một trẻ.](../anh/so-do-ghep-may.png "8.4")

**Nhịp tim (heartbeat).** Mỗi 60 giây, tác tử gửi trạng thái, hạn mức đã dùng và `policy_version` hiện có. Máy chủ trả giờ của máy chủ, `policy_version` mới nhất và trạng thái cần áp dụng (khóa, số phút được cộng, câu trả lời cho trẻ). Lệch phiên bản thì tác tử gọi `GET /api/policy`.

**Lệnh khẩn qua WebSocket.** Khi phụ huynh bấm khóa ngay, mở khóa hoặc cộng 15 phút, máy chủ gửi tín hiệu qua WebSocket [14] và tác tử thực hiện nhịp tim ngay (Hình 4.3). Tín hiệu không mang nội dung lệnh, nên WebSocket đứt thì nhịp tim định kỳ vẫn chuyển được lệnh, và nhận trùng cũng không sai kết quả.

![Hình 4.3. Trình tự từ khi phụ huynh đổi chính sách đến khi máy trẻ áp dụng.](../anh/so-do-doi-luat.png "7")

**Chế độ ngoại tuyến.** Khi mất mạng, tác tử áp chính sách trong bộ nhớ đệm, tiếp tục đếm giờ và xếp sự kiện vào hàng đợi. Có mạng lại thì gửi theo lô, tối đa 500 sự kiện mỗi lô. Mỗi lô có một khóa chống trùng (idempotency key) ghi xuống đĩa trước khi gửi; máy chủ nhận lại khóa cũ thì bỏ qua, nên sự kiện không bị đếm hai lần.

**Chính sách hết hạn.** Đề yêu cầu chọn fail-open hay fail-closed sau N ngày mất kết nối.

> **Lựa chọn của nhóm:** fail-closed, giữ chính sách cũ. Riêng lệnh "Khóa ngay" tự hết hiệu lực sau N = 7 ngày.

Nếu chọn fail-open, trẻ chỉ cần ngắt mạng đủ lâu là thoát khỏi mọi luật. Nếu giữ cả lệnh "Khóa ngay", máy chủ hỏng sẽ khóa máy của trẻ mãi, trong khi hạn mức và lịch tuần vẫn cho dùng mỗi ngày.

## 4.4. Mô hình dữ liệu
Mô hình hỗ trợ 1 phụ huynh : n trẻ : m thiết bị (Hình 4.4). Mỗi trẻ có một chính sách; hạn mức tính chung cho mọi thiết bị của trẻ.

![Hình 4.4. Quan hệ giữa các bảng chính. Chữ nhỏ là tên bảng trong cơ sở dữ liệu.](../anh/so-do-du-lieu.png "4.4")

Hai bảng ghi chép được tách riêng. Bảng `events` ghi việc sử dụng máy, đúng bảy trường và chín loại của F3. Bảng `audit` ghi thay đổi chính sách và các việc nằm ngoài chín loại đó: chỉnh đồng hồ, tắt khay, gỡ cài đặt.

# Chương 5. Đặc tả chức năng
Mỗi mục dưới đây đối chiếu yêu cầu của đề với cách làm và kết quả nghiệm thu. Ký hiệu mức: BB là BẮT BUỘC, NC là NÊN CÓ, CT là CÓ THÌ TỐT.

## 5.1. F1. Quản lý thời gian sử dụng
Bảng 5.1. Đáp ứng yêu cầu F1

| Mức | Yêu cầu | Cách làm | Nghiệm thu |
|---|---|---|---|
| BB | Hạn mức theo ngày, riêng ngày thường và cuối tuần | Mặc định 60 và 90 phút, phụ huynh đổi trên web | Đạt: đặt 3 phút, khóa đúng hạn |
| BB | Lịch tuần 7 × 48, ngoài giờ khóa trong 5 giây | Ma trận 7 ngày × 48 ô, mỗi ô 30 phút | Đạt: hết giờ, khóa sau 1 giây; vào máy lúc ngoài giờ, 20/20 lần khóa trong 5 giây, chậm nhất 4,28 giây |
| BB | Đếm thời gian thực, sai số tối đa 30 giây mỗi giờ | Đếm mỗi giây bằng đồng hồ đơn điệu; không tính khi máy khóa hoặc không thao tác quá 5 phút | Đạt: chạy 60 phút, dùng thật 3.420 giây, OGK đếm 3.420 giây, sai số dưới 0,1 giây (đo tự động, so với đồng hồ hệ thống) |
| BB | Cảnh báo 10, 5, 1 phút; ân hạn 60 giây | Cửa sổ cảnh báo và đồng hồ đếm ngược | Đạt (Hình 5.2, Hình 5.3) |
| BB | Chống chỉnh đồng hồ | Đối chiếu giờ máy chủ, xem Mục 6.6 | Đạt: lùi 3 giờ, hạn mức không tăng, có ghi nhật ký |
| NC | Ngân sách theo nhóm ứng dụng | Mỗi nhóm một bộ đếm, ví dụ trò chơi 45 phút, học tập không giới hạn | Đạt ở test tự động |
| CT | Thưởng giờ khi làm xong nhiệm vụ | Phụ huynh giao việc, trẻ nộp ảnh, phụ huynh duyệt rồi cộng giờ | Đạt |

Phụ huynh đặt hạn mức và lịch tuần trên cùng một trang (Hình 5.1). Trẻ nhận cảnh báo trước khi máy khóa (Hình 5.2), phút cuối có đồng hồ đếm ngược (Hình 5.3).

![Hình 5.1. Trang đặt hạn mức và lịch tuần. Dữ liệu mẫu, hạn mức đã được đổi khác mặc định.](../anh/man-gio-dung.jpg "6.7")

![Hình 5.2. Cảnh báo trước 10 phút trên máy của trẻ.](../anh/man-canh-bao-10.jpg "6.7")

![Hình 5.3. Đếm ngược 60 giây trước khi khóa máy.](../anh/man-dem-nguoc.jpg "6.7")

## 5.2. F2. Lọc ứng dụng và website theo độ tuổi
Bảng 5.2. Đáp ứng yêu cầu F2

| Mức | Yêu cầu | Cách làm | Nghiệm thu |
|---|---|---|---|
| BB | Kiểm soát ứng dụng theo tên tiến trình và SHA-256 | Quét tiến trình của trẻ mỗi giây, so mã băm của tệp thực thi | Đạt: đổi tên `notepad.exe` thành `game.exe` vẫn bị nhận ra, tắt sau 0,96 giây (Hình 5.4) |
| BB | Khi chặn: tắt tiến trình và hiện cửa sổ giải thích | Cửa sổ nêu lý do và người đặt luật | Đạt |
| BB | DNS proxy tại 127.0.0.1:53, chặn cả tên miền con | UDP và TCP, IPv4 và IPv6; tên bị chặn nhận NXDOMAIN | Đạt: chặn 50/50, nhầm 0/20 trang giáo dục |
| BB | Phân loại 6 nhóm, tối thiểu 200 mục, có mặc định cho trẻ 6–11 tuổi | Tệp `phan_loai.csv`, xem Bảng 5.3 | Đạt: 224 mục |
| BB | Cưỡng chế SafeSearch bằng DNS | Ánh xạ Google, Bing, YouTube, DuckDuckGo sang tên miền an toàn | Đạt: DNS của Google trùng `forcesafesearch.google.com`, của Bing trùng `strict.bing.com`; trang kiểm tra của Google và YouTube báo đang lọc (Hình 5.5) |
| NC | Đối phó DNS-over-HTTPS | Chặn danh sách điểm cuối DoH, trả NXDOMAIN cho tên canary, hướng dẫn đặt chính sách trình duyệt | Đạt trên Edge: DoH tự động thì trình duyệt quay về DNS của máy; DoH bắt buộc thì không mở được trang nào |
| NC | Chặn đổi DNS thủ công | Trẻ không có quyền đổi; tường lửa chặn cổng 53 ra ngoài | Đạt: đổi sang 8.8.8.8 bị Windows từ chối |

Bảng 5.3. Bảng phân loại và chính sách mặc định cho trẻ 6 đến 11 tuổi

| Nhóm | Số mục | Mặc định |
|---|---|---|
| Giáo dục | 91 | Cho phép |
| Giải trí | 42 | Cho phép |
| Trò chơi | 40 | Cho phép |
| Mạng xã hội | 41 | Chặn |
| Không phù hợp lứa tuổi | 10 | Chặn |
| Chưa phân loại | Mọi tên miền còn lại | Cho qua, có ghi nhận |

Khi trẻ mở trang bị chặn, trình duyệt chỉ báo không tìm thấy trang. Để đáp ứng NT4, OGK hiện một cửa sổ riêng nêu lý do và người đặt luật (Hình 5.6).

![Hình 5.4. Notepad đổi tên thành game.exe vẫn bị nhận ra và tắt.](../anh/man-doi-ten-notepad.jpg "6.7")

![Hình 5.5. Kiểm chứng SafeSearch và lọc tên miền bằng nslookup.](../anh/man-nslookup.jpg "6.7")

![Hình 5.6. Trẻ mở trang bị chặn, cửa sổ OGK nêu lý do và người đặt luật.](../anh/man-trang-bi-chan.jpg "6.7")

**Dữ liệu kiểm thử.** 50 tên miền phải chặn gồm 30 tên miền mạng xã hội, 10 điểm cuối DoH công khai và 10 tên mô phỏng dạng `.example`. Nhóm không sử dụng, không truy cập và không đính kèm tên miền có nội dung người lớn.

## 5.3. F3. Ghi nhận và báo cáo hoạt động
Bảng 5.4. Đáp ứng yêu cầu F3

| Mức | Yêu cầu | Cách làm | Nghiệm thu |
|---|---|---|---|
| BB | Lược đồ sự kiện 7 trường, 9 loại | Bảng `events` đúng 7 cột. `subject` là tên ứng dụng hoặc tên miền cấp hai | Đạt |
| BB | Dashboard phụ huynh | Biểu đồ theo ngày và tuần, top 10 ứng dụng, top 10 tên miền, số lần bị chặn, danh sách yêu cầu | Đạt |
| BB | Màn hình "Hôm nay em đã dùng gì" | Dùng chung hàm tính với trang phụ huynh, viết câu ngắn và có hình | Đạt |
| BB | Lưu 90 ngày, tự xóa; nút xóa toàn bộ dữ liệu | Tác vụ xóa mỗi 6 giờ ở máy chủ và tác tử. Nút xóa có hiệu lực ở cả hai nơi | Đạt |
| BB | `PRIVACY.md` dạng bảng | Mỗi trường có mục đích, thời hạn, người xem; kèm bản cho trẻ đọc | Đạt |
| NC | Xuất báo cáo tuần | Xuất CSV | Đạt |
| CT | Nghỉ mắt 20-20-20 | Dùng liền 20 phút thì nhắc nhìn xa 20 giây | Đạt |

Hình 5.7 là báo cáo của phụ huynh, Hình 5.8 là trang của trẻ. Hình 5.9 chụp trên điện thoại Android 14 bằng trình duyệt Chrome.

![Hình 5.7. Trang Báo cáo của phụ huynh. Dữ liệu mẫu.](../anh/man-bao-cao.jpg "6.7")

![Hình 5.8. Trang Hôm nay của trẻ. Dữ liệu mẫu.](../anh/man-hom-nay.jpg "6.7")

![Hình 5.9. Giao diện trên điện thoại thật. Dữ liệu mẫu.](../anh/man-dien-thoai-that.jpg "8.6")

Khi bấm "Xóa toàn bộ dữ liệu của con tôi", riêng số giây đã dùng trong ngày được giữ tới hết ngày. Đây là ngoại lệ có chủ đích, để việc xóa dữ liệu không đặt lại hạn mức.

## 5.4. F4. Tác tử, bảng điều khiển và cấu hình từ xa
Bảng 5.5. Đáp ứng yêu cầu F4

| Mức | Yêu cầu | Cách làm | Nghiệm thu |
|---|---|---|---|
| BB | 1 phụ huynh : n trẻ : m thiết bị | Xem Mục 4.4 | Đạt |
| BB | Đổi chính sách trong 60 giây, lệnh khẩn trong 5 giây | WebSocket báo, tác tử lấy chính sách ngay | Đạt: đổi chính sách p95 197 ms; lệnh khẩn dưới 5 giây |
| BB | Chính sách có phiên bản và mã toàn vẹn | HMAC-SHA256, mỗi thiết bị một khóa. Từ chối nếu sai mã, sai thiết bị hoặc phiên bản cũ hơn | Đạt |
| BB | Nhật ký kiểm toán mọi thay đổi, trẻ xem được | Ghi người đổi, thời điểm, địa chỉ IP, giá trị cũ và mới | Đạt |
| NC | Gỡ cài đặt bằng mật khẩu phụ huynh | Nhập trên máy trẻ, máy chủ kiểm tra, có ghi nhật ký | Đạt |
| CT | Tạm nghỉ của phụ huynh | Tạm dừng kiểm soát 2 giờ, có ghi nhật ký | Đạt |

Ngoài yêu cầu của đề, phụ huynh và trẻ nhắn tin được cho nhau trong OGK, kèm ảnh hoặc giọng nói do chính người gửi chọn. Nội dung này được mã hóa và cũng tự xóa sau 90 ngày.

## 5.5. F5. Bảo mật và quyền riêng tư
Bảng 5.6. Đáp ứng yêu cầu F5

| Hạng mục | Cách làm |
|---|---|
| Xác thực phụ huynh | Argon2id, tối thiểu 10 ký tự; khóa 15 phút sau 5 lần sai; giới hạn 30 lần thử trong 5 phút mỗi IP. Có TOTP hai yếu tố (điểm cộng) |
| Phiên làm việc | Cookie HttpOnly, Secure, SameSite=Lax; hạn 12 giờ; đăng xuất hủy phiên phía máy chủ; mã CSRF ở mọi thao tác ghi |
| Kênh truyền | TLS 1.2 trở lên; tác tử ghim CA và từ chối kết nối khi không khớp |
| Định danh thiết bị | Access token 15 phút và refresh token, gắn với `device_id` |
| Thu hồi thiết bị | Mọi lời gọi API đi qua một lớp kiểm tra chung: đúng mã HMAC, còn hạn, và thiết bị chưa bị thu hồi trong cơ sở dữ liệu. Thiết bị đã gỡ bị từ chối ngay (mã 410), kể cả khi token còn hạn |
| Dữ liệu lưu trữ | AES-256-GCM cho trường nhạy cảm; khóa lấy từ biến môi trường, trên máy trẻ dùng DPAPI; bí mật thiết bị chỉ lưu giá trị băm |
| Phân quyền | Ba vai trò `parent`, `child-view`, `admin`. Mọi truy vấn kèm điều kiện sở hữu để chống IDOR; không phải con mình thì trả lời như không tồn tại |
| Đặc quyền cục bộ | Tài khoản của trẻ không được thuộc Administrators; thư mục cấu hình có ACL chỉ cho SYSTEM và Administrators |
| Chống lạm dụng | Không có chế độ ẩn; không hiện được biểu tượng thì tự dừng; phạm vi hợp pháp nêu ở Mục 1.3 |

**Mô hình mối đe dọa.** Tệp `THREATMODEL.md` phân tích 17 mối đe dọa theo STRIDE [16] và có checklist OWASP ASVS [15]. Bảng 5.7 trích các mối đe dọa chính, gồm hai kịch bản đề bắt buộc.

Bảng 5.7. Các mối đe dọa chính theo STRIDE

| Loại | Mối đe dọa | Biện pháp |
|---|---|---|
| S | **Trẻ là người tấn công:** đoán mật khẩu của phụ huynh | Argon2id, khóa sau 5 lần sai, giới hạn theo IP |
| S | Giả làm máy chủ để đưa chính sách giả | Tác tử chỉ tin CA đã ghim |
| T | **Trẻ là người tấn công:** sửa chính sách, bộ đếm hoặc đồng hồ | ACL thư mục, HMAC, đồng hồ đơn điệu |
| T | Trang web lạ gửi lệnh thay phụ huynh (CSRF) | Mã CSRF, SameSite=Lax |
| R | Chối việc đã đổi luật | Nhật ký kiểm toán có người, thời điểm, IP |
| I | Phụ huynh khác xem trộm dữ liệu (IDOR) | Kiểm tra quyền sở hữu ở truy vấn |
| I | **Sản phẩm bị lạm dụng để theo dõi người lớn (stalkerware)** | Không có chế độ ẩn, không thu nội dung, người dùng máy xem được cùng số liệu |
| D | Mất mạng hoặc máy chủ ngừng | Chính sách lưu trên máy trẻ |
| E | Trẻ lợi dụng dịch vụ SYSTEM để lên quyền | Pipe có ACL, chỉ nhận đúng tiến trình khay |

## 5.6. Khung pháp lý
Đề dẫn Nghị định 13/2023/NĐ-CP. Từ ngày 01/01/2026, Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 có hiệu lực [17] và Nghị định 356/2025/NĐ-CP thay thế Nghị định 13/2023/NĐ-CP [18]. Bảng 5.8 liên hệ từng quy định với quyết định thiết kế.

Bảng 5.8. Quy định pháp lý và quyết định thiết kế

| Quy định | Quyết định thiết kế |
|---|---|
| Chỉ thu thập đúng phạm vi, mục đích cụ thể [17] | Rút tên miền về cấp hai trước khi ghi; bảng `events` chỉ có 7 trường |
| Lưu trong thời gian phù hợp với mục đích [17] | Tự xóa sau 90 ngày |
| Người đại diện theo pháp luật thay trẻ thực hiện quyền của chủ thể dữ liệu [17] | Phụ huynh phải xác nhận đồng ý khi ghép máy; có nút xóa dữ liệu của con |
| Ngừng xử lý khi rút lại sự đồng ý [17] | Gỡ máy thì tác tử xóa dữ liệu và ngừng ghi |
| Trẻ em có quyền bí mật đời sống riêng tư (Điều 21), được bảo vệ trên môi trường mạng (Điều 54) [19] | Không đọc nội dung; Tổng đài 111 luôn mở |
| Luật An ninh mạng số 116/2025/QH15 có quy định phòng, chống xâm hại trẻ em trên mạng [20] | Lọc theo độ tuổi, SafeSearch |

# Chương 6. Hạng mục đào sâu bắt buộc: kỹ thuật hệ thống và mạng
Chương này tóm tắt sáu hạng mục M1 đến M6. Nội dung đầy đủ nằm trong phụ lục `BaoCaoKyThuatMang.pdf`.

## 6.1. M1. Sơ đồ luồng gói tin
Hình 6.1 là đường đi của một truy vấn khi trẻ mở trang web: trình duyệt → stub resolver → DNS proxy của tác tử → tra cứu danh sách → phản hồi. Trang bị chặn nhận NXDOMAIN ngay trên máy, không có gói nào ra mạng. Trang hợp lệ được hỏi tiếp máy chủ DNS của mạng. Hình 6.2 là gói tin thật bắt được.

![Hình 6.1. Đường đi của một truy vấn DNS khi trẻ mở trang web.](../anh/so-do-goi-tin.png "6.4")

![Hình 6.2. Truy vấn và phản hồi DNS đọc bằng tcpdump. Hai gói cuối là của trang bị chặn.](../anh/tcpdump-dns.png "6")

## 6.2. M2. So sánh phương án chặn
Bảng 6.1. So sánh bốn phương án theo năm tiêu chí

| Tiêu chí | Tệp hosts | DNS proxy cục bộ | Proxy HTTP(S) | Bộ lọc WFP [6] |
|---|---|---|---|---|
| Độ chính xác | Thấp, không có tên miền con | Khá, theo tên miền và tên miền con | Cao, theo đường dẫn | Theo IP, dễ chặn nhầm |
| Chặn HTTPS | Được | Được | Phải giải mã | Được |
| Chi phí hiện thực | Rất thấp | Vừa | Cao | Rất cao |
| Khả năng bị vượt | Dễ | Trung bình | Trung bình | Khó |
| Ảnh hưởng hiệu năng | Gần như không | Nhỏ, 0,49 ms | Lớn nhất | Nhỏ |

Nhóm chọn **DNS proxy cục bộ** vì chặn được trang HTTPS mà không giải mã nội dung của trẻ, nêu được lý do chặn, và làm được SafeSearch bằng bản ghi DNS. Windows Firewall là lớp phụ, chặn việc hỏi thẳng DNS bên ngoài.

## 6.3. M3. Phân tích đường vòng
Đề yêu cầu tối thiểu 7 kỹ thuật. Nhóm phân tích 14 kỹ thuật và thử thật 13. Bảng 6.2 trình bày chín kỹ thuật đề nêu tên.

Bảng 6.2. Kết quả thử nghiệm các kỹ thuật vượt rào

| Kỹ thuật | Kết quả | Biện pháp đối phó hoặc lý do chấp nhận |
|---|---|---|
| Đổi DNS thủ công | Bị chặn | Trẻ không có quyền quản trị; dịch vụ đặt lại DNS nếu bị đổi |
| DNS-over-HTTPS | Bị chặn với Cloudflare, Google, Quad9 | Tường lửa chặn 26 địa chỉ, chặn tên miền DoH, tên canary |
| DNS-over-TLS | Bị chặn | Tường lửa chặn cổng 853 |
| Truy cập bằng địa chỉ IP | Lách được: kết nối được cổng 443 | Chấp nhận rủi ro: trình duyệt báo sai chứng chỉ, phần lớn trang không chạy; chặn theo IP sẽ chặn nhầm trang dùng chung địa chỉ |
| Kết thúc tiến trình | Bị chặn | Dịch vụ chạy quyền SYSTEM; khay bị tắt thì mở lại sau 3,4 giây |
| Tài khoản Windows khác | Không bị lọc | Chấp nhận rủi ro: OGK chỉ áp cho tài khoản của trẻ để không ghi dữ liệu của người lớn; phụ huynh đặt mật khẩu cho tài khoản khác |
| VPN, proxy công cộng | Lách được: đi qua một proxy HTTP thì mở được trang bị chặn. VPN chưa đo riêng | Chấp nhận rủi ro: chặn ứng dụng VPN theo SHA-256, khóa cài đặt proxy bằng chính sách trình duyệt |
| Safe Mode | Lách được: dịch vụ không chạy, mọi trang mở được | Chấp nhận rủi ro: không can thiệp Safe Mode để còn đường sửa máy; phụ huynh đặt chính sách Windows không cho tài khoản thường đăng nhập ở Safe Mode |
| Khởi động từ USB | Chưa đo | Mật khẩu BIOS, tắt khởi động từ USB, BitLocker |

Hình 6.3 là bốn phép thử bằng tài khoản của trẻ. Năm kỹ thuật thử thêm đều bị chặn: hỏi thẳng DNS ngoài, xóa luật tường lửa, sửa tệp hosts, chỉnh đồng hồ và đổi tên ứng dụng. Luật tường lửa do dịch vụ SYSTEM đặt và chỉ được gỡ khi chính dịch vụ dừng, nên tài khoản thường của trẻ không xóa được.

![Hình 6.3. Thử đổi DNS, hỏi thẳng DNS ngoài, dừng dịch vụ và tắt tiến trình bằng tài khoản của trẻ.](../anh/man-vuot-rao.jpg "6.7")

## 6.4. M4. Đo hiệu năng
Độ trễ DNS được đo bằng cách gửi cùng một truy vấn thẳng tới DNS của mạng và qua OGK. CPU và RAM đọc bằng `psutil` mỗi 0,5 giây. Độ trễ chính sách tính từ lúc gửi form trên web tới lúc DNS proxy trả lời theo luật mới. Máy chủ và máy trẻ chạy trên cùng một máy tính khi đo. Kết quả ở Bảng 6.3, Bảng 6.4 và Hình 6.4.

Bảng 6.3. Độ trễ DNS và độ trễ áp dụng chính sách

| Đại lượng | p50 (ms) | p95 (ms) | Số mẫu |
|---|---|---|---|
| DNS, không có tác tử | 0,37 | 0,47 | 200 |
| DNS, có tác tử, trang được phép | 0,86 | 1,06 | 200 |
| DNS, có tác tử, trang bị chặn | 0,36 | 0,43 | 120 |
| Từ dashboard đến máy trẻ | 160 | 197 | 30 |

Bảng 6.4. CPU và RAM của tác tử, 60 mẫu mỗi trạng thái

| Tiến trình | Trạng thái | CPU trung bình | CPU p95 | RAM lớn nhất |
|---|---|---|---|---|
| Dịch vụ | Lúc rảnh | 0,47% | 1,55% | 49,5 MB |
| Dịch vụ | Cao điểm | 2,13% | 4,67% | 49,5 MB |
| Khay | Lúc rảnh | 0,31% | 0,81% | 60,7 MB |
| Khay | Cao điểm | 2,09% | 11,86% | 77,8 MB |

![Hình 6.4. Phân bố độ trễ DNS. Chấm mờ là từng mẫu, chấm đậm là p50, vạch đứng là p95.](../anh/bieu-do-dns.png "4.8")

## 6.5. M5. Khả năng chịu lỗi
Bảng 6.5. Ba kịch bản lỗi

| Kịch bản | Hành vi mong đợi | Hành vi thực tế | Thời gian phục hồi |
|---|---|---|---|
| Mất mạng (3 lần) | Vẫn áp luật đã lưu | Tên miền bị cấm vẫn bị chặn | 0,55 đến 0,60 giây |
| Máy chủ ngừng (3 lần) | Vẫn lọc, tự kết nối lại | Vẫn lọc, tự kết nối lại | 5,07 đến 9,19 giây |
| Tác tử bị kết thúc (5 lần) | Windows chạy lại dịch vụ | Dịch vụ chạy lại, bộ lọc hoạt động trở lại | 1,58 đến 5,43 giây |

## 6.6. M6. Đồng bộ thời gian
- **Đồng hồ đơn điệu:** dùng để đếm số giây đã dùng, không bị ảnh hưởng khi chỉnh giờ Windows.
- **Đối chiếu giờ máy chủ:** mỗi nhịp tim, tác tử nhận giờ máy chủ. Giữa hai nhịp, giờ hiện tại bằng giờ máy chủ gần nhất cộng khoảng đơn điệu đã trôi qua.
- **Ngưỡng cảnh báo:** đồng hồ Windows lệch thêm quá 60 giây so với dự tính thì ghi nhật ký.
- **Khởi động lại:** giờ tin cậy và bộ đếm được ghi xuống đĩa mỗi 5 giây.

Kết quả thử lùi đồng hồ 3 giờ (22:00 thành 19:00): thời gian đã dùng vẫn là 102 phút, còn lại vẫn là 48 phút, có ghi nhật ký.

# Chương 7. Kiểm thử

## 7.1. Môi trường
Windows 11 Enterprise LTSC (bản 26100), CPU Intel Core i7-8750H, RAM 8 GB, trình duyệt Microsoft Edge. Các phép thử vượt rào chạy bằng tài khoản thường của trẻ; riêng "tài khoản Windows khác" và Safe Mode chạy bằng tài khoản khác. Số liệu gốc nằm trong `docs/so-lieu/`.

## 7.2. Bộ dữ liệu kiểm thử
Bảng 7.1. Bộ tên miền kiểm thử và kết quả

| Nhóm | Số lượng | Mong đợi | Kết quả |
|---|---|---|---|
| Mạng xã hội | 30 | Chặn | Đạt 30/30 |
| Điểm cuối DoH | 10 | Chặn | Đạt 10/10 |
| Tên miền mô phỏng `.example` | 10 | Chặn | Đạt 10/10 |
| Giáo dục | 20 | Mở | Đạt 20/20 |
| Giải trí phù hợp lứa tuổi | 10 | Mở | Đạt 10/10 |
| Trò chơi trực tuyến | 7 | Mở | Đạt 7/7 |

## 7.3. Kiểm thử tự động
Đề yêu cầu tối thiểu 15 unit test và 5 kịch bản tích hợp. Nhóm có 508 test, trong đó có 10 kịch bản tích hợp chạy máy chủ TLS và tác tử thật (Bảng 7.2). Toàn bộ đạt trên Windows 11 ngày 29/12/2026 (Hình 7.1).

Bảng 7.2. Mười kịch bản tích hợp

| Kịch bản | Kết quả mong đợi |
|---|---|
| Lệnh khẩn: khóa, mở khóa, cộng giờ | Tới máy trẻ dưới 5 giây |
| Xin thêm giờ, phụ huynh duyệt | Trẻ thấy câu trả lời, giờ được cộng |
| Báo chặn nhầm, phụ huynh duyệt | Trang được mở |
| Mất mạng rồi có lại | Luật vẫn áp, sự kiện gửi bù không trùng |
| Máy chủ khởi động lại | Tác tử tự kết nối lại |
| Gỡ thiết bị, xóa dữ liệu | Máy trẻ xóa sạch dữ liệu |
| Máy chủ dùng chứng chỉ giả | Tác tử từ chối kết nối |
| WebSocket không có token | Bị từ chối |
| Token hết hạn | Tác tử tự xin token mới |
| Phụ huynh nhắn tin | Hiện đúng một lần trên máy trẻ |

![Hình 7.1. Kết quả chạy test trên Windows 11.](../anh/man-ket-qua-test.jpg "6.7")

# Chương 8. Sản phẩm phải nộp

## 8.1. Danh mục sản phẩm
Bảng 8.1. Danh mục sản phẩm theo đề

| Thư mục, tệp | Nội dung |
|---|---|
| `/agent` | Mã nguồn tác tử, `requirements.txt`, hướng dẫn cài dịch vụ |
| `/server` | Mã nguồn FastAPI, migration, dữ liệu mẫu; tài khoản demo trong README |
| `/dashboard` | Giao diện phụ huynh và màn hình minh bạch cho trẻ |
| `/tests` | 508 test tự động, kèm ảnh kết quả |
| `/docs/BaoCao.docx` | Báo cáo này |
| `/docs/BaoCaoKyThuatMang.pdf` | Phụ lục M1 đến M6 |
| `/docs/PRIVACY.md` | Bảng dữ liệu, mục đích, thời hạn, người xem; kèm bản cho trẻ đọc |
| `/docs/THREATMODEL.md` | STRIDE 17 mối đe dọa và checklist ASVS |
| `/docs/AI_USAGE.md` | Nhật ký và khai báo sử dụng công cụ AI (kèm bản Word `AI_USAGE.docx`) |
| `/demo/video.mp4` | Video demo (thời lượng [ĐIỀN] phút) — Link YouTube: [ĐIỀN LINK YOUTUBE] |
| `/README.md` | Hướng dẫn cài đặt |

## 8.2. Hoạt động nhóm, phân công và tự đánh giá đóng góp
Bảng 8.2. Phân công công việc và tỉ lệ đóng góp

| Thành viên | Công việc | Đóng góp |
|---|---|---|
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |

Bảng 8.3. Hoạt động nhóm

| Thời gian | Nội dung họp hoặc làm chung | Người tham gia |
|---|---|---|
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN] |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN] |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN] |

## 8.3. Khai báo sử dụng AI
Nhóm sử dụng Claude Code như một công cụ hỗ trợ kỹ thuật trong quá trình phát triển đồ án. Nhóm trực tiếp phân tích yêu cầu đề bài, xác định kiến trúc hệ thống, lựa chọn công nghệ và chốt các quyết định thiết kế – bảo mật trọng yếu (Jinja2 + HTMX, mã khôi phục một lần, giữ nguyên 9 loại sự kiện và tách nhật ký kiểm toán, chính sách xóa dữ liệu, cơ chế gỡ cài đặt bằng mật khẩu phụ huynh), đánh giá giao diện, phát hiện lỗi và kiểm thử các chức năng chính trên Windows 11. Claude Code hỗ trợ tăng tốc sinh khung mã nguồn, viết kịch bản kiểm thử tự động, hỗ trợ thu thập số liệu đo đạc và dựng bản nháp tài liệu dưới sự rà soát, đối chiếu với mã nguồn và hiệu chỉnh của nhóm. Chi tiết từng hạng mục hỗ trợ, các lỗi phát hiện và phương thức kiểm chứng được trình bày đầy đủ trong tệp `docs/AI_USAGE.md` (kèm bản Word `docs/AI_USAGE.docx`).

## 8.4. Kết luận
Nhóm đã xây dựng hệ thống gồm tác tử Windows, máy chủ và bảng điều khiển web theo yêu cầu của đề. Hệ thống quản lý được thời gian, ứng dụng và trang web trên máy của trẻ mà vẫn giữ nguyên tắc minh bạch và tối thiểu dữ liệu. Hướng phát triển là bộ lọc WFP đọc tên miền trong gói mở đầu TLS để xử lý truy cập bằng địa chỉ IP và proxy, và mở rộng bảng phân loại tên miền.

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

