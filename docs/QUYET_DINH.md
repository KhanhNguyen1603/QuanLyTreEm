# Quyết định đã chốt

Mỗi mục ghi: chọn gì, lý do, phương án bị loại, ai chốt. Số Q theo bảng trong `KE_HOACH.md`.
"Đồng ý với đề xuất của AI" nghĩa là sinh viên duyệt nhưng không nêu lý do riêng.

## Phiên 1, ngày 24/12/2026

### G1. Danh sách màn hình và cách chia việc
- **Chọn:** danh sách màn hình AI đưa ra, làm theo 4 phần: (1) khung web, Tổng quan, Yêu cầu; (2) phần còn lại của web phụ huynh; (3) web của bé; (4) khay và cửa sổ.
- **Ai chốt:** sinh viên duyệt đề xuất của AI. Bản đầu thiếu hai chỗ: màn hình ghép đôi trên máy bé, màn hình của admin. Phiên Claude chuẩn bị phát hiện và gợi ý cho sinh viên, sinh viên yêu cầu thêm vào.

### G2. Xin thêm giờ từ web của bé và từ cửa sổ cảnh báo
- **Chọn:** ngoài menu khay, bé xin thêm giờ được ở web của bé, ở cảnh báo 10, 5, 1 phút và ở cửa sổ đếm ngược 60 giây.
- **Lý do:** máy khóa rồi thì bé không bấm được khay, đúng lúc cần xin nhất.
- **Bị loại:** chỉ xin được từ menu khay.
- **Ai chốt:** sinh viên đồng ý với đề xuất của AI.

### G3. Bấm trái vào khay lúc mất mạng
- **Chọn:** mở cửa sổ "Còn bao nhiêu giờ" kèm dòng "Đang mất mạng".
- **Lý do:** mở web lúc này chỉ hiện lỗi trình duyệt, bé tưởng máy hỏng.
- **Bị loại:** vẫn mở trình duyệt.
- **Ai chốt:** sinh viên đồng ý với đề xuất của AI.

### G4. Gửi yêu cầu lúc mất mạng
- **Chọn:** cửa sổ ghi "Đã lưu, sẽ gửi khi có mạng", không ghi "Đã gửi".
- **Lý do:** ba mẹ chưa nhận được, nói "Đã gửi" là nói sai với bé.
- **Ai chốt:** sinh viên đồng ý với đề xuất của AI.

### G5. Phiên của mẹ còn mở trên máy bé
- **Chọn:** mở web từ khay thì không dùng phiên của mẹ trên trình duyệt đó; xóa dữ liệu, gỡ máy, đổi mật khẩu của con phải nhập lại mật khẩu.
- **Rủi ro còn lại:** trình duyệt đã lưu mật khẩu của mẹ thì bé vẫn đăng nhập được. Bé cố ý dùng phiên của mẹ thì chỉ cần không bấm khay.
- **Ai chốt:** sinh viên đồng ý với đề xuất của AI. Cách tránh mất phần mẹ đang sửa: AI đã làm trang hỏi trước ở phần 3, CHỜ SINH VIÊN XEM. Khác đề xuất ban đầu: bỏ nút "Quay lại", vì nút đó đưa bé thẳng vào trang của mẹ; thay bằng lời dặn đóng thẻ.

### G6. Email của bé
- **Chọn:** email chỉ là tên đăng nhập, hệ thống không gửi thư tới đó. Bé quên mật khẩu thì phụ huynh đặt lại.
- **Lý do:** trẻ 6-11 tuổi thường chưa có email.
- **Ai chốt:** sinh viên đồng ý với đề xuất của AI.

### Q4. Web làm bằng Jinja2 + HTMX hay React
- **Chọn:** Jinja2 + HTMX.
- **Lý do của sinh viên:** dự án dùng Python là chính, làm web bằng Python thì đơn giản hơn và hợp hơn.
- **Đã chỉnh lại khi bàn:** React chỉ cần Node.js lúc build, không cần lúc chạy; FastAPI dùng được với cả hai. Khác nhau thật sự là ai dựng HTML (server hay trình duyệt) và số công cụ phải cài, phải hiểu.
- **Bị loại:** React. Hợp hơn cho bảng lịch 7×48, nhưng cả đồ án chỉ có một màn hình như vậy.
- **Nhược điểm chấp nhận:** bảng lịch phải tự viết JavaScript; phải cẩn thận để mảnh trang tự thay không xóa chữ đang gõ; server trả cả HTML (cho web) lẫn JSON (cho agent).
- **Ai chốt:** sinh viên.

