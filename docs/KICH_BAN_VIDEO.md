# Kịch bản video demo hai máy, 5 đến 7 phút

Nộp ở `demo/video.mp4`, có thuyết minh hoặc phụ đề tiếng Việt. Đề giới hạn 5 đến 7 phút, nên bám đúng cột thời lượng.

| Gọi là | Máy nào | Đăng nhập Windows | Mở sẵn |
|---|---|---|---|
| **MÁY MẸ** | Laptop chạy `OGK-Server.exe` | Tài khoản của mình | Web `https://127.0.0.1:8443`, tài khoản `me.lan@example.com` |
| **MÁY CON** | Máy Windows thứ hai (hoặc máy ảo) | `Be` (cảnh 2 và 11 dùng tài khoản quản trị) | Màn hình nền, trình duyệt Edge |
| **ĐIỆN THOẠI** | Cùng Wi-Fi | | Web của mẹ, địa chỉ ở dòng "Máy khác" |

Phân vai: **A** ngồi máy mẹ, **B** ngồi máy con, **C** đọc lời, **D** quay và bấm giờ. Lời để trong ngoặc kép, đọc gần đúng ý là được.

## 1. Chuẩn bị trước một ngày
- [ ] Hai máy cùng một Wi-Fi. Dùng Wi-Fi phát từ điện thoại là chắc nhất, Wi-Fi trường hay chặn các máy thấy nhau.
- [ ] Cả hai máy dùng đúng bản mới nhất ở trang Releases. Máy con bản cũ thì không có tin nhắn, nghỉ mắt, tạm nghỉ.
- [ ] Chủ của máy con đồng ý cho cài. Tài khoản chính của họ đã **Sign out**, không phải Switch user.
- [ ] Máy con đã cài bước 1 của `OGK-CaiMayBe.exe`, **chưa ghép** (để quay cảnh 2).
- [ ] Tải sẵn phần mềm quay màn hình (OBS) trên cả hai máy, quay thử 10 giây, nghe lại tiếng.
- [ ] Chép `notepad.exe` từ `C:\Windows\System32` ra Desktop của `Be`, đổi tên thành `game.exe`.
- [ ] Chạy thử trọn kịch bản một lần, bấm giờ.

## 2. Chuẩn bị ngay trước khi quay
| Việc | Máy | Làm ở đâu |
|---|---|---|
| Lịch hôm nay của An tô xanh đủ giờ quay | Mẹ | Giờ dùng, kéo ô xanh, Lưu |
| Hạn mức còn ít nhất 60 phút | Mẹ | Giờ dùng |
| Mạng xã hội: **Chặn**. Notepad: **Chặn** | Mẹ | Ứng dụng và web. Chưa thấy Notepad thì mở Notepad một lần ở máy con |
| Tắt thông báo Zalo, Messenger, email | Cả hai | Windows: bật Do not disturb |
| Đóng tab và ứng dụng không liên quan | Cả hai | |
| Che hoặc cuộn khuất dòng **Mật khẩu chung** trong cửa sổ server | Mẹ | |
| Bật đồng hồ có giây trong khung hình | Cả hai | Mở `time.is` hoặc để điện thoại bấm giờ cạnh máy |

**Cách quay:** mỗi máy tự quay màn hình bằng OBS, lúc bắt đầu cả hai cùng vỗ tay một cái để sau này ghép cho khớp tiếng. Khi dựng, đặt hai màn hình cạnh nhau: mẹ bên trái, con bên phải.

## 3. Các cảnh chính

### Cảnh 1. Giới thiệu (0:00 đến 0:30)
- **Hình:** sơ đồ `docs/anh/so-do-kien-truc.png`, chỉ lần lượt vào dịch vụ, khay, server, web.
- **C đọc:** "Đây là OGK, công cụ giúp ba mẹ quản lý giờ dùng máy của con từ 6 đến 11 tuổi. OGK không theo dõi lén: con luôn thấy nó đang chạy, biết vì sao bị chặn, và xem được đúng những gì ba mẹ xem. Bên trái là máy của mẹ, bên phải là máy của con."

### Cảnh 2. Ghép máy (0:30 đến 1:10)
| Bước | Máy | Bấm gì | Phải thấy |
|---|---|---|---|
| 1 | Mẹ | **Con và máy**, ở An bấm **Ghép thêm máy** | Mã 8 ký tự |
| 2 | Con (quản trị) | Mở `OGK-CaiMayBe.exe`, gõ `2`, gõ địa chỉ "Máy khác" của máy mẹ | Dấu vân CA |
| 3 | Cả hai | Đưa hai dấu vân cạnh nhau | Giống nhau |
| 4 | Con | Gõ mã, chọn tài khoản `Be`, đánh dấu đồng ý, bấm ghép | "Đã ghép xong" |
| 5 | Con | Sign out, đăng nhập `Be` | Lời chào của OGK, biểu tượng trên thanh tác vụ |
- **C đọc:** "Mã chỉ dùng một lần trong 10 phút. Người lớn so dấu vân để chắc là đúng server, rồi bấm đồng ý, lúc này được ghi lại. Con đăng nhập thì OGK chào ngay. OGK không có chế độ ẩn."
- **Cắt:** đoạn đăng nhập Windows, ghi chữ "tua nhanh".

