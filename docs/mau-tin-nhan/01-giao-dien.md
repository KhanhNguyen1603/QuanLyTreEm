# Giao diện, chạy bằng dữ liệu giả

Làm ở: Web xem trên Linux được; khay và cửa sổ nên xem trong Windows. Mở `claude`, gõ `/memory` thấy `AGENTS.md` rồi bắt đầu.

Prompt gửi được luôn, muốn đổi ý nào thì sửa. Chỗ `___` là điều chỉ mình biết: lý do mình chọn và thứ mình thấy tận mắt.

## Mở đầu
```text
Chào bạn. Mình làm đồ án công cụ giúp phụ huynh đồng hành với con khi con dùng máy tính Windows,
đề ở docs/QuanLyMayTinhTreEm.md. Mình muốn nhìn thấy sản phẩm trước rồi mới làm phần bên trong.
Trước hết bạn tạo Git cho thư mục này, rồi tóm tắt cho mình trong khoảng 10 dòng: hệ thống có những phần nào,
phần nào nằm trên máy bé, phần nào trên server.
Sau đó chỉ làm giao diện bằng dữ liệu giả, chưa có server thật, chưa đụng DNS hay khóa máy:
1. Web của phụ huynh.
2. Web của bé, chung một trang đăng nhập với phụ huynh.
3. Khay và các cửa sổ trên máy bé.
Dữ liệu giả để một chỗ, giống dữ liệu thật sau này: một mẹ, hai bé, ba máy, một tuần sử dụng.
Bạn liệt kê các màn hình của từng phần cho mình duyệt trước khi vẽ.
```

## Nói rõ khay và đăng nhập mình muốn
```text
Phần khay và đăng nhập mình muốn như này:
- Bấm trái vào biểu tượng khay là mở web của bé và tự đăng nhập, không hỏi mật khẩu.
- Chuột phải có thêm: Còn bao nhiêu giờ, Xin thêm giờ, Báo chặn nhầm, Ứng dụng này ghi nhận gì về em.
  Bốn cái này là cửa sổ vẽ bằng Python, mất mạng vẫn mở được.
- Bé và phụ huynh dùng chung một web. Bé dùng điện thoại thì đăng nhập bằng email và mật khẩu.
- Phụ huynh chỉ dùng web, cũng email và mật khẩu.
Bạn xem có chỗ nào khó dùng hoặc dễ thành lỗ hổng thì nói mình biết.
```

## Chốt: Web: Jinja2 + HTMX hay React
```text
So hai cách trên đúng ba thứ của đồ án mình: bảng lịch 7×48 kéo chuột để chọn giờ, biểu đồ theo tuần,
và thầy phải cài được trên máy sạch trong 15 phút. Mỗi cách cần cài thêm gì, mình phải học thêm gì để
giải thích được code?
```

## Web phụ huynh
```text
Web phụ huynh mình muốn mở lên là trong 5 giây biết ngay: hôm nay con dùng bao lâu, còn bao nhiêu,
có yêu cầu nào đang chờ. Ba nút Khóa ngay, Mở khóa, +15 phút phải thấy liền, bấm được bằng ngón cái trên điện thoại.
Lịch tuần là bảng 7 ngày × 48 ô, kéo chuột để tô giờ cho phép, có nút chép từ ngày này sang ngày khác.
Biểu đồ ngày và tuần, top 10 ứng dụng, top 10 trang, số lần bị chặn nằm ở trang báo cáo riêng.
Nhìn gọn, ít màu, chữ rõ, đừng nhồi thẻ và biểu tượng.
```

## Web của bé
```text
Web của bé dành cho học sinh cấp 1. Chữ to, câu ngắn, giọng nhẹ nhàng, không dọa và không trách.
Trang đầu là "Hôm nay em đã dùng gì", nhìn hình là hiểu, nhưng số liệu phải giống hệt bên phụ huynh.
Bé xem được: luật ba mẹ đang đặt, ai đổi luật lúc nào, yêu cầu của mình đang chờ hay đã được trả lời.
Trang của bé không có nút nào sửa được luật.
Viết xong bạn đọc lại từng câu xem một bé lớp 3 có hiểu không, câu nào khó thì đổi.
```

## Khay và cửa sổ
```text
Giờ tới phần trên máy bé, vẽ bằng Python. Trước khi làm, so giúp mình pystray + CustomTkinter với một
lựa chọn khác: đẹp cỡ nào, cài thêm bao nhiêu, có khó giải thích không.
Cần có: biểu tượng khay với menu đã thống nhất; cửa sổ Còn bao nhiêu giờ, Xin thêm giờ, Báo chặn nhầm,
Ứng dụng này ghi nhận gì về em; thông báo lúc agent khởi động; cửa sổ báo bị chặn; cảnh báo 10, 5, 1 phút;
đếm ngược 60 giây để bé lưu bài.
Cửa sổ bị chặn phải nói rõ ba ý: cái gì bị chặn, vì sao, ai đặt luật, và có nút Báo chặn nhầm ngay ở đó.
Cho mình một cách bật thử từng cửa sổ mà không cần chờ hết giờ thật.
```

## Bắt AI tự soi trước
```text
Trước khi mình xem, bạn tự soi như một phụ huynh không rành máy tính đang cầm điện thoại:
muốn cho con thêm 15 phút thì phải bấm mấy lần? Chỗ nào dễ bấm nhầm? Chữ nào quá kỹ thuật?
Liệt kê 5 chỗ yếu nhất rồi sửa.
```

## Nhờ sửa
```text
Ở màn hình ___ mình thấy ___ nên khó dùng, vì ___.
Đổi thành ___. Những chỗ khác giữ nguyên.
Sửa xong nói mình mở lại chỗ nào để xem.
```

## Báo đã xem
```text
Mình xem hết rồi:
- Web phụ huynh trên máy tính: ___. Trên cỡ điện thoại: ___.
- Web của bé: ___. Mình cho ___ xem thử thì họ hiểu/không hiểu chỗ ___.
- Khay và từng cửa sổ: ___.
Nút nào bấm không ăn: ___.
Sau này nối dữ liệu thật thì những file nào phải sửa, file nào giữ nguyên?
```

## Chốt một quyết định
```text
Mình chọn ___.
Lý do của mình: ___.
Cái mình chấp nhận mất là ___.
Bạn thử bẻ lại lý do này bằng một tình huống cụ thể. Nếu nó vẫn đứng được thì ghi vào QUYET_DINH.md
rồi qua câu tiếp theo.
```

## Trả lời vấn đáp
```text
Câu 1, mình nghĩ là: ___
Câu 2, mình nghĩ là: ___, nhưng chưa chắc chỗ ___.
Bạn chấm như thầy khó tính: thiếu ý nào, và thầy có thể hỏi vặn tiếp câu gì?
```

## Kết thúc
```text
Mình dừng phần này ở đây. Bạn tóm lại giúp mình:
1. Phần nào mình đã tự kiểm, phần nào còn chờ mình kiểm.
2. Hôm nay bạn làm sai chỗ nào và sửa ra sao, ghi vào AI_USAGE.md.
3. Lần sau bắt đầu từ đâu.
Rồi commit.
```

Xuất chat ở một terminal khác (Linux dùng `python3`), xong mới gõ `/clear`:
```bash
python tools/xuat_chat.py --ds
python tools/xuat_chat.py 01-giao-dien [số của phiên này]
```
