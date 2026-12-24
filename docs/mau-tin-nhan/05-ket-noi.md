# Nối agent với server

Làm ở: Máy ảo, PowerShell mở bằng Run as administrator. Mở `claude`, gõ `/memory` thấy `AGENTS.md` rồi bắt đầu.

Prompt gửi được luôn, muốn đổi ý nào thì sửa. Chỗ `___` là điều chỉ mình biết: lý do mình chọn và thứ mình thấy tận mắt.

## Mở đầu
```text
Agent và server đều chạy riêng được rồi, giờ nối lại thành một hệ thống. Mình muốn làm theo đúng thứ tự một gia đình dùng:
1. Mẹ tạo mã 8 ký tự, nhập trên máy bé, hai bên ghép đôi.
2. Mẹ đổi luật trên web, máy bé áp dụng; mẹ bấm Khóa ngay, máy bé khóa dưới 5 giây.
3. Bé xin thêm giờ, mẹ duyệt; bé bấm khay là vào web, tự đăng nhập.
4. Mất mạng rồi có lại, dữ liệu không mất và không bị đếm hai lần.
Trước tiên kể mình nghe lệnh "Khóa ngay" đi từ ngón tay mẹ tới máy bé qua những chặng nào, mỗi chặng tốn khoảng bao lâu.
```

## Hỏi về nhịp tim và WebSocket
```text
Agent đã hỏi server mỗi 60 giây, sao còn cần giữ thêm kết nối WebSocket? Bỏ một trong hai thì mất gì?
WebSocket đứt mà chưa ai biết, đúng lúc mẹ bấm Khóa ngay thì lệnh đó đi đâu?
```

## Hỏi về mất mạng
```text
Giả sử nhà bé mất Internet cả buổi tối. Phần nào vẫn chạy, phần nào đứng?
Bé có dùng máy vô hạn được không? Có mạng lại thì chuyện gì xảy ra đầu tiên?
```

## Chốt: Mất kết nối nhiều ngày
```text
So hai gia đình: nhà A bé cố tình rút mạng để chờ máy tự mở khóa; nhà B server hỏng thật và bé cần máy để học.
Mở khóa sau N ngày và khóa luôn sau N ngày thì mỗi nhà gặp chuyện gì?
Có cách ở giữa không, ví dụ vẫn giữ hạn mức cũ? N bằng 1, 3, 7 thì khác nhau sao?
```

## Chốt: Bé có nhiều máy
```text
Bé có máy bàn và laptop, hạn mức 90 phút một ngày. Tính riêng từng máy và tính chung thì bé dùng được tối đa
bao lâu? Nếu tính chung mà cả hai máy cùng mất mạng thì mỗi máy biết đường nào mà trừ?
```

## Chốt: Tự đăng nhập từ khay: vé một lần hay lưu mật khẩu
```text
Bạn kể từng bước từ lúc bé bấm biểu tượng tới lúc web mở ra, cho cả hai cách.
Rồi thử ba kiểu phá: bé copy link gửi bạn, bé mở lại link cũ trong lịch sử trình duyệt,
bé tìm cách biến phiên của mình thành phiên của mẹ. Cách nào chặn được ở bước nào?
```

## Chốt: Chống sửa chính sách: HMAC hay chữ ký số
```text
Đã có HTTPS rồi thì ký thêm chính sách để chống chuyện gì?
Giả sử bé mở được file chính sách lưu trên máy và sửa 90 phút thành 900 phút: với HMAC và với chữ ký số,
agent phát hiện ra sao? Nếu bé lấy được luôn khóa nằm trên máy thì cách nào còn đứng được?
```

## Hỏi về gửi trùng
```text
Máy bé gửi 50 sự kiện, server lưu xong nhưng mạng đứt trước khi trả lời. Có mạng lại, máy bé gửi lại đúng 50 cái đó.
Làm sao mẹ không thấy con dùng máy gấp đôi? Chỉ mình chỗ code xử lý và test chứng minh.
```

## Hỏi về tự đăng nhập và ghim chứng chỉ
```text
Kể lại từng bước từ lúc bé bấm khay tới lúc web hiện tên bé, vé được tạo ở đâu và hủy lúc nào.
Rồi giả sử có người dựng một server giả trong cùng Wi-Fi, agent nhận ra bằng cách nào và nó làm gì tiếp theo?
```

## Chốt một quyết định
```text
Mình chọn ___.
Lý do của mình: ___.
Cái mình chấp nhận mất là ___.
Bạn thử bẻ lại lý do này bằng một tình huống cụ thể. Nếu nó vẫn đứng được thì ghi vào QUYET_DINH.md
rồi qua câu tiếp theo.
```

## Bắt AI thử phá
```text
Thử giúp mình các tình huống xấu: dùng lại vé đã dùng, vé quá 60 giây, mã ghép đôi quá 10 phút,
chính sách bị sửa một ký tự, server có chứng chỉ khác, máy đã bị gỡ mà vẫn gửi dữ liệu, tắt server giữa chừng.
Mỗi cái nói rõ mong đợi, kết quả thật, có test chưa.
```

## Báo lỗi
```text
Mình bấm ___ trên web lúc ___ giờ, máy bé thì ___.
Đáng lẽ phải ___. Lúc đó mạng ___, server ___.
Bạn lần theo từng chặng xem tin nhắn tới được đâu rồi dừng, nói mình nghe rồi hãy sửa.
```

## Báo đã thử
```text
Mình thử như một gia đình thật:
- Ghép đôi bằng mã: ___.
- Khóa ngay: máy bé khóa sau ___ giây. +15 phút: có hiệu lực sau ___ giây.
- Đổi hạn mức trên web: máy bé nhận sau ___ giây.
- Bé xin thêm giờ, mẹ duyệt trên điện thoại: ___.
- Bấm khay tự đăng nhập: ___. Mở lại link cũ: ___.
- Ngắt mạng 3 phút rồi nối lại: ___.
Còn màn hình nào đang hiện chữ DỮ LIỆU GIẢ không?
```

## Kể lại để AI chấm
```text
Mình thử kể lại, bạn chấm nhé.
Khi bé mở trang bị chặn: đầu tiên ___, rồi ___, cuối cùng bé thấy ___.
Khi mẹ bấm "Khóa ngay": ___.
Mất mạng thì ___.
Chỗ nào sai hoặc thiếu cứ nói thẳng, rồi hỏi mình thêm 2 câu như thầy hỏi vấn đáp.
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
python tools/xuat_chat.py 05-ket-noi [số của phiên này]
```
