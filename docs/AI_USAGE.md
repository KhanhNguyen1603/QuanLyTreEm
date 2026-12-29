# NHẬT KÝ VÀ KHAI BÁO SỬ DỤNG CÔNG CỤ AI

- **Đồ án môn học:** Xây dựng ứng dụng hỗ trợ quản lý việc sử dụng máy tính của trẻ em (*OpenGuard Kids*)
- **Môn học:** Mạng máy tính — Khoa Công nghệ Thông tin, Trường Đại học Khoa học Tự nhiên (HCMUS)
- **Công cụ AI sử dụng:** Claude Code (Anthropic)
- **Thời gian thực hiện:** 24/12/2026 – 29/12/2026

---

## 0. Nguyên tắc sử dụng AI và cam kết trung thực học thuật

Trong quá trình xây dựng đồ án, nhóm sử dụng **Claude Code** như một trợ lý kỹ thuật có kiểm soát, phân định rõ vai trò giữa sinh viên và công cụ AI:

- **Vai trò của sinh viên:** Phân tích yêu cầu đề bài và ràng buộc đạo đức (NT1–NT6, danh mục cấm); trực tiếp lựa chọn kiến trúc, công nghệ và các quyết định thiết kế then chốt; duyệt giao diện web và khay hệ thống; thực nghiệm kiểm thử các kịch bản chính trên Windows 11; phát hiện lỗi giao diện và hành vi; rà soát đối chiếu sản phẩm với đề bài và chịu trách nhiệm cuối cùng về mã nguồn, số liệu cũng như nội dung báo cáo và sản phẩm cuối cùng.
- **Vai trò của công cụ AI:** Hỗ trợ sinh mã nguồn (FastAPI, SQLAlchemy, agent Windows, Jinja2/HTMX, bộ vẽ SVG), sinh bộ kiểm thử tự động, hỗ trợ viết kịch bản đo đạc hiệu năng và dựng bản nháp tài liệu kỹ thuật dựa trên mã nguồn và số liệu đo thực tế.
- **Cam kết trung thực và bảo mật:**

1. Không sử dụng AI để bịa đặt số đo hiệu năng, kết quả kiểm thử hay ảnh chụp màn hình; mọi số liệu báo cáo đều thu thập từ chạy thử thực tế trên Windows 11.
2. Tuyệt đối tuân thủ danh mục cấm của đề bài (không ẩn tiến trình/dịch vụ, không thu thập dữ liệu ngoài lược đồ 7 trường – 9 loại sự kiện ở mục F3, không dùng tên miền có nội dung người lớn để kiểm thử).
3. Mọi khóa bí mật, mật khẩu, token, biến môi trường (`.env`) và mã khôi phục xuất hiện trong quá trình làm việc đều đã được ẩn thành `[ĐÃ CHE]` trong phần phụ lục log ở cuối tài liệu.
4. Các hạng mục còn giới hạn kiểm thử được ghi nhận rõ ràng tại Mục 4 thay vì che giấu.

---

## 1. Khai báo tổng quan theo từng thành phần sản phẩm

Bảng dưới đây tóm tắt toàn bộ phạm vi sử dụng công cụ AI đối chiếu theo từng thư mục/tệp nộp bài của đồ án:

| Thành phần / Thư mục | Công cụ AI | Phần việc AI hỗ trợ | Quyết định của sinh viên & Phương thức kiểm chứng |
| :--- | :--- | :--- | :--- |
| **Giao diện web** (`/dashboard`, `demo/du_lieu_gia.py`, `tools/ve_nhan_vat.py`) | Claude Code | Dựng giao diện web cho phụ huynh, trẻ em và quản trị viên bằng Jinja2 + HTMX; tự vẽ nhân vật SVG và nhúng font cục bộ (không dùng CDN bên thứ ba). | Sinh viên chọn Jinja2 + HTMX thay React, cung cấp ảnh mẫu phong cách màu sắc, yêu cầu sửa bản đầu thô cứng; kiểm chứng bằng 69+ test web, kiểm thử trình duyệt Chromium ở cỡ máy tính (1280px) và điện thoại (375px), và sinh viên mở xem trực tiếp. |
| **Khay hệ thống & Cửa sổ trẻ em** (`agent/khay/`) | Claude Code | Xây dựng biểu tượng khay (`pystray`) và các cửa sổ tương tác (`CustomTkinter`: xem giờ còn lại, xin thêm giờ, báo chặn nhầm, màn hình minh bạch, ghép máy, cảnh báo 10/5/1 phút & ân hạn 60 giây). | Sinh viên chọn `pystray + CustomTkinter` thay PySide6 để cài gọn; sinh viên phát hiện lỗi chữ sát nút và lỗi sập khay trên Windows; kiểm chứng bằng 92 test cửa sổ ở độ phóng 100/125/150%, đo không cướp tiêu điểm bàn phím (0/8 lượt) và chạy thật trong phiên tài khoản `Be`. |
| **Máy chủ điều phối & Bảo mật** (`/server`) | Claude Code | Hiện thực API và giao diện trên FastAPI + SQLAlchemy + SQLite WAL + Uvicorn TLS; băm mật khẩu Argon2id, khóa tạm 15 phút sau 5 lần sai, chống CSRF, phân quyền chống IDOR ở truy vấn SQL, mã hóa AES-GCM, nhật ký kiểm toán, xác thực 2 bước (TOTP), nhắn tin & tệp đính kèm. | Sinh viên chốt cơ chế mã khôi phục thay vì để admin đặt lại mật khẩu (bảo vệ quyền riêng tư), chốt phạm vi nút "Xóa toàn bộ dữ liệu của con" và nhật ký kiểm toán; kiểm chứng qua hơn 200 test backend/bảo mật, kiểm tra đối chiếu mã TOTP chuẩn RFC 6238 và chạy thực tế qua HTTPS. |
| **Agent Windows & Kiểm soát mạng/ứng dụng** (`/agent`) | Claude Code | Xây dựng dịch vụ Windows `OGKAgent` (quyền LocalSystem), bộ đếm thời gian thực theo đồng hồ đơn điệu (`monotonic`), chặn ứng dụng theo tiến trình + mã băm SHA-256, DNS proxy cục bộ `127.0.0.1:53` (224 tên miền, 6 nhóm, SafeSearch, DoH canary), luật tường lửa `OGK-`, bộ đệm SQLite ngoại tuyến và giao thức heartbeat/WebSocket. | Sinh viên xác định yêu cầu chạy thực tế trên Windows và quy trình gỡ cài đặt bằng mật khẩu phụ huynh; kiểm chứng trực tiếp trên Windows 11 với tài khoản thường `Be` (đổi tên `notepad.exe` vẫn bị chặn, khóa máy đúng hạn, tự phục hồi dịch vụ sau 3,1–3,4 giây, dừng dịch vụ khôi phục DNS và tường lửa sạch). |
| **Kiểm thử tự động, Đo đạc & Đóng gói** (`/tests`, `/tools`, `/dist`) | Claude Code | Viết bộ kiểm thử đơn vị và tích hợp (`pytest`); viết công cụ đo độ trễ DNS, CPU/RAM, độ trễ đồng bộ luật, bắt gói DNS, kiểm tra 50+20 tên miền; đóng gói tệp thực thi `.exe` bằng PyInstaller. | Chạy đạt **508 test trên Windows 11**; đo thực tế 50/50 tên miền chặn, 20/20 tên miền giáo dục không dương tính giả, độ trễ đổi luật ~0,1 giây, đếm giờ 10 phút lệch 1 giây; sinh viên kiểm thử trực tiếp khóa/mở/cộng giờ và tự khởi động trên Windows 11. |
| **Tài liệu & Báo cáo** (`/docs`, `/README.md`) | Claude Code | Dựng bản nháp `BaoCao.docx`, `BaoCaoKyThuatMang.pdf`, `PRIVACY.md`, `PRIVACY_CHO_TRE.md`, `THREATMODEL.md`, `GIAO_THUC.md`, `DO_DAC.md`, `README.md`, kịch bản video. | Đối chiếu chéo từng mục với mã nguồn và đề bài (`DOI_CHIEU_DE.md`), soát lại các tài liệu RFC và trang web trích dẫn, chỉnh lại bố cục báo cáo và sơ đồ kiến trúc sau khi rà soát phát hiện sai lệch so với mã nguồn. |

