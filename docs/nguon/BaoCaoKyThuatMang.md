# Báo cáo kỹ thuật mạng
Phụ lục M1 đến M6 của đồ án OGK (OpenGuard Kids), công cụ đồng hành quản lý việc dùng máy tính của trẻ em. Môn Mạng máy tính.

Số liệu đo ngày 24/12/2026 trên Windows 11 Enterprise LTSC (bản 26100), CPU Intel Core i7-8750H, RAM 8 GB; riêng M3 thử thêm ngày 29/12/2026. Số thô ở `docs/so-lieu/`.
## Tóm tắt
| Mục | Kết luận |
|---|---|
| M1 | Trang bị chặn được trả lời ngay trên máy, không gói nào ra mạng |
| M2 | Chọn DNS proxy cục bộ: chặn được trang HTTPS mà không phải giải mã, đổi lại không chặn được truy cập bằng địa chỉ IP |
| M3 | Phân tích 14 kỹ thuật, thử thật 13. Đổi DNS, DoT, DoH phổ biến, tắt dịch vụ, chỉnh giờ đều bị chặn. Truy cập bằng IP, proxy, Safe Mode và tài khoản khác là rủi ro được chấp nhận |
| M4 | OGK cộng thêm khoảng 0,5 ms cho mỗi câu hỏi DNS; đổi luật có hiệu lực với p95 là 197 ms |
| M5 | Agent bị giết thì lọc lại sau 1,58 đến 5,43 giây; mất mạng hay mất server vẫn lọc |
| M6 | Lùi đồng hồ 3 giờ không được thêm phút nào |

## M1. Sơ đồ luồng gói tin

### 1.1. Khi trẻ mở một trang
![Hình 1. Đường đi của câu hỏi DNS. Nhánh đỏ là trang bị chặn, nhánh xanh là trang được phép.](../anh/so-do-goi-tin.png)

1. **Trình duyệt** cần địa chỉ IP của `tiktok.com`, hỏi hàm phân giải tên của Windows.
2. **Stub resolver** (dịch vụ DNS Client của Windows) xem bộ nhớ đệm và tệp hosts. Không có thì gửi câu hỏi tới máy chủ DNS đã cấu hình. OGK đã đổi cấu hình này thành `127.0.0.1` và `::1`.
3. **DNS proxy** của dịch vụ `OGKAgent` nhận gói ở cổng 53, UDP hoặc TCP, và đọc tên miền trong câu hỏi.
4. **Tra danh sách**. Kết quả là chặn, cho qua, hoặc đổi sang SafeSearch.
5. **Phản hồi.** Bị chặn thì trả NXDOMAIN (mã 3, "không có tên này") ngay. Được phép thì hỏi tiếp máy chủ DNS sẵn có của mạng nhà rồi chuyển câu trả lời về, hạ TTL xuống tối đa 30 giây để đổi luật là có hiệu lực sớm.
6. **Giải thích.** Dịch vụ báo khay qua named pipe, khay hiện cửa sổ nói lý do và ai đặt luật; mở lại trang đó thì hiện khung nhắc.

Vì không có địa chỉ IP nên trình duyệt không mở kết nối TCP hay TLS nào tới trang bị chặn.

### 1.2. Thứ tự tra danh sách
| Thứ tự | Kiểm gì | Kết quả |
|---|---|---|
| 1 | Danh sách luôn mở: Tổng đài 111, công an, cứu hỏa, cấp cứu, cổng giáo dục | Cho qua, luật khác không chặn được |
| 2 | Tên miền dịch vụ DoH và tên canary `use-application-dns.net` | NXDOMAIN |
| 3 | Danh sách riêng do phụ huynh đặt, tính cả tên miền con | Theo phụ huynh |
| 4 | Bảng phân loại 224 mục, 6 nhóm | Theo luật của nhóm; nhóm hết giờ riêng thì chặn |
| 5 | Google, Bing, YouTube, DuckDuckGo | Cho qua, nhưng đổi sang tên SafeSearch |
| 6 | Không có trong bảng | Cho qua, có ghi lại |

### 1.3. Gói tin bắt được
Tệp `docs/so-lieu/goi_dns.pcap`, bắt trên Windows 11 bằng `tools/bat_goi_dns.py`. Công cụ này dùng raw socket của Windows ở hai chỗ: `127.0.0.1` và card mạng. Câu hỏi do công cụ gửi, không phải trình duyệt, nhưng đi đúng đường từ bước 3 trở đi.

