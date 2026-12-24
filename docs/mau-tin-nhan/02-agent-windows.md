# Agent chạy thật trên Windows

Làm ở: Máy ảo, PowerShell mở bằng Run as administrator. Mở `claude`, gõ `/memory` thấy `AGENTS.md` rồi bắt đầu.

Prompt gửi được luôn, muốn đổi ý nào thì sửa. Chỗ `___` là điều chỉ mình biết: lý do mình chọn và thứ mình thấy tận mắt.

## Mở đầu
```text
Giao diện xong rồi, giờ mình muốn thấy nó chạy thật trên Windows, dù chỉ là bản mỏng nhất.
Mình đang ở máy ảo, tài khoản quản trị, terminal có quyền quản trị. Tài khoản của bé tên Be, là tài khoản thường.
Bạn kiểm lại mấy điều đó trước, kiểm cả cổng 53 có ai chiếm chưa.
Rồi làm theo thứ tự: dịch vụ OGKAgent và khay; chặn một tên miền thử và hiện cửa sổ lý do; khóa màn hình.
Trước lúc đụng tới DNS, dừng lại nhắc mình cách khôi phục mạng, vì mất mạng là bạn cũng mất kết nối.
```

## Hỏi vì sao agent có hai phần
```text
Mình chưa hiểu sao agent phải tách thành dịch vụ và khay. Nếu gộp làm một chương trình chạy bằng
tài khoản của bé thì cụ thể cái gì hỏng? Còn nếu gộp thành một dịch vụ chạy quyền SYSTEM thì cái gì hỏng?
```

## Chốt: Khóa máy: khóa của Windows hay màn hình phủ
```text
Lấy tình huống 21:00 hết giờ, bé đang chơi game toàn màn hình. Với từng cách, bé nhìn thấy gì?
Bé thử Ctrl+Alt+Del, Alt+Tab, Task Manager thì cách nào bị vượt?
Mẹ bấm "Mở khóa" từ điện thoại thì với mỗi cách bé phải làm gì để dùng lại máy?
```

## Chốt: Dịch vụ và khay nói chuyện: named pipe hay HTTP nội bộ
```text
Giả sử bé biết chút lập trình, viết một chương trình giả làm khay rồi gửi cho dịch vụ câu "cộng 60 phút".
Với named pipe và với HTTP nội bộ thì chuyện gì xảy ra, chặn bằng cách nào?
Dù chọn cách nào thì dịch vụ có nên nghe lời khay những việc như cộng giờ không?
```

## Chốt: Bé tắt khay
```text
Đề bắt agent tự dừng nếu không hiện được biểu tượng. Vậy bé cứ vào Task Manager tắt khay là thoát kiểm soát à?
Bạn kể theo từng giây: khay bị tắt, dịch vụ phát hiện lúc nào, mở lại mấy lần, lúc đó máy có khóa không,
khi nào thì chịu dừng. Rồi so với cách dừng ngay lập tức.
```

## Hỏi cho rõ về DNS
```text
Mình muốn hiểu DNS trước khi bạn viết proxy. Bé gõ tiktok.com vào Chrome: máy hỏi ai, hỏi cái gì, nhận lại cái gì?
Sao mình lại trỏ DNS về 127.0.0.1? Trang được phép thì proxy lấy câu trả lời ở đâu?
Bạn cho mình một lệnh nslookup để tự thấy sự khác nhau trước và sau khi có proxy.
```

## Hỏi về lọc web theo người dùng
```text
DNS là của cả máy, mà mình chỉ muốn lọc cho bé. Khi mẹ đăng nhập tài khoản của mẹ trên cùng máy đó thì có bị chặn không?
So hai cách: lọc cả máy, và chỉ lọc khi bé đang ngồi trước máy. Lúc chuyển qua lại hai tài khoản thì sao?
```

## Bắt AI thử phá
```text
Giờ bạn đóng vai bé muốn lách. Với bản hiện tại, thử giúp mình: tắt khay trong Task Manager, dừng dịch vụ,
đổi DNS sang 8.8.8.8, gõ thẳng địa chỉ IP. Cái nào lách được, cái nào không?
Ghi đúng kết quả thật để sau này đưa vào phần M3, cái nào chưa chặn được thì nói thẳng.
```

## Báo lỗi
```text
Bị lỗi rồi. Mình đang ở tài khoản ___, vừa làm: ___.
Mình thấy: ___. Đáng lẽ phải thấy: ___.
Trước đó thì vẫn chạy/chưa chạy lần nào.
Bạn nói 2-3 nguyên nhân có thể và cách kiểm từng cái, tìm ra đúng nguyên nhân rồi mới sửa.
```

## Báo đã thử
```text
Mình Switch user qua Be và thử rồi:
- Khay và thông báo khởi động: ___.
- Mở trang bị chặn: ___. Cửa sổ lý do hiện sau khoảng ___ giây. Tên miền con: ___.
- Mở trang thường: ___.
- Tắt khay trong Task Manager: ___.
- Lệnh khóa màn hình: ___.
- Quay lại tài khoản quản trị, dừng dịch vụ: mạng ___.
Chỗ nào khác với bạn dự đoán thì giải thích giúp mình.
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
python tools/xuat_chat.py 02-agent-windows [số của phiên này]
```
