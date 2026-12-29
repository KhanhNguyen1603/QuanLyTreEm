# Kế hoạch thực hiện

Nguyên tắc:
- **Giao diện trước, bên trong sau.** Sinh viên xem và chỉnh giao diện chạy bằng dữ liệu giả, rồi mới nối phần thật vào.
- Ngay sau giao diện là phần dễ hỏng nhất: agent trên Windows.
- Không có phiên riêng để chốt kiến trúc: quyết định nào thuộc phiên nào thì chốt ngay trước khi code phần dùng tới nó.
- Mỗi phần kết thúc bằng thứ sinh viên nhìn hoặc thử được.

Ký hiệu: `[ ]` chưa làm, `[~]` AI làm xong, chờ sinh viên kiểm, `[x]` sinh viên đã kiểm.

## Hệ thống gồm gì

- **Agent trên máy trẻ**, hai phần:
  - *Dịch vụ* (quyền SYSTEM): DNS proxy, chặn ứng dụng, đếm giờ, lưu tạm, nói chuyện với server.
  - *Khay* (quyền của trẻ): biểu tượng, cửa sổ thông báo, báo thao tác chuột phím, khóa màn hình.
- **Server** FastAPI: tài khoản, thiết bị, chính sách, sự kiện, báo cáo, nhật ký kiểm toán.
- **Một web chung**, một trang đăng nhập, hai giao diện theo vai trò phụ huynh và trẻ.

### Yêu cầu riêng của nhóm về khay và đăng nhập
- Bấm trái vào biểu tượng: mở trang web của trẻ, tự đăng nhập.
- Menu chuột phải có đúng **một mục mở web**: "Mở trang của em", tự đăng nhập, giống bấm trái.
- Các mục còn lại là cửa sổ nhỏ vẽ bằng Python, dùng được khi mất mạng: Còn bao nhiêu giờ; Xin thêm giờ; Báo chặn nhầm; Ứng dụng này ghi nhận gì về em. Gợi ý thư viện: pystray + CustomTkinter, hỏi sinh viên khi bắt đầu phiên 1.
- "Hôm nay em đã dùng gì" và "Luật của ba mẹ, lịch sử thay đổi" là trang bên trong web của trẻ.
- Trẻ đăng nhập từ điện thoại hay máy khác bằng email và mật khẩu do phụ huynh tạo.
- Phụ huynh chỉ dùng web, bằng email và mật khẩu. Ngoại lệ trên máy trẻ: gỡ cài đặt cần mật khẩu phụ huynh (F4); ghép đôi chỉ cần mã 8 ký tự, không nhập mật khẩu web.
- Phiên của trẻ không bao giờ có quyền phụ huynh.

## Thứ tự làm, đổi ngày 24/12/2026
Sinh viên chưa mở được máy ảo Windows trong ngày, nên làm trước phần không cần Windows. Số phiên giữ nguyên, chỉ đổi thứ tự:

1. Phiên 1: giao diện (xong, còn vài mục chờ kiểm).
2. **Phiên 3: server thật**, làm trên Linux.
3. **Phần tính toán của phiên 4**, chưa gọi Windows.
4. **Phiên 2: agent trên Windows**, đã cài và thử trong máy ảo Windows 11 ngày 24/12.
5. **Phiên 5: nối agent với server**, đã ghép thật với máy ảo Windows 11 ngày 24/12. Cửa sổ ghép AI đã thử đủ 4 bước trên Windows, chờ sinh viên kiểm.
6. Phần còn lại của phiên 4 (chặn ứng dụng, tường lửa), xong ngày 24/12, chờ kiểm. Tiếp theo là phiên 6, 7.

Máy của thầy chạy server bằng **Windows**, nên server phải chạy được trên Windows trước hết: chỉ dùng thư viện có bản cài sẵn cho Windows, không cần bash hay openssl, đọc ghi file ghi rõ UTF-8. Phần nào mới chạy trên Linux thì ghi "CHƯA THỬ TRÊN WINDOWS".