![Hình 2. Ảnh chụp tcpdump 4.99.7 đọc lại tệp goi_dns.pcap. Lệnh cuối chỉ lọc hai gói của trang bị chặn.](../anh/tcpdump-dns.png)

Cùng các gói đó, tô màu theo nhánh: đỏ là bị chặn, xanh là được phép.

![Hình 3. Bảng các gói, do tools/tao_bao_cao.py dựng từ tệp pcap.](../anh/goi-dns.png)

- Gói 1 và 2: `tiktok.com` được trả lời NXDOMAIN sau 0,5 ms. Không có gói nào ra card mạng.
- Gói 3 đến 6: `vi.wikipedia.org` được hỏi tiếp tới `192.168.122.1`. Mã giao dịch đổi từ `0x1001` (4097) thành `0x6161` (24929), vì OGK sinh mã ngẫu nhiên cho mỗi lần hỏi tiếp, để khó giả câu trả lời.
- Gói 7 và 8: OGK tự hỏi một tên kiểm tra để biết proxy còn sống.

![Hình 4. Trang bị chặn trong phiên của trẻ: trình duyệt báo không tìm thấy, cửa sổ OGK nói lý do và ai đặt luật.](../anh/man-trang-bi-chan.jpg)

## M2. So sánh phương án chặn

| Tiêu chí | Tệp hosts | DNS proxy cục bộ | Proxy HTTP(S) | Bộ lọc WFP |
|---|---|---|---|---|
| **Độ chính xác** | Thấp. Phải ghi từng tên, không có ký tự đại diện nên sót tên miền con | Khá. Chặn cả tên miền con, nhưng không phân biệt hai trang trên cùng một tên miền | Cao nhất. Lọc được theo đường dẫn nếu giải mã HTTPS | Theo IP và cổng thì dễ chặn nhầm, vì nhiều trang chung một IP. Muốn theo tên phải tự đọc gói |
| **Chặn trang HTTPS** | Được, vì chặn trước khi kết nối | Được, vì chặn trước khi kết nối | Theo tên thì được (lệnh CONNECT). Theo đường dẫn phải cài CA riêng và giải mã | Được, chặn kết nối. Không thấy đường dẫn |
| **Chi phí hiện thực** | Rất thấp | Vừa. Phải viết phần đọc gói DNS, đổi và trả lại DNS của máy | Cao. Phải xử lý chứng chỉ, HTTP/2, ứng dụng ghim chứng chỉ | Rất cao. Lọc sâu cần driver nhân viết bằng C và ký số |
| **Khả năng bị vượt** | Dễ: DoH bỏ qua tệp hosts | Vượt được bằng DoH, VPN, IP trực tiếp. Hai cách đầu chặn bớt bằng tường lửa | Vượt được bằng ứng dụng không dùng proxy hệ thống, QUIC | Khó nhất, vì nằm trong nhân Windows |
| **Ảnh hưởng hiệu năng** | Gần như không, trừ khi tệp rất dài | Nhỏ: thêm khoảng 0,5 ms mỗi câu hỏi (đo ở M4) | Lớn nhất: mọi dữ liệu đi qua proxy | Nhỏ |

Cột DNS proxy dựa trên kết quả đo của nhóm. Ba cột còn lại dựa trên cách hoạt động của từng kỹ thuật, nhóm không cài và không đo.

**Vì sao chọn DNS proxy cục bộ**

1. **Hợp với nguyên tắc tối thiểu dữ liệu.** Proxy chỉ thấy tên miền. Proxy HTTPS giải mã sẽ thấy cả mật khẩu và tin nhắn của trẻ, trái với danh mục cấm của đề.
2. **Chặn được HTTPS** mà không cài CA lạ vào máy trẻ. CA đó mà lộ thì kẻ xấu giả được mọi trang web.
3. **Giải thích được.** Biết tên miền thì nói được lý do. WFP chặn theo IP thì chỉ biết một con số.
4. **Làm được SafeSearch** bằng bản ghi DNS, đúng cách đề yêu cầu.

**Phương án phụ:** Windows Firewall (bản thân nó chạy trên WFP) với 4 luật chỉ áp cho tài khoản của trẻ, để bịt đường hỏi thẳng DNS bên ngoài.

