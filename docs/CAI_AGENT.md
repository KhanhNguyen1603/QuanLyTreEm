# Cài agent OGK trên máy của bé

Đã chạy trên Windows 11 24H2, Python 3.14, ngày 24/12/2026. Cài mất khoảng một phút, cần mạng để tải thư viện.

> Từ lúc dịch vụ chạy, DNS của cả máy đi qua OGK. Mất mạng thì xem mục **Khôi phục DNS** ở dưới. Nên đọc mục đó trước khi cài.

## Cần có trước
- Windows 10 hoặc 11 bản 64 bit; Python 3.11 trở lên từ python.org (bản trong Microsoft Store không dùng được).
- Một tài khoản Windows **thường** cho bé, ví dụ `Be`. Tài khoản quản trị bị từ chối, vì nó tắt được OGK.

## Cài
1. Dự án đang ở thư mục chia sẻ thì chép sang ổ C: trước, trong PowerShell:
   ```powershell
   robocopy Z:\ C:\OGK /E /XD .git .venv-linux du_lieu __pycache__ /XF .env
   ```
2. Mở `C:\OGK\tools`, chuột phải **cai_agent.bat**, chọn **Run as administrator**, gõ `Be`.
3. Đăng nhập tài khoản `Be`. Lời chào hiện ở góc màn hình, biểu tượng đồng hồ tai gấu nằm ở khay. OGK tự ghim nó ra thanh tác vụ; không thấy thì bấm dấu `^` rồi kéo ra.

Cài lại hay cập nhật thì chạy đúng tệp đó lần nữa, số phút đã dùng vẫn giữ.

| Nơi | Có gì | Bé làm được gì |
|---|---|---|
| `C:\Program Files\OGKAgent` | Bản Python riêng và code | Chỉ đọc |
| `C:\ProgramData\OGKAgent` | Database, nhật ký lỗi `ogk.log`, DNS cũ | Không mở được |

## Thử khi chưa ghép với server
Máy chưa ghép thì dùng luật thử: 90 phút mỗi ngày, mở cả ngày, chặn `example.com`. Mở PowerShell bằng **Run as administrator**:

```powershell
cd "C:\Program Files\OGKAgent"
.\ogk trang-thai
.\ogk khoa
.\ogk mo-khoa
.\ogk han-muc 3
.\ogk cong 15
.\ogk chan example.org
.\ogk bo-chan example.org
```

## Ghép với web
Lệnh ghép và cửa sổ nhập mã (bước 4) đã chạy trên Windows 11. Cửa sổ không mở được thì thêm `--ma MÃ --tai-khoan Be --dong-y` vào lệnh.

Máy của bé không tới được server thì thường do tường lửa ở máy chạy server. Linux dùng `ufw`: `sudo ufw allow in on virbr0 to any port 8443 proto tcp` (cho riêng máy ảo).

1. Máy chạy server: bật bằng `-m server --lan`, nhớ dòng **Dấu vân CA** và địa chỉ **Máy khác** nó in ra.
2. Trên web của mẹ: **Con và máy**, **Ghép thêm máy**, được mã 8 ký tự, dùng trong 10 phút.
3. Máy của bé, tài khoản quản trị, PowerShell mở bằng **Run as administrator** (thay bằng địa chỉ ở bước 1):
   ```powershell
   cd "C:\Program Files\OGKAgent"
   .\ogk ghep https://192.168.1.5:8443
   ```
4. So dấu vân CA hiện ra với bước 1, khác thì dừng. Giống thì nhập mã, chọn tài khoản `Be`, đọc và đồng ý.

Ghép xong thì luật lấy từ web, các lệnh thử ở trên không dùng được nữa. Đổi luật, khóa máy, cộng giờ đều làm trên web. Muốn dùng lại lệnh thử thì gỡ rồi cài lại agent.

## Chặn ứng dụng và tường lửa
- Ứng dụng bé đã dùng tự hiện trên web, mục **Ứng dụng và web**. Bấm **Chặn** thì máy tắt nó, đổi tên tệp vẫn bị nhận ra.
- Khi dịch vụ chạy có 4 luật tường lửa tên `OGK-...`, chỉ áp cho tài khoản của bé. Dừng dịch vụ là luật được gỡ. Xem: `Get-NetFirewallRule -DisplayName "OGK-*"`.