### G7. Phong cách giao diện
- **Chọn:** theo tinh thần ba ảnh mẫu sinh viên đưa: nền xanh trời pha mint, thẻ trắng bo tròn, vòng cam và xanh lá, nút viên thuốc, thú viền nâu, bong bóng thoại, mây và sao. Web tiết chế hơn khay vì phụ huynh cũng dùng.
- **Lý do của sinh viên:** bản đầu thô, cứng và xấu; cửa sổ khay dành cho trẻ nên được nhiều hình và màu hơn.
- **Cách làm:** hổ, gấu, mây, biểu tượng tự vẽ bằng `tools/ve_nhan_vat.py`, không cắt từ ảnh mẫu. Font Baloo 2 và Nunito (giấy phép OFL) để trong dự án.
- **Màu có nghĩa cố định:** cam là đã dùng, xanh lá là còn lại hoặc đồng ý, vàng là cộng giờ, đỏ san hô là khóa.
- **Không lấy từ ảnh mẫu, vì trái đề:** ô gửi ảnh chụp màn hình và ô dán đường dẫn đầy đủ (NT2). Không lấy nút "Cài đặt phụ huynh", vì phụ huynh chỉ dùng web.
- **Ai chốt:** sinh viên chọn phong cách. Sinh viên đã xem bản mới và đồng ý.

### Q16. Phụ huynh quên mật khẩu
- **Chọn:** phương án B, mã khôi phục. Mã hiện đúng một lần lúc đăng ký, phụ huynh chép lại; quên mật khẩu thì nhập mã để đặt mật khẩu mới và nhận mã khác.
- **Lý do của sinh viên:** không muốn admin xem được dữ liệu của bé.
- **Bị loại:** (A) admin đặt lại, vì admin có thể tự dùng để vào tài khoản phụ huynh; (C) gửi link qua email, vì thường phải qua dịch vụ bên thứ ba.
- **Kéo theo:** server chỉ lưu bản băm của mã; dùng mã xong thì mọi phiên cũ bị đăng xuất và nhật ký ghi lại; màn hình nhắc cất mã chỗ con không thấy.
- **Rủi ro còn lại:** mất cả mật khẩu lẫn mã thì phải tạo tài khoản mới và ghép lại máy; bé nhặt được mã thì chiếm được tài khoản.
- **Ai chốt:** sinh viên.

### G8. Thư viện vẽ khay và cửa sổ trên máy bé
- **Chọn:** pystray (biểu tượng khay) + CustomTkinter (cửa sổ).
- **Lý do của sinh viên:** ưu tiên cài nhanh gọn trong 15 phút; cửa sổ nhỏ, không chiếm cả màn hình, nên chỗ kém nét khó nhận ra.
- **Đã chỉnh lại khi bàn:** PySide6 nặng khoảng 82 MB, tải hơn 1 phút với mạng 10 Mbps, nên dung lượng không phải lý do quyết định; ít khái niệm phải học mới là lợi thế rõ hơn. Màn hình Windows phóng to 125-150% vẫn làm ảnh nhỏ bị mờ, nên ảnh phải xuất lớn gấp 3.
- **Bị loại:** PySide6. Đẹp hơn (SVG, bóng đổ, nền trong suốt), khay và cửa sổ chung một bộ, nhưng nặng và nhiều thứ phải học hơn.
- **Rủi ro chấp nhận:** khay và cửa sổ là hai vòng lặp riêng, nối sai thì treo; pystray bản mới nhất từ năm 2023, phải thử sớm trên Windows. Xem cửa sổ đầu tiên không đủ đẹp thì đổi lại PySide6.
- **Ai chốt:** sinh viên.

## Phiên 3, ngày 24/12/2026

### Q9. Chỉnh đồng hồ, tắt khay, gỡ cài đặt ghi ở đâu
- **Chọn:** ghi vào nhật ký kiểm toán, không thêm vào 9 loại sự kiện của đề.
- **Lý do:** đề khóa cứng 9 loại sự kiện. Nhật ký kiểm toán thì bé cũng xem được (NT5).
- **Bị loại:** thêm loại sự kiện thứ 10.
- **Ai chốt:** sinh viên chốt theo gợi ý trong kế hoạch.

### Q15. "Xóa toàn bộ dữ liệu của con tôi" xóa tới đâu
- **Chọn:** xóa lịch sử dùng máy, yêu cầu và ghép đôi. **Giữ tài khoản của bé.** Giữ một dòng nhật ký ghi rằng đã xóa. Giữ số phút đã dùng hôm nay tới hết ngày.
- **Lý do của sinh viên:** giữ số phút để bé không được thêm giờ nhờ việc xóa.
- **Bị loại:** xóa luôn tài khoản của bé.
- **Ai chốt:** sinh viên; phần giữ tài khoản của bé là yêu cầu riêng của sinh viên.
- **AI tạm hiểu, chờ sinh viên xác nhận:** "lịch sử" là lịch sử dùng máy, không phải lịch sử đổi luật, vì đó là nhật ký kiểm toán. Số phút mẹ đã cộng hôm nay cũng giữ, nếu không thì bé bị mất giờ mẹ cho.

