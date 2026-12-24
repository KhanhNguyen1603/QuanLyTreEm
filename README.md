# OGK: công cụ đồng hành quản lý việc dùng máy tính của trẻ em

Đồ án môn Mạng máy tính, Khoa Công nghệ Thông tin, Trường Đại học Khoa học Tự nhiên, ĐHQG-HCM. OGK (OpenGuard Kids) giúp ba mẹ đặt giờ dùng máy, chặn ứng dụng và trang web không hợp tuổi, còn trẻ luôn biết OGK đang chạy, vì sao bị chặn, và xin thêm giờ được.

| Phần | Chạy ở đâu | Làm gì |
|---|---|---|
| `server/`, `dashboard/` | Máy của ba mẹ hoặc máy lab | Web cho phụ huynh, trẻ và quản trị; lưu luật và lịch sử |
| `agent/` | Máy Windows của trẻ | Dịch vụ `OGKAgent` đếm giờ, lọc web, chặn ứng dụng, khóa máy; biểu tượng khay cho trẻ |
| `tests/` | Máy lập trình | Test đơn vị và kịch bản tích hợp |
| `docs/`, `demo/` | | Báo cáo, tài liệu; dữ liệu mẫu và video demo |

## Cần có
- Windows 10 hoặc 11 (64 bit), có mạng để tải thư viện.
- **Python 3.11 trở lên từ [python.org](https://www.python.org/downloads/windows/)**. Lúc cài đánh dấu *Add python.exe to PATH*. Bản trong Microsoft Store không dùng được.
- Quyền quản trị, chỉ cho bước cài agent.
- Một tài khoản Windows **thường** (không phải quản trị) cho trẻ. Chưa có thì mở PowerShell bằng quyền quản trị rồi chạy lệnh dưới, Windows sẽ hỏi mật khẩu mới:
  ```powershell
  net user Be * /add
  ```

Chép cả thư mục dự án vào **`C:\OGK`**. Không chạy từ USB hay thư mục chia sẻ.

> **Đọc trước khi cài agent:** từ lúc dịch vụ chạy, DNS của cả máy đi qua OGK. Mất mạng thì chuột phải `C:\OGK\tools\khoi_phuc_dns.bat`, chọn **Run as administrator**. Nên cài trong máy ảo.

## Bước 1: Chạy server
Mở PowerShell thường:

```powershell
cd C:\OGK
py -m venv .venv-win
.venv-win\Scripts\python -m pip install -r server\requirements.txt
.venv-win\Scripts\python -m server du-lieu-mau
.venv-win\Scripts\python -m server
```

Để cửa sổ này mở. Mở https://127.0.0.1:8443. Trình duyệt cảnh báo chứng chỉ là đúng, vì chứng chỉ do server tự tạo: chọn **Nâng cao**, rồi **Tiếp tục**.

### Tài khoản demo
Lệnh `du-lieu-mau` tạo các tài khoản này và **in ra mật khẩu chung**. Mật khẩu sinh ngẫu nhiên trên từng máy nên không ghi ở đây. Quên thì xem dòng `OGK_MAT_KHAU_MAU` trong `%LOCALAPPDATA%\OGKServer\.env`.

| Email | Vai |
|---|---|
| `me.lan@example.com` | Phụ huynh, có hai con là An và Bình |
| `ba.minh@example.com` | Phụ huynh, chưa có con |
| `be.an@example.com`, `be.binh@example.com` | Trẻ |
| `quan.tri@example.com` | Quản trị, không xem được dữ liệu của trẻ |

Lịch sử có sẵn của An và Bình là số liệu mẫu, nên web hiện dải **Dữ liệu mẫu**.

## Bước 2: Cài agent trên máy của trẻ
Làm trên cùng máy với server cũng được.

1. Vào `C:\OGK\tools`, chuột phải **`cai_agent.bat`**, chọn **Run as administrator**, gõ tên tài khoản của trẻ, ví dụ `Be`.
2. Trên web, đăng nhập `me.lan@example.com`, vào **Con và máy**, bấm **Ghép thêm máy** ở An để lấy mã 8 ký tự (dùng trong 10 phút).
3. Mở PowerShell bằng **Run as administrator**:
   ```powershell
   cd "C:\Program Files\OGKAgent"
   .\ogk ghep https://127.0.0.1:8443
   ```
   Server ở máy khác thì chạy server bằng `-m server --lan` và thay `127.0.0.1` bằng địa chỉ nó in ra.
4. So **dấu vân CA** hiện ra với dòng server đã in. Giống nhau thì nhập mã, chọn tài khoản `Be`, đọc và đồng ý.
5. Đăng nhập Windows bằng tài khoản `Be`. Lời chào hiện ở góc màn hình.

## Bước 3: Thử nhanh
| Làm | Phải thấy |
|---|---|
| Ở `Be`, mở `tiktok.com` | Trang không mở, cửa sổ OGK nói lý do và ai đặt luật |
| Mẹ bấm **Khóa ngay** ở Tổng quan | Máy `Be` khóa trong 5 giây. Bấm **Mở khóa** để dùng lại |
| Trẻ xin thêm giờ từ khay, mẹ duyệt ở **Yêu cầu** | Trẻ thấy câu trả lời, giờ được cộng |

Ngoài khung giờ mặc định (ngày thường 17:00 đến 20:30, cuối tuần 8:00 đến 11:00 và 14:00 đến 20:30) thì máy `Be` tự khóa. Mẹ bấm **+15 phút** hoặc sửa lịch ở **Giờ dùng** để thử tiếp.

## Gỡ
Để server chạy, chuột phải `C:\OGK\tools\go_agent.bat`, chọn **Run as administrator**, nhập mật khẩu phụ huynh. DNS về như cũ. Các trường hợp khác: [docs/CAI_AGENT.md](docs/CAI_AGENT.md).

## Chạy test
```powershell
.venv-win\Scripts\python -m pip install -r requirements-dev.txt
.venv-win\Scripts\python -m pytest
```
Kết quả ngày 25/12/2026: Windows 11: 434 đạt, gồm 330 phần chung và 104 phần cửa sổ chạy trong phiên của tài khoản Be. Linux (phần gọi Windows được giả lập): 431 đạt, 3 bỏ qua.

## Phạm vi sử dụng
Chỉ dùng trên máy của gia đình mình, cho con dưới 16 tuổi mà mình là cha mẹ hoặc người giám hộ, và con được biết. Không dùng để theo dõi người lớn, người yêu, vợ chồng hay nhân viên. OGK không có chế độ ẩn: không hiện được biểu tượng thì tự dừng. Chi tiết: [docs/THREATMODEL.md](docs/THREATMODEL.md).

## Tài liệu
| Tệp | Nội dung |
|---|---|
| [docs/BaoCao.docx](docs/BaoCao.docx) | Báo cáo chính |
| [docs/BaoCaoKyThuatMang.pdf](docs/BaoCaoKyThuatMang.pdf) | Phụ lục kỹ thuật mạng M1 đến M6 |
| [docs/PRIVACY.md](docs/PRIVACY.md), [bản cho trẻ](docs/PRIVACY_CHO_TRE.md) | Ghi dữ liệu gì, để làm gì, giữ bao lâu, ai xem |
| [docs/THREATMODEL.md](docs/THREATMODEL.md) | Mối đe dọa, checklist ASVS, phạm vi hợp pháp |
| [docs/GIAO_THUC.md](docs/GIAO_THUC.md) | Giao thức giữa agent và server |
| [docs/DO_DAC.md](docs/DO_DAC.md) | Số liệu đo và cách đo |
| [docs/CHAY_SERVER.md](docs/CHAY_SERVER.md), [docs/CAI_AGENT.md](docs/CAI_AGENT.md) | Hướng dẫn đầy đủ và xử lý lỗi |
| [docs/AI_USAGE.md](docs/AI_USAGE.md) | Khai báo dùng AI |
