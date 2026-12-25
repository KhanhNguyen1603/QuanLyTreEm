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
| 3 | 60 giây | `Be` mở `tiktok.com`, cửa sổ lý do hiện. Trong thư mục dự án chạy `tcpdump -nn -r docs/so-lieu/goi_dns.pcap` | Câu hỏi tới 127.0.0.1, trả về NXDOMAIN, không gói nào ra mạng |
| 4 | 30 giây | `Be` mở `game.exe`, bị tắt, hiện lý do | Nhận ra bằng SHA-256, không chỉ bằng tên |
| 5 | 60 giây | Mẹ đặt hạn mức sao cho còn hơn 1 phút. Cảnh báo, đếm ngược 60 giây, máy khóa. Cắt bớt đoạn chờ, ghi chữ "tua nhanh" | Trẻ luôn được báo trước để lưu bài |
| 6 | 60 giây, **không cắt** | Trẻ xin thêm giờ từ khay, mẹ duyệt trên điện thoại, máy trẻ nhận trong 5 giây. Để đồng hồ có giây trong khung hình | Lệnh đi qua WebSocket, trễ dưới 5 giây |
| 7 | 40 giây | Bấm trái vào khay, web của trẻ tự đăng nhập. Xem Hôm nay, Luật, lịch sử thay đổi | Trẻ xem cùng số liệu với ba mẹ |
| 8 | 40 giây | Ghi lại số phút còn lại. Bằng quyền quản trị, lùi đồng hồ 3 giờ. Số phút không tăng, web có dòng nhật ký. **Trả đồng hồ về đúng** | Đếm bằng đồng hồ đơn điệu, đối chiếu giờ server |
| 9 | 20 giây | Bảng hạn chế trong báo cáo | Nói thẳng: vào bằng IP thì lách được |

## Lời nói từng cảnh
Đọc gần đúng ý là được, không cần thuộc từng chữ.

1. **Giới thiệu.** "Đây là OGK, công cụ giúp ba mẹ quản lý giờ dùng máy của con từ 6 đến 11 tuổi. OGK không theo dõi lén: con luôn thấy OGK đang chạy và biết vì sao bị chặn. Hệ thống có bốn phần: dịch vụ trên máy của trẻ để đếm giờ và chặn, biểu tượng khay để nói chuyện với trẻ, server để lưu luật, và trang web cho ba mẹ."
2. **Ghép máy.** "Mẹ tạo mã 8 ký tự trên web, mã sống 10 phút và chỉ dùng một lần. Trên máy của trẻ, người lớn nhập mã, so dấu vân của server rồi bấm đồng ý. Khi trẻ đăng nhập, khay hiện lên và chào. OGK không có chế độ ẩn."
3. **Chặn web.** "Trẻ mở tiktok.com. Trình duyệt không vào được, và OGK hiện cửa sổ nói lý do. Bên dưới là gói tin đã bắt: máy hỏi địa chỉ của tiktok.com ở 127.0.0.1, tức là hỏi chính OGK, và OGK trả lời không có tên này. Không có gói nào ra mạng."
4. **Chặn ứng dụng.** "Mẹ đang chặn Notepad. Trẻ đổi tên tệp thành game.exe để lách. OGK vẫn nhận ra, vì so mã SHA-256 của nội dung tệp chứ không chỉ so tên."
5. **Hết giờ.** "OGK báo trước khi còn 10, 5 và 1 phút. Phút cuối có đồng hồ đếm ngược để trẻ lưu bài, rồi máy mới khóa."
6. **Xin thêm giờ.** "Trẻ xin thêm 15 phút từ khay. Mẹ bấm đồng ý, và máy của trẻ nhận trong dưới 5 giây. Đoạn này quay liền, không cắt."
7. **Trang của trẻ.** "Trẻ bấm vào khay là mở được trang của mình. Trẻ xem cùng số liệu với ba mẹ, và thấy cả những lần ba mẹ đổi luật."
8. **Chỉnh đồng hồ.** "Mình lùi đồng hồ Windows 3 giờ. Số phút còn lại không tăng, vì OGK đếm bằng đồng hồ đơn điệu, loại chỉ chạy tới, và đối chiếu với giờ server. Web của mẹ có ghi lần chỉnh giờ này."
9. **Hạn chế.** "OGK chưa chống được mọi cách lách. Vào thẳng bằng địa chỉ IP thì vẫn lách được. Nhóm chọn nói rõ giới hạn, vì mục tiêu là ba mẹ và con thống nhất giờ giấc, không phải theo dõi con."

## Chia lời cho 4 người (gợi ý)
| Người | Cảnh | Khoảng |
|---|---|---|
| 1 | 1, 2 | 90 giây |
| 2 | 3, 4 | 90 giây |
| 3 | 5, 6 | 120 giây |
| 4 | 7, 8, 9 | 100 giây |

## Trước khi nộp
- Chỉ dùng tài khoản giả lập, không có trẻ em thật trong video.
- Xem lại từng cảnh: không lộ mật khẩu, email thật, mã khôi phục.
- Chưa quay cảnh nào thì không nói là đã làm.
