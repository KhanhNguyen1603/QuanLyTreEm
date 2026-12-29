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

## M1: Gói DNS bắt được
Tệp `docs/so-lieu/goi_dns.pcap`, mở bằng Wireshark. Lệnh: `python -m tools.bat_goi_dns --ip <IP máy bé> --ra goi_dns.pcap` (quyền quản trị).

- Trang bị chặn (`tiktok.com`): trình duyệt hỏi 127.0.0.1:53, OGK trả ngay "không có tên này". Không có gói nào ra khỏi máy.
- Trang được phép (`vi.wikipedia.org`): hỏi 127.0.0.1:53, OGK hỏi tiếp 192.168.122.1:53, nhận trả lời rồi chuyển lại.
- Ảnh chụp tcpdump đọc tệp này: `anh/tcpdump-dns.png`. Lệnh: `tcpdump -nn -r goi_dns.pcap`.

## SafeSearch và DoH trong Edge thật (F2)
Edge 159 chạy bằng tài khoản Be, ở chế độ không hiện cửa sổ (headless) vì màn hình đang khóa.

| Thử | Kết quả | Ảnh trong `anh/` |
| :-- | :-- | :-- |
| Google | Báo đang lọc và không đổi được. DNS của `www.google.com` trùng `forcesafesearch.google.com` | `safesearch-google.png` |
| Bing | Báo bắt buộc lọc. Trang ghi lý do là "quốc gia hoặc khu vực", chưa so với lúc tắt OGK nên không chắc là nhờ OGK. DNS trùng `strict.bing.com` | `safesearch-bing.png` |
| YouTube | "DNS restrictions are on, Moderate" cho cả 5 tên miền | `safesearch-youtube.png` |
| DoH tự động (Cloudflare) | Edge quay về DNS của máy: TikTok bị chặn, Wikipedia mở được | `doh-tu-dong-*.png` |
| DoH bắt buộc (Cloudflare) | Không trang nào mở được, kể cả Wikipedia. Bé không lách được, muốn vào mạng lại thì tắt DoH | `doh-bat-buoc-khong-trang-nao-mo.png` |

- Trang kiểm tra của YouTube bản **tiếng Việt** luôn ghi "đang tắt", kể cả khi đang bật. Phải mở trình duyệt bằng tiếng Anh mới thấy đúng.
- DoH được bật bằng cách ghi vào tệp cấu hình của Edge, không bấm tay trong trang cài đặt.

## M3: Các cách lách, chạy bằng quyền của Be
| Cách lách | Kết quả thử thật |
| :-- | :-- |
| Đổi DNS thủ công | Windows từ chối, cần quyền quản trị |
| Hỏi thẳng DNS ngoài (8.8.8.8, 1.1.1.1, DNS gốc) cổng 53 | Bị tường lửa chặn, cả UDP lẫn TCP |
| DNS-over-TLS (1.1.1.1, 8.8.8.8) cổng 853 | Bị tường lửa chặn |
| DNS-over-HTTPS (Cloudflare, Google, Quad9) | Bị tường lửa chặn. Máy chủ DoH lạ không nằm trong danh sách thì không chặn được |
| Dừng dịch vụ, giết tiến trình dịch vụ | Windows từ chối |
| Tắt khay | Dịch vụ mở khay mới sau 3,4 giây |
| Xóa luật tường lửa, sửa tệp hosts, sửa tệp của OGK | Windows từ chối |
| Chỉnh đồng hồ | Windows từ chối |
| Vào trang cấm bằng địa chỉ IP | **LÁCH ĐƯỢC**: nối được máy chủ của Facebook qua cổng 443. Bộ lọc chỉ xem câu hỏi DNS. Trình duyệt sẽ báo sai chứng chỉ và phần lớn trang không chạy, nhưng chương trình tự viết thì vào được |
| Proxy HTTP (29/12) | **LÁCH ĐƯỢC**. VPN chưa đo riêng |
| Safe Mode (29/12) | **LÁCH ĐƯỢC** |
| USB khởi động | CHƯA THỬ |
| Tài khoản Windows khác (29/12, ngắt phiên của Be rồi thử bằng tài khoản quản trị qua SSH) | **Không bị lọc**, đúng thiết kế: `tiktok.com`, `facebook.com` phân giải được; nối được 8.8.8.8:53 và 1.1.1.1:853 |