---

## 2. Nhật ký sử dụng AI theo dòng thời gian

Nhật ký dưới đây ghi nhận đầy đủ quá trình làm việc theo trình tự thời gian từ khi bắt đầu dựng nguyên mẫu đến lúc hoàn thiện sản phẩm, bao gồm các sai sót thực tế của AI và cách nhóm phát hiện, xử lý.

### Ngày 24/12/2026 (09:40 – 11:06) — Thiết kế và dựng nguyên mẫu giao diện (dữ liệu giả)

| Hạng mục | Công cụ AI | Nội dung giao AI | Lỗi / Thiếu sót của AI phát hiện được | Cách kiểm chứng và khắc phục |
| :--- | :--- | :--- | :--- | :--- |
| Khởi tạo Git, kiến trúc màn hình, khung web phụ huynh (`demo/du_lieu_gia.py`, `server/`, `dashboard/`) | Claude Code | Thiết kế danh sách màn hình (phụ huynh, trẻ em, khay máy bé), tạo dữ liệu giả đồng nhất (1 phụ huynh, 2 trẻ, 3 máy, 1 tuần dùng) và dựng trang Đăng nhập, Đăng ký, Tổng quan, Yêu cầu. | Danh sách màn hình ban đầu thiếu màn hình ghép đôi trên máy bé và màn hình admin; trang đăng ký bị lỗi trùng tên biến khi nhập sai biểu mẫu; bản giao diện đầu thô cứng và đẩy 3 nút lệnh khẩn ra ngoài khung điện thoại 375px. | Sinh viên bổ sung 2 màn hình thiếu, đưa ảnh mẫu thẩm mỹ để thiết kế lại; kiểm chứng bằng 27 test tự động, kiểm thử hiển thị trên Chromium ở 1280px và 375px; sinh viên trực tiếp chạy web, xem giao diện bản mới và xác nhận đạt. |
| Hoàn thiện các trang quản trị phụ huynh & web của trẻ | Claude Code | Xây dựng các trang Báo cáo, Lịch tuần 7×48, Ứng dụng & Web (6 nhóm + danh sách miễn chặn), Con & Máy, Lịch sử thay đổi, Admin, Mã khôi phục, và 4 trang minh bạch cho trẻ em. | Tên miền dài bị bóp gãy chữ trên điện thoại; nút "Bỏ chặn" đối với ứng dụng bị trẻ báo nhầm xử lý nhầm sang tên miền web; thanh kéo lịch sai màu. | Sửa mã nguồn và bổ sung kiểm thử; đạt 69 test tự động; kiểm thử đồng thời hai vai trò trên Chromium (1280px & 375px). Sinh viên trực tiếp kiểm tra báo cáo, kéo lưu lịch tuần, thử chặn miễn trừ `tongdai111.vn`, trang admin và giao diện web của trẻ. |
| Khay hệ thống và 9 cửa sổ cục bộ trên máy trẻ (`agent/khay/`) | Claude Code | Hiện thực biểu tượng khay (`pystray`), menu chuột phải và toàn bộ cửa sổ cục bộ bằng `CustomTkinter` (hoạt động cả khi mất mạng). | Font chữ rơi về font hệ thống; lỗi sai số tham số khi bấm menu làm khay không chạy; bản đầu đặt tọa độ cứng khiến chữ đè nhau, tràn thẻ và sát mép nút; thiếu mục giờ giấc trong màn hình minh bạch; test bố cục ban đầu chưa bắt được lỗi chữ sát mép. | Sinh viên xem giao diện phát hiện chữ và nút quá sát nhau; AI viết lại bộ tự đo kích thước chữ (`ve.py`), xuất hình nét gấp 3 cho độ phóng DPI cao. Kiểm chứng 88 test tự động đo bố cục ở 100%, 125%, 150%; sinh viên tự chạy test, mở thử các cửa sổ và xác nhận đạt. |

### Ngày 24/12/2026 (12:27 – 16:54) — Xây dựng Server thật, Agent Windows và Giao thức đồng bộ

| Hạng mục | Công cụ AI | Nội dung giao AI | Lỗi / Thiếu sót của AI phát hiện được | Cách kiểm chứng và khắc phục |
| :--- | :--- | :--- | :--- | :--- |
| Máy chủ thật & nối giao diện web (`/server`) | Claude Code | Thay dữ liệu giả bằng SQLite WAL + SQLAlchemy, mã hóa AES-GCM, băm mật khẩu Argon2id, khóa tạm 15 phút sau 5 lần sai, chống CSRF, phân quyền chống IDOR, chạy HTTPS tự ký. | Tắt server bị treo hơn 20 giây khi trình duyệt đang mở kết nối; thẻ Tổng quan hiển thị nhầm nhãn "khóa lúc" thay vì "mở lại lúc" khi khóa ngoài khung giờ; thao tác xóa dữ liệu con suýt xóa luôn danh sách ứng dụng cho phép; kiểu MIME `.js` có rủi ro sai trên Windows. | Khắc phục cả 4 lỗi; đạt 205 test tự động (chạy trên cả Python 3.11 và 3.14); đối chiếu ảnh chụp 18 trang web ở hai cỡ màn hình so với bản giao diện sinh viên đã duyệt; kiểm thử 29/29 bước thao tác thật trên Chromium qua HTTPS. |
| Lõi tính toán của Agent (`agent/tinh_toan/`) | Claude Code | Hiện thực bộ đếm giờ, chống chỉnh đồng hồ, đối chiếu tiến trình kèm SHA-256 và bảng phân loại 224 tên miền theo 6 nhóm. | Logic "+15 phút" ban đầu cấp dư giờ khi sát khung giờ nghỉ; mặc định tin tưởng mọi tệp trong thư mục `Windows` nên trẻ có thể lách qua `Windows\Temp`; thông báo cảnh báo hiển thị "còn 5 phút" dù chỉ còn 3 phút. | Sửa cả 3 lỗi logic, loại `Windows\Temp` khỏi vùng tin cậy; kiểm chứng đạt 242 test tự động (trong đó bổ sung kiểm tra chống lách và bảng mã UTF-8 trên Windows). |
| Dịch vụ `OGKAgent`, DNS proxy và cài đặt Windows 11 (`agent/`, `docs/CAI_AGENT.md`) | Claude Code | Hiện thực dịch vụ chạy quyền LocalSystem, khay thật, DNS proxy `127.0.0.1:53`, khóa màn hình, kịch bản cài/gỡ và sao lưu khôi phục DNS. | Lời giải thích khi đăng nhập ngoài giờ bị xóa trước khi khay kịp đọc; đổi DNS của máy trước khi xác định máy chủ DNS chuyển tiếp; dùng một hằng số `pywin32` không tồn tại; lưu khóa mã hóa ở vị trí tài khoản trẻ có thể đọc. | Khắc phục toàn bộ và siết quyền ACL; cài đặt thực tế trên Windows 11: 281 test đạt; kiểm chứng chặn DNS, dừng dịch vụ, kết thúc ngang tiến trình, gỡ và cài lại đều tự khôi phục DNS sạch sẽ. |
| Giao thức đồng bộ & Chặn ứng dụng + Tường lửa (`docs/GIAO_THUC.md`, `agent/`, `server/`) | Claude Code | Đặc tả và hiện thực ghép máy bằng mã 8 ký tự, cặp token truy cập/làm mới, nhịp tim 60 giây, lệnh khẩn WebSocket (<5 giây), hàng đợi gửi bù chống trùng (idempotency), chặn ứng dụng theo SHA-256 và luật tường lửa `OGK-`. | Một yêu cầu lỗi định dạng có thể làm tắc hàng chờ gửi bù; test chống trùng ban đầu kiểm nhầm mục; cài đè bị từ chối do khay cũ giữ tệp; nhật ký báo oan lùi đồng hồ khi đồng hồ Windows lệch sẵn. | Siết kiểm thử gửi bù (cố ý cài 7 lỗi để xác minh test bắt được); chạy thật trên Windows 11 với tài khoản `Be`: đổi tên `notepad.exe` vẫn bị tắt, tài khoản `Be` không vượt được ra DNS ngoài/DoH bằng IP, độ trễ đồng bộ luật ~0,1 giây (10 lần đo), lệnh Khóa ngay 1,7 giây. |