## Các quyết định cần sinh viên chốt

| # | Quyết định | Chốt ở phiên |
|---|---|---|
| Q4 | Web: Jinja2 + HTMX hay React? | 1 |
| Q1 | Khóa máy: khóa của Windows hay màn hình phủ? | 2 |
| Q2 | Dịch vụ và khay nói chuyện: named pipe hay HTTP nội bộ có token? | 2 |
| Q3 | Trẻ tắt khay: mở lại mấy lần, cách nhau bao lâu? Trong lúc chờ có khóa máy không? (Mở không được thì agent phải dừng, đề bắt buộc) | 2 |
| Q8 | Lọc web cả máy hay chỉ khi trẻ đang ngồi trước máy? | 2 |
| Q9 | Chỉnh đồng hồ, gỡ cài đặt, khay bị tắt ghi ở đâu, vì 9 loại sự kiện của đề không có? Gợi ý: nhật ký kiểm toán | 3 |
| Q15 | "Xóa toàn bộ dữ liệu của con tôi" xóa tới đâu: sự kiện, yêu cầu, tài khoản của trẻ, ghép đôi? Gợi ý: vẫn giữ một dòng nhật ký rằng đã xóa. Xóa sự kiện của hôm nay làm số phút đã dùng về 0, tức là trẻ được thêm một lượt hạn mức: cần giữ riêng con số này tới hết ngày | 3 |
| Q10 | Ân hạn 60 giây nằm trước hay sau mốc hết giờ? Gợi ý: là 60 giây cuối trước mốc, để vẫn khóa đúng trong 5 giây; "Khóa ngay" không có ân hạn | 4 |
| Q11 | Tên miền "chưa phân loại": cho qua, chặn, hay cho qua và báo phụ huynh? | 4 |
| Q13 | "+15 phút" và "Mở khóa" thắng luật nào? Gợi ý: +15 phút thắng cả hạn mức lẫn lịch cho tới khi hết 15 phút; Mở khóa chỉ gỡ "Khóa ngay" | 4 |
| Q14 | Ứng dụng lạ, chưa có trong danh sách: cho chạy, chặn, hay cho chạy và báo phụ huynh? | 4 |
| Q5 | Tự đăng nhập từ khay: vé dùng một lần hay lưu mật khẩu? | 5 |
| Q6 | Chống sửa chính sách: HMAC hay chữ ký số? | 5 |
| Q7 | Mất kết nối N ngày: mở khóa hay khóa luôn, N bằng mấy? | 5 |
| Q12 | Hạn mức tính chung cho trẻ hay riêng từng máy? Gợi ý: chung cho trẻ, server cộng dồn | 5 |
| Q16 | Phụ huynh quên mật khẩu: admin đặt lại, hay mã khôi phục đưa lúc đăng ký? (admin đặt lại được thì có thể vào xem dữ liệu của trẻ) | 1 |

Phát sinh thêm, AI tạm chọn, chờ sinh viên chốt (chi tiết trong `QUYET_DINH.md`):

| # | Quyết định | Chốt ở phiên |
|---|---|---|
| Q17 | Tên miền thật của cổng trường và dịch vụ khẩn cấp trong danh sách luôn mở | 4 |
| Q18 | Khóa 15 phút theo email: bé cố ý gõ sai để khóa mẹ thì sao? | 3 |
| Q19 | Mã hóa những trường nào | 3 |
| Q20 | Nhật ký kiểm toán có tự xóa sau 90 ngày không | 3 |
| Q21 | 5 phút không chạm chuột phím đầu tiên có tính giờ không | 4 |
| Q22 | Trang bị chặn thì trả lời DNS thế nào, bao lâu hiện lại cửa sổ lý do | 2 |
| Q23 | Dữ liệu của server trên Windows để ở đâu | 3 |
| Q24 | Lần đầu ghép máy, làm sao biết đúng là server của mình | 5 |
| Q25 | Tắt ứng dụng bị chặn ngay hay cho lưu bài | 4 |
| Q26 | Luật tường lửa áp cho bé hay cả máy | 4 |
| Q27 | Chặn nhóm thì ứng dụng trong nhóm ra sao | 4 |
| Q28 | Cửa sổ "đã chặn" tự bật lên thế nào để không làm phiền, không cướp bàn phím | 4 |