### Cảnh 3. Chặn trang web (1:10 đến 1:50)
| Bước | Máy | Làm gì | Phải thấy |
|---|---|---|---|
| 1 | Con | Mở Edge, gõ `wikipedia.org` | Trang mở bình thường |
| 2 | Con | Tab mới, gõ `tiktok.com` | Trang không mở, cửa sổ OGK ở góc phải nói lý do và ai đặt luật |
| 3 | Con | Đóng cửa sổ, đợi 10 giây, mở lại `tiktok.com` | Khung nhắc nhỏ |
| 4 | Dựng phim | Chèn ảnh `docs/anh/tcpdump-dns.png` 5 giây | Dòng `NXDomain` |
- **C đọc:** "Con mở tiktok, máy phải hỏi địa chỉ trang đó. OGK nhận câu hỏi ngay trên máy và trả lời là không có tên này, nên trang không mở. Đây là gói tin bắt được: hỏi ở 127.0.0.1, trả về NXDOMAIN, không gói nào ra mạng."

### Cảnh 4. Đổi tên ứng dụng vẫn bị chặn (1:50 đến 2:10)
- **B làm:** mở `game.exe` trên Desktop.
- **Phải thấy:** cửa sổ Notepad tắt trong khoảng một giây, OGK hiện "Ứng dụng này đang bị chặn".
- **C đọc:** "Đây là Notepad đã đổi tên thành game. OGK vẫn nhận ra, vì so mã SHA-256 của nội dung tệp chứ không chỉ so tên."

### Cảnh 5. Xin thêm giờ, KHÔNG CẮT (2:10 đến 2:55)
| Bước | Máy | Làm gì | Phải thấy |
|---|---|---|---|
| 1 | Con | Chuột phải biểu tượng OGK, **Xin thêm giờ**, chọn 15 phút, lý do, **Gửi** | "Đã gửi cho Mẹ Lan" |
| 2 | Điện thoại | Mở Tổng quan, đợi yêu cầu hiện (tối đa 15 giây) | "Xin thêm 15 phút" |
| 3 | Điện thoại | D đếm to "ba, hai, một", bấm **Cho 15 phút** | |
| 4 | Con | Nhìn đồng hồ có giây | Khung "Em được thêm 15 phút" trong 5 giây |
- **C đọc:** "Đoạn này quay liền, không cắt. Mẹ bấm đồng ý trên điện thoại, máy con nhận trong dưới 5 giây, vì lệnh đi qua WebSocket."

### Cảnh 6. Nhắn tin và nhiệm vụ (2:55 đến 3:35)
| Bước | Máy | Làm gì | Phải thấy |
|---|---|---|---|
| 1 | Mẹ | Tổng quan, **Nhắn cho An**, gõ "Ăn cơm nào con ơi!", **Gửi** | |
| 2 | Con | | Khung "Mẹ Lan nhắn em" |
| 3 | Con | Bấm **Trả lời**, gõ "Dạ, con xuống ngay" | Tin hiện bên máy mẹ |
| 4 | Mẹ | Mục Nhiệm vụ: giao "Dọn phòng", thưởng 15 phút | Máy con báo có nhiệm vụ |
| 5 | Con | Trang của em, bấm **Em làm xong** | |
| 6 | Mẹ | Bấm **Thưởng 15 phút** | Số phút của An tăng |
- **C đọc:** "Ba mẹ và con nhắn cho nhau được, và con làm việc nhà thì được thưởng giờ. Mẹ xem rồi mới thưởng, không tự cộng."

### Cảnh 7. Con xem gì, mẹ xem gì (3:35 đến 4:05)
- **A làm:** mở **Báo cáo** của An, kéo tới **Dòng thời gian**.
- **B làm:** bấm trái biểu tượng OGK, web tự đăng nhập, vào **Tuần này**, kéo tới **Dòng thời gian**. Sau đó vào **Luật**, kéo tới "Ba mẹ đã đổi gì".
- **Phải thấy:** hai màn hình cùng một danh sách.
- **C đọc:** "Hai bên thấy cùng một số liệu. OGK chỉ ghi tên trang, không ghi con xem gì trong đó. Con còn thấy ba mẹ đã đổi luật nào."
- **Nhớ:** tài khoản này có dữ liệu mẫu, web có ghi dải "Dữ liệu mẫu". Nói rõ nếu hình có số liệu mẫu.