### Ngày 24/12/2026 (17:48 – 23:19) — Kiểm thử thực tế, Sửa lỗi sâu, Đo đạc M1–M6 và Tài liệu

| Hạng mục | Công cụ AI | Nội dung giao AI | Lỗi / Thiếu sót của AI phát hiện được | Cách kiểm chứng và khắc phục |
| :--- | :--- | :--- | :--- | :--- |
| Khắc phục lỗi sập khay & chống cướp bàn phím | Claude Code | Sửa lỗi sinh viên gặp khi chạy khay trên tài khoản `Be`, và hiện thực cơ chế cửa sổ tự bật không giành tiêu điểm bàn phím. | Lỗi do AI viết trước đó: hàm `mo` đặt trùng tên tham số `ten` làm chết khay khi mở cửa sổ giải thích (test cũ gọi thẳng cửa sổ nên không lộ); bản sửa chống cướp bàn phím đầu tiên làm cửa sổ nhảy lên góc trái màn hình. | Bổ sung 20 test đầu-cuối (dịch vụ → khay → cửa sổ); kiểm chứng trực tiếp trong phiên `Be` trên Windows 11: 92 test cửa sổ đạt, 0/8 lượt bị cướp bàn phím, đúng vị trí hiển thị. |
| Hai vòng kiểm thử thao tác thật toàn hệ thống | Claude Code | Thử tay toàn bộ chức năng trên Windows 11 (tài khoản `Be`) và giao diện web 3 vai trò (máy tính + điện thoại), kiểm tra chịu lỗi và chỉnh đồng hồ. | Phát hiện 8 lỗi hiển thị và chịu lỗi (dịch vụ DNS mạng chậm làm trẻ thấy trang lỗi; giờ khóa `20:30` hiển thị thành `20:29`; trang phụ huynh không tự hiện yêu cầu mới; địa chỉ sai hiện thông báo tiếng Anh; cửa sổ chặn cũ còn sót sau khi phụ huynh bỏ chặn; sai lệch số phút hiển thị khi Khóa ngay). | Sửa toàn bộ 8 lỗi và thêm test hồi quy; kiểm chứng giết dịch vụ 2 lần trên Windows 11 tự sống lại sau 3,1 giây và 3,4 giây; chỉnh đồng hồ sang ngày hôm sau không tăng hạn mức. |
| Đo đạc kỹ thuật M1–M6 & kiểm thử thực nghiệm (`tools/do_*.py`, `docs/DO_DAC.md`) | Claude Code | Đo 50 tên miền chặn + 20 tên miền giáo dục, độ trễ DNS (p50/p95), CPU/RAM, độ trễ đổi luật, bắt gói DNS, kiểm thử SafeSearch, DoH trên Edge và lùi đồng hồ đúng 3 giờ. | Phát hiện khay bị rò rỉ ~2,3 MB RAM mỗi cửa sổ do `CustomTkinter` không giải phóng; lần đo CPU rảnh đầu đặt sai thứ tự (đo ngay sau tải cao); bộ thử đầu có 1 tên miền không tồn tại; trang kiểm tra YouTube bản tiếng Việt báo sai trạng thái hạn chế. | Sửa dứt điểm rò rỉ bộ nhớ (RAM đứng yên 37 MB sau 60 cửa sổ); đo lại chuẩn xác: chặn 50/50 tên miền, 0/20 dương tính giả; kiểm chứng SafeSearch bằng `nslookup` và Edge. **Sinh viên trực tiếp kiểm chứng trên Windows 11 (24/12):** Khóa ngay, lời giải thích lúc đăng nhập lại, Mở khóa, tự khóa đúng lịch 20:30 (nhật ký 20:30:01), +15 phút ngoài giờ và tự chạy sau khi khởi động lại Windows. |
| Nhóm tính năng NÊN CÓ (ngân sách nhóm, CSV, gỡ bằng mật khẩu) | Claude Code | Hiện thực giới hạn giờ theo nhóm ứng dụng, xuất báo cáo CSV và quy trình gỡ cài đặt bắt buộc xác thực mật khẩu phụ huynh. | Thiếu 1 dòng import, trùng tên tham số (test tự động bắt được ngay); trước đó agent ghi nhận ứng dụng Microsoft Store thành tên tiến trình khung chung của Windows. | Sửa triệt để và thêm 35 test; đạt 418 test trên Windows 11; thử gỡ cài đặt trực tiếp trên Windows 11 với 3 tình huống (sai mật khẩu, mất kết nối server, đúng mật khẩu) đều hoạt động chuẩn xác. |
| Dựng bộ tài liệu & báo cáo ban đầu (`README`, `PRIVACY`, `THREATMODEL`, `BaoCao.docx`, `BaoCaoKyThuatMang.pdf`) | Claude Code | Tổng hợp dữ liệu từ mã nguồn, ghi chú quyết định của nhóm và `DO_DAC.md` thành bộ tài liệu nộp bài; bổ sung bộ lọc che bí mật cho `tools/xuat_chat.py`. | Bản nháp đầu ghi nhầm thứ tự lọc web (SafeSearch xét sau luật nhóm thay vì trước), nhầm thời hạn giữ tên máy, vẽ nhầm vị trí trình duyệt phụ huynh trên sơ đồ, và có dòng trống thừa trong bảng Word. | Đối chiếu lại trực tiếp với mã nguồn để sửa toàn bộ sai sót; kiểm tra lại cấu trúc bảng và bố cục xuất Word/PDF. |

### Ngày 25/12/2026 (00:55 – 13:38) — Tinh chỉnh giao diện, Đóng gói .exe và Tính năng nâng cao