Phát sinh thêm thì đánh số tiếp.

## Những chỗ dễ sai, đọc trước khi code

- Agent phải biết tài khoản Windows nào là của trẻ. Áp luật cho mọi tài khoản thì khóa luôn phụ huynh và cửa sổ Claude Code đang làm. Nhưng bỏ qua tài khoản khác cũng là một đường lách phải nêu ở M3.
- Đổi DNS tác động lên cả máy, không riêng tài khoản `Be`. Chính sách thử mà chặn cả nhóm "chưa phân loại" thì Claude Code mất kết nối.
- Cài dịch vụ, đổi DNS, sửa tường lửa cần quyền quản trị: terminal chạy Claude Code phải mở bằng Run as administrator.
- Dịch vụ chạy ở Session 0, không trực tiếp khóa màn hình hay đo thao tác chuột phím của trẻ được. Việc đó giao cho khay. Riêng khi **ra lệnh khóa** mà khay không trả lời, dịch vụ ngắt phiên của trẻ để thay cho khóa màn hình.
- Khay **biến mất** là chuyện khác: dịch vụ mở lại khay theo Q3. Mở không được thì agent dừng hẳn, khôi phục DNS và ghi lại.
- Tài khoản Windows của trẻ do phụ huynh chọn lúc ghép đôi; agent lưu SID của tài khoản đó.
- Tên miền được phép thì hỏi tiếp DNS sẵn có của mạng (lưu lại trước khi đổi), không tự chuyển sang DNS công cộng. Khai việc này trong `PRIVACY.md`.
- Phụ huynh tự đăng ký tài khoản trên web. `admin` chỉ quản lý tài khoản phụ huynh, không xem được dữ liệu của trẻ.
- Phụ huynh không tự biết SHA-256: agent gửi danh sách ứng dụng (tên và mã băm) qua đường riêng để phụ huynh chọn trên web, không nhét vào 7 trường sự kiện. Khai trong `PRIVACY.md`.
- Sau khi xóa dữ liệu, server từ chối sự kiện cũ hơn thời điểm xóa, để máy đang mất mạng không gửi bù lên lại.
- Lịch 7×48 dùng múi giờ cố định trong chính sách, không theo múi giờ máy, vì tài khoản thường có thể đổi được.
- Chỉnh đồng hồ tới ngày mai lúc mất mạng có thể được hạn mức mới: ghi lại, sửa khi có mạng, và nêu là giới hạn ở M6.
- Đổi chính sách thì server báo ngay qua WebSocket; nhịp tim 60 giây chỉ là dự phòng, vì chỉ dựa vào nhịp tim sẽ trễ quá 60 giây.
- Khóa chống trùng đặt ở gói gửi, không thêm vào 7 trường của sự kiện.
- "Tên miền cấp hai" với `.com.vn`, `.edu.vn` phải là `truong.edu.vn`, không phải `edu.vn`. Dùng danh sách đuôi có sẵn trong dự án, không tải từ mạng.
- DNS proxy phải lo cả UDP lẫn TCP, IPv4 lẫn IPv6; nếu không sẽ có đường lách. Cổng 53 có thể đã bị chương trình khác chiếm.
- Agent chết mà DNS vẫn trỏ về 127.0.0.1 thì máy mất mạng: cần tự khởi động lại và khôi phục khi dừng.
- Đếm giờ bằng đồng hồ đơn điệu, nhưng máy ngủ dậy có thể tạo một khoảng nhảy lớn: không được tính vào thời gian dùng. Khởi động lại máy thì đồng hồ này về đầu, nên phải lưu số phút đã dùng.
- "Hôm nay" tính theo giờ server đã đối chiếu, không theo đồng hồ máy trẻ. Khởi động lại khi mất mạng thì lấy mốc muộn hơn giữa giờ tin cậy đã lưu lần cuối và đồng hồ máy, không bao giờ lùi.
- Chứng chỉ tự tạo: ngày bắt đầu lùi lại một ngày, để thử lùi đồng hồ không làm hỏng kết nối. Chứng chỉ phải ghi đủ các địa chỉ sẽ dùng (127.0.0.1, IP mạng LAN). Trình duyệt máy trẻ và điện thoại cần cài CA của phòng lab.
- Nối agent với server (phiên 5): web đang tính "+15 phút" chỉ cộng vào hạn mức, còn agent cho mở cả khi ngoài lịch (Q13). Web phải dùng chung `agent/tinh_toan/luat_gio.py`, nếu không hai bên nói khác nhau.
- `ly_do_chan` trên server chưa biết bảng phân loại, nên trang bị chặn theo nhóm sẽ không hiện ở mục "Báo chặn nhầm" của bé. Ngoài ra sự kiện chỉ ghi tên cấp hai, nên mẹ chặn `game.truong.edu.vn` thì bé báo `truong.edu.vn`: bấm Bỏ chặn phải gỡ đúng luật đang chặn.
- Bảng ứng dụng trên server chưa có cột tên tệp (`exe`), agent cần cột này để nhận ra ứng dụng vừa tự cập nhật.
- Máy ảo dùng mạng NAT: điện thoại không vào thẳng được server trong máy ảo. Khi thử điện thoại, chạy server trên máy Linux.