### G9. Server phải chạy được trên Windows trước hết
- **Chọn:** Windows là nơi chạy chính của server, Linux chỉ là máy phát triển.
- **Lý do của sinh viên:** máy của thầy dùng để chạy server là Windows.
- **Ai chốt:** sinh viên.

### Q29. Hết giờ riêng của một nhóm (ví dụ trò chơi 45 phút) thì trang web cùng nhóm thế nào
- **Chọn:** đóng ứng dụng của nhóm và chặn luôn các trang web của nhóm tới hết ngày. Bé được báo trước và có 30 giây lưu bài.
- **Bị loại:** chỉ đóng ứng dụng, vì bé chuyển sang chơi trên web là chơi tiếp được.
- **Rủi ro:** OGK chỉ đếm được giờ dùng ứng dụng. Bé chỉ chơi trên web thì số phút của nhóm không bị trừ, chỉ bị giới hạn bởi tổng giờ trong ngày.
- **Ai chốt:** sinh viên chọn đề xuất của AI.

### Q30. Mẹ bấm +15 phút thì giờ riêng của nhóm có được cộng không
- **Chọn:** không, chỉ cộng tổng giờ dùng máy. Muốn cho chơi thêm thì mẹ tăng số phút của nhóm ở trang Ứng dụng và web.
- **Bị loại:** cộng cả hai, vì bé xin thêm giờ làm bài thì giờ chơi cũng dài ra.
- **Rủi ro:** bé hết giờ chơi, mẹ bấm +15 phút mà trò chơi vẫn đóng, mẹ có thể thấy lạ.
- **Ai chốt:** sinh viên duyệt đề xuất của AI, ngày 24/12/2026, không nêu lý do riêng.

### Q31. Gỡ cài đặt cần mật khẩu phụ huynh, lúc mất mạng thì sao
- **Chọn:** script gửi mật khẩu cho server kiểm qua TLS, đúng rồi mới gỡ. Không tới được server thì chưa gỡ gì. Server hỏng hẳn thì người có quyền quản trị Windows chạy `go_agent.bat --mat-server`.
- **Bị loại:** cất dấu vân mật khẩu trên máy bé để kiểm lúc mất mạng, vì ai lấy được tệp đó thì dò mật khẩu web của mẹ được. Mất mạng là cho gỡ luôn, vì rút dây mạng là bỏ qua được mật khẩu.
- **Rủi ro:** người có quyền quản trị Windows vẫn gỡ được bằng `--mat-server`. Đề không yêu cầu chống người này, và tài khoản của bé không có quyền đó.
- **Ai chốt:** sinh viên duyệt đề xuất của AI, ngày 24/12/2026, không nêu lý do riêng.

### Q17. Tên miền thật trong danh sách luôn mở (NT6)
- **Chọn:** `tongdai111.vn`, `bocongan.gov.vn` (113), `canhsatpccc.gov.vn` (114), `115.org.vn` và `ttcapcuu115.medinet.gov.vn` (115 TP.HCM), `moet.gov.vn`, `hanoi.edu.vn`, `hcm.edu.vn`, `vnedu.vn`. Tính cả tên miền con.
- **Lý do:** tên nào cũng chỉ ra được là của cơ quan nào. Ngày 24/12/2026 AI mở thử từng trang chủ, đúng tên cơ quan. Riêng `tongdai111.vn` máy của AI không vào được, chỉ thấy báo cáo năm 2025 của tổng đài ở tên miền này: CHỜ SINH VIÊN MỞ THỬ.
- **Bị loại:** mở mọi trang đuôi `.edu.vn`, vì mẹ sẽ không chặn được trang `.edu.vn` nào, kể cả trang bán khóa học. Cấp cứu 115 Hà Nội, vì trang tìm được chỉ là trang đăng nhập nội bộ.
- **Rủi ro:** trường ở tỉnh khác không có trong danh sách. Trang đó bình thường vẫn mở, nhưng mẹ chặn nhầm thì bị chặn thật.
- **Ai chốt:** sinh viên duyệt đề xuất của AI.
- **Đổi ở đâu:** `LUON_MO` trong `server/mac_dinh.py`.

### Q18. Khóa 15 phút tính theo cái gì
- **AI tạm chọn, chờ sinh viên chốt:** theo email người ta gõ, lưu trong database. Kèm giới hạn mỗi IP 30 lần gõ mật khẩu trong 5 phút. Gõ sai mật khẩu ở form xóa dữ liệu, gỡ máy cũng tính chung.
- **Lý do:** tắt server mở lại vẫn còn khóa; email không có thật cũng bị khóa y như vậy, nên không dò được email nào có tài khoản.
- **Bị loại:** khóa theo IP, vì cả nhà chung một IP; bé gõ sai thì mẹ cũng bị khóa ở mọi máy.
- **Rủi ro:** bé biết email của mẹ thì cố ý gõ sai 5 lần để mẹ không đăng nhập được trong 15 phút. Phiên mẹ đang mở vẫn dùng được, và mẹ có thể vào bằng mã khôi phục.