| Hạng mục | Công cụ AI | Nội dung giao AI | Lỗi / Thiếu sót của AI phát hiện được | Cách kiểm chứng và khắc phục |
| :--- | :--- | :--- | :--- | :--- |
| Rà soát khớp đề, chỉnh giao diện & dữ liệu mẫu | Claude Code | Bổ sung đủ 3 trường nhịp tim (mục 4.3), khung nhắc khi mở lại trang bị chặn (NT4), ghim biểu tượng khay Windows 11 (NT1), thêm logo ứng dụng, gộp tên miền phụ, xây dựng bộ dữ liệu mẫu gần gũi và trình bày lại báo cáo. | Bản trước để nhịp tim thiếu trường và biểu tượng dễ bị Windows 11 thu vào khay ẩn; cộng giờ gần nửa đêm web hiển thị quá 0h nhưng máy khóa lúc 0h; dữ liệu mẫu ban đầu chứa ứng dụng ít phổ biến; báo cáo bản đầu mục lục trống, hình nhỏ. | Sinh viên góp ý thẩm mỹ báo cáo và duyệt lại ảnh giao diện bản mới; sửa toàn bộ lỗi, đạt 434 test trên Windows 11. |
| Đóng gói bộ cài `.exe` (`tools/dong_goi.py`, `tools/exe_*.py`) | Claude Code | Đóng gói server và bộ cài agent thành tệp thực thi `.exe` độc lập bằng PyInstaller trên Windows 11, cập nhật `README.md`. | Chưa phát hiện lỗi nghiêm trọng trong quá trình đóng gói. | Thử chạy trực tiếp trên Windows 11: chạy server `.exe` mở web sau ~2 giây; bộ cài agent chạy ~30 giây, giữ được trạng thái ghép máy, từ chối gỡ khi sai mật khẩu; thử gỡ sạch và cài lại từ đầu thành công. |
| Viết lại báo cáo theo chuẩn học thuật & xử lý lỗi trên máy Windows thật | Claude Code | Tổ chức lại `BaoCao.docx` có tóm tắt, cơ sở lý thuyết, trích dẫn RFC đánh số; xử lý lỗi sinh viên gặp khi cài trên máy Windows thật (cửa sổ báo chặn `facebook.com`, `zalo.me` bật liên tục). | Bản nháp báo cáo đổi nhầm cụm "client–server" ở bảng 1.1; phán đoán ban đầu về nguyên nhân bật thông báo liên tục (cho rằng do ứng dụng Zalo chạy nền) chưa đúng hẳn; phiên bản nhắc thưa dần sau đó lại gây lỗi chỉ cảnh báo 5/100 lượt khi bé tự mở lại trang bị chặn. | Đối chiếu 8 tài liệu RFC và 5 nguồn web trích dẫn; sửa cơ chế lọc nền so với thao tác chủ động của trẻ và chạy kiểm chứng mô phỏng 100 lượt mở lại trang đạt 100/100 cảnh báo. |
| 4 mục CÓ THÌ TỐT & giao tiếp đa phương tiện (ảnh, giọng nói) | Claude Code | Hiện thực nhiệm vụ thưởng giờ, nhắc nghỉ mắt 20-20-20, tạm nghỉ 2 giờ, xác thực 2 bước (TOTP), nhắn tin hai chiều kèm gửi ảnh/giọng nói và nộp ảnh hoàn thành nhiệm vụ; biên soạn kịch bản video. | AI hiểu nhầm một tin nhắn nên ban đầu bỏ sót yêu cầu ảnh/giọng nói; bản đầu chụp camera ra ảnh đen khi khung video nằm ngoài vùng hiển thị màn hình. | Sửa mã nguồn (`server/tep.py`, `dashboard/static/tep.js`), bổ sung 44 test mới, cập nhật `PRIVACY.md` và `THREATMODEL.md`, đối chiếu mã TOTP đúng chuẩn RFC 6238. |

### Ngày 29/12/2026 (15:27 – 16:16) — Đối chiếu tổng thể đề bài và Hoàn thiện kiểm thử

| Hạng mục | Công cụ AI | Nội dung giao AI | Lỗi / Thiếu sót của AI phát hiện được | Cách kiểm chứng và khắc phục |
| :--- | :--- | :--- | :--- | :--- |
| Thử nghiệm webcam/micro thật, soát 8 điểm lệch đề (`DOI_CHIEU_DE.md`), đo đếm giờ & chốt báo cáo | Claude Code | Soát toàn bộ sản phẩm so với đề bài gốc, sửa 8 điểm còn lệch hoặc thiếu, viết công cụ đo đếm giờ tự động (`tools/do_dem_gio.py`), thử nghiệm thêm kịch bản lách bằng tài khoản khác và sắp lại báo cáo đúng khung đề. | Khay giả dùng trong kiểm thử không báo ngược trạng thái làm 1 test chập chờn trên Windows; báo cáo bản trước ghi sót việc đã hiện thực xác thực 2 bước (TOTP). | Chạy lại toàn bộ **508 test tự động đạt 100% trên Windows 11**; đo đếm giờ tự động 10 phút lệch 1 giây (vượt xa yêu cầu ±30 giây/giờ); thử chụp ảnh, nộp ảnh nhiệm vụ và ghi âm 4 giây bằng webcam và micro thật của laptop (phụ huynh xem ảnh và phát âm thanh thành công). |

---

## 3. Các quyết định kỹ thuật do sinh viên chốt & Bài học rút ra khi dùng AI

### 3.1. Các quyết định thiết kế then chốt do sinh viên lựa chọn

Thay vì để AI tự quyết, nhóm trực tiếp cân nhắc ưu/nhược điểm và chốt các phương án phù hợp nhất với đề bài. Các phương án do AI đề xuất đều được nhóm đọc lại trước khi giữ:

1. **Công nghệ Web (`Jinja2 + HTMX` thay vì `React`):** Giảm số công cụ cần cài và vận hành, đồng nhất bằng Python để cài đặt thuận tiện trong 15 phút trên máy sạch.
2. **Quên mật khẩu phụ huynh (Mã khôi phục một lần thay vì để Admin đặt lại):** Ngăn nguy cơ quản trị viên tự đặt lại mật khẩu rồi truy cập dữ liệu của trẻ; không phụ thuộc dịch vụ gửi email bên thứ ba.
3. **Giao diện máy trẻ (`pystray + CustomTkinter` thay vì `PySide6`):** Gọn nhẹ, ít phụ thuộc, đủ đáp ứng cửa sổ nhỏ và hoạt động ngoại tuyến.
4. **Bảo toàn lược đồ 9 loại sự kiện cố định (mục F3):** Các sự kiện bất thường (chỉnh đồng hồ, tắt khay, gỡ cài đặt) được ghi vào nhật ký kiểm toán thay vì tự ý mở rộng bảng sự kiện của đề.
5. **Phạm vi nút "Xóa toàn bộ dữ liệu của con":** Xóa lịch sử, yêu cầu và ghép đôi nhưng giữ tài khoản trẻ và số phút đã dùng trong ngày để tránh trẻ lợi dụng thao tác xóa nhằm đặt lại hạn mức giờ.
6. **Gỡ cài đặt hợp pháp:** Yêu cầu xác thực mật khẩu phụ huynh với máy chủ và ghi nhật ký, chống trẻ tự gỡ mà không dùng kỹ thuật chống gỡ kiểu mã độc.
7. **Không cướp tiêu điểm bàn phím:** Cửa sổ thông báo/cảnh báo tự bật không giật con trỏ gõ khi trẻ đang làm bài.

### 3.2. Các nhóm lỗi điển hình của AI và bài học kiểm chứng

Qua quá trình sử dụng Claude Code, nhóm rút ra 5 nhóm lỗi mà AI thường mắc phải và không thể bỏ qua khâu kiểm thử thực tế:

- **Lỗi chỉ lộ khi ghép hệ thống trên Windows 11 thật:** AI viết code vượt qua các unit test tách rời, nhưng khi ghép dịch vụ LocalSystem với khay hệ thống trên Windows 11 lại lộ lỗi trùng tên tham số, khóa tệp khi cài đè và rò rỉ bộ nhớ CustomTkinter (~2,3 MB/cửa sổ).
- **Lỗi giao diện ở màn hình nhỏ và độ phóng DPI cao:** Các bản dựng đầu của AI dễ bị tràn chữ, sát mép nút hoặc che nút trên màn hình điện thoại 375px; cần kiểm thử bằng ảnh chụp đa độ phân giải và có mắt người duyệt trực tiếp.
- **Lỗ hổng logic biên và bảo mật:** AI từng tin nhầm thư mục `Windows\Temp`, tính cộng giờ lố sang khung giờ nghỉ/qua nửa đêm, hoặc suýt xóa nhầm danh sách ứng dụng cho phép khi dọn dữ liệu.
- **Nhầm lẫn khi kiểm chứng hành vi bên ngoài:** AI từng đọc nhầm trạng thái SafeSearch YouTube trên trang tiếng Việt; cần đối chiếu đa nguồn (`nslookup`, bản tiếng Anh, trình duyệt thật).
- **Sai lệch giữa tài liệu và mã nguồn:** Khi sinh bản nháp báo cáo nhanh, AI có thể mô tả nhầm thứ tự lọc web hoặc vẽ sai vị trí thành phần trên sơ đồ; mọi chi tiết kỹ thuật trong báo cáo đều phải đối chiếu lại trực tiếp từ mã nguồn.

---

## 4. Phạm vi kiểm chứng và các giới hạn còn lại

