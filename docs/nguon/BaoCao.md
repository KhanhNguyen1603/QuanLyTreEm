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

# 1. Giới thiệu

## 1.1. Vấn đề
Nhiều gia đình muốn con dùng máy tính để học nhưng không dùng quá nhiều và không vào những trang không hợp tuổi. Phần mềm quản lý trẻ em có sẵn thường chọn một trong hai cách: chặn mà không giải thích, hoặc âm thầm ghi lại mọi việc trẻ làm. Cách thứ nhất khiến trẻ tưởng máy hỏng. Cách thứ hai làm mất lòng tin, và khi cài lên máy người lớn thì trở thành công cụ theo dõi.

Đồ án xây dựng **OGK** (OpenGuard Kids), một công cụ giúp ba mẹ đặt giờ dùng máy, chặn ứng dụng và trang web, nhưng trẻ luôn biết OGK đang chạy, biết vì sao bị chặn, xem được cùng số liệu với ba mẹ và xin thêm giờ được.

## 1.2. Phạm vi
| Trong phạm vi | Ngoài phạm vi |
|---|---|
| Máy Windows 10, 11 (64 bit) của trẻ 6 đến 11 tuổi | Điện thoại, máy tính bảng của trẻ |
| Đếm giờ, lịch tuần, chặn ứng dụng, lọc web theo tên miền | Đọc nội dung trang web, tin nhắn, tài liệu |
| Web cho phụ huynh, trẻ và quản trị | Lọc theo đường dẫn, giải mã HTTPS |
| Chạy trong mạng nhà hoặc phòng lab | Dịch vụ công cộng cho nhiều gia đình |

## 1.3. Mục tiêu học tập và phần thể hiện
| Mục tiêu của môn | Thể hiện ở |
|---|---|
| LO1. Kiến trúc client-server và giao thức đồng bộ | Chương 3, 4 |
| LO2. Kiểm soát truy cập ở tầng DNS và tầng tiến trình | Mục 5.2, phụ lục M1, M2 |
| LO3. Phân tích đường vòng | Mục 7.2, phụ lục M3 |
| LO4. Bảo mật và tối thiểu dữ liệu | Chương 6, `PRIVACY.md`, `THREATMODEL.md` |
| LO5. Khung pháp lý vào quyết định thiết kế | Mục 6.5 |
| LO6. Đo lường, kiểm thử | Chương 7, 8, phụ lục M4 đến M6 |

## 1.4. Kết quả chính
```the
50/50 | tên miền cần chặn đều bị chặn
0/20 | trang giáo dục bị chặn nhầm
197 ms | đổi luật trên web tới máy trẻ (p95)
434 | test tự động đạt trên Windows 11
```

- Hệ thống chạy thật trên máy ảo Windows 11: dịch vụ, khay, lọc DNS, khóa máy, chặn ứng dụng, ghép với server và điều khiển từ web.
- Đổi luật nhanh hơn nhiều so với mức 60 giây mà đề yêu cầu.
- Lùi đồng hồ 3 giờ không làm trẻ có thêm phút nào.
- Còn thiếu: đo sai số đếm giờ với đồng hồ bấm tay, và thử một số đường vòng. Danh sách đầy đủ ở mục 9.2.

# 2. Triết lý thiết kế: minh bạch với trẻ
Đề bài đặt sáu nguyên tắc bắt buộc. Nhóm coi đây là yêu cầu phải thấy được trong sản phẩm, không phải lời giới thiệu.

| Nguyên tắc | Thể hiện trong OGK |
|---|---|
| **NT1. Trẻ biết mình đang được hỗ trợ** | Biểu tượng khay hiện ngay trên thanh tác vụ, có lời chào mỗi lần khởi động. Mục "Ứng dụng này ghi nhận gì về em" viết cho học sinh cấp 1. Ba lần liền không hiện được biểu tượng thì dịch vụ tự dừng |
| **NT2. Tối thiểu dữ liệu** | Sự kiện đúng 7 trường, 9 loại. Chỉ ghi tên miền cấp hai, ví dụ `wikipedia.org`, không ghi địa chỉ đầy đủ |
| **NT3. Trẻ có tiếng nói** | Xin thêm giờ và báo chặn nhầm từ khay, từ cửa sổ cảnh báo và từ web. Câu trả lời của ba mẹ hiện lại trên máy trẻ |
| **NT4. Giải thích được** | Khi chặn thì hiện cửa sổ nói lý do và ai đặt luật, mở lại thì có khung nhắc. Khóa máy cũng nói lý do |
| **NT5. Minh bạch hai chiều** | Web của trẻ dùng cùng hàm tính số liệu với web của ba mẹ, và có lịch sử đổi luật |
| **NT6. An toàn ưu tiên tuyệt đối** | Danh sách luôn mở được xét trước mọi luật khác. Khóa máy dùng màn hình khóa của Windows nên không che chức năng khẩn cấp |

![Hình 1. Cửa sổ xin thêm giờ và báo chặn nhầm trên máy của trẻ.](../anh/khay-xin-gio-bao-nham.png "7")

**Ba ví dụ nguyên tắc làm thay đổi thiết kế**

1. *Mất mạng lúc xin thêm giờ.* Cửa sổ ghi "Đã lưu, sẽ gửi khi có mạng", không ghi "Đã gửi". Ba mẹ chưa nhận được mà nói đã gửi là nói sai với trẻ.
2. *Quên mật khẩu phụ huynh.* Nhóm không cho quản trị web đặt lại mật khẩu, vì người đó sẽ tự vào được tài khoản và xem dữ liệu của trẻ. Thay vào đó phụ huynh giữ một mã khôi phục, hiện đúng một lần.
3. *Lọc web chỉ khi trẻ ngồi trước máy.* Nếu lọc cho cả máy thì OGK sẽ ghi cả trang web của ba mẹ, vượt quá mức cần thiết.

