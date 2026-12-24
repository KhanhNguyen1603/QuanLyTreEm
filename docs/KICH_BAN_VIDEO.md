# Kịch bản video demo, 5 đến 7 phút

Nộp ở `demo/video.mp4`, có phụ đề hoặc thuyết minh tiếng Việt. Quay màn hình máy ảo và web cạnh nhau.

## Chuẩn bị
- Server đang chạy, máy ảo đã ghép với An, web ghi máy **đang bật**.
- Hạn mức của An còn ít nhất 30 phút, đang trong khung giờ cho phép. Trang `tiktok.com` đang bị chặn, `roblox.com` thì không cần.
- Chép sẵn `notepad.exe` ra Desktop của `Be`, đổi tên thành `game.exe`. Trên web, chặn **Notepad**.
- Tắt thông báo của máy. Đừng để lộ mật khẩu hay `.env` trên màn hình.
- Trước khi quay cảnh 8, chụp snapshot máy ảo.

## Các cảnh
| # | Thời lượng | Quay gì | Nói gì |
|---|---|---|---|
| 1 | 40 giây | Hình 2 trong báo cáo (`docs/anh/so-do-kien-truc.png`) | OGK là công cụ đồng hành, không theo dõi lén. Có dịch vụ, khay, server và web |
| 2 | 50 giây | Mẹ tạo mã ở **Con và máy**. Tài khoản quản trị chạy `ogk ghep`, so dấu vân CA, đồng ý. Đăng nhập `Be`, khay và lời chào hiện lên | Đồng ý được ghi lại. OGK không có chế độ ẩn |
| 3 | 60 giây | `Be` mở `tiktok.com`, cửa sổ lý do hiện. Mở `goi_dns.pcap` bằng Wireshark, lọc `dns` | Câu hỏi tới 127.0.0.1, trả về NXDOMAIN, không gói nào ra mạng |
| 4 | 30 giây | `Be` mở `game.exe`, bị tắt, hiện lý do | Nhận ra bằng SHA-256, không chỉ bằng tên |
| 5 | 60 giây | Mẹ đặt hạn mức sao cho còn hơn 1 phút. Cảnh báo, đếm ngược 60 giây, máy khóa. Cắt bớt đoạn chờ, ghi chữ "tua nhanh" | Trẻ luôn được báo trước để lưu bài |
| 6 | 60 giây, **không cắt** | Trẻ xin thêm giờ từ khay, mẹ duyệt trên điện thoại, máy trẻ nhận trong 5 giây. Để đồng hồ có giây trong khung hình | Lệnh đi qua WebSocket, trễ dưới 5 giây |
| 7 | 40 giây | Bấm trái vào khay, web của trẻ tự đăng nhập. Xem Hôm nay, Luật, lịch sử thay đổi | Trẻ xem cùng số liệu với ba mẹ |
| 8 | 40 giây | Ghi lại số phút còn lại. Bằng quyền quản trị, lùi đồng hồ 3 giờ. Số phút không tăng, web có dòng nhật ký. **Trả đồng hồ về đúng** | Đếm bằng đồng hồ đơn điệu, đối chiếu giờ server |
| 9 | 20 giây | Bảng hạn chế trong báo cáo | Nói thẳng: vào bằng IP thì lách được |

## Trước khi nộp
- Chỉ dùng tài khoản giả lập, không có trẻ em thật trong video.
- Xem lại từng cảnh: không lộ mật khẩu, email thật, mã khôi phục.
- Chưa quay cảnh nào thì không nói là đã làm.
