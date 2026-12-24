# KẾ HOẠCH TRIỂN KHAI TOÀN DIỆN ĐỒ ÁN: OGK - CHILDREN CONTROL
> **Hệ thống Quản lý và Đồng hành Máy tính Trẻ em**  
> *Môn học: Mạng máy tính — Nhóm 03 sinh viên — Thời lượng: **04 tuần (Chiến dịch thần tốc)***  
> *Tài liệu tham chiếu gốc: [QuanLyMayTinhTreEm.md](file:///home/qkhanh/Code/ChildrenControl/docs/QuanLyMayTinhTreEm.md)*

---

## MỤC LỤC
1. [Các Quyết Định Kiến Trúc Cần Nhóm Chốt (ADRs)](#1-các-quyết-định-kiến-trúc-cần-nhóm-chốt-adrs)
2. [Cấu Trúc Thư Mục Dự Án Chuẩn Đề Bài](#2-cấu-trúc-thư-mục-dự-án-chuẩn-đề-bài)
3. [Lộ Trình Triển Khai 4 Tuần Thần Tốc — Triết Lý UI-First](#3-lộ-trình-triển-khai-4-tuần-thần-tốc--triết-lý-ui-first)
   * [Giai đoạn 1: Agent UI-First & Lõi Lọc App/Mạng (Tuần 1)](#giai-đoạn-1-agent-ui-first--lõi-lọc-appmạng-tuần-1)
   * [Giai đoạn 2: UI Cảnh Báo, Lõi Đếm Giờ & Windows Service (Tuần 2)](#giai-đoạn-2-ui-cảnh-báo-lõi-đếm-giờ--windows-service-tuần-2)
   * [Giai đoạn 3: Web Dashboard UI-First (Tuần 3 — Ngày 15–16)](#giai-đoạn-3-web-dashboard-ui-first-tuần-3--ngày-1516)
   * [Giai đoạn 4: Máy Chủ FastAPI, CSDL & Bảo Mật Thật (Tuần 3 — Ngày 17–19)](#giai-đoạn-4-máy-chủ-fastapi-csdl--bảo-mật-thật-tuần-3--ngày-1719)
   * [Giai đoạn 5: Tích Hợp Real-time WebSocket, HMAC & Ngoại Tuyến (Tuần 3 — Ngày 20–21)](#giai-đoạn-5-tích-hợp-real-time-websocket-hmac--ngoại-tuyến-tuần-3--ngày-2021)
   * [Giai đoạn 6: Thực Nghiệm M1–M6, Kiểm Thử & Hồ Sơ Điểm 10 (Tuần 4)](#giai-đoạn-6-thực-nghiệm-m1m6-kiểm-thử--hồ-sơ-điểm-10-tuần-4)
4. [Bảng Đối Chiếu 100% Sản Phẩm & Tiêu Chí Nghiệm Thu](#4-bảng-đối-chiếu-100-sản-phẩm--tiêu-chí-nghiệm-thu)

---

## 1. CÁC QUYẾT ĐỊNH KIẾN TRÚC CẦN NHÓM CHỐT (ADRs)

Trước khi viết những dòng code đầu tiên, cả nhóm cần thảo luận và thống nhất **08 quyết định kỹ thuật then chốt** (bám sát yêu cầu kiến trúc & vấn đáp trong [QuanLyMayTinhTreEm.md](file:///home/qkhanh/Code/ChildrenControl/docs/QuanLyMayTinhTreEm.md)). Giảng viên sẽ hỏi trực tiếp những điểm này khi vấn đáp.

### ❓ Quyết định 1: Chính sách ngoại tuyến khi hết hạn (Fail-Open hay Fail-Closed?)
* **Ngữ cảnh**: Sau $N$ ngày máy trẻ bị mất mạng hoàn toàn (không liên lạc được với Server), Agent nên ứng xử thế nào?
* **Phương án A (Fail-Open - Khuyến nghị)**: Sau 7 ngày mất mạng, tự động mở khóa hoàn toàn để không cản trở việc học tập khẩn cấp của trẻ. Lý do bảo vệ trước giảng viên: Phù hợp triết lý nhân văn NT6 (An toàn và học tập là ưu tiên tuyệt đối, không biến máy tính thành "cục gạch").
* **Phương án B (Fail-Closed)**: Sau 3 ngày mất mạng, khóa máy hoàn toàn cho đến khi có mạng trở lại. Lý do: Đảm bảo kỷ luật tối đa, chống việc trẻ cố tình rút dây mạng để dùng vô hạn.
👉 **Nhóm cần chốt**: Chọn **Fail-Open** hay **Fail-Closed** và thời hạn $N$ ngày là bao nhiêu?

---

### ❓ Quyết định 2: Cơ chế IPC giữa Windows Service (SYSTEM) và Tray UI (User)
* **Ngữ cảnh**: Service chạy quyền `LocalSystem` (Session 0) không có giao diện, còn Tray UI chạy ở Session người dùng để hiện popup và icon khay. Hai tiến trình cần nói chuyện với nhau.
* **Phương án A (Named Pipe - `\\.\pipe\ogk_ipc` - Khuyến nghị)**: Chuẩn Windows IPC gốc, bảo mật bằng Win32 Security Descriptor (chỉ SYSTEM và user hiện tại có quyền đọc/ghi), không chiếm dụng cổng mạng.
* **Phương án B (Localhost HTTP REST API - `127.0.0.1:49152`)**: Service mở một mini HTTP server trên localhost, Tray UI gọi request kèm Secret Token ngẫu nhiên (sinh lúc khởi động). Dễ debug bằng curl/browser nhưng có rủi ro xung đột port.
👉 **Nhóm cần chốt**: Chọn **Named Pipe** hay **Localhost HTTP**?

---

### ✅ Quyết định 3: Thư viện GUI cho Tray UI & Pop-up cảnh báo *(ĐÃ CHỐT: `pystray` + `customtkinter`)*
* **Phương án đã chọn (`pystray` + `customtkinter`)**:
  * Ưu điểm: Chạy trên nền `tkinter` có sẵn của Python, tổng dung lượng cài đặt chỉ ~8 MB (đạt tiêu chí cài đặt máy sạch $\le 15$ phút), giao diện bo góc hiện đại, tươi sáng phù hợp học sinh tiểu học.
* **Phương án loại bỏ**: `tkinter` thuần (giao diện cũ) và `PySide6` (nặng ~200 MB).

---

### ❓ Quyết định 4: Công nghệ làm Dashboard Phụ Huynh
* **Phương án A (FastAPI + Jinja2 + TailwindCSS + HTMX - Khuyến nghị)**:
  * Ưu điểm: Toàn bộ code gói gọn trong Python, không cần cài Node.js/npm, tương tác thời gian thực cực mượt qua SSE/WebSocket, responsive ngay trên điện thoại di động mà không cần build tool phức tạp.
* **Phương án B (Tách riêng Frontend React/Vue + Vite)**:
  * Ưu điểm: Quen thuộc với ai chuyên Web Frontend.
  * Nhược điểm: Phải quản lý 2 repo hoặc 2 môi trường build riêng, tốn thời gian setup cho cả 3 bạn.
👉 **Nhóm cần chốt**: Chọn **Jinja2 + HTMX** hay **Tách riêng React/Vue**?

---

### ❓ Quyết định 5: Ứng xử khi chặn trang Web (Trải nghiệm người dùng — F2 & NT4)
* **Ngữ cảnh**: Khi trẻ truy cập trang bị cấm (ví dụ `tiktok.com`):
* **Phương án A (DNS Sinkhole về `0.0.0.0` / `::` + Pop-up Windows — Khuyến nghị)**:
  * Trình duyệt sẽ ngắt kết nối (`ERR_CONNECTION_REFUSED`), đồng thời Agent phát hiện truy vấn cấm và bắn **Pop-up khay hệ thống** giải thích rõ lý do chặn và ai đặt luật (đạt chuẩn NT4, tránh lỗi chứng chỉ SSL trên HTTPS).
* **Phương án B (Hybrid: HTTP cổng 80 trỏ Local Block Page `127.0.0.1:80`, HTTPS trả `0.0.0.0` + Pop-up)**:
  * Web HTTP mở thẳng trang giải thích thân thiện; web HTTPS vẫn dùng sinkhole + pop-up để không báo lỗi `ERR_CERT_COMMON_NAME_INVALID`.
👉 **Nhóm cần chốt**: Chọn **Phương án A** (gọn, đồng nhất) hay **Phương án B** (Hybrid)?

---

### ❓ Quyết định 6: Cơ chế can thiệp DNS Adapter trên Windows
* **Phương án A (`netsh interface ipv4 set dnsservers` — Khuyến nghị)**: Câu lệnh cổ điển, chạy được trên mọi bản Windows 10/11 từ cũ đến mới qua `subprocess`, kèm lưu cấu hình cũ ra file JSON để **auto-restore khi Agent dừng**.
* **Phương án B (PowerShell cmdlet `Set-DnsClientServerAddress`)**: Hiện đại, trả về đối tượng rõ ràng nhưng cần kiểm tra `ExecutionPolicy`.
👉 **Nhóm cần chốt**: Chọn **`netsh`** hay **PowerShell**?

---

### ❓ Quyết định 7: Cơ chế khóa máy & hành vi nút "Mở khóa" từ xa (F1 & Mục 4.3)
* **Ngữ cảnh**: Windows Service không thể tự bypass màn hình đăng nhập Windows (`Winlogon`) sau khi gọi `LockWorkStation()`.
* **Phương án A (`LockWorkStation()` chuẩn OS — Khuyến nghị)**:
  * Khi hết giờ / ngoài lịch / lệnh "Khóa ngay", Agent gọi `LockWorkStation()` (không bao giờ chặn cuộc gọi khẩn cấp của hệ điều hành — NT6).
  * Lệnh **"Mở khóa" / "+15 phút"** từ Web sẽ gỡ trạng thái khóa chính sách và cộng thêm giờ để trẻ tự nhập mật khẩu Windows vào lại mà không bị khóa tiếp trong 5 giây.
* **Phương án B (Màn hình Fullscreen Overlay khóa mềm)**:
  * Mở khóa từ xa biến mất ngay không cần nhập mật khẩu Windows, nhưng yếu hơn trước tổ hợp phím `Ctrl+Alt+Del`.
👉 **Nhóm cần chốt**: Chọn **`LockWorkStation()`** hay **Fullscreen Overlay**?

---

### ❓ Quyết định 8: Phạm vi các mục "CÓ THÌ TỐT" (Điểm thưởng F1–F5) trong 4 tuần
* **Ngữ cảnh**: Đề bài có 5 mục điểm thưởng/điểm cộng: (1) Thưởng giờ nhiệm vụ (F1), (2) Proxy HTTP/HTTPS lọc đường dẫn hoặc WFP (F2), (3) Nhắc nghỉ mắt 20-20-20 (F3), (4) Tạm nghỉ phụ huynh 2 giờ (F4), (5) TOTP 2FA (F5).
* **Phương án A (Khuyến nghị)**: Hiện thực 4 mục nhẹ, giá trị cao **(1), (3), (4), (5)**; **không hiện thực** Proxy HTTP/HTTPS MITM hay WFP để tránh vỡ tiến độ 4 tuần (chỉ phân tích kỹ trong bảng so sánh **M2**).
* **Phương án B**: Làm thêm cả Proxy HTTP cục bộ lọc theo đường dẫn.
👉 **Nhóm cần chốt**: Chốt **Phương án A** hay **Phương án B**?

---

## 💻 MÔ HÌNH TRIỂN KHAI & PHÒNG LAB (WINDOWS 10/11 — PYTHON 3.14)

Hệ thống được thiết kế theo kiến trúc mạng phân tán Client - Server chuẩn trên **Windows 10/11 (Python 3.14)** — cài đặt trọn bộ cả **Server** và **Agent** trực tiếp lên các máy Windows của giảng viên (Server viết bằng Python cross-platform dùng `pathlib.Path`, nên vẫn chạy mượt trên cả Windows lẫn Linux lúc dev):

```text
+---------------------------------------------------------------------------------------+
|  MÁY PHỤ HUYNH (WINDOWS 10/11 — SERVER)               MÁY TRẺ EM (WINDOWS 10/11 — VM) |
|  IP LAN: 192.168.x.10 (hoặc 127.0.0.1 nếu 1 máy)      IP LAN: 192.168.x.20            |
|  ----------------------------------------------       --------------------------------|
|  • Đóng vai: MÁY CHỦ TRUNG TÂM PHỤ HUYNH              • Đóng vai: MÁY TÍNH CỦA TRẺ EM |
|  • FastAPI Server (cổng 8000, Python 3.14)            • OGK-Agent (DNS Proxy UDP 53,  |
|  • SQLite CSDL với chế độ WAL                           Process Killer, Screen Timer) |
|  • Web Dashboard Phụ huynh (trình duyệt)              • Tray UI & Named Pipe IPC      |
|  • Wireshark bắt gói tin mạng (Phụ lục M1)            • Trình duyệt test trang web    |
|  • Có thể cài chung trên 1 máy Windows khi chấm       • Snapshot 'Clean OS' (test 15p)|
+---------------------------------------------------------------------------------------+
```

* **Ưu thế của mô hình này**:
  1. **Cài đặt đồng nhất trên Windows 10/11**: Cả Server lẫn Agent đều cài trực tiếp trên máy Windows của giảng viên (hỗ trợ cả mô hình **2 máy Windows cùng mạng LAN** lẫn **cài cả 2 trên cùng 1 máy Windows**).
  2. **An toàn tuyệt đối khi phát triển**: Lúc dev/test đổi DNS `netsh`, khóa máy `LockWorkStation`, kill app, nhóm chạy trên Windows VM có Snapshot `Clean_OS` (revert trong 5 giây) và dùng luôn cho bài đo cài đặt máy sạch $\le 15$ phút (Sản phẩm 11).
  3. **Bắt gói tin mạng Wireshark chuẩn xác (M1)**: Bắt trực tiếp trên card mạng LAN hoặc interface mạng ảo giữa Server và Client Windows.
  4. **Môi trường Python (Python 3.14)**: Không dùng chung `.venv` giữa các OS — trên máy dev Linux tạo 1 `venv` riêng (vd `uv venv .venv-linux`); trên Windows VM (máy ảo trắng chỉ làm đồ án OGK) cài thẳng thư viện vào Python hệ thống (khỏi cần `venv` cho gọn và tiện chạy Windows Service `LocalSystem`), tự ghi rõ các thư viện chính vào `agent/requirements.txt`.
  5. **Phân quyền tài khoản Windows đúng chuẩn F5**: Tạo sẵn 2 tài khoản trên máy Windows của trẻ — 1 tài khoản `Admin` (phụ huynh dùng để cài đặt Service & gỡ hợp pháp) và 1 tài khoản `Standard User` cho trẻ (không thuộc nhóm `Administrators`).

---

## 2. CẤU TRÚC THƯ MỤC DỰ ÁN CHUẨN ĐỀ BÀI

Để thỏa mãn đúng 100% mục **8. Sản phẩm phải nộp** trong đề bài, cấu trúc repository sẽ được tổ chức như sau:

```text
ChildrenControl/
├── agent/                         # [Sản phẩm 1] Mã nguồn Agent Windows
│   ├── core/                      # Lõi logic (DNS, Process, Timer)
│   │   ├── dns_proxy.py           # DNS Server port 53 UDP, regex match, SafeSearch
│   │   ├── adapter_manager.py     # Cấu hình & Restore DNS Adapter (netsh)
│   │   ├── process_monitor.py     # Quét process, băm SHA-256, kill process cấm
│   │   ├── screen_timer.py        # Đếm giờ monotonic, GetLastInputInfo (idle)
│   │   └── policy_enforcer.py     # Đối chiếu ma trận 7x48, quota ngày, app budget
│   ├── service/                   # Windows Service (SYSTEM)
│   │   ├── win_service.py         # Service wrapper (win32serviceutil)
│   │   └── installer.bat          # Script cài đặt & gỡ bỏ dịch vụ SCM
│   ├── tray/                      # Giao diện người dùng (User Session)
│   │   ├── tray_app.py            # Khay hệ thống, đồng hồ đếm ngược
│   │   └── ui_dialogs.py          # Popup lý do chặn, xin thêm giờ, báo nhầm
│   ├── ipc/                       # Giao tiếp nội bộ (Named Pipe)
│   │   ├── pipe_server.py         # Lắng nghe lệnh từ Tray UI
│   │   └── pipe_client.py         # Gửi lệnh từ Tray UI sang Service
│   ├── storage/                   # Lưu trữ offline cục bộ
│   │   └── local_cache.py         # SQLite ProgramData (chính sách, queue sự kiện)
│   ├── client/                    # Kết nối Server
│   │   ├── sync_client.py         # Heartbeat 60s, fetch policy, sync events
│   │   └── ws_client.py           # WebSocket nhận lệnh khẩn (< 5s)
│   ├── config.py                  # Cấu hình Agent, cert pinning
│   ├── requirements.txt           # Thư viện: dnslib, psutil, pywin32, pystray...
│   └── run_agent.py               # Entrypoint chạy thử nghiệm console
│
├── server/                        # [Sản phẩm 2] Máy chủ FastAPI điều phối
│   ├── api/                       # Router endpoints
│   │   ├── auth.py                # Đăng ký, đăng nhập phụ huynh (Argon2id, cookie)
│   │   ├── enroll.py              # Ghép đôi thiết bị (mã 8 ký tự, 10 phút)
│   │   ├── policy.py              # CRUD chính sách, ký số HMAC-SHA256
│   │   ├── events.py              # Nhận sự kiện từ Agent (idempotency key)
│   │   ├── commands.py            # WebSocket bắn lệnh khẩn (Lock, +15m)
│   │   ├── reports.py             # Báo cáo thời gian, top app/domain
│   │   └── audit.py               # Nhật ký kiểm toán thay đổi cấu hình
│   ├── core/                      # Logic bảo mật & DB
│   │   ├── database.py            # SQLAlchemy engine, SQLite WAL mode
│   │   ├── security.py            # Argon2id, JWT token pair, AES-GCM
│   │   └── config.py              # Biến môi trường, thời hạn lưu trữ (90 ngày)
│   ├── models/                    # CSDL ORM Models
│   │   ├── user.py                # Phụ huynh, phân quyền (parent, child-view)
│   │   ├── child.py               # Hồ sơ trẻ em
│   │   ├── device.py              # Thiết bị, fingerprint, tokens
│   │   ├── policy.py              # Hạn mức ngày, lịch 7x48, rules
│   │   ├── event.py               # Sự kiện sử dụng (schema tối thiểu)
│   │   └── audit_log.py           # Ai đổi gì, lúc nào, IP nào
│   ├── schemas/                   # Pydantic schemas (Validation)
│   ├── seeds/                     # Dữ liệu mẫu khởi tạo
│   │   ├── default_rules.json     # 200 tên miền phân loại 6 nhóm
│   │   └── seed_data.py           # Script nạp tài khoản demo & dữ liệu mẫu
│   ├── requirements.txt           # fastapi, uvicorn, sqlalchemy, passlib[argon2]...
│   └── main.py                    # Khởi chạy server
│
├── dashboard/                     # [Sản phẩm 3] Giao diện web Phụ huynh & Trẻ
│   ├── templates/                 # Jinja2 HTML templates
│   │   ├── base.html              # Layout chung, responsive mobile
│   │   ├── login.html             # Đăng nhập phụ huynh
│   │   ├── parent/                # Khu vực phụ huynh
│   │   │   ├── overview.html      # Biểu đồ thời lượng, top 10 app/domain
│   │   │   ├── schedule.html      # Ma trận lịch tuần 7x48 (click kéo chọn)
│   │   │   ├── rules.html         # Danh sách chặn/cho phép web & app
│   │   │   ├── requests.html      # Danh sách yêu cầu xin thêm giờ / báo nhầm
│   │   │   └── audit_log.html     # Xem nhật ký thay đổi
│   │   └── child/                 # Khu vực minh bạch của trẻ
│   │       ├── today.html         # "Hôm nay em đã dùng gì" (thân thiện cấp 1)
│   │       └── parent_rules.html  # Xem các luật ba mẹ đang đặt
│   └── static/                    # CSS (Tailwind), JS (HTMX, Chart.js)
│
├── tests/                         # [Sản phẩm 4] Kiểm thử tự động
│   ├── unit/                      # Tối thiểu 15 Unit tests
│   │   ├── test_dns_proxy.py      # Test khớp domain, wildcard, DoH canary
│   │   ├── test_safesearch.py     # Test rewrite DNS Google/Bing
│   │   ├── test_screen_timer.py   # Test monotonic clock, idle 5 phút
│   │   ├── test_process_hash.py   # Test băm SHA-256 nhận diện đúng file
│   │   ├── test_hmac_verify.py    # Test chống sửa đổi chính sách
│   │   └── test_auth_security.py  # Test băm Argon2id, lockout 5 lần
│   ├── integration/               # Tối thiểu 5 kịch bản tích hợp
│   │   ├── test_enrollment.py     # Ghép đôi thiết bị hoàn chỉnh
│   │   ├── test_heartbeat_sync.py # Heartbeat & pull policy khi lệch version
│   │   ├── test_ws_urgent_cmd.py  # Bắn lệnh khẩn WebSocket < 5s
│   │   ├── test_offline_buffer.py # Đệm sự kiện khi mất mạng & sync lại
│   │   └── test_delete_child_data.py # Xóa dữ liệu 90 ngày & xóa toàn bộ
│   └── conftest.py
│
├── docs/                          # [Sản phẩm 5, 6, 7, 8, 9] Báo cáo & Tài liệu
│   ├── QuanLyMayTinhTreEm.docx    # Đề bài gốc
│   ├── QuanLyMayTinhTreEm.md      # Đề bài dạng Markdown
│   ├── KE_HOACH_THUC_HIEN.md      # Tài liệu này
│   ├── BaoCao.docx                # Báo cáo chính 20–30 trang (phân công %)
│   ├── BaoCaoKyThuatMang.pdf      # Phụ lục kỹ thuật chuyên sâu M1–M6
│   ├── PRIVACY.md                 # Bảng dữ liệu - mục đích (phiên bản trẻ em)
│   ├── THREATMODEL.md             # Bảng STRIDE (>= 8 mối đe dọa) + ASVS
│   ├── AI_USAGE.md                # Khai báo sử dụng công cụ AI minh bạch
│   └── captures/                  # Ảnh chụp Wireshark, đồ thị p50/p95
│
├── demo/                          # [Sản phẩm 10] Video demo
│   └── video.mp4                  # Clip 5–7 phút có thuyết minh tiếng Việt
│
└── README.md                      # [Sản phẩm 11] Hướng dẫn cài đặt sạch trong 15 phút
```

---

## 3. LỘ TRÌNH TRIỂN KHAI 4 TUẦN THẦN TỐC — TRIẾT LÝ UI-FIRST

Theo đúng nguyên tắc **UI-First (Lúc nào cũng làm giao diện chạy bằng mock data trước $\rightarrow$ sau đó mới nối logic hệ thống/mạng thật vào)**, toàn bộ đồ án được chia làm 4 Sprint rõ ràng:

| Sprint / Tuần | Trọng tâm công việc (UI trước $\rightarrow$ Lõi thật sau) | Mục tiêu nghiệm thu dứt điểm |
| :---: | :--- | :--- |
| **Tuần 1 (Ngày 1 - 7)** | **Agent UI-First $\rightarrow$ Lõi Chặn App & DNS Proxy** | • **Ngày 1 [UI]**: Dựng full Tray UI + Popup chặn + Xin thêm giờ + Nhắc mắt 20-20-20 + Màn hình *"Ghi nhận gì về em"* (chạy mock).<br>• **Ngày 2-5 [THẬT]**: Nối Kill app SHA-256, DNS Proxy UDP 53, SafeSearch, DoH canary, `netsh` auto-restore.<br>• **Ngày 6-7**: Test 50 domain mẫu + Wireshark đợt 1.<br>👉 **Nghiệm thu**: Bật game cấm là tắt + popup giải thích; vào web cấm là chặn ngay! |
| **Tuần 2 (Ngày 8 - 14)** | **UI Cảnh Báo $\rightarrow$ Đếm Giờ & Windows Service** | • **Ngày 8 [UI + KHÓA]**: Dựng giao diện cảnh báo 10/5/1p & ân hạn 60s + nối `LockWorkStation`.<br>• **Ngày 9-10 [THẬT]**: Monotonic timer, Idle > 5p (`GetLastInputInfo`), Ma trận lịch 7x48, App Category Budget.<br>• **Ngày 11-13 [THẬT]**: Named Pipe IPC + Windows Service (`LocalSystem`) + Local SQLite cache.<br>👉 **Nghiệm thu**: Agent chạy độc lập, chống End Task! |
| **Tuần 3 (Ngày 15 - 21)** | **Web Dashboard UI-First $\rightarrow$ FastAPI & Real-time** | • **Ngày 15-16 [UI]**: Dựng full Web Phụ huynh (biểu đồ, lịch 7x48 kéo chọn, duyệt yêu cầu) & Màn hình trẻ (chạy mock).<br>• **Ngày 17-19 [THẬT]**: Nối FastAPI, SQLite WAL, Argon2id, RBAC, Enrollment 8 ký tự, Heartbeat 60s, Events.<br>• **Ngày 20-21 [THẬT]**: WebSocket lệnh khẩn < 5s, HMAC policy, TLS Pinning.<br>👉 **Nghiệm thu**: Bấm Web trên máy Windows phụ huynh $\rightarrow$ Máy Windows của trẻ khóa trong 2–3s! |
| **Tuần 4 (Ngày 22 - 28)** | **Thực Nghiệm M1–M6, Auto Tests & Hồ Sơ Điểm 10** | • Thực nghiệm M5 (chịu lỗi), M3 (7 bypass), M4 (30 mẫu p50/p95), M1–M2–M6.<br>• 15 unit tests + 5 integration tests (`pytest` pass 100%).<br>• Bộ hồ sơ (Báo cáo 30 trang, M1-M6, Privacy, ThreatModel, AI_USAGE, Video demo 5-7p, test sạch 15p).<br>👉 **Nghiệm thu**: Sẵn sàng bảo vệ điểm 10.0! |

```mermaid
flowchart TD
    G1["Tuần 1: Agent UI (Mock) -> Nối App Killer & DNS Proxy"] --> G2["Tuần 2: UI Cảnh báo -> Nối Đếm giờ & Windows Service"]
    G2 --> G3["Tuần 3 (Đầu): Full Web UI Phụ huynh & Trẻ (Mock)"]
    G3 --> G4["Tuần 3 (Giữa): Nối FastAPI + SQLite WAL + Bảo mật"]
    G4 --> G5["Tuần 3 (Cuối): Nối WebSocket < 5s + HMAC + Pinning"]
    G5 --> G6["Tuần 4: Thực nghiệm M1–M6, Tests, Báo cáo & Demo"]
```

---

### GIAI ĐOẠN 1: AGENT UI-FIRST & LÕI LỌC APP/MẠNG (TUẦN 1)
*Mục tiêu: Dựng trọn bộ giao diện máy trẻ trước (Ngày 1), sau đó lần lượt nối lõi chặn app & DNS thật vào.*

* [ ] **1.1. [100% UI MÁY TRẺ — 6 MẢNH] Bộ Giao diện Máy Trẻ (`pystray` + `customtkinter`, NT1, NT3, NT4, F1, F3)**:
  * **Mảnh 1 — Icon Khay hệ thống + nút Thoát (`pystray`)**: Biểu tượng luôn hiển thị ở Taskbar Windows.
  * **Mảnh 2 — Thông báo khởi động (NT1) & Ghép `customtkinter` qua `queue.Queue`**: Vừa chạy hiện thông báo chào *"OGK đang đồng hành cùng em"* và đảm bảo mở cửa sổ an toàn giữa 2 luồng.
  * **Mảnh 3 — Cửa sổ chính của trẻ**: Click icon mở cửa sổ hiển thị đồng hồ giờ còn lại (mock) + các nút điều hướng (kèm nút mở Web *"Hôm nay em đã dùng gì"*); bấm `X` ẩn về khay chứ không tắt app.
  * **Mảnh 4 — Màn hình *"Ứng dụng này ghi nhận gì về em"* (NT1/NT2) + Form *"Xin thêm giờ"* & *"Báo chặn nhầm"* (NT3)**: Ngôn ngữ học sinh cấp 1; chọn +15p / +30p kèm lý do ngắn.
  * **Mảnh 5 — Popup Giải thích Chặn (NT4)**: Luôn nổi trên cùng (`topmost`), hiện tên app/web, lý do chặn, ai đặt luật và nút báo chặn nhầm.
  * **Mảnh 6 — Các Popup Đếm ngược (`.after`)**: Popup **Nhắc nghỉ mắt 20-20-20** (Điểm thưởng F3) + Popup **Cảnh báo còn 10/5/1 phút & Ân hạn 60 giây** lưu bài trước khi khóa máy (F1).
  * *Chạy thử với mock data để hoàn thiện 100% UI máy trẻ trước khi viết lõi.*
* [ ] **1.2. [LÕI THẬT] Kiểm soát Tiến trình & Băm SHA-256 (`psutil`, `hashlib`, F2)**:
  * Quét tiến trình đang chạy chu kỳ 2–3 giây, đối chiếu tên tiến trình kèm mã băm **SHA-256** theo chunk 4096 bytes (có cache hash theo path + mtime) — đổi tên `notepad.exe` thành `game.exe` (hoặc ngược lại) vẫn nhận diện đúng.
  * Nếu trùng danh sách cấm: kết thúc tiến trình (`proc.terminate()`) và kích hoạt Popup Bước 1.1.
* [ ] **1.3. [LÕI THẬT] Lõi DNS Proxy UDP Port 53 & Danh sách Miễn chặn Vĩnh viễn (`dnslib`, F2, NT6)**:
  * Lắng nghe UDP 53 tại `127.0.0.1`, lọc tên miền chính xác và toàn bộ subdomain (`*.tiktok.com`, `*.facebook.com`).
  * **Danh sách miễn chặn vĩnh viễn (NT6 — Bắt buộc)**: Luôn cho qua các tên miền cổng thông tin trường học, Tổng đài quốc gia bảo vệ trẻ em 111 và dịch vụ cứu hộ khẩn cấp (không thể bị ghi đè bởi luật chặn).
  * Trả lời `0.0.0.0` (A) hoặc `::` (AAAA) khi bị chặn + kích hoạt Popup Bước 1.1; forward lên upstream (`1.1.1.1`) khi hợp lệ.
* [ ] **1.4. [LÕI THẬT] Cưỡng chế SafeSearch & Đối phó DoH (F2)**:
  * Ánh xạ Google sang `forcesafesearch.google.com` (`216.239.38.120`) và Bing sang `strict.bing.com` (kiểm chứng bằng `nslookup` và trình duyệt).
  * Đối phó DNS-over-HTTPS (Nên có): chặn danh sách điểm cuối DoH phổ biến, trả lời `NXDOMAIN` cho tên miền canary `use-application-dns.net`, và cung cấp file hướng dẫn/registry thiết lập Enterprise Policy tắt DoH cho Chrome/Edge.
* [ ] **1.5. [LÕI THẬT] Quản lý Adapter mạng & Kiểm thử Bộ Tên miền Mẫu (`netsh`, F2)**:
  * Tự động quét danh sách card mạng đang *Connected* (không hardcode tên card), xử lý cả DNS IPv4 & IPv6; phát hiện người dùng đổi DNS sang `8.8.8.8` và tự hoàn nguyên về `127.0.0.1`.
  * Lưu cấu hình DNS cũ ra `adapter_backup.json` và đăng ký `atexit`/signal để luôn auto-restore khi tắt app.
  * Kiểm thử đạt **chặn $\ge 95\%$** trên bộ 50–60 tên miền mẫu (20 giáo dục, 10 giải trí, 8 MXH, 7 game, 5 DoH, 10 mô phỏng trung tính) và **$0\%$ dương tính giả** trên 20 tên miền giáo dục.
  * > [!CAUTION]
    > **Quy định bắt buộc về dữ liệu kiểm thử (Trừ 10 điểm nếu vi phạm)**: Tuyệt đối **KHÔNG** sử dụng, truy cập hay đính kèm tên miền có nội dung người lớn thật trong bộ 200 domain seed hoặc bộ 50–60 domain kiểm thử. Chỉ dùng tên miền công khai, an toàn hoặc tên miền mô phỏng trung tính.

---

### GIAI ĐOẠN 2: LÕI ĐẾM GIỜ, KHÓA MÁY & WINDOWS SERVICE (TUẦN 2)
*Mục tiêu: Nối lõi khóa máy `LockWorkStation` vào Popup cảnh báo/ân hạn (đã dựng ở Bước 1.1), viết lõi đếm giờ Monotonic, lịch 7x48 và bọc thành Windows Service chống tắt.*

* [ ] **2.1. [LÕI THẬT] Lệnh khóa máy (`LockWorkStation`) & Monotonic Timer (F1, NT6)**:
  * Nối Win32 API `ctypes.windll.user32.LockWorkStation()` (không bao giờ chặn cuộc gọi khẩn cấp của hệ điều hành — NT6) với Popup cảnh báo 10/5/1p & ân hạn 60s đã dựng ở Bước 1.1; hỗ trợ gỡ trạng thái khóa khi nhận lệnh mở khóa/+15p từ xa.
  * Dùng `time.monotonic()` làm nguồn đếm chính (chống lùi đồng hồ Windows); thử lùi đồng hồ 3 giờ: quota không tăng và sự kiện bị ghi nhận.
* [ ] **2.3. [LÕI THẬT] Nhận diện máy rảnh (`GetLastInputInfo`, F1)**:
  * Không thao tác phím/chuột > 5 phút (300s) hoặc màn hình đang khóa $\rightarrow$ tạm dừng đếm giờ (sai số $\le \pm 30$s/giờ).
* [ ] **2.4. [LÕI THẬT] Ma trận lịch tuần 7x48 & Ngân sách theo nhóm App (F1)**:
  * Kiểm tra ma trận 7 ngày $\times$ 48 ô (30 phút/ô), ngoài giờ khóa máy trong $\le 5$ giây.
  * 2 bộ đếm độc lập: Nhóm học tập (không giới hạn) vs Nhóm game/giải trí (ví dụ 45 phút/ngày).
* [ ] **2.5. [LÕI THẬT] Giao tiếp Named Pipe IPC (`\\.\pipe\ogk_pipe`), Chống ẩn & Windows Service (SYSTEM, F5)**:
  * Tạo kênh Named Pipe có bảo vệ ACL nối Service (Session 0) với Tray UI (User Session 1).
  * **Cơ chế chống lạm dụng / anti-stalkerware (F5 — Bắt buộc)**: Không có chế độ ẩn; Service có watchdog kiểm tra Tray UI qua IPC — nếu không thể hiển thị biểu tượng khay hệ thống, Agent phải **tự dừng**.
  * Đóng gói lõi vào Windows Service (`win32serviceutil`, quyền `LocalSystem`, Service Recovery Options tự restart sau 5s).
* [ ] **2.6. [LÕI THẬT] Local SQLite Cache Offline & Bảo vệ Bí mật DPAPI (`%ProgramData%\OGKAgent`, F5)**:
  * Đặt ACL thư mục chỉ `SYSTEM` và `Administrators` được ghi; lưu chính sách gần nhất + hàng đợi sự kiện khi mất mạng.
  * Mã hóa token & bí mật thiết bị cục bộ bằng **Windows DPAPI** (tuyệt đối không hardcode khóa).

---

### GIAI ĐOẠN 3: WEB DASHBOARD UI-FIRST (TUẦN 3 — NGÀY 15–16)
*Mục tiêu: Dựng toàn bộ giao diện Web cho Phụ huynh (responsive điện thoại) & Trẻ em chạy bằng dữ liệu giả (mock) trước khi nối CSDL thật.*

* [ ] **3.1. [UI WEB] Trang Đăng nhập & Khung Dashboard Phụ huynh (Jinja2 + Tailwind + HTMX)**:
  * Responsive mượt mà trên điện thoại di động.
  * Khu vực điều khiển nhanh: Nút **Khóa ngay**, **Mở khóa**, **+15 phút**, **Tạm nghỉ phụ huynh 2 giờ** (Điểm thưởng), tạo mã ghép đôi 8 ký tự.
* [ ] **3.2. [UI WEB] Biểu đồ & Báo cáo Tổng quan (Chart.js, F3)**:
  * Biểu đồ thời lượng ngày/tuần, Top 10 ứng dụng, Top 10 tên miền, số lần bị chặn, nút xuất CSV/PDF.
* [ ] **3.3. [UI WEB] Ma trận Lịch tuần 7x48 kéo chọn & Quản lý Quy tắc (F1, F2)**:
  * Bảng 7 ngày $\times$ 48 ô cho phép click/kéo chuột bật-tắt giờ; màn hình quản lý danh sách chặn/cho phép 6 nhóm.
* [ ] **3.4. [UI WEB] Tab Phê duyệt Yêu cầu & Giao Nhiệm vụ Thưởng giờ (NT3, Điểm thưởng)**:
  * Duyệt yêu cầu "Xin thêm giờ" / "Báo chặn nhầm" của trẻ kèm lời nhắn; tạo nhiệm vụ thưởng 15–30 phút.
* [ ] **3.5. [UI WEB] Màn hình Minh bạch cho Trẻ (NT1, NT5)**:
  * Giao diện *"Hôm nay em đã dùng gì"* dễ thương, ngôn ngữ học sinh cấp 1 + Xem Nhật ký thay đổi luật của phụ huynh.

---

### GIAI ĐOẠN 4: MÁY CHỦ FASTAPI, CSDL & BẢO MẬT THẬT (TUẦN 3 — NGÀY 17–19)
*Mục tiêu: Thay thế toàn bộ mock data ở Giai đoạn 3 bằng API thật, CSDL SQLite WAL và lớp bảo mật chuẩn F5.*

* [ ] **4.1. CSDL SQLite WAL & SQLAlchemy Models (F3, F4, NT2)**:
  * Thiết lập SQLite chạy ở chế độ **WAL (Write-Ahead Logging)**, hỗ trợ mô hình **1 phụ huynh : n trẻ : m thiết bị**.
  * Các bảng: `User`, `Child`, `Device`, `Policy` (7x48, quota ngày thường/cuối tuần, app budget, rules, version, HMAC), `Event` (đúng 7 trường tối thiểu: `ts`, `device_id`, `child_id`, `type`, `subject`, `duration_sec`, `policy_id` với `type` $\in$ `{app_start, app_stop, domain_query, blocked_app, blocked_domain, quota_warning, locked, unlock_request, override_granted}` và `subject` chỉ là tên app hoặc domain cấp hai — tuyệt đối không lưu URL đầy đủ/tiêu đề cửa sổ/keystroke/screenshot), `AuditLog` (ai, lúc nào, IP nào, giá trị cũ và mới), `TaskReward`.
  * Script seed nạp tài khoản demo và **tối thiểu 200 tên miền mẫu chia 6 nhóm** (có chính sách mặc định cho trẻ 6–11 tuổi, tuyệt đối không có tên miền người lớn thật).
* [ ] **4.2. Bảo mật, Mã hóa & Xác thực Phụ huynh (F5)**:
  * Băm mật khẩu bằng **Argon2id** ($\ge 10$ ký tự), khóa tạm 15 phút sau 5 lần sai, Rate limiting theo IP; hỗ trợ **TOTP 2FA** (điểm cộng).
  * Phiên làm việc: Cookie `HttpOnly`, `Secure`, `SameSite=Lax` (hạn 12h), **đăng xuất hủy phiên phía máy chủ**, chống CSRF cho mọi thao tác ghi.
  * Phân quyền 3 vai trò (`parent`, `child-view`, `admin`), bắt buộc kiểm tra quyền sở hữu ở tầng truy vấn chống IDOR.
  * Mã hóa trường nhạy cảm bằng **AES-GCM** (khóa lấy từ biến môi trường, không hardcode) và **băm bí mật thiết bị**.
* [ ] **4.3. Luồng Ghép đôi (Enrollment), Thu hồi Thiết bị, Heartbeat 60s & Events Idempotent (Mục 4.3, F5)**:
  * `POST /enroll`: Mã 8 ký tự hạn 10 phút + device fingerprint $\rightarrow$ `device_id`, `access_token` (15p) + `refresh_token` (điểm ghi nhận sự đồng ý của cha mẹ theo Nghị định 13/2023); có **danh sách thu hồi (revocation list)** khi gỡ thiết bị.
  * `POST /heartbeat`: 60s/lần gửi trạng thái, quota đã dùng, `policy_version`; server trả `policy_version` mới nhất và danh sách lệnh chờ (lệch version thì agent gọi `GET /policy`, hiệu lực trong $\le 60$ giây).
  * `POST /events`: Nhận theo lô, có **Idempotency Key** chống đếm trùng.
* [ ] **4.4. Nhật ký Kiểm toán, Vòng đời Dữ liệu 90 ngày & Quyền được Lãng quên (F3, F4, NT5)**:
  * Mọi thay đổi chính sách/lệnh đều ghi `AuditLog` và cho phép **trẻ em xem** (NT5).
  * Tác vụ nền tự xóa dữ liệu > 90 ngày; nút *"Xóa toàn bộ dữ liệu của con tôi"* xóa đồng thời trên Server và phát lệnh xóa cache cục bộ của Agent.

---

### GIAI ĐOẠN 5: TÍCH HỢP REAL-TIME WEBSOCKET, HMAC & NGOẠI TUYẾN (TUẦN 3 — NGÀY 20–21)
*Mục tiêu: Ghép Agent (Windows) với Server (Windows/Cross-platform) thành hệ thống phân tán hoàn chỉnh.*

* [ ] **5.1. Kênh WebSocket Lệnh Khẩn (`/ws/commands`)**:
  * Duy trì kết nối 2 chiều kèm reconnect exponential backoff; bấm Khóa ngay / Mở khóa / +15p trên web $\rightarrow$ máy trẻ thực thi trong $< 5$ giây.
* [ ] **5.2. Ký Số Toàn Vẹn Chính Sách (HMAC-SHA256) & TLS Certificate Pinning**:
  * Server ký `HMAC_SHA256(policy_json, device_secret)`, Agent verify trước khi áp dụng.
  * TLS 1.2+ (CA tự ký phòng lab) + Agent ghim SHA-256 public key của server.
* [ ] **5.3. Quy trình Gỡ cài đặt hợp pháp & Chế độ Ngoại tuyến**:
  * Gỡ Agent cần nhập mật khẩu phụ huynh trên máy trẻ + gửi sự kiện `agent_uninstalled`.
  * Kiểm thử rút mạng: Agent chạy bằng cache SQLite cục bộ, cắm mạng tự sync bù.

---

### GIAI ĐOẠN 6: THỰC NGHIỆM M1–M6, KIỂM THỬ & HỒ SƠ ĐIỂM 10 (TUẦN 4)
*Mục tiêu: Hoàn thành 100% các tiêu chí học thuật, phụ lục kỹ thuật M1–M6, bộ tài liệu và video demo.*

* [ ] **6.1. Kiểm thử Tự Động (Automation Tests)**:
  * Viết và chạy thành công **tối thiểu 15 Unit tests** (DNS proxy, SafeSearch, NT6 whitelist, Monotonic timer, SHA-256 process, HMAC verify, Argon2id...).
  * Viết và chạy thành công **tối thiểu 05 Integration tests** (Enrollment, Heartbeat sync, WebSocket urgent command, Offline queue sync, Delete child data).
  * Chụp ảnh màn hình kết quả chạy `pytest --verbose` để đính kèm báo cáo.
* [ ] **6.2. Báo Cáo Kỹ Thuật Chuyên Sâu M1–M6 (`BaoCaoKyThuatMang.pdf`)**:
  * **M1 (Sơ đồ luồng gói tin)**: Bật Wireshark bắt gói tin DNS khi mở trang web bị chặn. Vẽ sơ đồ luồng gói tin từ Trình duyệt $\rightarrow$ Stub Resolver $\rightarrow$ Agent DNS Proxy $\rightarrow$ Tra cứu danh sách $\rightarrow$ Phản hồi kèm ảnh chụp Wireshark chú thích chi tiết.
  * **M2 (So sánh 4 phương án chặn)**: Hoàn thiện bảng so sánh chi tiết giữa: (1) Tệp hosts, (2) DNS Proxy cục bộ, (3) HTTP(S) Proxy, (4) Bộ lọc Windows Filtering Platform (WFP) theo 5 tiêu chí (độ chính xác, khả năng chặn HTTPS, chi phí hiện thực, khả năng bị vượt, ảnh hưởng hiệu năng) và nêu rõ vì sao chọn phương án chính.
  * **M3 (Phân tích tối thiểu 7 kỹ thuật đường vòng bypass)**: Thực nghiệm thực tế tối thiểu 7 trong 9 kỹ thuật của đề bài (Đổi DNS thủ công, DoH, DoT, VPN/Proxy công cộng, Truy cập trực tiếp bằng IP, Safe Mode, Khởi động từ USB, Tài khoản Windows khác, Kết thúc tiến trình). Mỗi kỹ thuật nêu rõ mô tả, kết quả thử nghiệm thực tế, biện pháp đối phó hoặc lý do chấp nhận rủi ro.
  * **M4 (Đo hiệu năng thực tế)**:
    * Đo mức chiếm dụng CPU & RAM của Agent ở trạng thái rảnh và cao điểm.
    * Đo độ trễ phân giải DNS ($p50, p95$) khi CÓ và KHÔNG CÓ Agent chạy (**tối thiểu 30 mẫu đo**, có nêu phương pháp đo).
    * Đo độ trễ áp dụng chính sách từ Dashboard đến máy trẻ (**tối thiểu 30 mẫu đo**).
  * **M5 (Khả năng chịu lỗi)**: Thử nghiệm 3 kịch bản: Mất mạng, Máy chủ ngừng hoạt động, Agent bị kết thúc. Ghi lại hành vi mong đợi, hành vi thực tế và thời gian phục hồi.
  * **M6 (Đồng bộ thời gian)**: Phân tích cơ chế `time.monotonic()`, đối chiếu timestamp Server - Agent mỗi nhịp tim và ngưỡng cảnh báo chống chỉnh đồng hồ hệ thống.
* [ ] **6.3. Bộ Tài Liệu Quy Chuẩn**:
  * `PRIVACY.md`: Lập bảng đối chiếu từng trường dữ liệu $\leftrightarrow$ Mục đích $\leftrightarrow$ Thời hạn lưu $\leftrightarrow$ Ai được xem theo Nghị định 13/2023 (**trường nào không giải thích được mục đích thì loại khỏi lược đồ**). Soạn thêm một phiên bản ngắn gọn, thân thiện dành riêng cho học sinh cấp 1.
  * `THREATMODEL.md`: Xây dựng bảng mô hình mối đe dọa theo khung STRIDE (**tối thiểu 8 kịch bản**, bắt buộc có kịch bản *"chính trẻ là người tấn công"* và *"sản phẩm bị lạm dụng để theo dõi người lớn — stalkerware"*), kèm checklist ASVS và tuyên bố rõ **phạm vi sử dụng hợp pháp**.
  * `AI_USAGE.md`: Liệt kê minh bạch các module có sử dụng AI hỗ trợ, công cụ sử dụng và phương pháp kiểm chứng độc lập của nhóm.
  * `BaoCao.docx`: Báo cáo tổng thể đồ án dài 20–30 trang, đặc tả đầy đủ giao thức vòng đời (Mục 4.3), có bảng phân công chi tiết và tự đánh giá đóng góp của từng thành viên theo tỷ lệ %.
  * `README.md`: Hướng dẫn chi tiết từng bước (kèm tài khoản demo) để cài đặt và chạy thử nghiệm hệ thống từ đầu trên một máy Windows trắng trong vòng **$\le 15$ phút**.
* [ ] **6.4. Video Demo (5–7 phút)**:
  * Kịch bản demo: (1) Cài đặt & ghép đôi thiết bị; (2) Trẻ lướt web trúng trang cấm $\rightarrow$ Bị chặn + popup giải thích; (3) Mở game cấm (kể cả đã đổi tên file) $\rightarrow$ Bị tắt ngay lập tức + popup; (4) Chỉnh lùi giờ hệ thống 3 tiếng để gian lận $\rightarrow$ Không thành công; (5) Hết giờ $\rightarrow$ Cảnh báo + ân hạn 60s + Khóa máy; (6) Trẻ gửi yêu cầu xin thêm giờ $\rightarrow$ Phụ huynh duyệt tức thì qua điện thoại $\rightarrow$ Máy nhận lệnh trong 5 giây; (7) Màn hình minh bạch *"Hôm nay em đã dùng gì"* & nhật ký thay đổi luật cho trẻ.
  * Xuất video file `demo/video.mp4` có phụ đề hoặc thuyết minh tiếng Việt.

---

## 4. BẢNG ĐỐI CHIẾU 100% SẢN PHẨM & TIÊU CHÍ NGHIỆM THU

| STT | Sản phẩm phải nộp | Mô tả chi tiết | Tiêu chí nghiệm thu đề bài | Trạng thái |
| :---: | :--- | :--- | :--- | :---: |
| 1 | `/agent` | Toàn bộ mã nguồn Agent Windows | Chạy được trên máy Windows 10/11 x64 sạch | ⏳ Chờ bắt đầu |
| 2 | `/server` | Mã nguồn FastAPI + SQLite WAL | API đầy đủ, kèm file seed nạp sẵn dữ liệu demo | ⏳ Chờ bắt đầu |
| 3 | `/dashboard` | Giao diện web Phụ huynh & Trẻ | Responsive mượt mà trên trình duyệt điện thoại | ⏳ Chờ bắt đầu |
| 4 | `/tests` | 15 unit tests + 5 integration tests | `pytest` pass 100%, có ảnh chụp kết quả | ⏳ Chờ bắt đầu |
| 5 | `/docs/BaoCao.docx` | Báo cáo chính đồ án | 20–30 trang, có bảng phân chia tỷ lệ % đóng góp | ⏳ Chờ bắt đầu |
| 6 | `/docs/BaoCaoKyThuatMang.pdf` | Phụ lục kỹ thuật M1–M6 | Đủ 6 mục thực nghiệm (Wireshark, p50/p95 >= 30 mẫu...) | ⏳ Chờ bắt đầu |
| 7 | `/docs/PRIVACY.md` | Bảng quản trị quyền riêng tư | Tuân thủ Nghị định 13/2023, có bản cho trẻ em | ⏳ Chờ bắt đầu |
| 8 | `/docs/THREATMODEL.md` | Mô hình an toàn thông tin | Bảng STRIDE $\ge 8$ mối đe dọa, checklist ASVS | ⏳ Chờ bắt đầu |
| 9 | `/docs/AI_USAGE.md` | Khai báo sử dụng AI | Minh bạch công cụ, phạm vi và cách kiểm chứng | ⏳ Chờ bắt đầu |
| 10 | `/demo/video.mp4` | Video quay màn hình demo | 5–7 phút, có thuyết minh/phụ đề tiếng Việt | ⏳ Chờ bắt đầu |
| 11 | `/README.md` | Tài liệu triển khai nhanh | Thao tác cài đặt thành công trên máy sạch $\le 15$ phút | ⏳ Chờ bắt đầu |

---

> [!TIP]
> **Bước tiếp theo ngay lúc này**:  
> Cả nhóm hãy đọc kỹ **Mục 1 (08 Quyết định kiến trúc)** ở trên để cùng chốt phương án. Ngay sau khi chốt xong, chúng ta sẽ tạo khung thư mục và bắt đầu **Giai đoạn 1.1 (Agent UI-First: Tray UI & Bộ Popup mock)** rồi nối tiếp sang lõi App Killer & DNS Proxy!