# 3. Kiến trúc hệ thống

## 3.1. Sơ đồ tổng thể
![Hình 2. Kiến trúc của OGK.](../anh/so-do-kien-truc.png)

| Thành phần | Trách nhiệm | Quyền |
|---|---|---|
| **Dịch vụ `OGKAgent`** | DNS proxy, đếm giờ, chặn ứng dụng, tường lửa, lưu tạm, nói chuyện với server | SYSTEM |
| **Khay** | Biểu tượng, cửa sổ, báo chuột phím có hoạt động không, khóa màn hình | Quyền của trẻ |
| **Server** | Tài khoản, máy, luật, sự kiện, báo cáo, nhật ký kiểm toán | Người dùng thường |
| **Web** | Một trang đăng nhập, ba giao diện: phụ huynh, trẻ, quản trị | Trình duyệt |

## 3.2. Vì sao agent tách làm hai
Dịch vụ Windows chạy ở phiên riêng, không vẽ được cửa sổ lên màn hình của trẻ. Ngược lại, chương trình chạy bằng quyền của trẻ thì trẻ tắt được, và không đổi được DNS. Vì vậy phần cần quyền cao nằm trong dịch vụ, phần cần màn hình nằm trong khay.

Hai phần nói chuyện qua **named pipe**, một kiểu ống dữ liệu có sẵn của Windows. Phương án khác là HTTP trên 127.0.0.1 kèm token, bị loại vì phải mở thêm cổng và phải để token ở nơi trẻ đọc được. Pipe của OGK có ba lớp bảo vệ: tên có phần ngẫu nhiên; chỉ SYSTEM, quản trị và tài khoản của trẻ mở được; dịch vụ chỉ nghe đúng tiến trình khay do chính nó mở.

## 3.3. Công nghệ
| Phần | Chọn | Lý do | Phương án bị loại |
|---|---|---|---|
| Server | FastAPI, Uvicorn | Theo đề; phục vụ được cả HTML, JSON và WebSocket | |
| Web | Jinja2 + HTMX | Dự án dùng Python là chính, không cần thêm công cụ dựng JavaScript | React: hợp cho bảng lịch, nhưng cả đồ án chỉ có một màn hình như vậy |
| Database | SQLite (WAL), SQLAlchemy Core, Alembic | Theo đề; một tệp, không phải cài máy chủ | |
| Khay và cửa sổ | pystray + CustomTkinter | Cài nhanh, ít khái niệm mới | PySide6: đẹp hơn nhưng nặng khoảng 82 MB |
| Windows | pywin32, psutil | Theo đề | |

Web không dùng CDN, font hay dịch vụ phân tích bên ngoài. Mọi thư viện web nằm trong dự án. Logo ứng dụng lấy từ bộ biểu tượng Papirus và từ Windows, nguồn ghi trong `dashboard/static/hinh/logo/NGUON.md`.

## 3.4. Tách phần tính toán khỏi phần gọi Windows
Thư mục `agent/tinh_toan/` chỉ nhận dữ liệu và trả kết quả, không gọi Windows. Nhờ vậy phần khó nhất về logic (hạn mức, lịch, đồng hồ, lọc tên miền) kiểm thử được trên mọi máy trong vài giây. Phần gọi Windows gom vào `agent/may_windows.py`, và có bản giả `agent/may_gia.py` để chạy thử cả agent mà không khóa máy thật.

## 3.5. Mô hình dữ liệu
Một phụ huynh có nhiều con, mỗi con có một bộ luật và nhiều máy.

![Hình 3. Quan hệ giữa các bảng chính. Chữ nhỏ là tên bảng trong database.](../anh/so-do-du-lieu.png "4.2")

| Nhóm bảng | Bảng | Ghi chú |
|---|---|---|
| Người | `accounts`, `children`, `sessions`, `login_attempts` | Mật khẩu băm Argon2id, phiên lưu dạng dấu vân |
| Máy | `devices`, `enrollments`, `batches` | `batches` giữ khóa chống trùng của các lô đã nhận |
| Luật | `policies`, `policy_apps`, `policy_domains` | Mỗi lần đổi thì `version` tăng 1 |
| Hoạt động | `events`, `requests`, `kept_usage` | `events` đúng 7 trường của đề |
| Truy vết | `audit`, `admin_log` | Ai, lúc nào, IP, giá trị cũ, giá trị mới |

Bảng `events` cố ý không có cột `id`, để đúng 7 trường: `ts`, `device_id`, `child_id`, `type`, `subject`, `duration_sec`, `policy_id`. Khóa chống trùng vì vậy đặt ở gói gửi, không đặt ở từng sự kiện.

Hạn mức tính chung cho mọi máy của trẻ. Nếu tính riêng từng máy thì trẻ có hai máy sẽ được gấp đôi giờ.

# 4. Giao thức giữa agent và server
Mọi lời gọi là JSON qua HTTPS, TLS 1.2 trở lên. Agent luôn là bên gọi trước, nên máy của trẻ không phải mở cổng nào.