**Nhược điểm chấp nhận:** không lọc được theo đường dẫn, không chặn được truy cập bằng IP, và cả máy phụ thuộc vào OGK để phân giải tên (xem M5).

## M3. Phân tích đường vòng
Đề yêu cầu tối thiểu 7 kỹ thuật. Bảng dưới có 14, trong đó 13 kỹ thuật đã thử thật.

Các phép thử chạy bằng quyền của tài khoản trẻ (`Be`, không phải quản trị) trên Windows 11. Riêng kỹ thuật 12 và 14 chạy bằng tài khoản khác.

| # | Kỹ thuật | Kết quả thử thật | Đối phó hoặc lý do chấp nhận |
|---|---|---|---|
| 1 | **Đổi DNS thủ công** sang 8.8.8.8 | Windows từ chối | Cần quyền quản trị. Nếu vẫn bị đổi, dịch vụ xem lại vài giây một lần và đặt lại |
| 2 | **Hỏi thẳng DNS ngoài** bằng chương trình (8.8.8.8, 1.1.1.1) | Bị chặn, cả UDP và TCP | Luật tường lửa cổng 53 |
| 3 | **DNS-over-TLS** | Bị chặn | Luật tường lửa cổng 853 |
| 4 | **DNS-over-HTTPS** (Cloudflare, Google, Quad9) | Bị chặn. Edge để DoH tự động thì quay về DNS của máy; để bắt buộc thì không trang nào mở được | Chặn 26 địa chỉ IP, chặn tên miền DoH, tên canary cho Firefox. **Máy chủ DoH lạ thì không chặn được.** Nên khóa thêm bằng chính sách trình duyệt, xem `CAI_AGENT.md`. |
| 5 | **Vào bằng địa chỉ IP** | Lách được: nối được cổng 443 của Facebook | Chấp nhận rủi ro. Trình duyệt báo sai chứng chỉ và phần lớn trang không chạy. Chặn theo IP sẽ chặn nhầm trang dùng chung IP |
| 6 | **Kết thúc tiến trình**, dừng dịch vụ | Windows từ chối | Dịch vụ chạy quyền SYSTEM |
| 7 | **Tắt khay** | Khay mở lại sau 3,4 giây | Mỗi lần tắt ghi một dòng nhật ký. Tắt đủ nhanh ba lần liền thì OGK tự dừng, vì đề cấm chạy ẩn |
| 8 | **Xóa luật tường lửa, sửa tệp hosts, sửa tệp của OGK** | Windows từ chối | Cần quyền quản trị |
| 9 | **Chỉnh đồng hồ** | Windows từ chối | Cần quyền quản trị. Có quyền thì vẫn không thêm giờ, xem M6 |
| 10 | **Đổi tên tệp ứng dụng** bị chặn | Notepad đổi tên vẫn bị nhận ra và tắt | So mã SHA-256, không chỉ tên |
| 11 | **VPN, proxy công cộng** | Lách được: đi thẳng thì `tiktok.com` bị chặn, đi qua một proxy HTTP thì mở được (mã 200). VPN cùng nguyên lý, chưa đo riêng | Chấp nhận rủi ro. Phụ huynh chặn ứng dụng VPN theo SHA-256. Bản dạng tiện ích trình duyệt thì khóa bằng chính sách trình duyệt |
| 12 | **Safe Mode** | Lách được: Windows không cho dịch vụ chạy ("This service cannot be started in Safe Mode"), DNS đã được trả lại lúc tắt máy nên mọi trang đều mở được | Chấp nhận rủi ro. Phụ huynh đặt chính sách Windows không cho tài khoản thường đăng nhập ở Safe Mode. OGK không tự ghi mình vào Safe Mode, để phụ huynh còn đường sửa máy |
| 13 | **Khởi động từ USB** | Chưa đo. Windows trên máy không chạy thì OGK cũng không chạy | Phụ huynh đặt mật khẩu BIOS, tắt khởi động từ USB, bật BitLocker |
| 14 | **Tài khoản Windows khác** | Không bị lọc: khi `Be` rời máy, tài khoản khác mở được `tiktok.com` và nối được 8.8.8.8 cổng 53 | Chấp nhận rủi ro, vì OGK chỉ áp cho tài khoản của trẻ để không ghi dữ liệu của ba mẹ. Phụ huynh đặt mật khẩu cho các tài khoản kia |