## Chuẩn bị (sinh viên)

- [ ] Ổ cứng máy thật trống khoảng 25-30 GB
- [ ] Máy ảo bật được; `slmgr /xpr` cho thấy Windows còn hạn
- [ ] Snapshot "máy sạch" trước khi cài gì
- [ ] Hai tài khoản Windows: một quản trị, một tài khoản thường tên `Be`
- [ ] Python, Git for Windows, Claude Code trong máy ảo
- [ ] Dự án có Git và một nơi lưu ngoài máy ảo
- [ ] Bấm thử `tools/khoi_phuc_dns.bat` một lần

## Phiên 1: Toàn bộ giao diện, chạy bằng dữ liệu giả
Chưa có server thật, chưa đụng DNS hay khóa máy. Bấm được, chuyển trang được, nhìn như thật.
- [x] Tạo `QUYET_DINH.md` và `AI_USAGE.md`. Dòng đầu `AI_USAGE.md` ghi: kế hoạch, `AGENTS.md`, hướng dẫn phiên, mẫu tin nhắn và script xuất chat được soạn cùng Claude ở một phiên chuẩn bị riêng
- [x] Tóm tắt hệ thống cho sinh viên; danh sách màn hình: tên, ai xem, có gì trên đó
- [x] Một tệp dữ liệu giả dùng chung, có đúng hình dạng dữ liệu mà server sẽ trả về sau này
- [x] Phong cách giao diện theo ảnh mẫu của sinh viên (xem G7 trong `QUYET_DINH.md`)
- [x] Web chung: trang đăng ký phụ huynh, trang đăng nhập (email + mật khẩu), đăng nhập giả vào vai phụ huynh hoặc trẻ
- [x] Web phụ huynh: tổng quan và biểu đồ ngày, tuần; top 10 ứng dụng, top 10 tên miền, số lần chặn
- [x] Web phụ huynh: hạn mức ngày thường và cuối tuần, lịch 7×48, danh sách ứng dụng và tên miền
- [~] Web phụ huynh: khóa ngay, mở khóa, +15 phút, duyệt yêu cầu, thêm con, ghép đôi máy, xóa dữ liệu (sinh viên chưa báo đã thử: thêm con, mã ghép máy, gỡ máy, xóa dữ liệu, mã khôi phục)
- [x] Web của trẻ: "Hôm nay em đã dùng gì" bằng lời và hình đơn giản, cùng bộ số liệu với phụ huynh (có cả tuần và top 10); luật đang áp dụng; lịch sử đổi luật; trạng thái yêu cầu
- [x] Khay: biểu tượng, đủ các mục menu, các cửa sổ nhỏ (sinh viên đã xem trên Linux; bấm trái AI đã thử trên Windows ngày 24/12)
  - [x] Biểu tượng, menu, cửa sổ "Còn bao nhiêu giờ" làm mẫu phong cách: sinh viên đã xem
  - [x] Xin thêm giờ, Báo chặn nhầm, Ứng dụng này ghi nhận gì về em