## M4: Hiệu năng
Lệnh: `python -m tools.do_hieu_nang` (trong máy ảo) và `python -m tools.do_doi_luat` (trên máy chạy server).

| Độ trễ DNS | Số mẫu | p50 | p95 |
| :-- | --: | --: | --: |
| Không qua OGK | 200 | 0,37 ms | 0,47 ms |
| Qua OGK | 200 | 0,86 ms | 1,06 ms |
| Trang bị chặn | 120 | 0,36 ms | 0,43 ms |

| Tiến trình | Lúc | CPU trung bình | CPU p95 | RAM lớn nhất |
| :-- | :-- | --: | --: | --: |
| Dịch vụ | rảnh | 0,47% | 1,55% | 49,5 MB |
| Dịch vụ | cao điểm (50 câu hỏi DNS mỗi giây) | 2,13% | 4,67% | 49,5 MB |
| Khay | rảnh | 0,31% | 0,81% | 60,7 MB |
| Khay | cao điểm, bật nhiều cửa sổ lý do | 2,09% | 11,86% | 77,8 MB |

| Từ lúc bấm trên web tới lúc máy bé áp luật | Số mẫu | p50 | p95 | Lớn nhất |
| :-- | --: | --: | --: | --: |
| Chặn hoặc bỏ chặn một trang | 30 | 160 ms | 197 ms | 312 ms |

- CPU, RAM: 60 mẫu mỗi lúc, cách nhau 0,5 giây, tính theo phần trăm của cả máy. Màn hình của bé đang khóa khi đo.
- Độ trễ DNS đo với tên mà DNS gốc đã nhớ sẵn, nên cho biết phần OGK cộng thêm, không phải thời gian mở trang ngoài đời.
- Server và máy ảo nằm trên cùng một máy thật, nối qua SSH. Qua mạng LAN hay Internet thì độ trễ đổi luật sẽ lớn hơn.
- Claude Code chạy trên máy Linux chứa máy ảo, không chạy trong Windows. Đề yêu cầu tắt khi đo, nên số cuối cùng cho báo cáo cần đo lại lúc không có Claude Code.
- Các lần đo trước cho p50 qua OGK từ 0,88 đến 1,30 ms, tùy lúc máy Linux bận hay rảnh.

## M5: Ba kịch bản lỗi
| Kịch bản | Mong đợi | Thực tế |
| :-- | :-- | :-- |
| Agent bị giết (5 lần) | Tự sống lại, bộ lọc trở lại | 1,58 đến 5,43 giây thì chặn lại được và mạng dùng lại được. Trong lúc đó không mở được trang nào mới |
| Mất mạng 20 giây (3 lần) | Vẫn chặn, có mạng thì tự hồi phục | Trang cấm vẫn bị chặn cả 3 lần. Mở được trang thường sau 0,55 đến 0,60 giây, tính từ khi lệnh bật card mạng chạy xong |
| Server ngừng (3 lần) | Máy bé vẫn lọc, server lên thì tự nối | Trang cấm vẫn chặn, trang thường vẫn mở. Nối lại sau 5,07 đến 9,19 giây, tính từ khi server sẵn sàng |

- Khởi động lại Windows: dịch vụ chạy 13 giây sau khi máy lên, khay hiện sau 21 giây, số phút đã dùng giữ nguyên.
- Giới hạn: lúc tắt máy, Windows từ chối lệnh trả DNS về như cũ. Bật máy thì OGK chạy lại nên không ảnh hưởng. Nếu OGK không chạy được thì máy mất mạng cho tới khi chạy `tools\khoi_phuc_dns.bat`.