### Q19. Trường nào được mã hóa AES-GCM
- **AI tạm chọn, chờ sinh viên chốt:** tên và email mọi người, tên máy, tài khoản Windows, tên ứng dụng và trang web trong lịch sử, lời bé viết và lời mẹ trả lời, giá trị cũ và mới trong nhật ký.
- **Không mã hóa:** thời gian, số phút, loại sự kiện, địa chỉ IP, danh sách ứng dụng và trang web trong luật, vì cần lọc và so khớp.
- **Rủi ro:** ai lấy được cả database lẫn tệp `.env` thì đọc được hết.
- **Đổi ở đâu:** cột kiểu `MaHoa` trong `server/bang.py`, kèm một migration.

### Q20. Nhật ký kiểm toán giữ bao lâu
- **AI tạm chọn, chờ sinh viên chốt:** 90 ngày, giống sự kiện và yêu cầu. Server tự xóa lúc bật và mỗi 6 giờ.
- **Lý do:** đề ghi thời hạn lưu trữ là 90 ngày, không nói ngoại lệ.
- **Nhược điểm:** sau 90 ngày không tra được ai đã đổi luật.
- **Đổi ở đâu:** hàm `don_cu` trong `server/kho.py`.

## Phiên 4, phần tính toán, ngày 24/12/2026
Tất cả mục dưới đây: **AI tạm chọn, chờ sinh viên chốt.**

### Q10. Ân hạn 60 giây nằm ở đâu
- **Tạm chọn:** là 60 giây cuối trước mốc, trùng với cảnh báo 1 phút, nên chỉ hiện một cửa sổ đếm ngược. "Khóa ngay" không có ân hạn.
- **Bị loại:** thêm 60 giây sau mốc, vì sẽ trái yêu cầu khóa trong 5 giây.
- **Đổi ở đâu:** `AN_HAN` và `BaoGio` trong `agent/tinh_toan/luat_gio.py`.

### Q11. Tên miền chưa phân loại
- **Tạm chọn:** cho qua, vẫn ghi tên cấp hai để ba mẹ thấy trong báo cáo. Trên web của mẹ ghi "Cho qua, có ghi lại", của bé ghi "Được dùng, có ghi lại".
- **Bị loại:** chặn hết, vì phần lớn trang bình thường không nằm trong 224 mục, bé sẽ không dùng được mạng.
- **Rủi ro:** trang xấu chưa có trong bảng thì vẫn mở được.

### Q13. "+15 phút" và "Mở khóa" thắng luật nào
- **Tạm chọn:** từ lúc mẹ bấm, bé chắc chắn được đủ số phút đó, dù hết hạn mức hay ngoài lịch. Bấm khi còn không quá 15 phút tới giờ nghỉ thì giờ nghỉ lùi 15 phút; bấm từ sớm thì giờ nghỉ giữ nguyên. "Khóa ngay" thắng "+15 phút". "Mở khóa" chỉ gỡ "Khóa ngay".
- **Lý do:** bé xin lúc 20:25, giờ nghỉ 20:30, thì mẹ hiểu "+15" là tới 20:45. Còn mẹ cộng lúc 18:00 thì không có ý cho thức khuya hơn.
- **Đổi ở đâu:** `phan_cong` trong `agent/tinh_toan/luat_gio.py`.

### Q14. Ứng dụng lạ
- **Tạm chọn:** cho chạy và báo ba mẹ. Ứng dụng đổi mã băm nhưng còn trùng tên tệp thì theo luật cũ.
- **Bị loại:** chặn hết, vì mỗi lần Windows hay ứng dụng cập nhật là bé bị chặn nhầm.
- **Rủi ro:** bé vừa sửa tệp vừa đổi tên thì chạy được cho tới khi ba mẹ chặn. Phải nêu ở M3.

### Q21. Năm phút không chạm chuột phím đầu tiên
- **Tạm chọn:** vẫn tính giờ, từ phút thứ sáu mới ngừng đếm.
- **Lý do:** bé có thể đang xem phim. Trừ ngược 5 phút thì đồng hồ của bé tự nhảy lùi, khó hiểu.
- **Rủi ro:** bé bỏ đi mà không khóa màn hình thì mất 5 phút.
- **Đổi ở đâu:** `DemGio.nhip` trong `agent/tinh_toan/thoi_gian.py`.

## Phiên 2, ngày 24/12/2026
Tất cả mục dưới đây: **AI tạm chọn, chờ sinh viên chốt.**