- [x] Cửa sổ ghép đôi trên máy trẻ: nhập mã, chọn tài khoản Windows của trẻ, phụ huynh xác nhận đồng ý
- [x] Web admin: danh sách tài khoản phụ huynh, nhật ký quản trị; không có dữ liệu của trẻ
- [x] Cửa sổ của agent: thông báo khởi động, lý do bị chặn và ai đặt luật, cảnh báo 10, 5, 1 phút, đếm ngược ân hạn
- [~] Dùng được trên điện thoại (AI xem 12 trang ở khổ 390 x 844 bằng trình duyệt, chưa thử trên điện thoại thật)

**Sinh viên thử:** bấm hết mọi nút; mở hai trình duyệt hai vai trò; thu cửa sổ bằng cỡ điện thoại; nhờ một người chưa biết đồ án nhìn xem có hiểu không. Chỉnh giao diện xong ở phiên này, sau đỡ phải sửa.

## Phiên 2: Nối phần khó nhất: agent trên Windows
Bản mỏng nhất chạy xuyên suốt, dùng lại các cửa sổ của phiên 1. Cách cài: `docs/CAI_AGENT.md`. AI đã thử qua SSH trong máy ảo Windows 11; phần nhìn màn hình chờ sinh viên thử bằng tài khoản `Be`.
- [~] Dịch vụ `OGKAgent` cài, chạy, dừng, tự chạy lại khi bị tắt
- [~] Khay hiện trong phiên của `Be`, có thông báo khi agent khởi động (NT1), nói chuyện được với dịch vụ
- [~] Khay bị tắt thì được mở lại; không mở được thì agent tự dừng theo Q3
- [~] DNS proxy chặn một tên miền thử và tên miền con, trang khác vẫn vào được
- [~] Bị chặn thật thì cửa sổ lý do hiện ra (NT4)
- [~] Khóa màn hình được từ lệnh của dịch vụ, không chặn chức năng khẩn cấp của hệ điều hành (NT6)
- [~] Dừng dịch vụ thì DNS trở lại như cũ

**Sinh viên thử:** đăng nhập `Be`, mở trang bị chặn và trang bình thường, tắt khay, tắt dịch vụ, xem mạng có còn.

## Phiên 3: Server thật, thay dữ liệu giả trên web
Cách chạy: `docs/CHAY_SERVER.md`. AI đã làm và tự kiểm trên Linux ngày 24/12/2026. Bộ test đạt trên Windows 11, bấm thử bằng trình duyệt mới làm trên Linux. Chờ sinh viên kiểm.
- [~] Mô hình 1 phụ huynh : n trẻ : m thiết bị; migration; dữ liệu mẫu và tài khoản demo
- [~] Đăng nhập email + mật khẩu cho phụ huynh và trẻ; ba vai trò `parent`, `child-view`, `admin`
- [~] Phụ huynh tạo tài khoản cho con và đặt lại mật khẩu
- [~] Argon2id, tối thiểu 10 ký tự, khóa 15 phút sau 5 lần sai, giới hạn tần suất theo IP
- [~] Cookie HttpOnly, Secure, SameSite=Lax, hạn 12 giờ, đăng xuất hủy phiên ở server, chống CSRF
- [~] TLS 1.2 trở lên; AES-GCM cho trường nhạy cảm; khóa lấy từ biến môi trường; băm bí mật thiết bị (đã có cột và hàm băm; bí mật thật sinh ra lúc ghép máy, phiên 5)
- [~] Kiểm tra quyền sở hữu ở tầng truy vấn; có test phụ huynh A không xem được con của B
- [~] Nhật ký kiểm toán: ai, lúc nào, IP, giá trị cũ và mới
- [~] Mọi trang web dùng dữ liệu thật; phân trang cho các danh sách dài (số liệu dùng máy vẫn là mẫu tới khi có agent, web ghi rõ DỮ LIỆU GIẢ)
- [~] "Xóa toàn bộ dữ liệu của con tôi"; tự xóa sau 90 ngày
- [~] Xuất báo cáo tuần ra CSV (NÊN CÓ), chờ sinh viên kiểm

