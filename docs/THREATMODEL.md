# Mô hình mối đe dọa

## 1. Bảo vệ cái gì, chống ai
**Tài sản:** lịch sử dùng máy của trẻ; tài khoản phụ huynh; tính đúng của luật; quyền SYSTEM trên máy trẻ; kết nối mạng của máy trẻ; lòng tin giữa trẻ và ba mẹ.

| Ai | Làm được gì |
|---|---|
| **Trẻ** | Ngồi trước máy, tài khoản Windows thường, có thể tìm cách lách trên mạng. Không có quyền quản trị |
| Người trong cùng mạng LAN | Nghe lén, giả làm server, gọi thẳng API |
| Người dùng web khác | Có tài khoản phụ huynh hợp lệ của nhà khác |
| Quản trị web | Khóa, mở tài khoản phụ huynh |
| **Người lắp OGK sai mục đích** | Có quyền quản trị trên máy của một người lớn |
| Người lấy được máy chủ | Đọc được tệp database, có thể cả `.env` |

**Ranh giới tin cậy:** trình duyệt với server (TLS, cookie); agent với server (TLS ghim CA, token, HMAC); khay của trẻ với dịch vụ SYSTEM (named pipe); chương trình của trẻ với DNS proxy (127.0.0.1:53).

**Giả định:** trẻ không có mật khẩu quản trị Windows. Ai có quyền quản trị thì tắt được OGK, và OGK không cố chống người đó, vì chống đến cùng là cách làm của mã độc.

## 2. Bảng STRIDE
S giả mạo, T sửa đổi, R chối bỏ, I lộ thông tin, D từ chối dịch vụ, E leo thang quyền.

| # | Loại | Mối đe dọa | Cách chống trong OGK | Rủi ro còn lại |
|---|---|---|---|---|
| 1 | S | **Trẻ là người tấn công:** đoán mật khẩu của mẹ | Argon2id, từ 10 ký tự; sai 5 lần khóa 15 phút; mỗi IP tối đa 30 lần gõ trong 5 phút | Trẻ cố ý gõ sai để khóa mẹ 15 phút. Phiên mẹ đang mở và mã khôi phục vẫn dùng được |
| 2 | S | **Trẻ** dùng phiên web mẹ để quên trên máy | Mở web từ khay thì không dùng phiên của mẹ. Xóa dữ liệu, gỡ máy, đổi mật khẩu con phải nhập lại mật khẩu | Trẻ mở thẳng trình duyệt thì vẫn dùng được phiên đó để đổi luật. Việc đổi hiện trong lịch sử |
| 3 | S | Giả làm server để đưa luật giả | Agent chỉ tin CA đã ghim lúc ghép; người cài so dấu vân CA | Không so dấu vân ở lần ghép đầu thì bị lừa được |
| 4 | S | Đoán mã ghép để gắn máy lạ | 8 ký tự ngẫu nhiên, sống 10 phút, dùng một lần, giới hạn theo IP | Rất thấp |
| 5 | T | **Trẻ** sửa luật, số giờ, tệp của OGK | Thư mục chỉ SYSTEM và quản trị mở được; gói luật ký HMAC, có số phiên bản chống dùng lại bản cũ | Người có quyền quản trị đọc được khóa của máy đó |
| 6 | T | **Trẻ** chỉnh đồng hồ để có thêm giờ | Đếm bằng đồng hồ đơn điệu, lấy giờ server mỗi 60 giây, tài khoản thường không chỉnh được giờ | Mất mạng, tắt máy rồi chỉnh giờ trong BIOS thì được tính sang ngày mới tới khi có mạng |
| 7 | T | **Trẻ** lách lọc web: đổi DNS, DoH, DoT, VPN, vào bằng IP | Tường lửa chặn cổng 53, 853 và 26 địa chỉ DoH; chặn tên miền DoH; trả NXDOMAIN cho tên canary | Vào bằng IP thì **lách được**. VPN và máy chủ DoH lạ không chặn được. Xem M3 |
| 8 | T | Trang web lạ gửi lệnh thay phụ huynh (CSRF), chèn mã (XSS) | Mã CSRF ở mọi thao tác ghi, SameSite=Lax; Jinja2 tự thoát ký tự; CSP chỉ cho tải từ chính server | Thấp |
| 9 | R | Phụ huynh hoặc trẻ chối "không phải tôi đổi luật" | Nhật ký ghi ai, lúc nào, IP, giá trị cũ và mới; hai bên cùng xem | Giữ 90 ngày. Người có quyền ghi database sửa được nhật ký |
| 10 | I | Phụ huynh nhà khác đổi số `id` trên địa chỉ để xem trộm (IDOR) | Mọi câu truy vấn kèm điều kiện `parent_id`; không phải con mình thì trả 404 như không tồn tại | Thấp, có test tự động |
| 11 | I | Tệp database bị chép mất | AES-256-GCM cho tên, email, tên ứng dụng, trang web, lời nhắn, ảnh và giọng nói; mật khẩu băm Argon2id | Mất cả `.env` thì đọc được hết. Thời gian, số phút, IP không mã hóa |
| 12 | I | Quản trị web tò mò xem dữ liệu của trẻ | Vai `admin` không có trang nào đọc dữ liệu trẻ; không đặt lại được mật khẩu phụ huynh | Người giữ máy chủ vẫn đọc được bằng khóa |
| 13 | D | Làm tê liệt server, hoặc rút mạng để thoát luật | Giới hạn 600 yêu cầu mỗi phút mỗi IP; mất mạng vẫn áp luật đã lưu | Nhiều IP cùng tấn công thì không chống được |
| 14 | D | OGK hỏng làm cả máy mất mạng | Dừng dịch vụ là trả DNS; DNS cũ ghi ra đĩa trước khi đổi; Windows tự chạy lại dịch vụ; có `khoi_phuc_dns.bat` | Lúc tắt máy Windows không cho trả DNS. OGK không chạy lại được thì phải dùng tệp khôi phục |
| 15 | E | **Trẻ** mượn dịch vụ SYSTEM để lên quyền | Named pipe chỉ nghe đúng tiến trình khay do dịch vụ mở; code trong Program Files trẻ chỉ đọc được | Lỗi trong phần xử lý pipe: phần này chưa có test riêng và chưa có người ngoài rà soát |
| 16 | D | **Trẻ** tắt khay liên tục để OGK tự dừng | Mở lại sau 2 giây, ghi nhật ký; chỉ dừng khi ba lần liền không hiện được | Chương trình tự viết tắt khay đủ nhanh thì làm OGK dừng tới lần khởi động sau. Chấp nhận, vì đề bắt buộc không hiện được là phải dừng |
| 17 | I | **Bị lạm dụng để theo dõi người lớn (stalkerware)** | Xem mục 3 | Xem mục 3 |