## Khuyến nghị: khóa DNS-over-HTTPS trong trình duyệt
OGK đã chặn các dịch vụ DNS-over-HTTPS phổ biến. Muốn chắc hơn, phụ huynh tắt hẳn chức năng này bằng chính sách của trình duyệt, trẻ không bật lại được. PowerShell mở bằng **Run as administrator**:

```powershell
reg add "HKLM\SOFTWARE\Policies\Google\Chrome" /v DnsOverHttpsMode /t REG_SZ /d off /f
reg add "HKLM\SOFTWARE\Policies\Microsoft\Edge" /v DnsOverHttpsMode /t REG_SZ /d off /f
reg add "HKLM\SOFTWARE\Policies\Mozilla\Firefox\DNSOverHTTPS" /v Enabled /t REG_DWORD /d 0 /f
reg add "HKLM\SOFTWARE\Policies\Mozilla\Firefox\DNSOverHTTPS" /v Locked /t REG_DWORD /d 1 /f
```

Mở lại trình duyệt, xem ở `chrome://policy`, `edge://policy` hoặc `about:policies`. Chính sách áp cho mọi tài khoản trên máy. Script cài của OGK không tự đặt. CHƯA THỬ trong máy ảo.

## Khôi phục DNS
Dừng dịch vụ là DNS tự về như cũ:

```powershell
sc.exe stop OGKAgent
```

Vẫn mất mạng thì chuột phải **khoi_phuc_dns.bat** (trong `C:\OGK\tools` hoặc `C:\Program Files\OGKAgent`), chọn **Run as administrator**. Tệp này dừng dịch vụ rồi đưa DNS của mọi card về tự động. Máy vốn đặt DNS bằng tay thì phải tự đặt lại.

Làm bằng tay khi không có tệp nào: Settings, Network & internet, Ethernet hoặc Wi-Fi, DNS server assignment, Edit, chọn **Automatic (DHCP)**.

## Gỡ
Chuột phải **go_agent.bat**, chọn **Run as administrator**. Máy đã ghép thì phải gõ **mật khẩu phụ huynh** trên web, nên server phải đang chạy. Đúng mật khẩu rồi script mới trả DNS, gỡ dịch vụ, xóa cả hai thư mục trên, gồm số phút đã dùng. Trên web, máy biến mất khỏi **Con và máy** và lịch sử có thêm một dòng ghi OGK đã được gỡ.

- Sai mật khẩu thì chưa có gì bị gỡ. Sai 5 lần thì đợi 15 phút, chung bộ đếm với đăng nhập web.
- Máy chưa ghép, hoặc đã bấm **Gỡ** trên web, thì không hỏi mật khẩu.
- Server hỏng hẳn, không bật lại được: mở cmd bằng quyền quản trị, chạy `go_agent.bat --mat-server`. Cách này không hỏi mật khẩu nhưng vẫn cần quyền quản trị, tài khoản của bé không có.

## Hỏng thì xem gì
Đọc 20 dòng cuối của nhật ký, trong PowerShell quản trị:

```powershell
Get-Content -Encoding utf8 C:\ProgramData\OGKAgent\ogk.log -Tail 20
```

| Thấy | Nghĩa là |
|---|---|
| `cổng 53 đang bị chiếm bởi ...` | Chương trình khác đang làm máy chủ DNS. OGK vẫn đếm giờ và khóa máy nhưng chưa lọc web, 30 giây thử lại một lần |
| `Không giữ được biểu tượng khay nên OGK dừng hẳn` | Ba lần liền không hiện được biểu tượng. OGK cam kết không chạy ẩn nên tự dừng. Bật lại: `sc.exe start OGKAgent` |
| `Khay không khóa được máy, dịch vụ ngắt phiên của bé` | Khay không trả lời, dịch vụ đưa máy về màn hình đăng nhập. Ứng dụng của bé vẫn còn nguyên |