**Sinh viên thử:** đổi một luật rồi tải lại trang xem có còn; nhập sai mật khẩu 5 lần; đổi số id trên thanh địa chỉ để xem trộm; dùng tài khoản trẻ gõ thẳng địa chỉ trang phụ huynh.

## Phiên 4: Hoàn thiện agent
Chưa nối server: chính sách, giờ server và yêu cầu của trẻ lấy từ một nguồn giả, phiên 5 thay bằng thật.

**Đã có phần tính toán** trong `agent/tinh_toan/` (24/12/2026), chưa gọi Windows, xem thử bằng `python -m agent.tinh_toan`:
- [~] Tính hạn mức, lịch, "+15 phút", mốc cảnh báo và ân hạn (`luat_gio.py`)
- [~] Đếm giờ, bỏ lúc khóa màn hình, rảnh quá 5 phút, máy ngủ; giờ tin cậy khi đồng hồ bị chỉnh (`thoi_gian.py`)
- [~] Lọc tên miền, SafeSearch, luôn mở, DoH; bảng phân loại 224 mục (`ten_mien.py`, `phan_loai.csv`)
- [~] Nhận diện ứng dụng bằng SHA-256 rồi tới tên tệp (`ung_dung.py`)

Trên Windows, đã cài và chạy trong máy ảo ngày 24/12. Cảnh báo, đếm ngược và các cửa sổ thì chờ sinh viên nhìn tận mắt:
- [~] Hạn mức ngày, lịch 7×48, khóa trong 5 giây khi ngoài giờ
- [~] Không đếm khi máy khóa hoặc không thao tác quá 5 phút
- [~] Cảnh báo 10, 5, 1 phút; ân hạn 60 giây
- [~] Chống lùi đồng hồ (M6)
- [~] Chặn ứng dụng theo tên và SHA-256; đổi tên file vẫn nhận ra; có cửa sổ giải thích
- [~] Bảng phân loại từ 200 mục, 6 nhóm, chính sách mặc định cho trẻ 6-11 tuổi
- [~] SafeSearch bằng DNS; danh sách miễn chặn vĩnh viễn (NT6)
- [~] Đối phó DoH: chặn điểm cuối phổ biến, NXDOMAIN cho tên miền canary; đối phó đổi DNS thủ công (NÊN CÓ, cần cho M3)
- [~] Ngân sách riêng theo nhóm ứng dụng, ví dụ trò chơi 45 phút (NÊN CÓ), chờ sinh viên kiểm
- [~] Các cửa sổ nhỏ của khay hiện số liệu thật của agent
- [~] Thư mục dữ liệu chỉ SYSTEM và Administrators được ghi; bí mật bảo vệ bằng DPAPI

**Sinh viên thử:** hạn mức 3 phút; đổi tên một ứng dụng bị chặn; lùi đồng hồ 3 giờ; đổi DNS sang 8.8.8.8.