Để đảm bảo tính trung thực học thuật, nhóm phân tách rõ những hạng mục đã được kiểm chứng thực nghiệm và các giới hạn còn tồn tại:

### 4.1. Hạng mục đã kiểm chứng thực nghiệm

- Bộ kiểm thử tự động: **508 test đạt 100% trên Windows 11**.
- Kiểm thử trực tiếp trên Windows 11 với tài khoản chuẩn `Be`: khóa máy tức thì, mở khóa, hiển thị lời giải thích khi đăng nhập lại, tự khóa đúng lịch 20:30, cộng thêm 15 phút ngoài giờ, tự chạy dịch vụ sau khi khởi động lại Windows, đổi tên `notepad.exe` vẫn bị chặn, tự phục hồi dịch vụ sau 3,1–3,4 giây khi bị kết thúc ngang.
- Thực nghiệm mạng và đo đạc: chặn 50/50 tên miền kiểm thử, 0/20 dương tính giả trên tên miền giáo dục, SafeSearch, đối phó DoH, tường lửa `OGK-`, lùi đồng hồ 3 giờ, đo độ trễ DNS/đổi luật và bắt gói tin.
- Kiểm thử đa phương tiện trên phần cứng laptop thật (webcam, micro): chụp ảnh, nộp ảnh nhiệm vụ và gửi tin nhắn thoại 4 giây thành công.

### 4.2. Các giới hạn được ghi nhận minh bạch

- Chưa kiểm thử cài đặt bộ `.exe` trên một máy Windows 11 hoàn toàn sạch chưa từng cài Python (mới thử gỡ sạch và cài lại bằng `.exe` trên Windows 11 đã cài môi trường).
- Chưa kiểm thử quét mã QR TOTP và gửi ảnh/giọng nói trên điện thoại di động vật lý (mới kiểm thử trên trình duyệt giả lập kích thước điện thoại 375px và laptop).
- Một số kịch bản đường vòng ở mức hệ điều hành khởi động (Safe Mode, khởi động từ USB, VPN thương mại ngoài) được phân tích cơ chế và nêu rõ giới hạn kỹ thuật trong báo cáo M3 thay vì vượt phạm vi dịch vụ user-space/LocalSystem.
- Các quy định pháp luật Việt Nam được tham khảo từ tài liệu giới thiệu và văn bản tóm tắt công khai, chưa đối chiếu trực tiếp toàn văn công báo in; danh sách 224 tên miền phân loại cần tiếp tục được rà soát bổ sung khi mở rộng thực tế.

---

## 5. Phụ lục: Trích đoạn hội thoại thực tế với AI (Log tiêu biểu)

Phụ lục dưới đây tuyển chọn **10 trích đoạn hội thoại tiêu biểu** từ hai phiên làm việc chính với Claude Code (`0da0a2f9-feaa-45de-824f-d5aab154f481` và `cefb3a24-1eae-4262-b0e3-6eeddfaa4cbb`). Mỗi trích đoạn đi kèm một **khung tóm tắt kỹ thuật** nhằm làm rõ vấn đề sinh viên thẩm định và kết quả kiểm chứng thực tế trên Windows 11.

- **Quy tắc trích xuất:** Nội dung bám sát lịch sử hội thoại thực tế, chỉ chuẩn hóa chính tả, dấu câu và lược gọn các đoạn dài lặp lại bằng ký hiệu `[...]` để thuận tiện theo dõi; mật khẩu, token và khóa bí mật được ẩn thành `[ĐÃ CHE]`.

---

### Trích đoạn 1 — Thiết kế kiến trúc tổng thể và danh sách màn hình (24/12/2026 · 09:40)

> **Trọng tâm thẩm định:** Sinh viên yêu cầu dựng nguyên mẫu giao diện trước khi làm backend, đồng thời chủ động rà soát lỗ hổng phiên đăng nhập khi phụ huynh và trẻ dùng chung máy, yêu cầu bổ sung màn hình ghép đôi có xác nhận của cha mẹ và cơ chế ngăn quản trị viên xem dữ liệu của trẻ.

**SINH VIÊN:** Chào bạn. Mình làm đồ án công cụ giúp phụ huynh đồng hành với con khi con dùng máy tính Windows, đề ở `docs/QuanLyMayTinhTreEm.md`. Mình muốn nhìn thấy sản phẩm trước rồi mới làm phần bên trong. Trước hết bạn tạo Git cho thư mục này, rồi tóm tắt cho mình trong khoảng 10 dòng: hệ thống có những phần nào, phần nào nằm trên máy bé, phần nào trên server. Sau đó chỉ làm giao diện bằng dữ liệu giả, chưa có server thật, chưa đụng DNS hay khóa máy:
1. Web của phụ huynh.
2. Web của bé, chung một trang đăng nhập với phụ huynh.
3. Khay và các cửa sổ trên máy bé.

Dữ liệu giả để một chỗ, giống dữ liệu thật sau này: một mẹ, hai bé, ba máy, một tuần sử dụng. Bạn liệt kê các màn hình của từng phần cho mình duyệt trước khi vẽ. Phần khay và đăng nhập mình muốn: bấm trái mở web của bé và tự đăng nhập không hỏi mật khẩu; chuột phải mở 4 cửa sổ Python (Còn bao nhiêu giờ, Xin thêm giờ, Báo chặn nhầm, Ứng dụng này ghi nhận gì về em) mất mạng vẫn mở được. Bạn xem có chỗ nào khó dùng hoặc dễ thành lỗ hổng bảo mật thì phân tích giúp mình.

**AI:** Git đã xong: nhánh `main`, commit đầu `b371b00`. Hệ thống gồm hai phía: (1) **Trên máy bé:** dịch vụ `OGKAgent` chạy ngầm quyền LocalSystem (đếm giờ, chặn ứng dụng, DNS proxy lọc web, bộ đệm SQLite ngoại tuyến) và khay chạy dưới tài khoản của bé; (2) **Trên server:** FastAPI + SQLite quản lý tài khoản, luật, sự kiện, yêu cầu, nhật ký và phục vụ một web chung phân giao diện theo vai trò; hai bên trao đổi qua heartbeat 60 giây và WebSocket cho lệnh khẩn dưới 5 giây. [...]

**SINH VIÊN:** Mình duyệt danh sách màn hình, các mục đề xuất bổ sung và cách chia 4 phần. Về kịch bản bé bấm khay khi mẹ quên đăng xuất, bạn phân tích thêm: nếu bé bấm khay đúng lúc mẹ đang sửa luật dở trên trình duyệt đó thì mẹ có bị mất phần đang sửa không?

Ngoài ra mình thấy bản đề xuất còn thiếu hai chỗ quan trọng: (1) Web có tạo mã ghép đôi nhưng trên máy bé chưa có màn hình nhập mã — chỗ đó cần chọn tài khoản Windows của bé và cho phụ huynh xác nhận đồng ý; (2) Đề yêu cầu ba vai trò nhưng hiện mới có phụ huynh và bé — vậy Admin cần màn hình gì, và thiết kế thế nào để Admin không xem được dữ liệu cá nhân của trẻ?

**AI:** Đã ghi nhận các điểm bạn duyệt vào `docs/QUYET_DINH.md`, bổ sung hai màn hình còn thiếu (ghép đôi trên máy bé và quản trị viên) vào kế hoạch và tra cứu quy định về sự đồng ý khi xử lý dữ liệu trẻ em để thiết kế đúng bước xác nhận trên màn hình ghép đôi.

---

### Trích đoạn 2 — Phân tích và chốt công nghệ Web: Jinja2 + HTMX thay vì React (24/12/2026 · 09:50)

> **Trọng tâm thẩm định:** Sinh viên yêu cầu phân tích kỹ sự khác nhau về kiến trúc dựng giao diện, chi phí triển khai trong 15 phút và khả năng bảo trì giữa `Jinja2 + HTMX` và `React` trước khi chốt phương án đồng nhất bằng Python.