### Q1. Khóa máy bằng gì
- **Tạm chọn:** khóa của Windows, giống bấm Win+L. Khay không khóa được trong 6 giây thì dịch vụ ngắt phiên của bé về màn hình đăng nhập, ứng dụng vẫn còn nguyên.
- **Bị loại:** cửa sổ tự vẽ phủ kín màn hình, vì dễ bị tắt và có thể che mất nút khẩn cấp của Windows (NT6).
- **Nhược điểm:** bé biết mật khẩu Windows thì mở khóa lại được. Lúc đó cửa sổ lý do hiện 4 giây rồi máy khóa tiếp.
- **Đổi ở đâu:** `_ep_khoa` trong `agent/dieu_phoi.py`, `khoa_man_hinh` trong `agent/may_windows.py`.

### Q2. Dịch vụ và khay nói chuyện bằng gì
- **Tạm chọn:** named pipe. Tên có phần ngẫu nhiên, chỉ SYSTEM, quản trị và tài khoản của bé mở được. Dịch vụ chỉ nghe đúng tiến trình khay do nó mở. Khay hỏi mỗi giây một lần.
- **Bị loại:** HTTP nội bộ có token, vì phải mở thêm cổng và phải để token ở chỗ bé đọc được.
- **Đổi ở đâu:** `agent/ong.py`.

### Q3. Bé tắt khay thì sao
- **Tạm chọn:** 2 giây sau mở lại, không giới hạn số lần, mỗi lần ghi một dòng nhật ký. Ba lần **liền** không hiện được biểu tượng (mỗi lần chờ 30 giây) thì agent dừng hẳn và trả DNS. Trong lúc chờ không khóa máy, đồng hồ vẫn đếm.
- **Rủi ro:** bé viết được chương trình tắt khay liên tục trước khi nó kịp hiện thì sau ba lần agent dừng, bé dùng máy tự do tới lần khởi động sau. Đề bắt buộc phải dừng, nên chỉ ghi nhật ký và nêu ở M3.
- **Đổi ở đâu:** `LAN_MO_KHAY`, `CHO_KHAY_HIEN` trong `agent/dieu_phoi.py`.

### Q8. Lọc web cả máy hay chỉ khi bé ngồi trước máy
- **Tạm chọn:** chỉ khi tài khoản của bé đang ở màn hình. Người khác dùng máy thì không lọc và không ghi lại gì.
- **Bị loại:** lọc cả máy, vì ghi lại cả trang web của ba mẹ là thu thập quá mức cần thiết.
- **Rủi ro:** bé dùng tài khoản Windows khác thì không bị lọc, phải nêu ở M3. Ngược lại, tài khoản khác còn đăng nhập phía sau (Switch user) thì truy vấn DNS của nó bị tính cho bé, vì DNS dùng chung cả máy. Nên Sign out trước khi đưa máy cho bé.
- **Đổi ở đâu:** `hoi_ten_mien` trong `agent/dieu_phoi.py`.

### Q22. Trang bị chặn thì trả lời DNS thế nào
- **Tạm chọn:** trả "không có tên này" (NXDOMAIN), kèm cửa sổ lý do. Bé tự mở trang bị chặn thì **lần nào cũng báo**: lần đầu hoặc sau hai phút là cửa sổ lớn, sớm hơn là khung nhỏ. Trình duyệt tự gọi ngầm thì mỗi ngày nhắc nhỏ một lần. DNS không cho biết ai hỏi, nên OGK đoán: bé vừa chạm chuột phím trong 6 giây, đang ở trình duyệt, tên hỏi là trang chính (không phải `analytics.`, `sp.`), và không vừa mở trang khác trong 2 giây.
- **Bị loại:** trả về một trang chặn riêng của OGK, vì trang HTTPS sẽ báo lỗi chứng chỉ, trông như bị tấn công.
- **Nhược điểm:** trình duyệt ghi "không tìm thấy trang", bé phải nhìn cửa sổ OGK mới biết lý do. Có thể hiện cửa sổ cho một trang bé không tự mở.
- **Đã sửa hai lần ngày 25/12/2026, đều do sinh viên phát hiện trên máy thật:** bản đầu cứ hai phút bật cửa sổ dù bé không mở; bản sửa thứ nhất nhắc thưa dần nên bé tự mở lại 100 lần chỉ báo 5 lần (đo bằng mô phỏng). Bản này: 100/100 khi mở lại sau 20 giây trở lên.
- **Đổi ở đâu:** `tra_loi` trong `agent/dns_proxy.py`, `_ai_mo` và `_bao_chan_trang` trong `agent/dieu_phoi.py`.

### Q23. Dữ liệu của server trên Windows để ở đâu
- **Tạm chọn:** `%LOCALAPPDATA%\OGKServer`, luôn ở ổ C:, tài khoản của bé không đọc được.
- **Bị loại:** để trong thư mục dự án, vì `C:\OGK` mọi tài khoản đều đọc được, kể cả khóa mã hóa.
- **Đổi ở đâu:** `NHA` trong `server/cau_hinh.py`, hoặc đặt `OGK_THU_MUC`.

