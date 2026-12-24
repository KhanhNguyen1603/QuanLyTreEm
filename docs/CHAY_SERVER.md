# Chạy server trên Windows

CHƯA THỬ TRÊN WINDOWS (đã chạy trên Linux bằng Python 3.11 và 3.14). Cần Python 3.11 trở lên, không cần quyền quản trị.

Mở PowerShell ở thư mục dự án:

```powershell
py -m venv .venv-win
.venv-win\Scripts\python -m pip install -r server\requirements.txt
.venv-win\Scripts\python -m server du-lieu-mau
.venv-win\Scripts\python -m server
```

Mở https://127.0.0.1:8443. Trình duyệt báo chứng chỉ không tin cậy là đúng, vì chứng chỉ do server tự tạo: bấm **Nâng cao**, rồi **Tiếp tục**.

Lệnh `du-lieu-mau` in ra mật khẩu chung của các tài khoản mẫu. Mật khẩu này mỗi máy một khác, nằm ở dòng `OGK_MAT_KHAU_MAU` trong tệp `.env`.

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
| `-m server du-lieu-mau --lam-lai` | Làm lại dữ liệu mẫu. Database cũ được đổi tên, không bị xóa |
| `-m server tao-admin EMAIL` | Tạo tài khoản quản trị |

Hết cảnh báo chứng chỉ: `certutil -user -addstore Root du_lieu\ogk-ca.crt`, bấm Yes. Thử xong thì gỡ: `certutil -user -delstore Root "OGK CA phong lab"`.

## Cần giữ kỹ
- `.env` chứa khóa mã hóa. **Mất tệp này thì không đọc lại được database.** Chép database sang máy khác thì phải chép cả `.env`.
- `du_lieu\` chứa database và khóa của chứng chỉ. Cả hai không được đưa lên Git (đã chặn trong `.gitignore`).