## 4.1. Các lời gọi
| Lời gọi | Cần có | Việc |
|---|---|---|
| `GET /api/ca` | | Lấy chứng chỉ CA để ghim |
| `POST /api/enroll/check` | Mã ghép | Xem mã thuộc về con nào |
| `POST /api/enroll` | Mã ghép | Ghép máy, nhận token và khóa luật |
| `POST /api/token` | Refresh token | Lấy access token mới |
| `POST /api/heartbeat` | Access token | Nhịp tim: gửi trạng thái, số giây đã dùng, phiên bản luật |
| `GET /api/policy` | Access token | Lấy luật có chữ ký |
| `POST /api/events` | Access token | Gửi lô sự kiện, yêu cầu, nhật ký |
| `POST /api/ticket` | Access token | Vé mở web của trẻ, dùng một lần, sống 60 giây |
| `POST /api/uninstall` | Access token, mật khẩu phụ huynh | Gỡ cài đặt |
| `WS /api/ws` | Access token | Báo có thay đổi |

## 4.2. Ghép đôi
![Hình 4. Trình tự ghép một máy với một trẻ.](../anh/so-do-ghep-may.png)

- Mã 8 ký tự sống 10 phút, dùng một lần, server chỉ lưu dấu vân. Bảng chữ của mã bỏ các ký tự dễ nhầm như O và 0.
- Bước đồng ý là lúc ghi nhận sự đồng ý của cha mẹ. Server lưu lúc nào, từ IP nào.
- Dấu vân của máy là SHA-256 của mã cài đặt Windows, để ghép lại đúng máy cũ thì thay bản ghép cũ.
- Agent từ chối tài khoản Windows thuộc nhóm quản trị, vì tài khoản đó tắt được OGK.
- Lần lấy CA đầu tiên chưa có gì để kiểm. Người cài phải so dấu vân CA hiện trên agent với dòng server in ra.

![Hình 5. Các bước trong cửa sổ ghép máy.](../anh/ghep-may.png)

## 4.3. Token
**Access token** sống 15 phút, chứa số hiệu máy, hạn dùng và mã HMAC. **Refresh token** là 32 byte ngẫu nhiên, server chỉ giữ dấu vân. Mỗi lần gọi, server kiểm luôn máy đã bị gỡ chưa, nên gỡ máy có hiệu lực ngay, không phải chờ hết 15 phút.

## 4.4. Nhịp tim và lệnh khẩn
![Hình 6. Từ lúc phụ huynh đổi luật tới lúc máy trẻ áp dụng.](../anh/so-do-doi-luat.png)

Mỗi 60 giây agent gửi hết sự kiện đang chờ rồi gọi nhịp tim, kèm trạng thái máy, số giây đã dùng hôm nay và phiên bản luật đang áp. Nhờ vậy web cho ba mẹ biết máy đã khóa và đã nhận luật mới chưa. Server trả giờ hiện tại, phiên bản luật mới nhất, trạng thái khóa, các lần cộng giờ hôm nay, số giây đã dùng ở máy này và máy khác, và câu trả lời của ba mẹ.

Hai quyết định đáng chú ý:

- **WebSocket chỉ báo "có thay đổi", không mang nội dung lệnh.** Nhận tin thì agent gọi nhịp tim ngay. Như vậy chỉ có một đường xử lý trạng thái, và WebSocket đứt thì nhịp tim 60 giây vẫn đưa lệnh tới.
- **Server gửi trạng thái hiện tại, không gửi từng lệnh.** Ví dụ gửi "hôm nay đã cộng những lần này" thay vì "cộng thêm 15 phút". Mất một nhịp thì nhịp sau vẫn đúng, nhận hai lần cũng không cộng hai lần.

## 4.5. Chính sách có phiên bản và chữ ký
Gói luật là một chuỗi JSON kèm chữ ký HMAC-SHA256. Mỗi máy có một khóa riêng. Agent từ chối gói khi sai chữ ký, sai số hiệu máy, hoặc có phiên bản thấp hơn bản đang áp. Điều kiện cuối chặn việc đưa lại một bản luật cũ dễ dãi hơn. Gói lưu trên máy cũng được kiểm lại mỗi lần dịch vụ khởi động.

Nhóm chọn HMAC thay cho chữ ký số vì đơn giản hơn. Chữ ký số hơn ở chỗ máy trẻ không giữ khóa ký được. Nhưng ai đọc được khóa trên máy trẻ thì đã có quyền quản trị, tức là đã tắt được cả OGK.

## 4.6. Chế độ ngoại tuyến
Agent áp luật đã lưu, tiếp tục đếm giờ và xếp sự kiện vào hàng chờ. Có mạng lại thì gửi theo lô, tối đa 500 mục, mỗi lô một khóa chống trùng ngẫu nhiên. Khóa và ranh giới của lô được ghi xuống đĩa **trước khi gửi**. Nếu mất điện ngay sau khi server đã nhận, lần sau agent gửi lại đúng lô đó với đúng khóa đó, server nhận ra và không ghi thêm.

## 4.7. Chính sách hết hạn
Đề yêu cầu nhóm tự chọn fail-open (mở) hay fail-closed (vẫn áp luật) sau N ngày mất kết nối.

> **Nhóm chọn: vẫn áp luật cũ mãi, riêng lệnh "Khóa ngay" tự gỡ sau 7 ngày.**

- Nếu mở hết sau N ngày thì trẻ chỉ cần rút dây mạng đủ lâu.
- Nếu giữ cả "Khóa ngay" thì server hỏng sẽ khóa máy của trẻ mãi mãi, trong khi hạn mức và lịch vẫn cho trẻ dùng máy mỗi ngày.

# 5. Chức năng