**Nhận xét.** Đường lách nào cần quyền quản trị thì đều đóng, với điều kiện trẻ dùng tài khoản thường. Đường còn mở là những thứ nằm ngoài DNS (IP trực tiếp, VPN) hoặc ngoài Windows đang chạy (Safe Mode, USB). Nhóm không dùng kỹ thuật giống mã độc để bịt các đường này, vì đề cấm.

![Hình 5. Edge để DoH tự động: tiktok.com vẫn bị chặn.](../anh/doh-tu-dong-tiktok-bi-chan.png)

## M4. Đo hiệu năng

### 4.1. Cách đo
| Phép đo | Cách làm | Số mẫu |
|---|---|---|
| Độ trễ DNS | Gửi cùng câu hỏi A thẳng tới DNS gốc của mạng, và qua OGK. Tên đã có trong bộ nhớ của DNS gốc, nên hiệu số là phần OGK cộng thêm | 200 mỗi bên, 120 cho trang bị chặn |
| CPU, RAM | `psutil` đọc tiến trình mỗi 0,5 giây, tính theo phần trăm của cả máy. Cao điểm là 50 câu hỏi DNS mỗi giây cùng nhiều cửa sổ lý do | 60 mỗi lúc |
| Đổi luật | Từ lúc gửi form trên web tới lúc DNS proxy trả lời theo luật mới | 30 |

Công cụ: `tools/do_hieu_nang.py`, `tools/do_doi_luat.py`.

### 4.2. Kết quả
| Độ trễ DNS | p50 | p95 |
|---|---|---|
| Không qua OGK | 0,37 ms | 0,47 ms |
| Qua OGK, trang được phép | 0,86 ms | 1,06 ms |
| Qua OGK, trang bị chặn | 0,36 ms | 0,43 ms |

![Hình 6. Độ trễ DNS, vẽ từ docs/so-lieu/dns.csv. Chấm mờ là từng mẫu, chấm đậm là p50, vạch đứng là p95.](../anh/bieu-do-dns.png)

| Tiến trình | Lúc | CPU trung bình | CPU p95 | RAM lớn nhất |
|---|---|---|---|---|
| Dịch vụ | rảnh | 0,47% | 1,55% | 49,5 MB |
| Dịch vụ | cao điểm | 2,13% | 4,67% | 49,5 MB |
| Khay | rảnh | 0,31% | 0,81% | 60,7 MB |
| Khay | cao điểm | 2,09% | 11,86% | 77,8 MB |

| Từ web tới máy trẻ | p50 | p95 | Lớn nhất | Đề yêu cầu |
|---|---|---|---|---|
| Chặn hoặc bỏ chặn một trang | 160 ms | 197 ms | 312 ms | 60 giây |

### 4.3. Đọc số liệu cho đúng
- Trang bị chặn trả lời nhanh hơn trang được phép vì không phải hỏi tiếp ra ngoài.
- Máy chủ và máy trẻ chạy trên cùng một máy tính khi đo, nên độ trễ đổi luật qua LAN hay Internet sẽ lớn hơn.
- Đo ở các lúc khác nhau, p50 qua OGK dao động từ 0,86 đến 1,30 ms tùy lúc máy bận hay rảnh.
- Màn hình của trẻ đang khóa khi đo CPU và RAM.

## M5. Khả năng chịu lỗi
| Kịch bản | Hành vi mong đợi | Hành vi thực tế | Thời gian phục hồi |
|---|---|---|---|
| **Mất mạng** 20 giây (3 lần) | Vẫn áp luật đã lưu, có mạng thì tự hồi phục | Trang cấm vẫn bị chặn cả 3 lần | Mở được trang thường sau 0,55 đến 0,60 giây |
| **Server ngừng** (3 lần) | Máy trẻ vẫn lọc, server lên thì tự nối | Trang cấm vẫn chặn, trang thường vẫn mở | Nối lại sau 5,07 đến 9,19 giây |
| **Agent bị giết** (5 lần) | Windows chạy lại dịch vụ, bộ lọc trở lại | Đúng như mong đợi. Trong lúc chờ không mở được trang mới | 1,58 đến 5,43 giây |

