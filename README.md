# OGK: công cụ đồng hành quản lý việc dùng máy tính của trẻ em

Đồ án môn Mạng máy tính, Khoa Công nghệ Thông tin, Trường Đại học Khoa học Tự nhiên, ĐHQG-HCM. OGK (OpenGuard Kids) giúp ba mẹ đặt giờ dùng máy, chặn ứng dụng và trang web không hợp tuổi, còn trẻ luôn biết OGK đang chạy, vì sao bị chặn, và xin thêm giờ được.

| Phần | Chạy ở đâu | Làm gì |
|---|---|---|
| `server/`, `dashboard/` | Máy của ba mẹ hoặc máy lab | Web cho phụ huynh, trẻ và quản trị; lưu luật và lịch sử |
| `agent/` | Máy Windows của trẻ | Dịch vụ `OGKAgent` đếm giờ, lọc web, chặn ứng dụng, khóa máy; biểu tượng khay cho trẻ |
| `tests/` | Máy lập trình | Test đơn vị và kịch bản tích hợp |
| `docs/`, `demo/` | | Báo cáo, tài liệu; dữ liệu mẫu và video demo |

## Cài đặt
Có hai cách, kết quả như nhau. Người dùng bình thường nên chọn cách A.

| | A. Dùng tệp `.exe` | B. Chạy từ mã nguồn |
|---|---|---|
| Cần cài Python | Không | Python 3.11 trở lên |
| Cần mạng lúc cài | Chỉ để tải tệp | Có, để tải thư viện |
| Hợp với | Ba mẹ, người chấm | Người muốn đọc và sửa code |

Cả hai cách đều cần:
- Windows 10 hoặc 11 bản 64 bit (đã thử trên Windows 11), và quyền quản trị ở máy của trẻ.
- Một tài khoản Windows **thường** (không phải quản trị) cho trẻ. Chưa có thì mở PowerShell bằng quyền quản trị rồi chạy lệnh dưới, Windows sẽ hỏi mật khẩu mới:
  ```powershell
  net user Be * /add
  ```