## 5.1. Quản lý thời gian (F1)
**Đếm giờ.** Mỗi giây dịch vụ cộng thời gian trôi qua theo đồng hồ đơn điệu, nếu màn hình của trẻ không khóa và có chạm chuột phím trong 5 phút gần nhất. Hai nhịp cách nhau quá 5 giây thì coi là máy vừa ngủ và không tính.

**Hạn mức và lịch.** Hạn mức riêng cho ngày thường và cuối tuần. Lịch tuần là bảng 7 × 48 ô, mỗi ô 30 phút, phụ huynh kéo chuột để tô. Mặc định cho trẻ 6 đến 11 tuổi là 60 phút ngày thường, 90 phút cuối tuần.

**Cảnh báo.** Trẻ được báo lúc còn 10, 5 và 1 phút. Phút cuối là khoảng ân hạn 60 giây với đồng hồ đếm ngược, để trẻ lưu bài và vẫn khóa đúng mốc.

![Hình 7. Trang Giờ dùng: hạn mức và lịch tuần.](../anh/web-gio-dung.png "8.5")

![Hình 8. Cảnh báo còn 10 phút, còn 5 phút và đếm ngược 60 giây, chụp trên Windows ở chế độ xem thử.](../anh/khay-canh-bao-dem-nguoc.png)

**Thứ tự ưu tiên giữa các luật**

| Tình huống | Kết quả |
|---|---|
| Phụ huynh bấm Khóa ngay | Thắng mọi luật khác, không có ân hạn |
| Phụ huynh bấm +15 phút khi đã hết giờ hoặc ngoài lịch | Từ lúc bấm, trẻ chắc chắn được đủ 15 phút |
| Bấm +15 phút lúc 20:25, giờ nghỉ 20:30 | Giờ nghỉ lùi tới 20:45 |
| Bấm +15 phút lúc 18:00 | Hạn mức tăng, giờ nghỉ vẫn 20:30 |

**Giới hạn theo nhóm.** Phụ huynh đặt được, ví dụ, trò chơi 45 phút mỗi ngày trong khi học tập không giới hạn. Hết giờ của nhóm thì ứng dụng trong nhóm được đóng sau 30 giây lưu bài, và trang web cùng nhóm bị chặn tới hết ngày.

![Hình 9. Trang Ứng dụng và web của phụ huynh, có giới hạn phút cho từng nhóm.](../anh/web-gioi-han-theo-nhom.png "8.8")

## 5.2. Lọc ứng dụng và trang web (F2)
**Ứng dụng.** Dịch vụ xem các tiến trình của trẻ mỗi giây một lần, tính mã SHA-256 của tệp chạy và so với danh sách. Đổi tên tệp không đổi mã băm nên vẫn bị nhận ra: Notepad đổi tên đã bị tắt khi thử trên Windows. Ngược lại, ứng dụng vừa tự cập nhật thì mã băm đổi nhưng tên tệp còn trùng, OGK áp luật cũ. Trẻ vừa mở ứng dụng bị chặn thì tắt ngay; ứng dụng đang mở mà ba mẹ mới chặn thì trẻ có 30 giây lưu bài.

**Trang web.** DNS proxy nghe ở `127.0.0.1:53` và `[::1]:53`, cả UDP và TCP. Chặn một tên miền là chặn luôn mọi tên miền con. Trang bị chặn được trả lời "không có tên này" (NXDOMAIN). Lý do được hiện bằng cửa sổ của khay, vì chèn trang thông báo vào HTTPS phải cài CA riêng lên máy trẻ.

![Hình 10. Trẻ mở trang bị chặn: cửa sổ ở góc phải nói lý do và ai đặt luật.](../anh/khay-trang-bi-chan.png "7.5")

**Phân loại.** Bảng `phan_loai.csv` có 224 mục.

| Nhóm | Số mục | Mặc định cho trẻ 6 đến 11 tuổi |
|---|---|---|
| Giáo dục | 91 | Cho phép |
| Giải trí | 42 | Cho phép |
| Trò chơi | 40 | Cho phép |
| Mạng xã hội | 41 | Chặn |
| Không phù hợp lứa tuổi | 10 | Chặn |
| Chưa phân loại | | Cho qua, có ghi lại để ba mẹ thấy |

Nhóm "không phù hợp" chỉ gồm tên miền thử nghiệm trung tính, đúng quy định của đề. Trang chưa phân loại được cho qua, vì chặn hết thì trẻ gần như không dùng được mạng. Cái giá là trang xấu chưa có trong bảng vẫn mở được.

**SafeSearch.** Khi trẻ mở Google, Bing, YouTube hay DuckDuckGo, proxy trả về bản tìm kiếm an toàn của chính dịch vụ đó, ví dụ `forcesafesearch.google.com`.

![Hình 11. Google báo Tìm kiếm an toàn đang bật và không đổi được trong phiên của trẻ.](../anh/safesearch-google-cat.png "5.5")

**Chống lách DNS.** Bốn luật Windows Firewall, chỉ áp cho tài khoản của trẻ, chặn cổng 53 và 853 ra ngoài và chặn HTTPS tới 26 địa chỉ DNS công cộng. Các luật đều có tên bắt đầu bằng `OGK-` và được gỡ khi dịch vụ dừng.

## 5.3. Ghi nhận và báo cáo (F3)
Web của phụ huynh có biểu đồ theo ngày và tuần, 10 ứng dụng và 10 tên miền dùng nhiều nhất, số lần bị chặn, danh sách yêu cầu, và nút tải báo cáo 7 ngày dạng CSV. Mỗi ứng dụng và trang web có hình riêng kèm tên nhóm. Những tên miền do Windows và trình duyệt tự gọi được gộp thành một dòng, để ba mẹ không hiểu nhầm là con đã mở.