## 3. Chống bị lạm dụng làm phần mềm theo dõi người lớn
| Kẻ lạm dụng muốn | OGK làm gì |
|---|---|
| Chạy lén | Không có chế độ ẩn. Biểu tượng được ghim trên thanh tác vụ suốt lúc chạy, có lời chào lúc khởi động. Ba lần liền không hiện được thì dịch vụ **tự dừng** và trả DNS |
| Đọc tin nhắn, xem màn hình, ghi phím | Không có chức năng đó, database cũng không có chỗ chứa |
| Nghe lén, nhìn lén qua micro, camera | Không mở từ xa được. Chỉ chính người dùng máy bấm nút trên web mới mở, trình duyệt hỏi phép |
| Biết xem trang nào | Chỉ có tên miền cấp hai, không có địa chỉ đầy đủ |
| Để nạn nhân không biết mình bị xem gì | Người dùng máy xem được cùng số liệu và lịch sử đổi luật, biết tên người đặt luật |
| Không cho gỡ | Gỡ được bằng quyền quản trị, kể cả khi không có server (`--mat-server`) |
| Theo dõi máy người khác từ xa | Phải ngồi trước máy, có quyền quản trị, đọc và đồng ý |

**Còn lại:** người có quyền quản trị trên máy của nạn nhân vẫn ép cài được, và OGK không kiểm được tuổi người dùng. OGK chỉ làm cho việc đó không thể diễn ra trong bí mật.

## 4. Phạm vi sử dụng hợp pháp
**Được dùng khi có đủ:** người đặt luật là cha mẹ hoặc người giám hộ; người dùng máy là con dưới 16 tuổi; máy thuộc gia đình; trẻ được giải thích trước (đưa trẻ đọc [PRIVACY_CHO_TRE.md](PRIVACY_CHO_TRE.md)).

