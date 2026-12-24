# Chạy server trên Windows

Đã chạy trên Windows 11 (Python 3.14) và Linux (Python 3.11, 3.14). Cần Python 3.11 trở lên, không cần quyền quản trị.

**Dự án phải nằm trên ổ C:.** Nếu đang ở thư mục chia sẻ (ví dụ `Z:`) thì chép sang trước. Lệnh dưới bỏ qua Git và phần của Linux, chạy lại nhiều lần được:

```powershell
robocopy Z:\ C:\OGK /E /XD .git .venv-linux du_lieu __pycache__ /XF .env
```

Rồi chạy trong PowerShell:

```powershell
cd C:\OGK
py -m venv .venv-win
.venv-win\Scripts\python -m pip install -r server\requirements.txt
.venv-win\Scripts\python -m server du-lieu-mau
.venv-win\Scripts\python -m server
```

Mở https://127.0.0.1:8443. Trình duyệt báo chứng chỉ không tin cậy là đúng, vì chứng chỉ do server tự tạo: bấm **Nâng cao**, rồi **Tiếp tục**.

Lệnh `du-lieu-mau` in ra mật khẩu chung của các tài khoản mẫu, và cho biết tệp `.env` nào đang giữ mật khẩu đó.

| Email | Vai |
|---|---|
| me.lan@example.com | Phụ huynh, có hai con |
| ba.minh@example.com | Phụ huynh, chưa có con |
| be.an@example.com, be.binh@example.com | Bé |
| quan.tri@example.com | Quản trị |

## Các lệnh khác

| Lệnh (sau `.venv-win\Scripts\python`) | Để làm gì |
|---|---|
| `-m server --lan` | Cho điện thoại, máy khác trong mạng vào. Windows hỏi tường lửa thì chọn mạng riêng (Private) |
| `-m server du-lieu-mau --lich-su` | Chỉ làm mới lịch sử của hai bé mẫu, giữ máy đã ghép. **Xóa cả lịch sử thật** của hai bé này; tự chép một bản database cũ trước. Chạy sau 19:30 thì trang Hôm nay mới có số liệu |
| `-m server du-lieu-mau --lam-lai` | Làm lại dữ liệu mẫu. Database cũ được đổi tên, không bị xóa |
| `-m server tao-admin EMAIL` | Tạo tài khoản quản trị |

Hết cảnh báo chứng chỉ: `certutil -user -addstore Root "$env:LOCALAPPDATA\OGKServer\du_lieu\ogk-ca.crt"`, bấm Yes. Thử xong thì gỡ: `certutil -user -delstore Root "OGK CA phong lab"`.

## Thử ghép máy mà không cần cài agent
Agent giả lập chạy đúng phần tính giờ và kết nối của agent thật, nhưng **không khóa máy, không đổi DNS**. Server đang chạy thì mở thêm một cửa sổ PowerShell:

```powershell
cd C:\OGK
.venv-win\Scripts\python -m pip install -r agent\requirements.txt
.venv-win\Scripts\python -m demo.agent_gia_lap --ma MÃ_8_KÝ_TỰ
```

Lấy mã ở web của mẹ: **Con và máy**, **Ghép thêm máy**. Trong lúc chạy gõ được: `mo example.com`, `xin 15`, `web`, `ngat`, `noi`, `thoat`.

## Dữ liệu nằm ở đâu

| | Windows | Linux |
|---|---|---|
| Khóa mã hóa và mật khẩu mẫu | `%LOCALAPPDATA%\OGKServer\.env` | `.env` trong dự án |
| Database và chứng chỉ | `%LOCALAPPDATA%\OGKServer\du_lieu\` | `du_lieu/` trong dự án |

- **Mất `.env` thì không đọc lại được database.** Chép database sang máy khác thì phải chép cả `.env`.
- Trên Windows không để trong thư mục dự án vì tài khoản của bé đọc được `C:\OGK`, và database để ở thư mục chia sẻ dễ hỏng.
- Cả hai không được đưa lên Git (đã chặn trong `.gitignore`).