Trẻ có trang "Hôm nay" với cùng số liệu, viết bằng câu ngắn và hình.

![Hình 12. Cùng một nguồn số liệu: trang Báo cáo của phụ huynh (trái) và trang Hôm nay của trẻ (phải). Số liệu trong hình là dữ liệu mẫu, không phải số đo.](../anh/web-hai-ben-cung-so-lieu.png)

Web dùng được trên điện thoại: thanh chức năng chuyển xuống dưới, các ô xếp thành một cột.

Dữ liệu tự xóa sau 90 ngày. Nút "Xóa toàn bộ dữ liệu của con tôi" xóa lịch sử, yêu cầu và ghép đôi trên server, và bộ đệm trên máy trẻ. Số phút đã dùng hôm nay được giữ tới hết ngày, nếu không thì xóa dữ liệu sẽ thành cách để trẻ có thêm giờ. Máy đang mất mạng cũng không gửi bù lên lại được những sự kiện cũ hơn lúc xóa.

![Hình 13. Ba trang ở khổ điện thoại 390 điểm: Hôm nay của trẻ, Tổng quan và Báo cáo của phụ huynh.](../anh/web-dien-thoai.png "11")

## 5.4. Cấu hình từ xa và gỡ cài đặt (F4)
Mọi thay đổi vào nhật ký kiểm toán: ai, lúc nào, từ IP nào, giá trị cũ và mới. Việc chỉnh đồng hồ, tắt khay và gỡ cài đặt cũng vào nhật ký này, vì 9 loại sự kiện của đề không có loại nào phù hợp và nhóm không tự thêm loại thứ mười.

Gỡ cài đặt hỏi mật khẩu phụ huynh trên máy trẻ và nhờ server kiểm qua TLS. Nhóm không cất dấu vân mật khẩu trên máy trẻ để kiểm lúc mất mạng, vì ai lấy được tệp đó thì dò được mật khẩu web của ba mẹ. Server hỏng hẳn thì người có quyền quản trị Windows vẫn gỡ được bằng `go_agent.bat --mat-server`.

# 6. Bảo mật và quyền riêng tư

## 6.1. Đối chiếu yêu cầu F5
| Hạng mục | Cách làm |
|---|---|
| Mật khẩu | Argon2id, tối thiểu 10 ký tự. Sai 5 lần khóa 15 phút, lưu trong database nên tắt server mở lại vẫn còn khóa. Mỗi IP tối đa 30 lần gõ trong 5 phút |
| Phiên | Cookie HttpOnly, Secure, SameSite=Lax, sống 12 giờ. Đăng xuất hủy phiên ở server. Mã CSRF ở mọi thao tác ghi |
| Kênh truyền | TLS 1.2 trở lên. Agent ghim CA, không tin kho chứng chỉ của Windows |
| Máy | Access token 15 phút, refresh token, thu hồi khi gỡ |
| Dữ liệu | AES-256-GCM cho trường nhạy cảm. Khóa sinh ngẫu nhiên lần chạy đầu, nằm trong `.env` ngoài thư mục dự án (trên Windows). Token trên máy trẻ bảo vệ bằng DPAPI |
| Phân quyền | Ba vai `parent`, `child-view`, `admin` |
| Máy trẻ | Thư mục dữ liệu chỉ SYSTEM và Administrators mở được; từ chối tài khoản quản trị làm tài khoản của trẻ |

## 6.2. Chống xem trộm bằng cách đổi số trên địa chỉ
Lỗi này (IDOR) xảy ra khi web chỉ ẩn nút mà không kiểm quyền. Trong OGK, mọi câu truy vấn về một trẻ đều kèm điều kiện `parent_id` là người đang đăng nhập. Không phải con của mình thì server trả lời "không tìm thấy", giống hệt khi số đó không tồn tại, nên người xem trộm cũng không biết trẻ nào có thật. Test tự động thử toàn bộ đường dẫn có số hiệu bằng tài khoản của phụ huynh khác, của trẻ và của quản trị.

## 6.3. Quản trị không xem được dữ liệu của trẻ
Vai quản trị chỉ có hai trang: danh sách phụ huynh để khóa hoặc mở, và nhật ký quản trị. Giới hạn phải nói rõ: người giữ máy chủ, có cả database lẫn khóa, vẫn đọc được. Vì vậy OGK hợp với mô hình gia đình tự giữ server.

## 6.4. Mô hình mối đe dọa
`THREATMODEL.md` phân tích 17 mối đe dọa theo STRIDE. Hai kịch bản đề bắt buộc:

- **Chính trẻ là người tấn công.** Trẻ có tài khoản Windows thường và ngồi trước máy. OGK chống được các cách cần quyền quản trị. OGK không chống được truy cập bằng địa chỉ IP, và dự đoán không chống được VPN có sẵn hay tài khoản Windows khác.
- **Bị lạm dụng để theo dõi người lớn.** OGK không có chế độ ẩn, không có chức năng đọc nội dung, cho người dùng máy xem cùng số liệu, và tự dừng khi không hiện được biểu tượng. OGK không ngăn được người có quyền quản trị ép cài, nhưng việc đó không thể diễn ra trong bí mật.

## 6.5. Khung pháp lý và quyết định thiết kế
Đề bài dẫn Nghị định 13/2023/NĐ-CP. Từ 01/01/2026, Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 có hiệu lực [1], và Nghị định 356/2025/NĐ-CP thay thế Nghị định 13/2023 [2]. Nhóm dựa vào quy định mới và giữ nguyên bước ghi nhận đồng ý mà đề yêu cầu.

