# OGK ghi dữ liệu gì

Bản cho trẻ đọc: [PRIVACY_CHO_TRE.md](PRIVACY_CHO_TRE.md).

OGK chỉ ghi thứ cần để đếm giờ, áp luật và cho ba mẹ con cái cùng xem lại. Trường nào không nói được dùng để làm gì thì không có trong database. Dữ liệu nằm trên máy chạy server của gia đình, không gửi cho bên thứ ba.

**Người xem** trong các bảng dưới: *phụ huynh* là người tạo tài khoản của trẻ, *trẻ* là chính trẻ đó. Phụ huynh khác và quản trị web không xem được dữ liệu của trẻ. Người giữ máy chạy server, có cả database lẫn khóa trong `.env`, thì về kỹ thuật đọc được hết. Vì vậy server nên do chính gia đình giữ.

## 1. Sự kiện sử dụng, đúng 7 trường
| Trường | Là gì | Mục đích | Giữ | Ai xem |
|---|---|---|---|---|
| `ts` | Lúc xảy ra | Tính số phút theo ngày, vẽ biểu đồ | 90 ngày | Phụ huynh, trẻ |
| `device_id` | Máy nào | Cộng giờ khi trẻ có nhiều máy | 90 ngày | Không hiện trong báo cáo |
| `child_id` | Của trẻ nào | Để đúng người xem đúng dữ liệu | 90 ngày | Không hiện trực tiếp |
| `type` | Một trong 9 loại: mở, đóng ứng dụng; hỏi tên miền; ứng dụng, tên miền bị chặn; cảnh báo; khóa máy; xin mở; được cộng giờ | Phân biệt dùng, bị chặn, bị khóa | 90 ngày | Phụ huynh, trẻ |
| `subject` *(mã hóa)* | Tên ứng dụng, hoặc tên miền cấp hai như `wikipedia.org` | 10 ứng dụng và trang dùng nhiều nhất | 90 ngày | Phụ huynh, trẻ |
| `duration_sec` | Số giây | Tính hạn mức | 90 ngày | Phụ huynh, trẻ |
| `policy_id` | Bộ luật của trẻ nào | Biết sự kiện thuộc bộ luật nào | 90 ngày | Không hiện trực tiếp |

## 2. Tài khoản và máy
| Dữ liệu | Mục đích | Giữ | Ai xem |
|---|---|---|---|
| Tên, email của phụ huynh *(mã hóa)* | Đăng nhập; cho trẻ biết ai đặt luật | Tới khi xóa database | Chính người đó; trẻ thấy tên; quản trị thấy tên, email và trạng thái khóa |
| Tên, tuổi, hình đại diện của trẻ *(tên mã hóa)* | Gọi đúng tên, phân biệt các con | Như trên | Phụ huynh, trẻ |
| **Email của trẻ** *(mã hóa)* | **Chỉ là tên đăng nhập.** OGK không gửi thư, nên không cần hộp thư có thật | Như trên | Phụ huynh, trẻ |
| Mật khẩu, mã khôi phục, mã ghép máy, mã phiên, bí mật của máy | Đăng nhập, ghép máy | Mã ghép 10 phút, phiên 12 giờ, còn lại theo tài khoản hoặc máy | Không ai. Chỉ lưu bản băm |
| Tên máy, tài khoản Windows của trẻ *(mã hóa)*, lần kết nối cuối, trạng thái, số giây đã dùng, phiên bản luật | Biết luật áp cho máy nào, máy có đang bật, đã khóa và nhận luật mới chưa | Gỡ máy là xóa, trừ lần kết nối cuối | Phụ huynh |
| Dấu vân của máy (SHA-256, không phải mã gốc) | Ghép lại đúng máy cũ thì thay bản ghép cũ; từ chối máy đã gỡ còn gọi về | Tới khi xóa database | Không ai |
| Số lần gõ sai mật khẩu, theo dấu vân email | Khóa 15 phút sau 5 lần sai | 1 ngày | Không ai |

