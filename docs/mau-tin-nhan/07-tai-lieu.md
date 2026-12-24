# Tài liệu

Làm ở: Linux hoặc máy ảo; thử README trên snapshot "máy sạch". Mở `claude`, gõ `/memory` thấy `AGENTS.md` rồi bắt đầu.

Prompt gửi được luôn, muốn đổi ý nào thì sửa. Chỗ `___` là điều chỉ mình biết: lý do mình chọn và thứ mình thấy tận mắt.

## Mở đầu
```text
Sản phẩm xong rồi, giờ viết tài liệu nộp. Nguyên tắc: chỉ viết những gì có trong code, QUYET_DINH.md và số đo thật.
Bạn đối chiếu mục 8 của đề, lập danh sách file phải nộp, cái nào có rồi, cái nào thiếu.
Làm README trước, vì mình cần thời gian cài thử trên máy sạch, rồi tới PRIVACY, THREATMODEL, phụ lục M1-M6, báo cáo chính.
```

## README
```text
Viết README cho một người chưa biết gì về đồ án, dùng Windows mới cài, chỉ có 15 phút.
Mỗi bước một lệnh chép được, kèm dòng "thấy ___ là đúng". Có tài khoản demo, cách gỡ, và cách lấy lại mạng nếu lỗi.
Viết xong bạn tự đi qua từng bước xem có bước nào ngầm hiểu mà chưa viết ra không.
```

## Quyền riêng tư
```text
PRIVACY.md lấy từ đúng các cột trong database, không viết theo trí nhớ. Mỗi trường: để làm gì, giữ bao lâu, ai xem được.
Trường nào không giải thích được mục đích thì báo mình để bỏ khỏi database.
Nhớ email của bé, danh sách ứng dụng gửi lên và việc tên miền được chuyển tiếp tới DNS của mạng.
Thêm một trang cho bé đọc, câu ngắn, dễ hiểu.
```

## Mối đe dọa
```text
Lập bảng STRIDE từ 8 mối đe dọa trở lên, lấy từ những lần thử phá thật mình đã làm, có hai kịch bản bắt buộc:
bé là người tấn công, và sản phẩm bị dùng để theo dõi lén người lớn.
Mỗi dòng ghi cách chống nằm ở file nào. Cái nào chưa chống được thì ghi là rủi ro còn lại.
```

## Báo cáo
```text
Lên dàn ý báo cáo 20-30 trang, mỗi mục ghi lấy dữ liệu từ đâu, chỗ nào cần ảnh hoặc sơ đồ. Mình duyệt dàn ý rồi mới viết.
Phần lý do chọn kiến trúc phải theo đúng lời mình đã chốt trong QUYET_DINH.md.
Phần phân công thì để trống, mình tự điền.
```

## Soi lỗi báo cáo
```text
Đọc lại báo cáo như người chấm khó tính: câu nào nói quá so với code, số nào không có file số thô, chỗ nào hai tài liệu nói khác nhau?
Rồi liệt kê 10 câu thầy dễ hỏi mình nhất, chưa đưa đáp án, để mình tự trả lời trước.
```

## Nhờ sửa
```text
Trong file ___, đoạn nói về ___, mình thấy ___ (khác code / khó hiểu / thiếu).
Theo mình hiểu thì ___. Bạn kiểm lại với code, ai đúng thì sửa theo người đó, chỉ sửa đoạn này.
```

## Báo đã cài thử
```text
Mình cài theo README trên máy sạch, mất ___ phút.
Kẹt ở bước ___: README viết ___ nhưng mình thấy ___.
Bước ___ mình phải tự đoán. Bạn sửa README, rồi mình thử lại từ đầu.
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
python tools/xuat_chat.py 07-tai-lieu [số của phiên này]
```