| Quy định | Quyết định trong mã nguồn |
|---|---|
| Chỉ thu thập đúng phạm vi, mục đích cụ thể [1] | Hàm `cap_hai` rút tên miền về cấp hai trước khi ghi; bảng `events` chỉ có 7 cột |
| Lưu trong khoảng thời gian phù hợp với mục đích [1] | Hàm `don_cu` xóa dữ liệu quá 90 ngày mỗi khi server bật và mỗi 6 giờ |
| Người đại diện theo pháp luật thay trẻ thực hiện quyền của chủ thể dữ liệu [1] | Trường `dong_y` bắt buộc khi ghép máy; nút xóa dữ liệu của con |
| Ngừng xử lý khi rút lại sự đồng ý [1] | Gỡ máy thì server trả mã 410, agent xóa sạch bộ đệm và thôi ghi |
| Công bố đời sống riêng tư của trẻ từ đủ 07 tuổi cần cả trẻ và người đại diện đồng ý [1] | Không có chức năng chia sẻ; người ngoài gia đình không xem được |
| Trẻ em có quyền bí mật đời sống riêng tư (Điều 21), được bảo vệ trên môi trường mạng (Điều 54) [3] | Không đọc nội dung; Tổng đài 111 không bao giờ bị chặn |
| Luật An ninh mạng số 116/2025/QH15, hiệu lực 01/07/2026, có quy định phòng, chống xâm hại trẻ em trên mạng [4] | Lọc theo độ tuổi, SafeSearch, để ba mẹ đồng hành thay vì cấm hẳn |

Nhóm đọc tài liệu giới thiệu và bài tóm tắt, chưa đối chiếu từng điều với bản công báo.

# 7. Kỹ thuật mạng
Chương này tóm tắt. Bản đầy đủ là phụ lục `BaoCaoKyThuatMang.pdf`.

## 7.1. Đường đi của gói tin và lý do chọn DNS proxy
![Hình 14. Đường đi của câu hỏi DNS khi trẻ mở một trang.](../anh/so-do-goi-tin.png)

Gói bắt được trong máy ảo cho thấy `tiktok.com` được trả lời NXDOMAIN sau 0,5 ms và không có gói nào ra card mạng. `vi.wikipedia.org` thì được hỏi tiếp tới DNS của mạng.

So với tệp hosts, proxy HTTPS và bộ lọc WFP, DNS proxy là điểm cân bằng: chặn được trang HTTPS mà không phải giải mã, chỉ nhìn thấy tên miền nên hợp với nguyên tắc tối thiểu dữ liệu, và viết được bằng Python. Đổi lại, nó không lọc theo đường dẫn và không chặn được truy cập bằng IP.

## 7.2. Đường vòng
| Kết quả | Kỹ thuật |
|---|---|
| Chặn được, đã thử thật | Đổi DNS, hỏi DNS ngoài, DoT, DoH của Cloudflare, Google, Quad9; dừng hoặc giết dịch vụ; tắt khay; xóa luật tường lửa; sửa hosts; chỉnh đồng hồ; đổi tên ứng dụng |
| **Lách được**, đã thử thật | Vào bằng địa chỉ IP |
| **Chưa thử** | VPN và proxy công cộng, Safe Mode, USB khởi động, tài khoản Windows khác |

## 7.3. Hiệu năng
| Phép đo | Kết quả |
|---|---|
| Độ trễ DNS, không OGK | p50 0,37 ms, p95 0,47 ms (200 mẫu) |
| Độ trễ DNS, có OGK | p50 0,86 ms, p95 1,06 ms (200 mẫu) |
| Từ lúc bấm trên web tới lúc máy trẻ áp luật | p50 160 ms, p95 197 ms (30 mẫu) |
| CPU của dịch vụ | 0,47% lúc rảnh, 2,13% lúc cao điểm |
| RAM lớn nhất | Dịch vụ 49,5 MB, khay 77,8 MB |

![Hình 15. Độ trễ DNS, vẽ từ số thô trong docs/so-lieu/dns.csv. Chấm mờ là từng mẫu, chấm đậm là p50, vạch đứng là p95.](../anh/bieu-do-dns.png)

Server và máy ảo nằm trên cùng một máy thật khi đo, nên độ trễ qua mạng thật sẽ lớn hơn.

## 7.4. Chịu lỗi và thời gian
| Kịch bản | Kết quả |
|---|---|
| Agent bị giết | Windows chạy lại, lọc trở lại sau 1,58 đến 5,43 giây |
| Mất mạng 20 giây | Vẫn chặn; mở lại được trang thường sau 0,55 đến 0,60 giây |
| Server ngừng | Vẫn lọc; nối lại sau 5,07 đến 9,19 giây |
| Lùi đồng hồ 3 giờ | Vẫn đã dùng 102 phút, còn 48 phút; có ghi nhật ký |

# 8. Kiểm thử

## 8.1. Các lớp kiểm thử
| Lớp | Cách làm | Ví dụ |
|---|---|---|
| Đơn vị | Gọi thẳng hàm tính toán, đồng hồ giả | Hạn mức, lịch, lọc tên miền, đếm giờ |
| Web | Gọi server bằng trình khách thử, database tạm | Đăng nhập, CSRF, quyền sở hữu |
| Tích hợp | Chạy server TLS thật và agent thật với phần Windows giả | Xem bảng dưới |
| Trên Windows | Cài vào máy ảo, thử trong phiên của trẻ | DNS, khóa máy, khay, tường lửa |
| Bằng tay | Sinh viên bấm trên máy ảo | Khóa ngay, tự khóa 20:30, khởi động lại |

