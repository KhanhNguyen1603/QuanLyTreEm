# Server thật

Làm ở: Linux hoặc máy ảo. Mở `claude`, gõ `/memory` thấy `AGENTS.md` rồi bắt đầu.

Prompt gửi được luôn, muốn đổi ý nào thì sửa. Chỗ `___` là điều chỉ mình biết: lý do mình chọn và thứ mình thấy tận mắt.

## Mở đầu
```text
Giờ mình muốn web chạy bằng dữ liệu thật thay cho dữ liệu giả.
Trước khi code, bạn giải thích cho mình ba chuyện bằng ví dụ trong đồ án:
1. Mẹ gõ email và mật khẩu rồi bấm Đăng nhập, server làm những gì cho tới lúc trang tổng quan hiện ra.
2. Server nhớ mẹ đã đăng nhập bằng cách nào, bấm Đăng xuất thì cái gì bị hủy.
3. Server biết đây là mẹ hay bé ở bước nào.
Xong thì làm lần lượt: tài khoản và đăng nhập, phân quyền, rồi mới tới chính sách, báo cáo và xóa dữ liệu.
Giao diện đã duyệt thì giữ nguyên.
```

## Hỏi về mật khẩu
```text
Giả sử có người lấy được nguyên file database. Họ đọc được gì, không đọc được gì?
Mật khẩu băm bằng Argon2id thì khác gì với mã hóa AES-GCM, sao không dùng một thứ cho cả hai?
```

## Hỏi về phân quyền
```text
Mẹ A biết con của mẹ B có id là 7, đổi số trên thanh địa chỉ thành 7. Chuyện gì xảy ra trong code, ở hàm nào?
Còn bé đăng nhập rồi gõ thẳng địa chỉ trang sửa luật của phụ huynh thì sao?
Mình muốn việc chặn nằm ở server, không phải chỉ giấu nút. Bạn chỉ mình đúng dòng code làm chuyện đó và viết test cho cả hai trường hợp.
```

## Hỏi về nhật ký
```text
Đề bắt ghi nhận chuyện bé lùi đồng hồ, gỡ cài đặt, tắt khay, nhưng 9 loại sự kiện cho phép không có loại nào hợp.
Ghi vào nhật ký kiểm toán thì có trái đề không? Bé được xem nhật ký thì sẽ thấy những dòng đó dạng nào?
```

## Chốt: Xóa toàn bộ dữ liệu của con
```text
Mẹ bấm "Xóa toàn bộ dữ liệu của con tôi". Bạn liệt kê từng thứ đang lưu và nói cái nào mất, cái nào còn:
sự kiện, yêu cầu của bé, tài khoản của bé, máy đã ghép đôi, nhật ký kiểm toán.
Laptop của bé đang tắt lúc đó, mai bật lên thì dữ liệu cũ có bị gửi lên lại không?
```

## Bắt AI thử phá
```text
Bạn đóng vai người tấn công vào chính server này. Thử: đoán mật khẩu nhiều lần, đổi id để xem trộm con người khác,
gửi form từ một trang web khác, dùng lại phiên đã đăng xuất, bé gọi thẳng API của phụ huynh.
Lập bảng: thử gì, kết quả thật, chặn ở đâu. Cái nào lọt thì sửa và thêm test.
```

## Báo lỗi
```text
Mình đăng nhập bằng tài khoản ___, vào trang ___, bấm ___.
Mình thấy: ___. Đáng lẽ phải thấy: ___.
Bạn tìm nguyên nhân, nói mình nghe rồi hãy sửa, sửa xong thêm một test để lỗi này không quay lại.
```

## Báo đã thử
```text
Mình tự thử rồi:
- Sai mật khẩu 5 lần: ___. Lần thứ 6 nhập đúng: ___.
- Đổi id sang con của người khác: ___.
- Đăng nhập bằng bé rồi gõ địa chỉ trang phụ huynh: ___.
- Đổi hạn mức, tải lại trang: ___. Nhật ký ghi: ___.
- Đăng xuất rồi bấm nút Back: ___.
- Xóa dữ liệu của con: ___.
Có chỗ nào mình nên thử mà chưa thử không?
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
python tools/xuat_chat.py 03-server [số của phiên này]
```