**SINH VIÊN:** Bạn giải thích kỹ hơn giúp mình sự khác nhau cốt lõi giữa làm web bằng Jinja2 + HTMX và React. Hai hướng này khác nhau ở đâu, ưu nhược điểm ra sao và phương án nào phù hợp hơn cho đồ án này?

**AI:** Khác nhau cốt lõi là **ai dựng ra trang web**: với Jinja2 + HTMX là server, với React là trình duyệt. Mình khuyên chọn **Jinja2 + HTMX** cho đồ án này:
- **Lịch 7×48 kéo chuột:** React hợp hơn; với Jinja2 thì dùng một tệp JavaScript nhỏ để kéo tô màu rồi bấm Lưu gửi cả bảng.
- **Các trang còn lại:** Jinja2 gọn hơn (Tổng quan, Yêu cầu, Báo cáo, Lịch sử, web của bé và admin chủ yếu hiển thị dữ liệu và bấm nút).
- **Cài đặt trong 15 phút:** Jinja2 an toàn hơn vì chỉ cần Python; React thêm bước build bằng Node.js.
- **Bảo mật:** ngang nhau vì quyền sở hữu luôn phải kiểm tra ở server.

**Nhược điểm của Jinja2 + HTMX:** dễ mất chữ đang gõ nếu cập nhật đè vào ô nhập (phải chỉ cập nhật phần số liệu), và server trả cả HTML lẫn JSON nên phần tính toán cần dùng chung một chỗ. [...] Theo bạn, đồ án mình hợp với cách nào hơn và vì sao?

**SINH VIÊN:** Mình chọn Jinja2 + HTMX vì dự án dùng Python và FastAPI là chính, giữ một hệ sinh thái sẽ đơn giản, dễ cài đặt và dễ kiểm soát hơn so với việc phải thêm công cụ build của React.

**AI:** Chốt Q4: **Jinja2 + HTMX**. Lý do "dự án dùng Python là chính, một ngôn ngữ thì đơn giản hơn" hoàn toàn vững. Lưu ý thêm về mặt kỹ thuật: React chỉ cần Node.js lúc build (build xong FastAPI vẫn phát file tĩnh được), còn điểm khác biệt thực sự là nơi dựng HTML và số bộ công cụ cần cài đặt, bảo trì.

---

### Trích đoạn 3 — Sinh viên kiểm thử bản giao diện đầu, phản hồi thẩm mỹ và loại bỏ thành phần trái NT2 (24/12/2026 · 10:05)

> **Trọng tâm thẩm định & kiểm chứng:** Sinh viên trực tiếp mở chạy thử bản web đầu tiên, xác nhận chức năng hoạt động đúng nhưng đánh giá giao diện còn thô cứng, cung cấp 3 ảnh định hướng thẩm mỹ; đồng thời cùng AI rà soát và loại bỏ 3 chi tiết từ ảnh mẫu vì vi phạm nguyên tắc tối thiểu dữ liệu (NT2).

**SINH VIÊN:** Mình vừa mở chạy thử bản web đầu tiên: các chức năng đã chạy tốt nhưng giao diện còn hơi thô, cứng và chưa thân thiện với trẻ. Mình gửi 3 ảnh mẫu để định hướng phong cách giao diện (không cần làm giống y chang). Cửa sổ khay dành cho trẻ có thể nhiều hình ảnh và màu sắc hơn, còn bên web có thể tiết chế bớt vì cả phụ huynh và trẻ em đều dùng, bạn làm kỹ và đẹp nhất có thể nhé. `[gửi 3 ảnh mẫu]`

**AI:** Đồng ý, bản đầu đúng chức năng nhưng trông như biểu mẫu hành chính. Từ ba ảnh mẫu, mình thiết kế lại theo bảng màu xanh trời – mint, thẻ trắng bo tròn, vòng tròn cam (đã dùng) và xanh lá (còn lại), nút viên thuốc và nhân vật thú tự vẽ bằng SVG (không cắt từ ảnh mẫu để tránh bản quyền), nhúng sẵn font tiếng Việt cục bộ trong dự án. [...]

**Ba thành phần trong ảnh mẫu sẽ không đưa vào sản phẩm vì trái yêu cầu đề bài:**
1. **"Chụp màn hình lỗi":** đề cấm thu thập ảnh chụp màn hình (NT2).
2. **Ô dán "Đường dẫn (Link)":** đề cấm lưu URL đầy đủ — thay bằng danh sách chọn tên miền vừa bị chặn.
3. **Nút "Cài đặt phụ huynh":** giữ đúng thiết kế phụ huynh chỉ thao tác trên web. [...]

**SINH VIÊN:** Giao diện mới mình xem lại thấy ổn và đẹp rồi. Tiếp theo còn quyết định bảo mật nào quan trọng cần chốt không?

---

### Trích đoạn 4 — Thẩm định bảo mật và chốt cơ chế quên mật khẩu phụ huynh (24/12/2026 · 10:15)

> **Trọng tâm thẩm định:** So sánh 3 cơ chế khôi phục tài khoản phụ huynh theo tiêu chí quyền riêng tư và không phụ thuộc dịch vụ bên thứ ba; sinh viên chốt phương án **Mã khôi phục một lần** (lưu dạng băm) để ngăn quản trị viên lạm quyền xem dữ liệu của trẻ.

**AI:** Cần chốt Q16 trước khi thiết kế màn hình "Quên mật khẩu", vì chọn sai sẽ tạo lỗ hổng để admin xem được dữ liệu của trẻ:
- **A. Admin đặt lại giúp:** tiện nhưng admin có thể tự dùng mã để vào tài khoản phụ huynh và xem dữ liệu của trẻ.
- **B. Mã khôi phục (khuyên chọn):** hiện đúng một lần khi đăng ký để phụ huynh lưu lại; server chỉ lưu bản băm; dùng xong sẽ cấp mã mới, đăng xuất mọi phiên cũ và ghi nhật ký kiểm toán.
- **C. Gửi link qua email:** thường phải qua dịch vụ email bên thứ ba, trái ràng buộc không gửi dữ liệu ra ngoài.

Bạn chọn A, B hay C và vì sao?

**SINH VIÊN:** Q16 mình chốt phương án B (mã khôi phục), vì nguyên tắc là không để Admin có khả năng truy cập vào tài khoản phụ huynh hay xem được dữ liệu của trẻ. Phần 1 mình đã kiểm tra xong và ổn rồi, bạn commit rồi triển khai tiếp phần 2 nhé.

**AI:** Chốt Q16: **phương án B, mã khôi phục**. Lý do của bạn đi đúng trọng tâm bảo mật của đề bài.

---

### Trích đoạn 5 — Sinh viên kiểm thử web phụ huynh & web trẻ, chốt thư viện khay hệ thống (24/12/2026 · 10:40)

> **Trọng tâm thẩm định & kiểm chứng:** Sinh viên trực tiếp mở web kiểm tra từng tính năng (báo cáo, kéo lưu lịch tuần 7×48, kiểm tra miễn chặn `tongdai111.vn`, trang admin, giao diện web của trẻ), sau đó đặt câu hỏi kỹ thuật đánh giá chất lượng đồ họa giữa `pystray + CustomTkinter` và `PySide6` theo tiêu chí cài đặt nhanh gọn trong 15 phút.

**SINH VIÊN:** Mình vừa mở kiểm tra phần 2 rồi: trang báo cáo, kéo chọn và lưu lịch tuần 7×48, thử chặn tên miền miễn trừ `tongdai111.vn` và trang admin đều chạy đúng yêu cầu.

**AI:** Đã ghi nhận phần 2 đạt và hoàn thiện phần 3 (giao diện web của bé gồm 4 màn hình minh bạch cùng cơ chế tách phiên khi mở từ khay, đạt 69 test tự động). [...]

