# Hoàn thiện agent

Làm ở: Máy ảo, PowerShell mở bằng Run as administrator. Mở `claude`, gõ `/memory` thấy `AGENTS.md` rồi bắt đầu.

Prompt gửi được luôn, muốn đổi ý nào thì sửa. Chỗ `___` là điều chỉ mình biết: lý do mình chọn và thứ mình thấy tận mắt.

## Mở đầu
```text
Khung agent chạy rồi, giờ làm cho đủ chức năng. Mình muốn chia thành ba phần:
1. Thời gian: hạn mức ngày, lịch tuần, cảnh báo 10, 5, 1 phút, 60 giây lưu bài, khóa máy, chống lùi đồng hồ.
2. Ứng dụng: chặn theo tên và mã SHA-256, hiện cửa sổ giải thích.
3. Web: danh sách 6 nhóm từ 200 mục, SafeSearch, chặn DoH và đổi DNS thủ công.
Phần nào cũng phải có cách thử nhanh, mình không ngồi chờ 90 phút được.
Bắt đầu bằng việc giải thích agent đếm giờ kiểu gì.
```

## Hỏi về đếm giờ
```text
Bé bật máy lúc 19:00, dùng 20 phút, bỏ đi ăn 30 phút không tắt máy, quay lại dùng 10 phút, gập máy ngủ tới 21:00
rồi dùng thêm 5 phút. Agent tính bao nhiêu phút? Kể từng đoạn, đoạn nào được tính, đoạn nào không, dựa vào đâu.
Nếu giữa chừng bé lùi đồng hồ 3 giờ thì con số đó có đổi không?
```

## Hỏi về ân hạn
```text
Đề vừa đòi ngoài giờ là khóa trong 5 giây, vừa đòi cho bé 60 giây lưu bài. Lịch cho tới 21:00 thì 60 giây đó là
20:59 tới 21:00 hay 21:00 tới 21:01? Mỗi cách thì máy khóa lúc mấy giờ, có đạt tiêu chí của đề không?
Còn khi mẹ bấm "Khóa ngay" thì có cho 60 giây không?
```

## Hỏi về tên miền chưa phân loại
```text
Bé mở một trang tra từ điển chưa có trong danh sách của mình. Ba cách cho qua, chặn, cho qua và báo mẹ thì bé gặp gì?
Một trang bình thường còn tải thêm ảnh và script từ nhiều tên miền khác, chặn hết thứ lạ thì trang đó còn đọc được không?
```

## Hỏi về chặn ứng dụng
```text
Bé đổi tên game.exe thành baitap.exe thì agent nhận ra bằng gì? Bé cập nhật game hoặc sửa một byte trong file thì
còn nhận ra không? Có khi nào agent tắt nhầm chương trình của Windows không, mình chặn chuyện đó ở đâu?
```

## Chốt: "+15 phút" và "Mở khóa" thắng luật nào
```text
Lịch chỉ cho dùng tới 21:00, bé còn 0 phút. Lúc 21:05 mẹ bấm "+15 phút". Máy mở tới mấy giờ?
Nếu mẹ bấm "Mở khóa" thay vì "+15 phút" thì sao? Mình không muốn vừa mở 5 giây lại khóa,
nhưng cũng không muốn một lần bấm là mở cả đêm.
```

## Chốt: Ứng dụng lạ
```text
Bé tải một game mới chưa có trong danh sách nào. Ba cách cho chạy, chặn, cho chạy và báo mẹ thì tối đó
xảy ra chuyện gì? Nếu chọn chặn hết thứ lạ thì có làm hỏng chương trình của Windows hay phần mềm học không?
```

## Bắt AI thử phá
```text
Đóng vai bé 11 tuổi rành máy tính và rất muốn chơi thêm. Thử lùi đồng hồ, đổi múi giờ, khởi động lại máy,
đổi tên ứng dụng, bật DNS an toàn trong Chrome, đổi DNS sang 8.8.8.8.
Lập bảng: cách lách, kết quả thật, cách đối phó hoặc lý do chấp nhận. Đây là dữ liệu cho phần M3 nên đừng tô hồng.
```

## Báo lỗi
```text
Mình đang ở tài khoản ___, hạn mức đặt ___, vừa làm: ___.
Mình thấy: ___ lúc ___ giờ. Đáng lẽ phải thấy: ___.
Bạn xem nhật ký của agent quanh lúc đó, nói nguyên nhân rồi hãy sửa.
```

## Báo đã thử
```text
Mình thử ở tài khoản Be:
- Hạn mức 3 phút: cảnh báo hiện lúc ___, khóa sau ___ phút ___ giây.
- Ngoài khung giờ: khóa sau ___ giây.
- Để yên quá 5 phút: giờ còn lại ___.
- Lùi đồng hồ 3 giờ: giờ còn lại từ ___ thành ___.
- Đổi tên ứng dụng bị chặn: ___.
- Tìm kiếm trên Google để xem SafeSearch: ___.
- Đổi DNS sang 8.8.8.8: ___. Bật DNS an toàn trong Chrome: ___.
Kết quả nào chưa đạt tiêu chí của đề thì chỉ ra giúp mình.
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
python tools/xuat_chat.py 04-agent-day-du [số của phiên này]
```