> **Đọc trước khi cài trên máy của trẻ:** từ lúc dịch vụ chạy, DNS của cả máy đi qua OGK. Mất mạng thì xem mục [Mất mạng](#mất-mạng). Nên thử trong máy ảo trước.

### Cách A: dùng tệp .exe
Tải hai tệp ở trang [Releases](https://github.com/KhanhNguyen1603/QuanLyTreEm/releases/latest). Kho đang để riêng tư nên phải đăng nhập GitHub bằng tài khoản được mời.

| Tệp | Chạy ở đâu |
|---|---|
| `OGK-Server.exe` | Máy của ba mẹ |
| `OGK-CaiMayBe.exe` | Máy của trẻ, bằng tài khoản quản trị |

Windows có thể hiện "Windows protected your PC", vì tệp của nhóm chưa có chữ ký số. Chỉ khi tệp tải từ đúng trang trên thì chọn **More info**, **Run anyway**. Muốn chắc thì so mã với `SHA256.txt`: `Get-FileHash .\OGK-Server.exe`.

**A1. Bật web cho ba mẹ**
1. Bấm đúp `OGK-Server.exe`. Lần đầu, chương trình tạo dữ liệu mẫu và **in ra mật khẩu chung**, hãy ghi lại.
2. Được hỏi có cho máy khác vào không: chỉ thử trên một máy thì bấm Enter. Máy của trẻ hoặc điện thoại là máy khác thì gõ `c`, và cho phép ở hộp thoại tường lửa của Windows (mạng riêng, Private).
3. Trình duyệt tự mở https://127.0.0.1:8443. Cảnh báo chứng chỉ là đúng, vì chứng chỉ do server tự tạo: chọn **Nâng cao**, **Tiếp tục**.
4. Để cửa sổ đen này mở. Đóng nó là web dừng.

**A2. Cài trên máy của trẻ**
1. Bấm đúp `OGK-CaiMayBe.exe`, đồng ý cấp quyền quản trị.
2. Chọn **1**, gõ tên tài khoản của trẻ, ví dụ `Be`. Cài mất khoảng nửa phút.
3. Trên web, đăng nhập `me.lan@example.com`, vào **Con và máy**, bấm **Ghép thêm máy** ở An để lấy mã 8 ký tự (dùng trong 10 phút).
4. Quay lại chương trình cài, chọn **2**. Cùng một máy thì bấm Enter; khác máy thì gõ địa chỉ mà cửa sổ server in ra.
5. So **dấu vân CA** với dòng server đã in. Giống nhau thì nhập mã, chọn tài khoản `Be`, đọc và đồng ý.
6. Đăng nhập Windows bằng tài khoản `Be`. Lời chào hiện ở góc màn hình.

Tài khoản của người lớn thì chọn **Sign out**, đừng chọn Switch user. DNS dùng chung cả máy, nên ứng dụng còn chạy phía sau sẽ bị tính cho trẻ.

### Cách B: chạy từ mã nguồn
Cài **Python từ [python.org](https://www.python.org/downloads/windows/)**, đánh dấu *Add python.exe to PATH*. Bản trong Microsoft Store không dùng được.

Đưa mã nguồn vào **`C:\OGK`**, không chạy từ USB hay thư mục chia sẻ:
```powershell
git clone https://github.com/KhanhNguyen1603/QuanLyTreEm.git C:\OGK
```
Không có Git thì tải ZIP từ nút **Code** rồi giải nén vào đó.

**B1. Bật web cho ba mẹ.** Mở PowerShell thường:
```powershell
cd C:\OGK
py -m venv .venv-win
.venv-win\Scripts\python -m pip install -r server\requirements.txt
.venv-win\Scripts\python -m server du-lieu-mau
.venv-win\Scripts\python -m server
```
Mở https://127.0.0.1:8443. Muốn máy khác hay điện thoại vào được thì thêm `--lan` ở lệnh cuối.

**B2. Cài trên máy của trẻ**
1. Vào `C:\OGK\tools`, chuột phải **`cai_agent.bat`**, chọn **Run as administrator**, gõ `Be`.
2. Lấy mã ghép trên web như bước 3 của A2.
3. Mở PowerShell bằng **Run as administrator**:
   ```powershell
   cd "C:\Program Files\OGKAgent"
   .\ogk ghep https://127.0.0.1:8443
   ```
4. Làm tiếp bước 5 và 6 của A2.

### Tự build tệp .exe
Phải làm trên Windows, vì PyInstaller không đóng gói cho Windows từ máy khác được. Không cần quyền quản trị, mất khoảng 3 phút.
```powershell
cd C:\OGK
py -m venv .venv-win
.venv-win\Scripts\python -m pip install -r requirements-build.txt
.venv-win\Scripts\python -m tools.dong_goi
```
Kết quả ở `C:\OGK\dist`: hai tệp `.exe` và `SHA256.txt`.

## Tài khoản demo
Mật khẩu chung sinh ngẫu nhiên trên từng máy, in ra ở lần chạy đầu. Quên thì xem dòng `OGK_MAT_KHAU_MAU` trong `%LOCALAPPDATA%\OGKServer\.env`.

| Email | Vai |
|---|---|
| `me.lan@example.com` | Phụ huynh, có hai con là An và Bình |
| `ba.minh@example.com` | Phụ huynh, chưa có con |
| `be.an@example.com`, `be.binh@example.com` | Trẻ |
| `quan.tri@example.com` | Quản trị, không xem được dữ liệu của trẻ |

Lịch sử có sẵn của An và Bình là số liệu mẫu, nên web hiện dải **Dữ liệu mẫu**.

## Thử nhanh
| Làm | Phải thấy |
|---|---|
| Ở `Be`, mở `tiktok.com` | Trang không mở, cửa sổ OGK nói lý do và ai đặt luật |
| Mẹ bấm **Khóa ngay** ở Tổng quan | Máy `Be` khóa trong 5 giây. Bấm **Mở khóa** để dùng lại |
| Trẻ xin thêm giờ từ khay, mẹ duyệt ở **Yêu cầu** | Trẻ thấy câu trả lời, giờ được cộng |

Ngoài khung giờ mặc định (ngày thường 17:00 đến 20:30, cuối tuần 8:00 đến 11:00 và 14:00 đến 20:30) thì máy `Be` tự khóa. Mẹ bấm **+15 phút** hoặc sửa lịch ở **Giờ dùng** để thử tiếp.

## Gỡ
Để server chạy, rồi nhập mật khẩu phụ huynh khi được hỏi. DNS về như cũ.
- Cách A: mở `OGK-CaiMayBe.exe`, chọn **3**.
- Cách B: chuột phải `C:\OGK\tools\go_agent.bat`, chọn **Run as administrator**.

Các trường hợp khác: [docs/CAI_AGENT.md](docs/CAI_AGENT.md).

## Mất mạng
Mở `OGK-CaiMayBe.exe`, chọn **4**. Hoặc chuột phải `C:\Program Files\OGKAgent\khoi_phuc_dns.bat`, chọn **Run as administrator**.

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