**SINH VIÊN:** Mình vừa mở thử giao diện web của bé, thấy hiển thị và thao tác rất tốt. Sang phần khay hệ thống (system tray), vì mục tiêu là cài đặt nhanh gọn trong 15 phút nên mình nghiêng về `pystray + CustomTkinter`. Cho mình hỏi kỹ: về chất lượng giao diện, `CustomTkinter` có thể đạt độ đẹp tương đương `PySide6` không?

**AI:** **Không hẳn bằng nhau.** `CustomTkinter` vẫn dựng được cửa sổ đẹp nhưng phải đi đường vòng: ảnh thú và vòng giờ phải xuất sẵn PNG, nền không trong suốt thật, còn `pystray` và cửa sổ chạy hai vòng lặp riêng nên phải phối hợp bằng hàng đợi tin nhắn để tránh treo. Đổi lại bộ cài nhẹ, ít phụ thuộc và dễ bảo trì. Với mục tiêu của nhóm, **chọn `pystray + CustomTkinter` là hợp lý**. Bạn chốt phương án này chứ?

**SINH VIÊN:** Ổn, vì cửa sổ khay trên Windows kích thước nhỏ chứ không hiển thị toàn màn hình nên hạn chế đồ họa không quá đáng kể, đổi lại cài đặt rất gọn. Bạn triển khai theo hướng này nhé.

**AI:** Chốt `pystray + CustomTkinter`. Để tránh mờ hình khi màn hình Windows phóng to 125–150%, mình sẽ xuất ảnh ở độ phân giải gấp 3 rồi thu lại.

---

### Trích đoạn 6 — Sinh viên phát hiện lỗi bố cục cửa sổ khay, chạy test và nghiệm thu UI/UX (24/12/2026 · 11:00)

> **Trọng tâm thẩm định & kiểm chứng:** Sau khi xem cửa sổ khay đầu tiên, sinh viên kiểm tra bộ 9 cửa sổ cục bộ và phát hiện lỗi chữ sát mép nút gây rối; yêu cầu chỉnh lại bộ tự đo kích thước chữ (kèm test bố cục ở 100%, 125%, 150%), sau đó tự chạy `pytest` và mở xem lại để nghiệm thu.

**SINH VIÊN:** Cửa sổ đầu tiên nhìn tốt và đẹp rồi, bạn vẽ tiếp toàn bộ các cửa sổ còn lại theo đúng phong cách này nhé.

**AI:** Đã dựng đủ tám cửa sổ còn lại: Xin thêm giờ, Báo chặn nhầm, Ứng dụng này ghi nhận gì về em, Thông báo khởi động, Bị chặn, Cảnh báo 10-5-1 phút, Đếm ngược 60 giây và Ghép đôi 4 bước. [...]

**SINH VIÊN:** Mình xem thử giao diện các cửa sổ mới thấy phần chữ và các nút bấm còn hơi sát nhau, nhìn hơi rối. Bạn rà soát và căn chỉnh lại cho thoáng hơn nhé.

**AI:** Nhận xét của bạn rất chuẩn: bản đầu đặt tọa độ cứng nên có chỗ chữ đè nhau và tràn khỏi thẻ. **Mình đã viết lại bộ xếp chữ tự đo cho cả chín cửa sổ** (commit `b9d3894`, đạt 88 test): mọi cửa sổ dùng chung quy chuẩn khoảng cách, tự đo chiều cao chữ trước khi đặt thành phần kế tiếp và có test tự động kiểm tra chữ đè, tràn, sát mép ở độ phóng 100%, 125% và 150%. [...]

**SINH VIÊN:** Mình vừa tự chạy bộ test và mở xem lại các cửa sổ, giao diện UI/UX đã gọn và ổn rồi. Bước tiếp theo nhóm sẽ triển khai phần nào?

---

### Trích đoạn 7 — Đặt tiêu chí nghiệm thu Server thật và chốt chính sách xóa dữ liệu (24/12/2026 · 12:27)

> **Trọng tâm thẩm định:** Sinh viên đưa ra bộ tiêu chí nghiệm thu bảo mật cụ thể cho máy chủ thật (3 vai trò, khóa 15 phút sau 5 lần sai, chống IDOR, tương thích Windows UTF-8), đồng thời chốt nguyên tắc nhật ký kiểm toán và phạm vi xóa dữ liệu nhằm ngăn trẻ lợi dụng thao tác xóa để đặt lại hạn mức giờ.

**SINH VIÊN:** Giao diện xong rồi, giờ triển khai server thật để thay dữ liệu giả trên web. Mình cần nghiệm thu đủ các tiêu chí sau:
- Đăng ký, đăng nhập thật bằng email và mật khẩu, phân đủ 3 vai trò phụ huynh, bé và admin.
- Phụ huynh đổi luật, thêm con, duyệt yêu cầu, tắt server mở lại dữ liệu vẫn giữ nguyên.
- Nhập sai mật khẩu 5 lần thì khóa tạm 15 phút.
- Chống IDOR: bé không vào được trang của mẹ, phụ huynh này không xem được con của phụ huynh khác, admin không xem được dữ liệu của bé.
- Giao diện giữ nguyên như bản đã duyệt.

Mình chốt hai quyết định thiết kế: (1) Q9: bé chỉnh đồng hồ hay tắt khay thì ghi vào nhật ký kiểm toán (giữ nguyên 9 loại sự kiện cố định của đề); (2) Q15: khi phụ huynh bấm xóa dữ liệu của con thì xóa lịch sử, yêu cầu và ghép đôi nhưng giữ tài khoản của bé và giữ số phút đã dùng hôm nay để bé không lợi dụng đặt lại giờ. Code phải đọc/ghi UTF-8 rõ ràng, không lưu mật khẩu hay khóa trong mã nguồn và đảm bảo chạy mượt trên Windows.

**AI:** Đã hiện thực `server/kho.py` với điều kiện lọc `parent_id` ngay trong mọi truy vấn SQL để chống IDOR. Server thật đạt 205 test tự động (29/29 bước bấm thử qua HTTPS đạt) và lõi tính toán của agent (đếm giờ, chống chỉnh đồng hồ, 224 tên miền 6 nhóm, nhận diện ứng dụng theo SHA-256) đạt 242 test.

---

### Trích đoạn 8 — Sinh viên phát hiện lỗi sập khay trên Windows 11 và chốt chống cướp bàn phím (24/12/2026 · 17:48)

> **Trọng tâm thẩm định & kiểm chứng:** Khi thử nghiệm thực tế bằng tài khoản chuẩn `Be` trên Windows 11, sinh viên phát hiện lỗi khay treo chết ngay sau khi chặn trang web (`TypeError: multiple values for argument 'ten'`), yêu cầu sửa 6 hạng mục kèm test đầu-cuối (dịch vụ → khay → cửa sổ) và chốt cơ chế cửa sổ tự bật không giành tiêu điểm bàn phím.

**SINH VIÊN:** Mình vừa thử trực tiếp trên tài khoản `Be` ở Windows 11: trang web bị chặn đúng nhưng không hiện cửa sổ giải thích lý do, sau đó bấm bất kỳ mục nào của khay cũng đứng im. Nguyên nhân là `TypeError: UngDung.mo() got multiple values for argument 'ten'` (`agent/khay/__main__.py` dòng 43 và 71): `bi_chan`, `bao_chan`, `tra_loi` đều truyền `ten=...` làm vỡ vòng lặp `_doc_viec` nên khay chết hẳn.

Bạn kiểm tra lại và xử lý đủ 6 điểm:
1. Sửa lỗi trùng tên tham số cho cả ba cửa sổ.
2. Một cửa sổ lỗi không được làm dừng `_doc_viec`, và lỗi phải ghi đầy đủ ra nhật ký.
3. Nhịp khay gửi về phải báo luồng cửa sổ còn sống để dịch vụ tự mở lại khay nếu treo.
4. Yêu cầu xin giờ từ hôm trước chưa được trả lời không được chặn bé gửi yêu cầu hôm nay.
5. Kiểm tra xem trang web có nhúng miền bị chặn có làm cửa sổ bật lên cướp bàn phím không; nếu có thì đề xuất phương án cho mình chọn.
6. Bổ sung test đầu-cuối: dịch vụ giao việc → `NguonThat` → `_doc_viec` → mở cửa sổ cho đủ mọi loại việc.