## Phiên 5, ngày 24/12/2026
Tất cả mục dưới đây: **AI tạm chọn, chờ sinh viên chốt.** Đặc tả đầy đủ: `docs/GIAO_THUC.md`.

### Q5. Bấm khay thì tự đăng nhập web bằng gì
- **Tạm chọn:** vé dùng một lần, sống 60 giây. Khay hỏi dịch vụ, dịch vụ xin server bằng token của máy.
- **Bị loại:** lưu mật khẩu web của bé trên máy, vì ai đọc được tệp là có mật khẩu dùng mãi.
- **Nhược điểm:** ai ngồi ở tài khoản Windows của bé cũng mở được trang của bé. Trình duyệt báo chứng chỉ không tin cậy cho tới khi cài CA; OGK không tự cài CA vào Windows.
- **Đổi ở đâu:** `duong_web` trong `agent/ket_noi.py`, `tao_ve_khay` trong `server/kho.py`.

### Q6. Chống sửa chính sách
- **Tạm chọn:** HMAC-SHA256, mỗi máy một khóa riêng. Có số phiên bản để không ai đưa luật cũ vào lại.
- **Bị loại:** chữ ký số. Nó hơn ở chỗ máy của bé không giữ khóa ký được, nhưng kẻ đọc được khóa trên máy bé thì đã có quyền quản trị và tắt được cả OGK.
- **Nhược điểm:** lấy được khóa của một máy thì giả được luật cho đúng máy đó.
- **Đổi ở đâu:** `luat_cho_may` trong `server/kho_thiet_bi.py`, `mo_goi` trong `agent/dieu_phoi.py`.

### Q7. Mất liên lạc với server nhiều ngày
- **Tạm chọn:** luật cũ vẫn áp mãi. Riêng "Khóa ngay" tự gỡ sau 7 ngày.
- **Lý do:** ngắt mạng không được thành cách thoát luật, nhưng server hỏng cũng không được khóa máy của bé mãi mãi.
- **Rủi ro:** bé ngắt mạng, tắt máy, chỉnh đồng hồ tới 8 ngày sau rồi bật lại thì "Khóa ngay" bị gỡ, và được tính là ngày mới. Có mạng lại thì giờ và số phút được sửa đúng, việc chỉnh đồng hồ hiện trong nhật ký. Phải nêu ở M3 và M6.
- **Đổi ở đâu:** `HAN_LIEN_LAC` trong `agent/dieu_phoi.py`.

### Q12. Bé có nhiều máy thì hạn mức tính thế nào
- **Tạm chọn:** chung cho bé. Server cộng các máy, mỗi nhịp tim báo cho từng máy.
- **Bị loại:** riêng từng máy, vì có hai máy là được gấp đôi giờ.
- **Nhược điểm:** hai máy cùng mất mạng thì không biết của nhau, số được cộng lại khi có mạng.
- **Đổi ở đâu:** `nhip` trong `server/kho_thiet_bi.py`, `_da_dung` trong `agent/dieu_phoi.py`.

### Q24. Lần đầu ghép, làm sao biết đúng server
- **Tạm chọn:** agent tải CA từ server rồi ghim lại. Người cài so dấu vân CA với dòng server in ra.
- **Bị loại:** chép tệp CA sang máy bé bằng tay (chắc hơn nhưng khó làm); tin kho chứng chỉ của Windows (chứng chỉ phòng lab không có trong đó).
- **Rủi ro:** người cài không so thì kẻ ở giữa mạng có thể giả làm server.
- **Đổi ở đâu:** `lay_ca` trong `agent/ket_noi.py`.

## Phiên 4, phần chạy trên Windows, ngày 24/12/2026
**AI tạm chọn, chờ sinh viên chốt.**

### Q25. Tắt ứng dụng bị chặn thế nào
- **Tạm chọn:** bé mở thì tắt ngay và hiện lý do. Ứng dụng đang mở mà ba mẹ vừa chặn thì bé có 30 giây lưu bài rồi mới tắt.
- **Bị loại:** tắt ngay trong mọi trường hợp (mất bài đang làm); chặn từ trước khi chạy bằng AppLocker (không có trên Windows Home, khó hiện lý do).
- **Nhược điểm:** dịch vụ xem mỗi giây một lần nên ứng dụng có thể hiện lên trong tối đa khoảng một giây. Bé có thêm 30 giây với ứng dụng vừa bị chặn.
- **Đổi ở đâu:** `LUU_BAI`, `soat_ung_dung` trong `agent/dieu_phoi.py`.

