# Khai báo sử dụng công cụ AI

Kế hoạch, `AGENTS.md`, hướng dẫn phiên, mẫu tin nhắn và script xuất chat được soạn cùng Claude ở một phiên chuẩn bị riêng.

Công cụ: Claude Code. Chỉ ghi "sinh viên đã kiểm" khi sinh viên đã báo.

| Phiên | Phần | AI làm gì | AI sai hoặc thiếu gì | Kiểm chứng, ai kiểm |
|---|---|---|---|---|
| 1 | Tóm tắt hệ thống, danh sách màn hình | Đọc đề và kế hoạch, đề xuất màn hình, nêu chỗ khó dùng và lỗ hổng | Thiếu màn hình ghép đôi trên máy bé và màn hình admin. Đề xuất tự đăng xuất phiên của mẹ mà chưa nói mẹ có thể mất phần đang sửa | Sinh viên đọc danh sách và chỉ ra cả ba chỗ |
| 1 | Phần 1 giao diện: `demo/du_lieu_gia.py`, `server/`, `dashboard/` (đăng nhập, đăng ký, Tổng quan, Yêu cầu) | Viết dữ liệu giả, chương trình web, giao diện và test | Trang đăng ký vỡ khi gõ sai form (trùng tên biến). Bản đầu của Tổng quan đẩy ba nút lệnh ra khỏi màn hình điện thoại | AI: 27 test đạt, bấm thử bằng Chromium ở cỡ 1280 và 375 điểm ảnh. Sinh viên đã chạy: chức năng tốt, giao diện chưa đạt |
| 1 | Làm lại phần nhìn của web theo ảnh mẫu; vẽ hổ, gấu, biểu tượng bằng SVG | Viết CSS, mẫu HTML, script vẽ hình | Bản đầu cứng và xấu. Bản mới trên điện thoại có lúc dòng báo che nút Mở khóa, đã sửa | AI: 27 test đạt, bấm thử bằng Chromium ở hai cỡ. Sinh viên đã xem và báo ổn |
| 1 | Phần 2 giao diện: báo cáo, giờ dùng, ứng dụng và web, con và máy, lịch sử, admin, mã khôi phục | Viết trang, phần tính toán, JavaScript kéo lịch, vẽ thêm gấu trúc và thỏ, viết test | Tên trang web bị bóp gãy chữ trên điện thoại, thanh kéo lạc màu, đã sửa sau khi xem ảnh chụp | AI: 49 test đạt, bấm thử bằng Chromium ở hai cỡ, có thao tác chạm. Sinh viên đã kiểm: báo cáo, kéo lịch rồi lưu, chặn thử tongdai111.vn, trang admin. Sinh viên chưa báo về: thêm con, mã ghép máy, gỡ máy, xóa dữ liệu, mã khôi phục |
| 1 | Phần 3 giao diện: web của bé (Hôm nay, Tuần này, Yêu cầu, Luật), trang hỏi khi bấm khay lúc mẹ còn đăng nhập | Viết trang, tách mẫu báo cáo dùng chung cho mẹ và bé, vẽ hình sáu nhóm, viết test | Bản phần 2 bấm "Bỏ chặn" cho một ứng dụng bé báo nhầm sẽ hỏng vì coi tên ứng dụng là tên trang web, đã sửa | AI: 69 test đạt, bấm thử bằng Chromium với hai vai cùng lúc, ở hai cỡ. Sinh viên đã mở web xem và báo rất tốt, không nói riêng từng bước |
| 1 | Phần 4a: khay, menu, cửa sổ "Còn bao nhiêu giờ" (`agent/khay/`, `tools/xuat_hinh_khay.py`) | Viết bộ vẽ, khay, dữ liệu giả, test; xuất hình và font từ web | Font rơi về font hệ thống, góc nút bị vỡ, hàm bấm menu sai số tham số làm khay không chạy: đã sửa | AI: test đạt, chạy khay thật trên Linux, chụp sáu tình huống ở độ phóng 100% và một ở 150%. CHƯA THỬ TRÊN WINDOWS. CHỜ SINH VIÊN KIỂM |
