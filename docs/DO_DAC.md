# Số liệu đo (phiên 6)

Đo ngày 24/12/2026 trong máy ảo Windows 11 Enterprise LTSC (bản 26100), 4 nhân ảo của i7-8750H, 7,9 GB RAM. DNS gốc của mạng là 192.168.122.1.
Số thô nằm ở `docs/so-lieu/`. Mục nào ghi CHƯA ĐO thì chưa có số.

## Bộ tên miền (F2)
Bộ thử: `tests/bo_ten_mien.csv`. Lệnh: `python -m tools.do_ten_mien --goc 192.168.122.1 --ra ten_mien.csv` (quyền quản trị).

| Nhóm | Mong đợi | Đạt |
| :-- | :-- | :-- |
| Mạng xã hội (30), điểm cuối DoH (10), mô phỏng (10) | chặn | 50/50 |
| Giáo dục | mở | 20/20 |
| Giải trí phù hợp lứa tuổi | mở | 10/10 |
| Trò chơi trực tuyến | mở (An đang được phép) | 7/7 |

- Cách kết luận: hỏi cùng một tên qua OGK và hỏi thẳng DNS gốc. OGK trả "không có tên này" còn DNS gốc trả khác thì mới là OGK chặn. Tên mô phỏng vốn không có thật, nên dựa vào nhật ký chặn của agent.
- `www.hust.edu.vn` ở bản đầu của bộ thử đã đổi thành `hust.edu.vn`, vì DNS gốc cũng không có tên này.
- Giới hạn: phần lớn tên phải chặn đã nằm trong bảng phân loại `phan_loai.csv`. Con số này cho biết bộ lọc chạy đúng, không cho biết bảng phân loại phủ được bao nhiêu trang ngoài đời.

## M4: Hiệu năng
Lệnh: `python -m tools.do_hieu_nang --goc 192.168.122.1 --ra thu_muc`.

| Độ trễ DNS | Số mẫu | p50 | p95 |
| :-- | --: | --: | --: |
| Không qua OGK | 200 | 0,53 ms | 0,98 ms |
| Qua OGK | 200 | 1,30 ms | 2,06 ms |
| Trang bị chặn | 120 | 0,51 ms | 0,76 ms |

| Tiến trình | Lúc | CPU trung bình | CPU p95 | RAM lớn nhất |
| :-- | :-- | --: | --: | --: |
| Dịch vụ | rảnh | 0,48% | 1,59% | 49,9 MB |
| Dịch vụ | cao điểm (50 câu hỏi DNS mỗi giây) | 1,23% | 3,12% | 49,8 MB |
| Khay | rảnh | 0,31% | 0,81% | CHƯA ĐO LẠI |
| Khay | cao điểm | 0,26% | 0,78% | CHƯA ĐO LẠI |

- Mỗi phép đo CPU, RAM có 60 mẫu, cách nhau 0,5 giây. CPU tính theo phần trăm của cả máy. Lúc đo, màn hình của bé đang khóa.
- RAM của khay đo được 157,3 MB, là số của bản có lỗi giữ bộ nhớ (mỗi cửa sổ thêm khoảng 2,3 MB). Lỗi đã sửa: 60 cửa sổ liên tiếp trong một tiến trình thử thì đứng yên ở 37 MB. Phải đo lại trên bản mới.
- Độ trễ áp dụng luật từ web tới máy bé: CHƯA ĐO đủ 30 mẫu.

## Còn CHƯA ĐO
Sai số đếm giờ so với đồng hồ bấm tay, M1 (ảnh Wireshark), M3, M5, M6.