## 3. Luật, yêu cầu và nhật ký
| Dữ liệu | Mục đích | Giữ | Ai xem |
|---|---|---|---|
| Hạn mức, lịch tuần, nhóm và trang bị chặn | Để áp luật | Tới khi phụ huynh đổi | Phụ huynh, trẻ |
| Danh sách ứng dụng: tên, tên tệp, mã SHA-256 | Đổi tên tệp vẫn nhận ra. Không ghi đường dẫn | Tới khi xóa database | Phụ huynh; trẻ thấy phần bị chặn |
| Yêu cầu của trẻ, lý do, câu trả lời *(mã hóa)* | Trẻ có tiếng nói và nhận được phản hồi | 90 ngày | Phụ huynh, trẻ |
| Nhiệm vụ thưởng giờ *(mã hóa)*, số phút, lúc giao, lúc xong | Trẻ biết việc cần làm, phụ huynh biết để thưởng | 90 ngày | Phụ huynh, trẻ |
| Khóa xác thực hai bước của phụ huynh *(mã hóa)* | Đăng nhập cần thêm mã trên điện thoại | Tới khi tắt | Không ai |
| Tin nhắn giữa phụ huynh và trẻ trong OGK *(mã hóa)*, lúc gửi, lúc xem | Hai bên nói chuyện mà không phải khóa máy. OGK không đọc tin nhắn ở ứng dụng khác | 90 ngày | Phụ huynh, trẻ |
| Ảnh, giọng nói hai bên tự gửi trong tin nhắn; ảnh trẻ nộp khi làm xong nhiệm vụ *(mã hóa)* | Trẻ kể chuyện và cho phụ huynh xem việc đã làm. Nơi chụp, máy chụp, giờ chụp ghi trong ảnh bị xóa trước khi lưu. Không bắt buộc | 90 ngày; nộp lại thì ảnh cũ bị xóa ngay | Phụ huynh, trẻ. Anh chị em và quản trị không mở được |
| Lịch sử đổi luật: ai, lúc nào, địa chỉ IP, giá trị cũ và mới *(giá trị mã hóa)* | Minh bạch hai chiều, phát hiện người lạ đổi luật | 90 ngày | Phụ huynh, trẻ |
| Số phút đã dùng và được cộng hôm nay | Xóa dữ liệu không thành cách để có thêm giờ | Hết ngày | Phụ huynh, trẻ |
| Lịch sử khóa, mở tài khoản phụ huynh | Quản trị phải chịu trách nhiệm việc mình làm | 90 ngày | Quản trị |

## 4. Trên máy của trẻ
| Dữ liệu | Mục đích | Giữ | Ai đọc |
|---|---|---|---|
| Bản sao luật, số giây đã dùng, danh sách vừa bị chặn | Mất mạng vẫn áp luật và vẫn giải thích được | Số giây: 3 ngày gần nhất; danh sách bị chặn: 90 ngày | Chỉ SYSTEM và quản trị Windows |
| Sự kiện chờ gửi | Gửi bù khi có mạng | Gửi xong là xóa, lâu nhất 90 ngày | Như trên |
| Token và khóa của máy (mã hóa bằng DPAPI) | Nói chuyện với server | Tới khi gỡ máy | Như trên |
| `ogk.log` | Tìm lỗi | Tới khi gỡ OGK | Như trên |

Tài khoản Windows khác dùng máy thì OGK không lọc và không ghi gì.

## 5. OGK không ghi
Địa chỉ trang đầy đủ, từ khóa tìm kiếm, tiêu đề cửa sổ, phím gõ, ảnh màn hình, tin nhắn và email ở ứng dụng khác, nội dung tài liệu, vị trí.

OGK không tự mở camera hay micro, và phụ huynh không bật từ xa được. Camera và micro chỉ mở trên trang web khi chính người dùng bấm "Chụp ảnh" hoặc "Ghi giọng nói", trình duyệt hỏi phép trước, xong là tắt.