### Q26. Luật tường lửa áp cho ai
- **Tạm chọn:** chỉ tài khoản của bé. Chặn cổng 53 và 853 ra ngoài, chặn HTTPS tới 26 địa chỉ DNS công cộng. Dừng dịch vụ là gỡ luật.
- **Bị loại:** cả máy, vì chặn luôn ba mẹ và chặn chính dịch vụ OGK đi hỏi DNS.
- **Nhược điểm:** không chặn được VPN, hay máy chủ DoH không có trong danh sách. Phải nêu ở M3.
- **Đổi ở đâu:** `agent/tuong_lua.py`.

### Q27. Chặn một nhóm thì ứng dụng trong nhóm ra sao
- **Tạm chọn:** đổi theo cả nhóm, sau đó vẫn mở riêng từng cái được. Ứng dụng mới thuộc nhóm đang chặn thì bị chặn luôn.
- **Nhược điểm:** bật tắt nhóm sẽ ghi đè lựa chọn riêng của từng ứng dụng trong nhóm. Nhóm do AI xếp theo tên tệp, tên lạ thì là "chưa phân loại" và được chạy (Q14).
- **Đổi ở đâu:** `dat_nhom` trong `server/kho.py`, `NHOM_APP` trong `server/mac_dinh.py`.

### Q28. Cửa sổ "OGK đã chặn" tự bật lên thế nào
- **Chọn: A**, cửa sổ vẫn tự hiện đầy đủ ở góc phải dưới, nằm trên cùng, nhưng không giành bàn phím. Cửa sổ bé tự bấm mở thì vẫn nhận bàn phím.
- **Ai chốt:** sinh viên, ngày 24/12/2026, theo khuyến nghị của AI, không nêu lý do riêng.
- **Vấn đề:** DNS không phân biệt được bé tự mở trang hay trang khác nhúng nó. Trang thử có nhúng facebook và tiktok làm cửa sổ bật lên và giành bàn phím sau 1,1 giây. Trang chủ tuoitre.vn và vnexpress.net không gọi trang nào bị chặn nên không bật.
- **Đo ở máy ảo Windows 11, bé vừa dùng khay rồi quay lại gõ:** trước khi sửa bị cướp bàn phím 8/8 lượt, sau khi sửa 0/8.
- **Bị loại:** B, khung nhỏ tự đóng sau 15 giây (bé có thể lỡ mất lý do); C, không bật gì (bé không biết vì sao, dễ trái NT4).
- **Nhược điểm còn lại:** trang có nhúng vẫn làm bật cửa sổ lớn, một lần mỗi ngày cho mỗi tên miền (xem Q22).
- **Đổi ở đâu:** `CuaSo.hien` trong `agent/khay/cua_so.py`, `giu_ban_phim` trong `agent/may_windows.py`, `_bao_chan_trang` trong `agent/dieu_phoi.py`.

## Sửa cho khớp đề, ngày 29/12/2026

### Q41. Đăng nhập lúc ngoài giờ mà khay chưa kịp lên
- **Tạm chọn:** hết 5 giây từ lúc màn hình nền hiện thì dịch vụ tự khóa, dù chưa kịp hiện lý do. Lần đăng nhập sau khay đã chạy nên trẻ thấy lý do rồi mới khóa.
- **Lý do:** đề ghi khóa trong 5 giây (F1). Bản cũ chờ khay tối đa 30 giây để nói lý do trước (NT4), nên trễ hơn đề.
- **Nhược điểm:** máy chậm thì lần đầu trẻ bị khóa mà chưa thấy lý do.
- **Ai chốt:** sinh viên đồng ý sửa chỗ khóa chậm; cách xử lý khi khay chưa lên do AI chọn, chờ sinh viên duyệt.
- **Đổi ở đâu:** `HAN_KHOA` và `_ep_khoa` trong `agent/dieu_phoi.py`.

## Phiên 7, ngày 25/12/2026

### Q32. Cho ba mẹ xem con đang dùng gì tới mức nào
- **Chọn:** Tổng quan hiện ứng dụng đang mở và tên trang gần nhất, trễ tối đa khoảng một phút; Báo cáo có dòng thời gian của từng ngày. Trẻ thấy đúng những gì ba mẹ thấy (NT5).
- **Ai chốt:** sinh viên yêu cầu tính năng; cách làm do AI chọn.
- **Lý do:** chỉ dùng lại các sự kiện đề bắt phải ghi, không thêm trường nào (NT2).
- **Bị loại:** hiện tên video hay địa chỉ đầy đủ, vì đề cấm. Báo đẩy ra điện thoại, vì phải đi qua máy chủ của bên thứ ba.
- **Nhược điểm:** OGK chỉ biết máy hỏi địa chỉ trang nào, nên có trang do trình duyệt tự gọi chứ trẻ không mở. Web có ghi rõ điều này.
- **Đổi ở đâu:** `dong_thoi_gian`, `dang_dung` trong `server/tinh.py`.