## Phiên 5: Nối agent với server
- [~] Ghi đặc tả giao thức vào `docs/GIAO_THUC.md` trước khi code: ghép đôi, nhịp tim, lệnh khẩn, ngoại tuyến, hết hạn (mục 4.3 của đề)
- [~] Ghép đôi bằng mã 8 ký tự hạn 10 phút, kèm device fingerprint, chọn tài khoản Windows của trẻ (từ chối nếu tài khoản đó thuộc nhóm Administrators), ghi nhận sự đồng ý của phụ huynh
- [~] Token 15 phút + refresh token, thu hồi khi gỡ thiết bị; ghim chứng chỉ
- [~] Nhịp tim 60 giây; đổi chính sách được báo qua WebSocket, có hiệu lực trong 60 giây
- [~] Lệnh khẩn qua WebSocket dưới 5 giây
- [~] Chính sách có phiên bản và chống sửa đổi
- [~] Mất mạng vẫn chạy, có mạng thì gửi bù không trùng
- [~] Tự đăng nhập từ khay theo Q5
- [~] Xin thêm giờ, báo chặn nhầm và phản hồi của phụ huynh
- [~] Không còn chỗ nào dùng dữ liệu giả (trừ tài khoản mẫu của lệnh `du-lieu-mau`, web có ghi "Dữ liệu mẫu")
- [~] Xóa dữ liệu trên web thì bộ đệm của agent cũng bị xóa
- [~] Gỡ cài đặt bằng mật khẩu phụ huynh (NÊN CÓ), chờ sinh viên kiểm

**Sinh viên thử:** bấm "Khóa ngay" và bấm giờ; ngắt mạng 3 phút rồi nối lại; mở lại link tự đăng nhập đã dùng.
## Phiên 6: Kiểm thử và đo M1-M6
- [~] Tối thiểu 15 unit test và 5 kịch bản tích hợp, có ảnh kết quả (508 đạt trên Windows 11, ngày 29/12)
- [~] Bộ tên miền thử là bảng có cột "kết quả mong đợi": 50 tên miền phải chặn (thêm miền mô phỏng cho đủ) và 20 trang giáo dục phải cho qua. Tỉ lệ chặn = chặn đúng / 50, từ 95%; chặn nhầm trang giáo dục = 0
- [ ] Sai số đếm giờ tối đa 30 giây mỗi giờ, so với đồng hồ bấm tay
- [~] M1 sơ đồ gói tin (đã có ảnh tcpdump đọc `docs/so-lieu/goi_dns.pcap`)
- [~] M2 bảng so sánh 4 phương án theo 5 tiêu chí
- [~] M3 thử thật tối thiểu 7 đường vòng (đã thử 10; chưa thử VPN, Safe Mode, USB, tài khoản Windows khác)
- [~] M4 CPU, RAM, độ trễ DNS p50/p95, độ trễ chính sách, mỗi phép đo từ 30 mẫu; tắt Claude Code khi đo
- [~] M5 ba kịch bản lỗi và thời gian phục hồi
- [~] M6 chống chỉnh đồng hồ

**Số liệu lấy từ lần chạy thật. Chưa đo thì để "CHƯA ĐO".**

## Phiên 7: Tài liệu và nộp
- [~] `README.md` có tài khoản demo và cách cài dịch vụ; `requirements.txt` cho agent và server (24/12, chờ sinh viên kiểm)
- [ ] Thử cài theo README trên snapshot "máy sạch" trong 15 phút
- [~] `PRIVACY.md` và bản cho trẻ đọc (có mục email của trẻ)
- [~] `THREATMODEL.md`: từ 8 mối đe dọa, có "trẻ là người tấn công" và "bị lạm dụng để theo dõi người lớn"; checklist ASVS; phạm vi sử dụng hợp pháp
- [~] `BaoCao.docx` 20-30 trang, dựng từ `docs/nguon/BaoCao.md` bằng `tools/tao_bao_cao.py`
- [ ] Sinh viên điền bìa, phân công và phần trăm đóng góp đúng thực tế; cập nhật mục lục trong Word
- [~] `BaoCaoKyThuatMang.pdf` gồm M1-M6
- [~] `AI_USAGE.md` rà lại; `docs/ai-chat/` đã xuất ba phiên và mục lục, chưa commit, chờ sinh viên đọc. Xuất lại ngay trước khi nộp
- [ ] `demo/video.mp4` 5-7 phút, có phụ đề hoặc thuyết minh. Kịch bản: `docs/KICH_BAN_VIDEO.md`