Tên miền vẫn được hỏi máy chủ DNS sẵn có của mạng nhà, như khi chưa cài OGK. OGK không chuyển câu hỏi đó sang dịch vụ DNS nào khác.

## 6. Quyền của trẻ và phụ huynh
- **Biết và xem:** trẻ xem cùng số liệu với phụ huynh ở web của mình, gồm cả lịch sử đổi luật. Khay có mục "Ứng dụng này ghi nhận gì về em".
- **Đồng ý:** ghép máy phải có phụ huynh đọc và đánh dấu đồng ý. Server ghi lại lúc nào, từ IP nào.
- **Rút lại đồng ý:** bấm **Gỡ** ở "Con và máy", hoặc gỡ cài đặt. Máy ngừng ghi ở lần liên lạc tới.
- **Xóa:** nút "Xóa toàn bộ dữ liệu của con tôi" xóa lịch sử dùng máy, yêu cầu và ghép đôi trên server, rồi xóa bộ đệm trên máy khi máy có mạng. Còn giữ: tài khoản của trẻ, luật, lịch sử đổi luật, và số phút đã dùng tới hết ngày.
- **Mang dữ liệu đi:** tải báo cáo 7 ngày dạng CSV.
- **Tự xóa:** server xóa dữ liệu quá 90 ngày mỗi khi bật và mỗi 6 giờ.

## 7. Còn thiếu
- Chưa có nút xóa hẳn tài khoản phụ huynh hay tài khoản của trẻ. Muốn xóa hết thì tắt server và xóa thư mục `%LOCALAPPDATA%\OGKServer`.
- Lệnh `du-lieu-mau --lam-lai` và `--lich-su` giữ lại database cũ với tên `ogk-cu-*.db` chứ không xóa, người chạy phải tự xóa.

## 8. Căn cứ pháp luật
| Quy định | Thể hiện trong OGK |
|---|---|
| Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15, hiệu lực 01/01/2026: chỉ thu thập đúng phạm vi, mục đích; lưu trong thời gian phù hợp mục đích [1] | 7 trường, không có URL đầy đủ, tự xóa sau 90 ngày |
| Cùng luật: người đại diện theo pháp luật thay trẻ thực hiện quyền của chủ thể dữ liệu; ngừng xử lý khi rút lại đồng ý [1] | Phụ huynh đồng ý lúc ghép máy; gỡ máy là ngừng |
| Cùng luật: công bố đời sống riêng tư của trẻ từ đủ 07 tuổi phải có đồng ý của cả trẻ và người đại diện [1] | OGK không công bố cho ai ngoài phụ huynh và trẻ |
| Nghị định 356/2025/NĐ-CP, thay Nghị định 13/2023/NĐ-CP từ 01/01/2026 [2] | Đề bài dẫn Nghị định 13/2023. Nhóm giữ nguyên bước ghi nhận đồng ý mà đề yêu cầu |
| Luật Trẻ em 2016, Điều 21: quyền bí mật đời sống riêng tư; Điều 54: bảo vệ trẻ trên môi trường mạng [3] | Không đọc nội dung; miễn chặn Tổng đài 111 |

Nhóm đọc qua tài liệu giới thiệu và bài tóm tắt, chưa đối chiếu từng điều với bản công báo. Đây là bài tập môn học, không phải tư vấn pháp lý.

[1] [Tài liệu quán triệt Luật Bảo vệ dữ liệu cá nhân, Trường Đại học Tiền Giang](https://www.tgu.edu.vn/upload/files/Tailieu-gioithieu-LuatBaovedulieucanhan.pdf)
[2] [PwC Việt Nam: Quy định mới về bảo vệ dữ liệu cá nhân](https://www.pwc.com/vn/vn/publications/legal-news-brief/20260128-new-rules-personal-data-protection.html)
[3] [Luật Trẻ em số 102/2016/QH13](https://hoatieu.vn/phap-luat/luat-tre-em-so-102-2016-qh13-110797)