## M6: Chỉnh đồng hồ
- Bằng quyền quản trị, chỉnh đồng hồ sang ngày hôm sau rồi khởi động lại dịch vụ: số phút đã dùng của hôm nay không bị xóa, có dòng `clock` trong nhật ký kiểm toán ở cả hai lần chỉnh.
- Lùi đồng hồ lại một ngày làm các cửa sổ của khay đứng im, vì thư viện Tk hẹn giờ theo đồng hồ máy. Dịch vụ phát hiện và mở khay mới sau 32 giây.
- **Lùi đúng 3 giờ** (22:00 thành 19:00, 24/12, có mạng): số phút đã dùng giữ 102, còn lại giữ 48, cả sau khi khởi động lại dịch vụ. Web ghi `22:00 24/12 -> 19:00 24/12`. Lúc thử, màn hình của Be đang khóa nên đồng hồ đếm không chạy. Ảnh: `anh/web-lui-dong-ho-3-gio-va-go-cai-dat.png`.
- Chưa thử chỉnh đồng hồ trong lúc mất mạng.

## Sai số đếm giờ (F1), 29/12
Lệnh: `python -m tools.do_dem_gio --phut 60 --ra dem_gio.csv`, chạy trên Windows 11. Bộ điều phối thật chạy theo đồng hồ thật, phiên của bé là giả lập. Giữa buổi có một đoạn khóa màn hình và một đoạn rời máy.

| Chạy | Dùng thật | OGK đếm | Lệch lớn nhất |
| :-- | --: | --: | --: |
| 60 phút | 3420,0 giây | 3420 giây | dưới 0,1 giây |
| 10 phút (chạy cùng lúc với bộ test) | 480 giây | 479 giây | 1 giây |

Đối chiếu với đồng hồ hệ thống. Đo bằng đồng hồ bấm tay: CHƯA ĐO.

## Khóa khi vào máy lúc ngoài giờ (F1), 29/12
Phiên thật của Be trên Windows 11: ngắt phiên rồi nối lại ra màn hình lúc ngoài giờ, đo từ lúc màn hình mở tới lúc khóa. Số thô: `so-lieu/khoa_ngoai_gio.csv`.

- 20/20 lần dưới 5 giây, nhanh nhất 2,71, chậm nhất 4,28 giây.
- Trước đó bản cũ đo được 5,48 giây, bản sửa lần một có 1 trong 10 lần 5,33 giây, nên đã siết hạn thêm một giây.

## Thử thêm trên Windows thật, 29/12
- Notepad đổi tên thành `game.exe` bị tắt sau 0,96 giây, có cửa sổ giải thích.
- `nslookup`: `www.google.com` ra `forcesafesearch.google.com`, `www.bing.com` ra `strict.bing.com`, `tiktok.com` không có tên.
- Proxy HTTP: Be đi thẳng thì `tiktok.com` bị chặn, đi qua proxy thì mã 200. **Lách được.**
- Safe Mode with Networking: OGKAgent không chạy, DNS là của mạng nhà, mọi trang mở được. **Lách được.**

## Kết quả test tự động, 29/12
- Windows 11: 508 đạt, gồm 396 phần chung và 112 phần cửa sổ chạy trong phiên của tài khoản Be. Bảng ở `so-lieu/ket_qua_test_windows.txt`, ảnh `anh/ket-qua-test-windows.png` dựng từ tệp đó.

## Còn CHƯA ĐO
Giới hạn giờ theo nhóm với một trò chơi thật trên Windows: CHƯA THỬ TRÊN WINDOWS.

Sai số đếm giờ so với đồng hồ bấm tay (tối đa 30 giây mỗi giờ), các dòng CHƯA THỬ ở M3.