## 8.2. Kịch bản tích hợp
Các kịch bản dưới đây nằm trong `tests/test_ghep_noi.py`, trừ khi ghi khác.

| # | Kịch bản | Kiểm điều gì |
|---|---|---|
| 1 | Khóa ngay, mở khóa, cộng giờ, đổi luật | Tới máy trong dưới 5 giây |
| 2 | Trẻ xin giờ, mẹ duyệt | Trẻ thấy câu trả lời |
| 3 | Báo chặn nhầm được duyệt | Trang mở được |
| 4 | Mất mạng rồi có lại | Vẫn áp luật, gửi bù không trùng |
| 5 | Server tắt rồi mở lại | Agent tự nối |
| 6 | Gỡ máy, xóa dữ liệu | Máy trẻ xóa sạch bộ đệm |
| 7 | Server có chứng chỉ khác | Agent từ chối |
| 8 | Token hết hạn giữa chừng | Tự xin token mới |
| 9 | Mở trò chơi, mẹ chặn, trẻ báo nhầm, mẹ mở lại (`test_chan_ung_dung.py`) | Cả vòng chặn ứng dụng |
| 10 | Gỡ cài đặt hỏi mật khẩu qua TLS (`test_go_va_csv.py`) | Sai thì không gỡ |

## 8.3. Kết quả
![Hình 16. Kết quả chạy bộ test trên Windows 11 ngày 25/12/2026, dựng từ tệp docs/so-lieu/ket_qua_test_windows.txt.](../anh/ket-qua-test-windows.png "8")

Windows 11: 434 đạt, gồm 330 phần chung và 104 phần cửa sổ chạy trong phiên của trẻ. Khi viết code, nhóm chạy cùng bộ test này trên Linux cho nhanh, phần gọi Windows được giả lập: 431 đạt, 3 bỏ qua.

## 8.4. Đối chiếu tiêu chí nghiệm thu
| Tiêu chí của đề | Kết quả |
|---|---|
| Đặt hạn mức, khóa đúng hạn | Đạt trên Windows: cảnh báo, đếm ngược 60 giây rồi khóa |
| Ngoài khung giờ, khóa trong 5 giây | Đạt: lịch nghỉ 20:30, nhật ký ghi khóa lúc 20:30:01. Sinh viên đã kiểm |
| Sai số đếm giờ tối đa 30 giây mỗi giờ | **CHƯA ĐO** với đồng hồ bấm tay |
| Lùi đồng hồ 3 giờ | Đạt |
| Đổi tên tệp vẫn bị nhận diện | Đạt trên Windows |
| Chặn từ 95% trong 50 tên miền; 0 nhầm trên 20 trang giáo dục | Đạt: 50/50 và 0/20 |
| SafeSearch kiểm bằng DNS và trình duyệt | Đạt với Google, YouTube. Bing báo đang lọc nhưng ghi lý do là quốc gia, nên chưa chắc nhờ OGK |
| Đổi luật trong 60 giây, lệnh khẩn trong 5 giây | Đổi luật: p95 197 ms. Khóa ngay: test tự động dưới 5 giây, sinh viên đã thử trên máy ảo |
| Bảng phân loại từ 200 mục | Đạt: 224 mục |
| Từ 15 unit test, 5 kịch bản tích hợp | Đạt |
| Hai bộ đếm độc lập theo nhóm | Test tự động đạt. **CHƯA THỬ** với trò chơi thật trên Windows |
| Dùng được trên điện thoại | Đã xem 12 trang ở khổ 390 × 844 bằng trình duyệt. **CHƯA THỬ** trên điện thoại thật |

Con số 50/50 cho biết bộ lọc chạy đúng, không cho biết bảng phân loại phủ được bao nhiêu trang ngoài đời, vì phần lớn tên thử đã nằm trong bảng.

## 8.5. Đối chiếu yêu cầu chức năng
| Mục | Bắt buộc | Nên có |
|---|---|---|
| F1. Giới hạn thời gian | Đủ. Sai số đếm giờ **CHƯA ĐO** | Giới hạn theo nhóm |
| F2. Lọc ứng dụng và web | Đủ | Đối phó DNS-over-HTTPS, chống đổi DNS |
| F3. Ghi nhận và báo cáo | Đủ | Tải báo cáo tuần CSV |
| F4. Cấu hình từ xa | Đủ | Gỡ cài đặt bằng mật khẩu phụ huynh |
| F5. Bảo mật | Đủ, xem 6.1 | |

## 8.6. Lỗi đáng nhớ
Những lỗi này cho thấy vì sao phải thử trên máy thật, không chỉ chạy test.

| Lỗi | Nguyên nhân | Bài học |
|---|---|---|
| Trang bị chặn nhưng không hiện lý do, sau đó khay chết hẳn | Trùng tên tham số khi mở cửa sổ; một cửa sổ lỗi làm dừng cả vòng nhận việc | Thêm test đi đúng đường thật, từ dịch vụ tới cửa sổ. Một cửa sổ hỏng không được kéo theo cả khay |
| Cửa sổ lý do cướp bàn phím khi trẻ đang gõ | Trang bình thường có nhúng tên miền bị chặn | Cửa sổ tự bật không nhận bàn phím. Đo lại: từ 8/8 lượt bị cướp còn 0/8 |
| Khay giữ thêm khoảng 2,3 MB mỗi cửa sổ | Thư viện giao diện không quên cửa sổ đã đóng | Chỉ thấy khi đo bộ nhớ qua 60 cửa sổ |
| Thỉnh thoảng trang được phép báo lỗi mạng | DNS của mạng rớt một gói là OGK báo lỗi ngay | Hỏi lại thêm một lượt |
| Lịch 20:30 mà web ghi 20:29 | Cắt phần lẻ của giây | Làm tròn lên |