### Q33. Nút bớt 15 phút
- **Chọn:** bớt vào lần cộng gần nhất trước, nên giờ nghỉ đã lùi cũng quay lại; hết phần đã cộng thì trừ vào hạn mức ngày. Luôn chừa một phút để trẻ lưu bài. Ghi vào lịch sử thay đổi, trẻ thấy được.
- **Ai chốt:** sinh viên yêu cầu nút; cách tính do AI chọn.
- **Bị loại:** cho bớt về 0, vì máy khóa ngay lúc trẻ đang làm dở; việc đó đã có Khóa ngay.
- **Lưu ý:** ghi bằng sự kiện `override_granted` với `duration_sec` âm, vì đề chỉ cho chín loại sự kiện.
- **Đổi ở đâu:** `bot_gio` trong `server/kho.py`, `tru_lan_bot` trong `server/tinh.py`.

### Q34. Ba mẹ thêm, bỏ trang web trong từng nhóm
- **Chọn:** mỗi bộ luật có thêm bảng `web_groups` {tên miền: nhóm}, thắng bảng `phan_loai.csv`. Bỏ một trang có sẵn thì nó thành "chưa phân loại".
- **Ai chốt:** sinh viên yêu cầu; cách làm do AI chọn.
- **Tương thích:** gói luật kèm thêm mục `theo_nhom` trong `domains`, để agent bản cũ vẫn chặn đúng. Số phút của nhóm thì chỉ agent từ bản 1.3 mới tính cho trang tự thêm.
- **Đổi ở đâu:** `dat_nhom_web` trong `server/kho.py`, `nhom_cua` trong `agent/tinh_toan/ten_mien.py`.

### Q35. Ba mẹ nhắn cho con
- **Chọn:** nhắn chữ, tối đa 200 chữ cái. Lúc đầu một chiều, cùng ngày sinh viên yêu cầu đổi thành hai chiều: con nhắn từ web hoặc từ khay. Máy của con hiện khung có nút "Em biết rồi"; con cũng xem lại được trên web. Mã hóa trong database, giữ 90 ngày, xóa cùng dữ liệu của con.
- **Ai chốt:** sinh viên ("chỉ cần nhắn tin thôi").
- **Đổi lại ngày 25/12:** lúc đầu AI khuyên bỏ giọng nói và hình ảnh vì là dữ liệu nhạy cảm của trẻ (NT2). Sinh viên quyết định vẫn làm. Cách giảm rủi ro: chỉ gửi khi người dùng tự bấm, xóa phần ghi kèm trong ảnh, mã hóa, 90 ngày, tối đa 40 tệp một ngày, giọng nói tối đa một phút.
- **Đổi ở đâu:** `nhan_con` trong `server/kho.py`, `LoiNhan` trong `agent/khay/cua_so_be.py`.

### Q36 đến Q39. Các mục CÓ THÌ TỐT của đề
Sinh viên yêu cầu làm; cách làm do AI chọn, chờ sinh viên duyệt.
- **Q36, nhiệm vụ thưởng giờ (F1):** ba mẹ giao, con bấm "Em làm xong", ba mẹ xem rồi mới thưởng. Không tự cộng giờ khi con báo xong. Tối đa 10 việc một lúc.
- **Q37, nghỉ mắt 20-20-20 (F3):** chỉ nhắc, không khóa. Rời máy 20 giây là đếm lại. Mặc định bật, tắt ở Giờ dùng.
- **Q38, tạm nghỉ hai giờ (F4):** trong lúc đó không chặn, không đếm giờ, không ghi trang web. Bật và tắt đều vào lịch sử thay đổi. Khóa ngay thắng tạm nghỉ. Luật tường lửa chống đổi DNS vẫn giữ.
- **Q39, xác thực hai bước (F5):** TOTP theo RFC 6238, bí mật mã hóa trong database, một mã không dùng được hai lần, sai 5 lần khóa 15 phút. Mất điện thoại thì dùng mã khôi phục.
- **Không làm:** proxy HTTPS hoặc bộ lọc WFP (F2). Proxy phải giải mã cả mật khẩu và tin nhắn, trái danh mục cấm; WFP phải viết driver riêng.

### Q40. Con nộp ảnh khi làm xong nhiệm vụ
- **Chọn:** bấm "Em làm xong" thì kèm được một ảnh, chọn từ máy hoặc chụp bằng webcam. Ba mẹ thấy ảnh cạnh nút thưởng. Không có ảnh vẫn báo xong được, vì không phải máy nào cũng có camera; ba mẹ thấy chữ "không kèm ảnh".
- **Ai chốt:** sinh viên yêu cầu; việc không bắt buộc có ảnh do AI chọn, chờ sinh viên duyệt.
- **Đổi ở đâu:** `bao_xong` trong `server/kho.py`, kiểm và làm sạch tệp ở `server/tep.py`, chụp và ghi âm ở `dashboard/static/tep.js`.