### Cảnh 8. Hết giờ thì khóa (4:05 đến 4:50)
| Bước | Máy | Làm gì | Phải thấy |
|---|---|---|---|
| 1 | Mẹ | Bấm **−15 phút** nhiều lần tới khi còn 1 phút | "Còn 1 phút", nút không cho bớt về 0 |
| 2 | Con | Chờ | Đồng hồ đếm ngược 60 giây |
| 3 | Con | | Màn hình khóa Windows |
| 4 | Mẹ | Bấm **+15 phút** | Con mở khóa dùng tiếp được |
- **C đọc:** "OGK báo trước khi còn 10, 5 và 1 phút. Phút cuối có đếm ngược để con lưu bài rồi mới khóa."
- **Cắt:** tua nhanh đoạn chờ, ghi chữ "tua nhanh".

### Cảnh 9. Rút mạng vẫn áp luật (4:50 đến 5:15)
- **B làm:** tắt Wi-Fi máy con, bấm biểu tượng OGK.
- **Phải thấy:** cửa sổ OGK ghi "Đang mất mạng", số phút vẫn đếm. Bật Wi-Fi lại thì web của mẹ thấy máy đang bật.
- **C đọc:** "Luật nằm trên máy con và có chữ ký, nên rút mạng cũng không thoát. Có mạng lại thì gửi bù, không tính hai lần."

### Cảnh 10. Chỉnh đồng hồ (5:15 đến 5:45)
| Bước | Máy | Làm gì | Phải thấy |
|---|---|---|---|
| 1 | Con | Bấm OGK, đọc to số phút còn lại | Ví dụ "còn 14 phút" |
| 2 | Con | Settings, Time, chỉnh lùi 3 giờ, nhập mật khẩu quản trị | Đồng hồ Windows lùi |
| 3 | Con | Bấm OGK lần nữa | Số phút **không tăng** |
| 4 | Mẹ | **Lịch sử thay đổi** | Dòng ghi giờ cũ và giờ mới |
| 5 | Con | **Trả đồng hồ về đúng** (bật Set time automatically) | |
- **C đọc:** "OGK đếm bằng đồng hồ chỉ chạy tới và đối chiếu với giờ server, nên lùi đồng hồ không có thêm phút nào."

### Cảnh 11. Gỡ cài đặt (5:45 đến 6:15), quay CUỐI CÙNG
| Bước | Máy | Làm gì | Phải thấy |
|---|---|---|---|
| 1 | Con (quản trị) | `OGK-CaiMayBe.exe`, gõ `3`, nhập **sai** mật khẩu | "Chưa gỡ gì" |
| 2 | Con | Gõ `3`, nhập đúng mật khẩu phụ huynh | "Đã gỡ OGK khỏi máy này" |
| 3 | Mẹ | **Lịch sử thay đổi** | Dòng ghi OGK đã được gỡ |
- **C đọc:** "Gỡ phải có mật khẩu phụ huynh ngay trên máy con, và có ghi lại."

### Cảnh 12. Hạn chế và kết (6:15 đến 6:45)
- **Hình:** bảng hạn chế trong báo cáo.
- **C đọc:** "OGK chưa chống được mọi cách lách: vào thẳng bằng địa chỉ IP thì vẫn được. Nhóm chọn nói rõ, vì mục tiêu là ba mẹ và con thống nhất giờ giấc, không phải theo dõi con. Cảm ơn thầy đã xem."

## 4. Dài quá 7 phút thì bỏ gì
Bỏ theo thứ tự: cảnh 9, bước nhiệm vụ của cảnh 6, cảnh 11. **Không bỏ** cảnh 3, 4, 5, 8, 10, vì đó là các tiêu chí bắt buộc.

## 5. Gặp trục trặc lúc quay
| Thấy | Làm |
|---|---|
| Con vào là bị khóa ngay | Ngoài giờ cho phép. Mẹ bấm **+15 phút**, hoặc tô xanh lịch hôm nay |
| Máy con không tới được server | Hai máy cùng Wi-Fi chưa, server đã mở với `c` chưa, tường lửa máy mẹ đã Allow chưa |
| Tin nhắn không hiện ở máy con | Máy con còn bản cũ. Mở bộ cài mới, chọn `1` |
| Mở tiktok không thấy cửa sổ | Đợi 10 giây rồi mở lại; kiểm biểu tượng OGK còn trên thanh tác vụ không |
| Máy con mất mạng hẳn | `OGK-CaiMayBe.exe`, chọn `4` |

## 6. Trước khi nộp
- [ ] Xem lại cả video: không lộ mật khẩu, email thật, mã khôi phục, mã QR hai bước, thông báo riêng tư.
- [ ] Không có trẻ em thật trong video. Người đóng vai con là thành viên nhóm.
- [ ] Cảnh nào tua nhanh thì có chữ "tua nhanh". Cảnh 5 không có vết cắt.
- [ ] Chưa quay cảnh nào thì không nói là đã làm.
- [ ] Đồng hồ máy con đã về đúng giờ.
- [ ] Độ dài từ 5 đến 7 phút, tên tệp `demo/video.mp4`.
