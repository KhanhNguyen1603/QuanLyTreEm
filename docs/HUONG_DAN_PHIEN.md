# Hướng dẫn cho sinh viên khi làm từng phiên

Đây là giấy nhắc để không bỏ sót, **không phải lời thoại để chép**. Hỏi theo chỗ mình thật sự thắc mắc, bằng lời của mình. Mẫu tin nhắn cho từng đoạn chat: `docs/mau-tin-nhan/`.

## Mỗi phiên
1. Trong máy ảo, đăng nhập tài khoản quản trị, mở PowerShell bằng **Run as administrator**, vào thư mục dự án, gõ `claude` (chế độ thường). Không có quyền này thì AI không cài được dịch vụ.
2. Gõ `/memory`, xem có `AGENTS.md` không. Không có thì dừng, kiểm tra lại thư mục.
3. Nói hôm nay muốn làm gì, không cần nói số phiên. AI sẽ chia việc thành 2-4 phần, xem có hợp lý không.
4. Hỏi, chốt, để AI làm, rồi **tự kiểm theo hướng dẫn của AI**.
5. Báo lại đúng những gì mình thấy, kể cả khi lạ hoặc không chắc.
6. Phần nào lên video thì quay thử luôn khi nó đang chạy tốt.
7. Mở một terminal khác, xuất chat: `python tools/xuat_chat.py 01-giao-dien`. Đọc lướt xem có lộ gì riêng tư không.
8. Commit cả code lẫn chat, đẩy ra ngoài máy ảo.
9. Gõ `/clear` trước khi sang phiên mới.

## Năm câu hỏi dùng được ở mọi chỗ
- Cái này là gì, ví dụ trong đồ án mình?
- Khác phương án kia chỗ nào?
- Trẻ lách được không?
- Hỏng thì chuyện gì xảy ra?
- Làm sao mình tự kiểm được là nó đúng?

## Nên tránh
- "Còn lại bạn tự chọn": AI sẽ chốt thay và ghi là AI chọn.
- "Ok làm đi" khi chưa hiểu: chốt thì kèm một lý do.
- Bỏ qua bước tự kiểm vì thấy AI báo test đạt. Test đạt không có nghĩa là popup có hiện.
- Dán mật khẩu hoặc token thật vào chat.

## Khi kiểm giao diện (phiên 1)
Màn hình có chữ "DỮ LIỆU GIẢ" là đúng ở phiên này: chỉ xem bố cục, chữ, nút và cách chuyển trang, chưa xem số liệu. Muốn đổi gì thì đổi ngay, vì sau khi nối phần thật sẽ khó sửa hơn.

## Khi thử bằng tài khoản của trẻ
Dùng **Switch user** để sang `Be`, đừng Sign out tài khoản quản trị, vì Sign out sẽ tắt Claude Code.

## Khi báo lỗi cho AI
Nói đủ ba ý: mình đã bấm gì, mình thấy gì, mình tưởng sẽ thấy gì. Có ảnh chụp thì gửi kèm.

## Từng phiên: cần hiểu gì, nên vặn chỗ nào

| Phiên | Cần hiểu | Nên vặn |
|---|---|---|
| 1. Giao diện | Hệ thống có mấy phần; có những màn hình nào, ai xem; dữ liệu giả là gì | Trẻ lớp 3 đọc có hiểu không; phụ huynh có tìm ra nút trong vài giây không |
| 2. Agent trên Windows | DNS là gì, vì sao trỏ về 127.0.0.1; dịch vụ khác ứng dụng thường; vì sao agent có hai phần | Tắt khay hoặc tắt dịch vụ thì sao; mạng có mất không |
| 3. Server | Băm khác mã hóa; phiên và cookie; IDOR; CSRF; vì sao ẩn nút là chưa đủ | Database bị lộ thì mất gì; trẻ gõ thẳng địa chỉ trang phụ huynh thì sao |
| 4. Agent đầy đủ | SHA-256; đồng hồ đơn điệu; SafeSearch qua DNS; DoH | Sửa một byte trong file thì còn nhận ra không; ngủ máy có bị tính giờ không |
| 5. Kết nối | Token ngắn và dài hạn; nhịp tim khác WebSocket; khóa chống trùng; ghim chứng chỉ | Copy link tự đăng nhập cho người khác; gửi trùng sự kiện |
| 6. Đo | p50 và p95; vì sao cần 30 mẫu; đọc gói DNS trong Wireshark | Số đo này có bị Claude Code hay máy ảo làm lệch không |
| 7. Tài liệu | Tự kể lại toàn bộ, không nhìn máy | Mỗi trường dữ liệu có thật sự cần không |

## Trước khi chốt một quyết định, tự hỏi
Vấn đề là gì? Có những cách nào? Mình chọn gì, vì sao? Nhược điểm là gì? Trả lời được bốn câu này là đủ để thuyết minh trong video và báo cáo.

## Khi mất mạng trong máy ảo
Chuột phải `tools/khoi_phuc_dns.bat`, chọn Run as administrator. Có mạng lại rồi báo AI chuyện vừa xảy ra.