### 5.1. Vì sao chịu được
- **Luật nằm trên máy trẻ** trong SQLite, có chữ ký HMAC, nên không cần server để quyết định.
- **Sự kiện xếp hàng chờ.** Mỗi lô có khóa chống trùng, ghi xuống đĩa trước khi gửi. Đứt giữa chừng thì gửi lại đúng lô đó, server nhận ra và không ghi hai lần.
- **Nối lại tăng dần:** sau 1, 2, 4... tối đa 30 giây, để server vừa sống lại không bị dồn dập.
- **Agent chết trong khi DNS trỏ về nó** thì máy tạm không phân giải được tên. Windows chạy lại dịch vụ theo cấu hình Service Recovery.

### 5.2. Mất liên lạc nhiều ngày
Luật cũ vẫn áp mãi (fail-closed), vì nếu ngắt mạng là hết luật thì trẻ chỉ cần rút dây. Riêng lệnh "Khóa ngay" tự gỡ sau 7 ngày, để server hỏng không khóa máy của trẻ mãi mãi. Ngược lại, khi phần quyết định trong DNS proxy gặp lỗi lập trình thì proxy cho qua (fail-open), vì mất mạng cả máy tệ hơn lọt một trang.

### 5.3. Lúc tắt máy
Lúc tắt máy, Windows từ chối lệnh trả DNS về như cũ. Bật lại thì OGK chạy nên không ảnh hưởng: đo được dịch vụ chạy sau 13 giây, khay hiện sau 21 giây. Nhưng nếu OGK không chạy được nữa thì máy mất phân giải tên cho tới khi chạy `tools\khoi_phuc_dns.bat`.

## M6. Đồng bộ thời gian

### 6.1. Cơ chế
| Thành phần | Dùng để | Vì sao không bị lừa |
|---|---|---|
| **Đồng hồ đơn điệu** (`time.monotonic`) | Đếm số giây đã dùng | Chỉ tăng, chỉnh giờ Windows không làm nó đổi |
| **Giờ server**, mỗi nhịp tim 60 giây | Biết hôm nay là ngày nào, có trong lịch không | Trẻ không chỉnh được giờ của server |
| **Giờ tin cậy** = giờ server lần cuối + số giây đơn điệu đã trôi | Dùng giữa hai nhịp tim và lúc mất mạng | Không đọc đồng hồ Windows khi dịch vụ đang chạy |
| **Ngưỡng 60 giây** | Đồng hồ Windows lệch thêm quá 60 giây so với dự tính thì ghi nhật ký | Lệch nhỏ do Windows tự đồng bộ thì không báo nhầm |

Đồng hồ đơn điệu về 0 khi khởi động lại máy, nên giờ tin cậy và số giây đã dùng được ghi xuống đĩa mỗi 5 giây. Lúc khởi động mà mất mạng, OGK lấy mốc **muộn hơn** giữa giờ đã ghi và giờ Windows, nên lùi giờ lúc tắt máy cũng vô ích.

Hai nhịp đếm cách nhau quá 5 giây thì coi là máy vừa ngủ, khoảng đó không tính. Không chạm chuột phím quá 5 phút thì ngừng đếm.

### 6.2. Kết quả thử
| Phép thử | Kết quả |
|---|---|
| **Lùi đúng 3 giờ** (22:00 thành 19:00), có mạng | Đã dùng vẫn 102 phút, còn lại vẫn 48 phút, kể cả sau khi khởi động lại dịch vụ. Nhật ký ghi `22:00 24/12 -> 19:00 24/12` |
| Tiến sang ngày hôm sau, khởi động lại dịch vụ | Số phút đã dùng hôm nay không bị xóa, có ghi nhật ký |
| Lùi lại một ngày | Cửa sổ khay đứng im, vì thư viện Tk hẹn giờ theo đồng hồ máy. Dịch vụ phát hiện và mở khay mới sau 32 giây |
| Chỉnh giờ lúc mất mạng | Đạt trong test tự động |

![Hình 7. Nhật ký trên web của phụ huynh: dòng đầu là lần lùi đồng hồ 3 giờ.](../anh/web-lui-dong-ho-3-gio-va-go-cai-dat.png)

### 6.3. Trường hợp đặc biệt
Trẻ ngắt mạng, tắt máy, chỉnh giờ trong BIOS tới ngày khác rồi bật lại thì được tính là ngày mới. Khi có mạng, giờ và số phút được sửa đúng, và việc chỉnh giờ hiện trong nhật ký. Phụ huynh có thể đặt mật khẩu BIOS.