# 9. Đánh giá

## 9.1. Điểm mạnh
- Mọi quyết định chặn được đưa ra trên máy trẻ, nên mất mạng hay mất server vẫn đúng luật.
- Số liệu của trẻ và ba mẹ đi chung một hàm tính, nên không thể lệch nhau.
- Giới hạn được nói thẳng trong tài liệu và trong giao diện.

## 9.2. Hạn chế
| Hạn chế | Hướng xử lý |
|---|---|
| Vào bằng địa chỉ IP thì lách được | Bộ lọc WFP theo tên miền trong gói TLS (SNI) |
| Không chặn được VPN và máy chủ DoH lạ | Chặn ứng dụng VPN theo mã băm; cập nhật danh sách DoH |
| Bảng phân loại 224 mục còn nhỏ, do AI xếp và chưa có người rà | Rà tay, cho phụ huynh góp ý nhóm |
| Trò chơi trên web không trừ vào giờ của nhóm | Tiện ích trình duyệt, nhưng phải cân nhắc quyền riêng tư |
| Lúc tắt máy Windows không cho trả DNS | Tác vụ kiểm tra lúc khởi động, độc lập với dịch vụ |
| Chưa có xác thực hai yếu tố, chưa xóa hẳn được tài khoản | Thêm TOTP và nút xóa tài khoản |
| Chưa thử: Safe Mode, USB, VPN, tài khoản khác, sai số đếm giờ, điện thoại thật | Thử trước khi nộp |

## 9.3. Kết luận
OGK chứng minh rằng quản lý giờ dùng máy của trẻ không cần theo dõi lén. Lọc ở tầng DNS đủ để chặn phần lớn trang không hợp tuổi mà không đọc nội dung, và lưu luật trên máy giúp hệ thống chạy được khi mất mạng. Bộ lọc này không chống được mọi cách lách. Nhóm cho rằng điều đó chấp nhận được, vì mục tiêu là giúp ba mẹ và con thống nhất về giờ giấc, không phải thắng con trong một cuộc đuổi bắt kỹ thuật.

# 10. Phân công và sử dụng AI

## 10.1. Phân công và tự đánh giá đóng góp
| Thành viên | Việc đã làm | Đóng góp |
|---|---|---|
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |
| [ĐIỀN] | [ĐIỀN] | [ĐIỀN]% |

## 10.2. Sử dụng AI
Nhóm dùng Claude Code. AI viết phần lớn mã nguồn, test và bản nháp các tài liệu, gồm cả báo cáo này. Sinh viên chọn hướng làm, chốt hoặc duyệt các quyết định, và kiểm sản phẩm trên máy ảo. Một số quyết định kỹ thuật vẫn đang là lựa chọn tạm của AI, chờ sinh viên chốt.

`AI_USAGE.md` ghi theo từng phần: AI làm gì, sai gì, đã kiểm bằng cách nào và ai kiểm. `QUYET_DINH.md` ghi ai chốt từng quyết định.

# Tài liệu tham khảo
1. Tài liệu quán triệt nội dung cơ bản của Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15, Trường Đại học Tiền Giang. https://www.tgu.edu.vn/upload/files/Tailieu-gioithieu-LuatBaovedulieucanhan.pdf
2. PwC Việt Nam, Quy định mới về bảo vệ dữ liệu cá nhân (Nghị định 356/2025/NĐ-CP), 28/01/2026. https://www.pwc.com/vn/vn/publications/legal-news-brief/20260128-new-rules-personal-data-protection.html
3. Luật Trẻ em số 102/2016/QH13. https://hoatieu.vn/phap-luat/luat-tre-em-so-102-2016-qh13-110797
4. Luật An ninh mạng số 116/2025/QH15. https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Luat-An-ninh-mang-2025-so-116-2025-QH15-666020.aspx
5. RFC 1035, Domain Names: Implementation and Specification. https://www.rfc-editor.org/rfc/rfc1035
6. RFC 8484, DNS Queries over HTTPS (DoH). https://www.rfc-editor.org/rfc/rfc8484
7. RFC 7858, Specification for DNS over Transport Layer Security. https://www.rfc-editor.org/rfc/rfc7858
8. OWASP Application Security Verification Standard 4.0.3. https://owasp.org/www-project-application-security-verification-standard/

# Phụ lục: tài liệu kèm theo
| Tệp | Nội dung |
|---|---|
| `README.md` | Cài đặt, tài khoản demo |
| `docs/BaoCaoKyThuatMang.pdf` | Phụ lục M1 đến M6 |
| `docs/PRIVACY.md`, `docs/PRIVACY_CHO_TRE.md` | Dữ liệu, mục đích, thời hạn, người xem; bản cho trẻ đọc |
| `docs/THREATMODEL.md` | STRIDE, ASVS, phạm vi sử dụng hợp pháp |
| `docs/GIAO_THUC.md` | Đặc tả giao thức đầy đủ |
| `docs/DO_DAC.md`, `docs/so-lieu/` | Số liệu và cách đo |
| `docs/QUYET_DINH.md` | Các quyết định, phương án bị loại, ai chốt |
| `docs/AI_USAGE.md` | Khai báo sử dụng AI |