**Không được dùng để:** theo dõi vợ, chồng, người yêu, nhân viên hay người lớn khác; cài lên máy người khác khi chưa được đồng ý; công bố lịch sử của trẻ; thử trên trẻ em thật trong khuôn khổ môn học.

Trong đồ án, nhóm chỉ thử nghiệm trên Windows 11 với tài khoản giả lập (`Be`), không thử trên trẻ em thật. Căn cứ pháp luật ở [PRIVACY.md](PRIVACY.md), mục 8.

## 5. Checklist ASVS
Chọn các mục liên quan của OWASP ASVS **4.0.3**. **Đạt**: có trong code. Cột "Kiểm bằng" ghi tệp test, hoặc "đọc code" nếu không có test riêng. Các mục được đối chiếu trực tiếp với mã nguồn và bộ kiểm thử tự động tương ứng.

| Mục | Yêu cầu | Kết quả | Kiểm bằng |
|---|---|---|---|
| 2.1.1 | Mật khẩu từ 12 ký tự | **Chưa đạt**: 10 ký tự, theo mức tối thiểu của đề | đọc code |
| 2.1.7 | Đối chiếu danh sách mật khẩu đã lộ | **Chưa làm** | |
| 2.2.1 | Chống dò mật khẩu tự động | Đạt | `test_bao_mat.py` |
| 2.4.1 | Lưu mật khẩu bằng hàm băm có muối | Đạt, Argon2id | `test_bao_mat.py` |
| 2.8 | Xác thực hai yếu tố dùng mã một lần | Đạt: TOTP, tùy chọn cho phụ huynh; một mã không dùng được hai lần | `server/totp.py`, `tests/test_co_thi_tot.py` |
| 3.2.1 | Đăng nhập thì cấp mã phiên mới | Đạt | `test_bao_mat.py` |
| 3.3.1 | Đăng xuất thì phiên hết hiệu lực ở server | Đạt | `test_bao_mat.py` |
| 3.4.1, 3.4.2, 3.4.3 | Cookie Secure, HttpOnly, SameSite | Đạt | `test_bao_mat.py` |
| 3.4.4 | Tên cookie có tiền tố `__Host-` | Đạt | `test_bao_mat.py` |
| 4.1.1 | Kiểm quyền ở server | Đạt | `test_bao_mat.py` |
| 4.2.1 | Chống IDOR | Đạt | `test_bao_mat.py` |
| 4.2.2 | Chống CSRF | Đạt | `test_bao_mat.py` |
| 5.3.3 | Thoát ký tự chống XSS | Đạt, Jinja2 tự thoát, không chỗ nào tắt | đọc code |
| 5.3.4 | Truy vấn có tham số, chống SQL injection | Đạt, SQLAlchemy Core | đọc code |
| 6.2.1 | Mã hóa sai thì báo lỗi, không lộ dữ liệu | Đạt, AES-GCM | `test_nen_server.py` |
| 6.4.1 | Có nơi quản lý bí mật chuyên dụng | **Một phần**: khóa trong `.env`, chỉ chủ tệp đọc được; máy trẻ dùng DPAPI | đọc code |
| 7.1.1 | Không ghi mật khẩu, token vào nhật ký | Đạt | đọc code |
| 8.3.2 | Người dùng xóa, xuất được dữ liệu | **Một phần**: xóa dữ liệu của trẻ và xuất CSV được, chưa xóa được tài khoản | `test_vong_doi.py`, `test_go_va_csv.py` |
| 9.1.1 | TLS cho mọi kết nối | Đạt, từ TLS 1.2 | `test_bao_mat.py` |
| 9.2.1 | Kiểm chứng chỉ của server | Đạt, ghim CA | `test_ghep_noi.py` |
| 13.2.3 | API không bị CSRF | Đạt, dùng token trong header, không dùng cookie | `test_ghep_noi.py` |
| 14.4.3 | Content-Security-Policy | Đạt | đọc code |
| 14.4.4, 14.4.6, 14.4.7 | nosniff, Referrer-Policy, chống nhúng khung | Đạt | đọc code |
| 14.4.5 | Strict-Transport-Security | Đạt, nửa năm. Không gửi khi mở bằng `localhost`. Mở bằng địa chỉ IP thì trình duyệt bỏ qua header này | `test_bao_mat.py` |

**Nên làm tiếp:** mật khẩu 12 ký tự, nút xóa hẳn tài khoản.
