# Kiểm thử và đo M1 tới M6

Làm ở: Máy ảo; tắt Claude Code khi đo CPU và RAM. Mở `claude`, gõ `/memory` thấy `AGENTS.md` rồi bắt đầu.

Prompt gửi được luôn, muốn đổi ý nào thì sửa. Chỗ `___` là điều chỉ mình biết: lý do mình chọn và thứ mình thấy tận mắt.

## Mở đầu
```text
Giờ mình cần bằng chứng là hệ thống chạy đúng, lấy số liệu cho phụ lục M1 tới M6.
Bạn lập bảng: mỗi mục cần đo hay thử gì, cái nào script tự chạy, cái nào mình phải tự tay làm, cần bao nhiêu mẫu.
Script lưu số thô ra file để ai cũng tính lại được. Số nào chưa đo thì để CHƯA ĐO, đừng điền số ước lượng.
Làm phần tự động trước, rồi hướng dẫn mình phần tự tay.
```

## Bộ kiểm thử
```text
Rà lại toàn bộ test: đã đủ 15 unit test và 5 kịch bản tích hợp chưa, mỗi test chứng minh yêu cầu nào của đề?
Test nào chỉ để cho đủ số thì bỏ hoặc viết lại. Rồi cố tình làm hỏng code ở 3 chỗ quan trọng xem test có báo đỏ không.
```

## M1: gói tin DNS
```text
Hướng dẫn mình bắt gói DNS bằng Wireshark lúc bé mở trang bị chặn và lúc mở trang bình thường:
chọn card mạng nào, gõ bộ lọc gì, nhìn dòng nào. Mình tự chụp.
Xong bạn giải thích từng trường trong ảnh của mình và vẽ sơ đồ đường đi khớp với ảnh.
```

## M3: các đường lách
```text
Mình muốn thử thật các cách lách trong đề: đổi DNS, DoH, DoT, VPN hoặc proxy, vào bằng IP, Safe Mode, USB,
tài khoản Windows khác, tắt tiến trình. Cái nào thử được trong máy ảo, cái nào nguy hiểm hoặc không thử được?
Với từng cái, chỉ mình cách thử, rồi mình báo kết quả để bạn ghi. Lách được thì ghi là lách được.
```

## M4: hiệu năng
```text
Giải thích p50 và p95 bằng ví dụ độ trễ DNS của mình, sao không lấy trung bình cho gọn?
Rồi viết script đo: CPU và RAM lúc rảnh và lúc bận, độ trễ DNS có và không có agent, độ trễ từ lúc đổi luật tới lúc áp dụng,
mỗi thứ ít nhất 30 mẫu. Mình sẽ tắt Claude Code khi đo CPU và RAM, nên script phải chạy một mình được.
DNS có bộ nhớ đệm, bạn xử lý sao để số đo không bị đẹp giả?
```

## Khi số liệu lạ
```text
Số ___ ra ___, mình thấy lạ vì ___.
Bạn kiểm lại cách đo và số thô trước. Đo sai thì đo lại, còn nếu đúng là hệ thống chậm thì cứ ghi vậy và giải thích.
```

## Báo kết quả phần tự làm
```text
Mình làm xong:
- Wireshark: ảnh ở ___, mình thấy truy vấn ___ và phản hồi ___.
- Đếm giờ so với đồng hồ bấm tay: chạy ___ phút, lệch ___ giây.
- Các đường lách: đổi DNS ___, DoH ___, IP ___, tài khoản khác ___, Safe Mode ___, tắt tiến trình ___, VPN ___.
- Mất mạng, tắt server, tắt agent: hồi phục sau ___, ___, ___.
Mục nào chưa đủ bằng chứng để đưa vào báo cáo?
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
python tools/xuat_chat.py 06-kiem-thu [số của phiên này]
```