## Cảnh trong video, cũng là thứ tự ưu tiên
1. Giới thiệu và kiến trúc
2. Ghép đôi máy, khay hiện lên
3. Mở trang bị chặn, hiện lý do, gói DNS trong tcpdump
4. Đổi tên ứng dụng vẫn bị chặn
5. Cảnh báo, ân hạn, khóa máy
6. Trẻ xin thêm giờ, phụ huynh duyệt trên điện thoại, hiệu lực dưới 5 giây (không cắt cảnh)
7. Bấm khay tự đăng nhập, trang của trẻ, lịch sử đổi luật
8. Lùi đồng hồ không được thêm giờ

## Khi trễ
Các mục CÓ THÌ TỐT (TOTP, thưởng giờ, nhắc nghỉ mắt, tạm nghỉ của phụ huynh, proxy HTTP) không nằm trong kế hoạch, chỉ làm khi dư giờ. Trễ thì bỏ tiếp NÊN CÓ (trừ phần M3 cần), rồi hiệu ứng video. Giữ mục BẮT BUỘC, M1-M6 và video chạy thật.

## Việc còn lại, soát theo đề ngày 25/12/2026
Cập nhật 29/12/2026: AI đã sửa phần code và chạy lại toàn bộ test trên Windows 11 (508 đạt). Bảng đối chiếu từng mục của đề: `DOI_CHIEU_DE.md`.

**Sửa code cho khớp đề**
- [~] Đăng nhập lúc ngoài giờ: khóa trong 5 giây từ lúc màn hình nền hiện. Đo thật 20 lần, chậm nhất 4,28 giây (`_ep_khoa` trong `agent/dieu_phoi.py`)
- [~] Trường `subject`: chỉ còn tên ứng dụng, tên miền hoặc để trống
- [~] Tuổi của con: web nhận từ 3 đến 15, khớp tài liệu ghi dưới 16
- [~] Tự xóa sau 90 ngày trên máy trẻ chạy mỗi 6 giờ
- [~] Cửa sổ "Ứng dụng này ghi nhận gì về em" đã nhắc tin nhắn, ảnh, giọng nói
- [~] Phần nhiệm vụ tự cập nhật, xem lại được ảnh đã thưởng; giao và bỏ nhiệm vụ vào nhật ký
- [~] Header HSTS và cookie có tiền tố `__Host-` (mọi người phải đăng nhập lại một lần)

**Đo và thử**
- [~] Sai số đếm giờ, đo tự động trên Windows: 60 phút lệch dưới 0,1 giây (`tools/do_dem_gio.py`)
- [ ] Sai số đếm giờ so với đồng hồ bấm tay (BẮT BUỘC, F1), cách đo ở `DO_DAC.md`
- [ ] M3: USB khởi động, VPN thật. Đã thử 8 trong 9 cách đề nêu tên
- [~] Chạy lại toàn bộ test trên Windows: 508 đạt, đã thay số và ảnh
- [ ] Cài theo README trên máy sạch trong 15 phút

**Tài liệu và nộp**
- [~] `BaoCao.docx`: đã viết lại, 28 trang khi đếm bằng OnlyOffice, theo đúng thứ tự mục của đề, chờ sinh viên đọc
- [ ] `BaoCao.docx`: điền tên, giảng viên, phân công, phần trăm; mở bằng Word xem số trang
- [ ] Cho thầy vào được kho GitHub và tệp cài, vì kho đang riêng tư
- [ ] Quay `demo/video.mp4`, dùng bản rút gọn 6:51 vì đề ghi 5-7 phút

**Sinh viên cần chốt hoặc hỏi thầy**
- [ ] Đề ghi 2 sinh viên một nhóm, báo cáo và kịch bản ghi 4 người
- [ ] Giữ hay bỏ ảnh và giọng nói: NT2 chỉ cho thu thập siêu dữ liệu sử dụng
- [ ] Các quyết định còn ghi "AI tạm chọn", trước hết là Q7 (mất kết nối nhiều ngày)