**AI:** Chẩn đoán hoàn toàn chính xác. Đã sửa các mục 1, 2, 3, 4, 6 (commit `d59d970`), thêm 20 test đường thật và xử lý thêm lỗi cửa sổ lý do bị nằm khuất dưới trình duyệt Edge.

**Đề xuất cho mục 5 (cửa sổ tự bật — Q28):** Thực nghiệm cho thấy Be đang gõ bị cướp tiêu điểm bàn phím 8/8 lần.
- **A (khuyên chọn):** vẫn hiện ở góc phải dưới nhưng không giành tiêu điểm bàn phím (0/8 lần bị cướp).
- **B:** khung nhỏ tự đóng sau 15 giây (dễ lỡ lý do).
- **C:** không bật thông báo khi chặn web (dễ trái NT4).

Bạn chọn phương án nào?

**SINH VIÊN:** Mình chọn phương án A để vẫn giải thích rõ lý do cho trẻ đúng nguyên tắc NT4 mà không làm gián đoạn việc gõ bài.

**AI:** Chốt A (commit `f68eb8d`). Kiểm chứng trực tiếp bằng khay thật trong phiên `Be` trên Windows 11: số lần bị cướp bàn phím giảm từ 8/8 xuống **0/8 lượt**, khắc phục lỗi vị trí cửa sổ và đạt 92 test cửa sổ.

---

### Trích đoạn 9 — Sinh viên nghiệm thu khóa máy, lịch 20:30, cộng 15 phút và tự khởi động Windows 11 (24/12/2026 · 20:30)

> **Trọng tâm thẩm định & kiểm chứng:** Sinh viên trực tiếp chạy 4 kịch bản nghiệm thu liên tiếp trên Windows 11 bằng tài khoản `Be`: Khóa ngay & đăng nhập lại xem lý do, tự khóa đúng lịch 20:30, mở +15 phút khi đang khóa và khởi động lại Windows 11 để xác minh dịch vụ `OGKAgent` tự phục hồi.

**SINH VIÊN:** Mình đã thử trực tiếp việc 1 (Khóa ngay, đăng nhập lại xem lời giải thích và Mở khóa) trên Windows 11, thấy hoạt động ổn rồi.

**AI:** Đã ghi nhận việc 1 đạt. Bạn để tài khoản `Be` mở tới 20:30 để kiểm chứng tiếp cảnh báo 5 phút, đếm ngược 60 giây và tự khóa theo lịch. [...]

**SINH VIÊN:** Mình vừa kiểm tra chức năng tự khóa đúng lịch lúc 20:30, hoạt động ổn rồi. Khi máy đang bị khóa mình bấm mở cộng thêm 15 phút để test tiếp vẫn hoạt động bình thường đúng không? Còn tính năng nào cần kiểm tra thêm nữa không?

**AI:** Nhật ký hệ thống khớp chính xác: máy khóa lúc **20:30:01**, và khi Khóa ngay thì đăng nhập lại khoảng 5 giây sau máy khóa tiếp. Đồng thời lỗi rò rỉ bộ nhớ của khay đã xử lý dứt điểm: 60 cửa sổ liên tiếp RAM giữ ổn định ở **37 MB** (trước đó tăng tới 180 MB). Bước tiếp theo bạn bấm **+15 phút** ngoài giờ và khởi động lại Windows 11 để xác minh dịch vụ tự chạy. [...]

**Kết quả sau khi khởi động lại Windows 11:** Windows lên lúc 20:38:11, dịch vụ `OGKAgent` khởi chạy lúc 20:38:24, khay hiện lúc 20:38:32; `tiktok.com`, `facebook.com` tiếp tục bị chặn; Wikipedia và Hocmai mở bình thường; số phút đã dùng được giữ nguyên.

**SINH VIÊN:** Mình đã kiểm tra xong +15 phút ngoài giờ và khởi động lại Windows 11, dịch vụ tự chạy và chặn web ổn rồi.

---

### Trích đoạn 10 — Duyệt danh sách miễn chặn thật và chốt giới hạn giờ theo nhóm ứng dụng (24/12/2026 · 21:15)

> **Trọng tâm thẩm định & kiểm chứng:** Sinh viên đặt thứ tự ưu tiên hoàn thiện 5 hạng mục cốt lõi trước khi viết báo cáo: thẩm định tên miền thật của cổng trường học và dịch vụ khẩn cấp 111–113–114–115, chốt chính sách ngân sách nhóm Trò chơi, xuất CSV, gỡ cài đặt bằng mật khẩu phụ huynh và kiểm thử thực nghiệm SafeSearch/DoH/lùi đồng hồ 3 giờ.

**SINH VIÊN:** Bỏ chữ "Chờ chốt" trên giao diện web giúp mình, rồi ưu tiên hoàn thiện 5 việc sau theo thứ tự trước khi viết báo cáo:
1. Q17: đề xuất danh sách tên miền thật của cổng trường học và các dịch vụ khẩn cấp, kiểm tra hoạt động rồi gửi mình duyệt.
2. Giới hạn giờ riêng theo nhóm ứng dụng (ví dụ nhóm Trò chơi 45 phút).
3. Xuất báo cáo tuần ra tệp CSV.
4. Gỡ cài đặt bắt buộc xác thực mật khẩu phụ huynh.
5. Kiểm thử thực tế SafeSearch, bật DoH trên trình duyệt thật và lùi đồng hồ đúng 3 giờ, lưu ảnh kết quả.

**AI:** Đã kiểm tra và tổng hợp danh sách miễn chặn chính thức (Q17): Bộ Giáo dục và Đào tạo (`moet.gov.vn`), Sở GD Hà Nội (`hanoi.edu.vn`), Ngành GD TP.HCM (`hcm.edu.vn`), Mạng giáo dục `vnedu.vn`, Bộ Công an 113 (`bocongan.gov.vn`), Cảnh sát PCCC 114 (`canhsatpccc.gov.vn`), Cấp cứu 115 TP.HCM (`115.org.vn`, `ttcapcuu115.medinet.gov.vn`) và Tổng đài 111 (`tongdai111.vn`). Bạn chọn **A** (dùng đúng danh sách đã xác minh trên) hay **B** (miễn chặn toàn bộ đuôi `.edu.vn`)?

**SINH VIÊN:** Mình duyệt phương án A để kiểm soát rõ từng tên miền chính thức.

**AI:** Chốt **A** (commit `9e7f0c8`). Sang việc 2 (giới hạn giờ nhóm Trò chơi): khi hết 45 phút, bạn chọn **A** (đóng ứng dụng trò chơi kèm chặn các trang web trò chơi tới hết ngày, có cảnh báo trước và 30 giây lưu bài) hay **B** (chỉ đóng ứng dụng, giữ nguyên trang web)?

**SINH VIÊN:** Mình chọn phương án A để tránh trẻ chuyển sang chơi game trên trình duyệt khi đã hết giờ ứng dụng.

**AI:** Chốt **A** (Q29). Đã hoàn thiện cả 5 hạng mục (commit `ae7ec78`, **418 test đạt trên Windows 11**): giới hạn theo nhóm hoạt động chuẩn xác, trang Báo cáo có nút tải CSV 7 ngày, quy trình gỡ cài đặt bằng mật khẩu phụ huynh vượt qua đủ 3 kịch bản (sai mật khẩu, mất kết nối server, đúng mật khẩu) và trả DNS sạch; kiểm thử Edge thật xác nhận SafeSearch (Google, Bing, YouTube), đối phó DoH và lùi đồng hồ Windows 3 giờ không tăng hạn mức.

**SINH VIÊN:** Mình duyệt kết quả. Bây giờ bắt đầu tổng hợp và hoàn thiện bộ tài liệu nộp bài nhé.
