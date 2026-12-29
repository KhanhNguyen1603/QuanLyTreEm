# Đối chiếu sản phẩm với đề bài

Lập ngày 25/12/2026 theo `docs/QuanLyMayTinhTreEm.md`. Cập nhật ngày 29/12/2026 sau khi sửa code và chạy lại toàn bộ test trên Windows 11. Số đo lấy từ `DO_DAC.md`. **Chờ sinh viên rà.**

| Tình trạng | Nghĩa là | Số mục |
|---|---|---|
| Đủ | Làm đúng yêu cầu | 44 |
| Đủ, có hạn chế | Làm rồi, nhưng có giới hạn hoặc chỗ chưa thử, cần biết để trả lời thầy | 39 |
| **Lệch** | Có làm nhưng khác lời đề | 2 |
| **Chưa đủ** | Còn thiếu một phần, phải làm tiếp | 4 |
| **Thiếu** | Chưa có | 1 |
| Không làm | Mục không bắt buộc, có nêu lý do | 1 |

Tổng cộng 91 mục. Đề (cả bản `.docx`) không có mục 3 và mục 7, và F1 nhắc "demo D1" mà không định nghĩa: nên hỏi thầy có thiếu trang không.

## Phải xử lý trước khi nộp
- **Lệch** (Hình thức chung): Nhóm 02 sinh viên
- **Chưa đủ** (Mục 1): LO3 Phân tích đường vòng, nêu giới hạn
- **Lệch** (Mục 2): NT2 Chỉ thu thập siêu dữ liệu sử dụng
- **Chưa đủ** (Mục 6): M3 Từ 7 đường vòng, có kết quả thử thật
- **Chưa đủ** (Mục 8): `BaoCao.docx` 20–30 trang, có phân công và phần trăm
- **Thiếu** (Mục 8): `demo/video.mp4` 5–7 phút, tiếng Việt
- **Chưa đủ** (Mục 8): `README.md`: cài trong 15 phút trên máy sạch

## Hình thức chung (đầu đề)
| Đề yêu cầu | Đúng, đủ chưa | Lệch hoặc hạn chế | Nằm ở |
|---|---|---|---|
| Nhóm 02 sinh viên | **Lệch** | Báo cáo và kịch bản video ghi 4 người. Cần hỏi thầy | `docs/nguon/BaoCao.md` |
| Agent chạy Windows 10/11 x64 | Đủ, có hạn chế | Mới thử trên Windows 11, chưa thử Windows 10 | `agent/` |
| Python 3.11+, FastAPI, SQLite, SQLAlchemy, Uvicorn, pywin32, psutil | Đủ |  | `server/requirements.txt`, `agent/requirements.txt` |

## Mục 1. Mục tiêu học tập
| Đề yêu cầu | Đúng, đủ chưa | Lệch hoặc hạn chế | Nằm ở |
|---|---|---|---|
| LO1 Kiến trúc agent, server, web và đặc tả giao thức | Đủ |  | `docs/GIAO_THUC.md`, báo cáo chương 3 |
| LO2 Kiểm soát ở tầng DNS và tầng tiến trình | Đủ |  | `agent/dns_proxy.py`, `agent/dieu_phoi.py` |
| LO3 Phân tích đường vòng, nêu giới hạn | **Chưa đủ** | Còn 4 cách đề nêu tên chưa thử thật, xem M3 | M3 |
| LO4 Xác thực, mã hóa, phân quyền, kiểm toán, tối thiểu dữ liệu | Đủ, có hạn chế | Ảnh và giọng nói trong tin nhắn dễ bị hỏi về tối thiểu dữ liệu, xem NT2 | `docs/THREATMODEL.md` |
| LO5 Đưa pháp luật Việt Nam vào quyết định trong code | Đủ, có hạn chế | Đọc qua tài liệu giới thiệu, chưa đối chiếu bản công báo | Báo cáo mục 5.4, `docs/PRIVACY.md` mục 8 |
| LO6 Đo lường, kiểm thử, bảo vệ được lựa chọn | Đủ, có hạn chế | Còn phép đo giờ bằng đồng hồ bấm tay. Nhiều quyết định vẫn ghi "AI tạm chọn" | `docs/DO_DAC.md`, `docs/QUYET_DINH.md` |

## Mục 2. Sáu nguyên tắc và danh mục cấm
| Đề yêu cầu | Đúng, đủ chưa | Lệch hoặc hạn chế | Nằm ở |
|---|---|---|---|
| NT1 Biểu tượng khay luôn hiện, thông báo khi khởi động | Đủ | Ba lần liền không hiện được thì agent tự dừng | `agent/khay/`, `_trong_khay` |
| NT1 Màn hình "Ứng dụng này ghi nhận gì về em" | Đủ | Đã thêm dòng tin nhắn, ảnh, giọng nói | `CO_GHI` trong `agent/khay/noi_dung.py` |
| NT2 Chỉ thu thập siêu dữ liệu sử dụng | **Lệch** | Phần theo dõi thì đúng: không URL, tiêu đề cửa sổ, phím gõ, ảnh màn hình. Nhưng nhóm thêm tin nhắn, ảnh, giọng nói do người dùng tự gửi, đề không yêu cầu | `server/tep.py`, Q35, Q40 |
| NT3 "Xin thêm giờ", "Em nghĩ trang này bị chặn nhầm", có phản hồi | Đủ | Mất mạng thì lưu lại, có mạng mới gửi | `agent/khay/cua_so_be.py`, `be_yeu_cau.html` |
| NT4 Khi chặn phải nói lý do và ai đặt luật | Đủ, có hạn chế | Trình duyệt vẫn ghi "không tìm thấy trang", lý do nằm ở cửa sổ OGK. OGK phải đoán trang nào do trẻ tự mở | `_bao_chan_trang`, cửa sổ `BiChan` |
| NT5 Trẻ xem cùng báo cáo và nhật ký đổi luật | Đủ | Hai bên dùng chung hàm tính | `_bao_cao.html`, `be_luat.html` |
| NT6 Luôn mở trang trường học, 111, cứu hộ | Đủ, có hạn chế | Có 9 tên miền, thiếu trường ở nhiều tỉnh. `tongdai111.vn` chờ sinh viên mở thử | `LUON_MO` trong `server/mac_dinh.py` |
| NT6 Khóa máy không chặn gọi khẩn cấp | Đủ | Dùng màn hình khóa của Windows, không tự vẽ | `khoa_man_hinh` |
| Cấm đọc tin nhắn, email, tài liệu | Đủ | OGK không đọc tin nhắn ở ứng dụng khác |  |
| Cấm ẩn tiến trình, rootkit, chống gỡ kiểu mã độc | Đủ |  | `docs/THREATMODEL.md` mục 3 |
| Cấm gửi dữ liệu cho bên thứ ba | Đủ | Font và thư viện web để trong dự án | `dashboard/static/` |
| Cấm thử trên trẻ thật hoặc máy người khác khi chưa đồng ý | Đủ, có hạn chế | Theo tài liệu thì đúng. Máy dùng quay video cần chủ máy đồng ý | `docs/KICH_BAN_VIDEO.md` |

## Mục 4. Kiến trúc và giao thức
| Đề yêu cầu | Đúng, đủ chưa | Lệch hoặc hạn chế | Nằm ở |
|---|---|---|---|
| Dịch vụ chạy LocalSystem, tự chạy lại khi bị tắt | Đủ | Đo được 1,58 đến 5,43 giây | `tools/cai_agent.py` |
| Khay chạy quyền người dùng, nói chuyện qua named pipe hoặc HTTP cục bộ | Đủ | Chọn named pipe | `agent/ong.py` |
| Server: TLS, SQLite WAL, phân trang, giới hạn tần suất | Đủ |  | `server/co_so.py`, `server/gioi_han.py` |
| Web Jinja2 + HTMX hoặc React, dùng được trên điện thoại | Đủ, có hạn chế | Mới xem ở khổ 390 × 844 trên trình duyệt, chưa thử điện thoại thật | `dashboard/` |
| Kho cục bộ trong ProgramData, chỉ SYSTEM và Administrators ghi được | Đủ | Trẻ cũng không đọc được | `agent/kho_may.py`, `tools/cai_agent.py` |
| Ghép đôi: mã 8 ký tự, 10 phút, fingerprint, device_id, cặp token, ghi nhận đồng ý | Đủ, có hạn chế | Lần đầu phải so dấu vân CA bằng mắt | `server/kho_thiet_bi.py` |
| Nhịp tim 60 giây: trạng thái, quota, phiên bản luật | Đủ |  | `agent/ket_noi.py` |
| Lệnh khẩn qua WebSocket dưới 5 giây | Đủ, có hạn chế | Test tự động đạt. Trên Windows đo Khóa ngay một lần: 1,7 giây | `server/api_may.py` |
| Ngoại tuyến: vẫn áp luật, đếm giờ, gửi bù không trùng | Đủ | Khóa chống trùng đặt ở lô gửi | `lay_lo` trong `agent/kho_may.py` |
| Hết hạn sau N ngày: chọn fail-open hay fail-closed | Đủ, có hạn chế | Giữ luật cũ mãi, "Khóa ngay" tự gỡ sau 7 ngày. Q7 còn là AI tạm chọn, sinh viên phải chốt và hiểu lý do | `HAN_LIEN_LAC` |

## F1. Thời gian sử dụng
| Đề yêu cầu | Đúng, đủ chưa | Lệch hoặc hạn chế | Nằm ở |
|---|---|---|---|
| BẮT BUỘC: hạn mức ngày thường và cuối tuần | Đủ | Quota 3 phút khóa đúng hạn trong test tự động | `agent/tinh_toan/luat_gio.py` |
| BẮT BUỘC: lịch 7 × 48, ngoài giờ khóa trong 5 giây | Đủ, có hạn chế | Đang dùng mà tới giờ: 20:30:01. Vừa đăng nhập ngoài giờ: khóa trong 5 giây từ lúc màn hình nền hiện, đạt trong test tự động, chưa bấm giờ bằng tay. Khay lên chậm thì lần đầu khóa trước, lần sau mới thấy lý do | `_ep_khoa` trong `agent/dieu_phoi.py` |
| BẮT BUỘC: đếm giờ thực, sai số tối đa ±30 giây mỗi giờ | Đủ, có hạn chế | Đo tự động trên Windows 11: 10 phút lệch 1 giây. Chưa đo 60 phút bằng đồng hồ bấm tay. Năm phút rảnh đầu tiên vẫn tính giờ (Q21) | `agent/tinh_toan/thoi_gian.py` |
| BẮT BUỘC: cảnh báo 10, 5, 1 phút và ân hạn 60 giây | Đủ | Ân hạn là phút cuối, nằm trước lúc khóa | `BaoGio` |
| BẮT BUỘC: lùi đồng hồ 3 giờ không được thêm giờ, có ghi nhận | Đủ, có hạn chế | Đạt khi có mạng. Lúc mất mạng chưa thử trên Windows. Ghi ở nhật ký kiểm toán, vì 9 loại sự kiện không có loại này | `DongHoTin` |
| NÊN CÓ: ngân sách theo nhóm ứng dụng | Đủ, có hạn chế | Chưa thử với trò chơi thật trên Windows. Chơi trên web không bị trừ phút của nhóm | `DemNhom` |
| CÓ THÌ TỐT: thưởng giờ khi xong nhiệm vụ | Đủ | Có nộp ảnh, trang tự cập nhật, thưởng rồi vẫn xem lại được ảnh | `bao_xong`, `cham_nhiem_vu` |

## F2. Lọc ứng dụng và website
| Đề yêu cầu | Đúng, đủ chưa | Lệch hoặc hạn chế | Nằm ở |
|---|---|---|---|
| BẮT BUỘC: chặn ứng dụng theo tên và SHA-256 | Đủ, có hạn chế | Đổi tên vẫn nhận ra. Vừa sửa nội dung tệp vừa đổi tên thì lọt | `agent/tinh_toan/ung_dung.py` |
| BẮT BUỘC: tắt tiến trình và hiện lý do | Đủ |  | `soat_ung_dung` |
| BẮT BUỘC: DNS proxy 127.0.0.1:53, chặn từ 95% trên 50 tên miền, 0 nhầm trên 20 | Đủ, có hạn chế | Đạt 50/50 và 0/20. Phần lớn tên đã có sẵn trong bảng, nên không nói lên độ phủ ngoài đời | `agent/dns_proxy.py`, `docs/so-lieu/ten_mien.csv` |
| BẮT BUỘC: 6 nhóm, từ 200 mục, mặc định cho trẻ 6–11 tuổi | Đủ, có hạn chế | Có 224 mục, do AI xếp, chưa có người rà. Nhóm "không phù hợp" chỉ có tên giả lập | `agent/tinh_toan/phan_loai.csv` |
| BẮT BUỘC: SafeSearch bằng DNS, kiểm bằng nslookup và trình duyệt | Đủ, có hạn chế | Google, YouTube đạt. Bing đang lọc nhưng chưa chắc nhờ OGK | `docs/DO_DAC.md` |
| NÊN CÓ: đối phó DNS-over-HTTPS | Đủ, có hạn chế | Đã thử trên Edge, chưa thử Chrome như đề ghi. Máy chủ DoH lạ thì không chặn được | `agent/tuong_lua.py` |
| NÊN CÓ: chặn đổi DNS thủ công | Đủ | Đổi sang 8.8.8.8 bị từ chối. Hỏi thẳng cổng 53 bị tường lửa chặn | `agent/dns_may.py` |
| CÓ THÌ TỐT: proxy HTTP/HTTPS hoặc WFP | Không làm | Proxy phải giải mã cả mật khẩu và tin nhắn; WFP lọc sâu cần viết driver | M2 |
| Dữ liệu thử an toàn, không có tên miền người lớn | Đủ | Tên mô phỏng dùng đuôi `.example` | `tests/bo_ten_mien.csv` |

## F3. Ghi nhận và báo cáo
| Đề yêu cầu | Đúng, đủ chưa | Lệch hoặc hạn chế | Nằm ở |
|---|---|---|---|
| BẮT BUỘC: sự kiện đúng 7 trường, 9 loại | Đủ | Bớt giờ được ghi bằng `override_granted` với số giây âm | `events` trong `server/bang.py` |
| BẮT BUỘC: `subject` là tên ứng dụng hoặc tên miền cấp hai | Đủ | `locked` để trống; `quota_warning` của nhóm ghi tên ứng dụng đang dùng | `_bao_gio`, `_dem_cua_nhom` |
| BẮT BUỘC: biểu đồ ngày và tuần, top 10 ứng dụng, top 10 tên miền, số lần chặn, yêu cầu | Đủ | Tên miền đếm theo lượt hỏi DNS, không phải số phút | `_bao_cao.html` |
| BẮT BUỘC: màn hình "Hôm nay em đã dùng gì" | Đủ |  | `be_hom_nay.html` |
| BẮT BUỘC: giữ 90 ngày, tự xóa | Đủ | Server và máy trẻ đều xóa mỗi 6 giờ | `don_cu` |
| BẮT BUỘC: nút xóa toàn bộ dữ liệu, cả server và agent | Đủ, có hạn chế | Máy đang mất mạng thì có mạng lại mới xóa. Giữ tài khoản, luật, nhật ký và số phút đã dùng hôm nay (Q15) | `xoa_du_lieu`, `quen_het` |
| BẮT BUỘC: PRIVACY.md dạng bảng | Đủ |  | `docs/PRIVACY.md` |
| NÊN CÓ: báo cáo tuần PDF hoặc CSV | Đủ | Chọn CSV | `bao_cao_csv` |
| CÓ THÌ TỐT: nghỉ mắt 20-20-20 | Đủ | Chỉ nhắc, không khóa | `_nhac_nghi_mat` |

## F4. Cấu hình từ xa
| Đề yêu cầu | Đúng, đủ chưa | Lệch hoặc hạn chế | Nằm ở |
|---|---|---|---|
| BẮT BUỘC: 1 phụ huynh : n trẻ : m thiết bị | Đủ, có hạn chế | Mỗi máy chỉ gắn với một trẻ | `server/bang.py` |
| BẮT BUỘC: đổi luật trong 60 giây, lệnh khẩn trong 5 giây | Đủ, có hạn chế | Đổi luật: p95 197 ms, nhưng server và máy ảo cùng một máy thật. Chưa đo qua mạng LAN thật | `docs/so-lieu/doi_luat.csv` |
| BẮT BUỘC: luật có phiên bản và HMAC hoặc chữ ký | Đủ | Từ chối cả bản cũ hơn | `mo_goi`, `ap_luat` |
| BẮT BUỘC: nhật ký ai, lúc nào, IP, giá trị cũ và mới; trẻ xem được | Đủ, có hạn chế | Giao và bỏ nhiệm vụ cũng đã vào nhật ký. Nhật ký xóa sau 90 ngày (Q20) | `_nhat_ky` trong `server/kho.py` |
| NÊN CÓ: gỡ cài đặt bằng mật khẩu phụ huynh, có ghi lại | Đủ, có hạn chế | Có quyền quản trị Windows thì gỡ được bằng `--mat-server` | `tools/cai_agent.py` |
| CÓ THÌ TỐT: tạm nghỉ 2 giờ, có ghi log | Đủ |  | `tam_nghi` |

## F5. Bảo mật và quyền riêng tư
| Đề yêu cầu | Đúng, đủ chưa | Lệch hoặc hạn chế | Nằm ở |
|---|---|---|---|
| Argon2id, từ 10 ký tự, khóa 15 phút sau 5 lần sai, giới hạn theo IP | Đủ, có hạn chế | Trẻ cố ý gõ sai thì khóa được mẹ 15 phút (Q18) | `server/mat_ma.py`, `_thu` |
| Điểm cộng: TOTP hai yếu tố | Đủ, có hạn chế | Chưa quét mã bằng điện thoại thật | `server/totp.py` |
| Cookie HttpOnly, Secure, SameSite=Lax; 12 giờ; hủy phiên ở server; CSRF | Đủ |  | `server/app.py` |
| TLS 1.2+, agent ghim chứng chỉ | Đủ, có hạn chế | Ghim CA của server, không ghim từng chứng chỉ | `MayChu` trong `agent/ket_noi.py` |
| Token 15 phút, refresh token, thu hồi khi gỡ máy | Đủ | Gỡ là có hiệu lực ngay | `server/kho_thiet_bi.py` |
| AES-GCM cho trường nhạy cảm, khóa từ biến môi trường hoặc DPAPI, băm bí mật thiết bị | Đủ, có hạn chế | Thời gian, số phút, IP không mã hóa. Mất cả `.env` thì đọc được hết | `server/mat_ma.py`, `may_windows.py` |
| Ba vai trò, kiểm quyền sở hữu ở truy vấn | Đủ | Có test đổi số id | `tests/test_bao_mat.py` |
| Tài khoản trẻ không thuộc Administrators, ACL thư mục | Đủ | Trình cài từ chối tài khoản quản trị | `_tai_khoan_be` |
| STRIDE từ 8 mối đe dọa, có hai kịch bản bắt buộc | Đủ | Có 17 mối đe dọa | `docs/THREATMODEL.md` |
| Không có chế độ ẩn; nêu phạm vi sử dụng hợp pháp | Đủ | Web nhận con từ 3 đến 15 tuổi, khớp tài liệu ghi dưới 16 | `them_con` trong `server/kho.py` |

## Mục 6. Báo cáo kỹ thuật M1–M6
| Đề yêu cầu | Đúng, đủ chưa | Lệch hoặc hạn chế | Nằm ở |
|---|---|---|---|
| M1 Sơ đồ gói tin, ảnh Wireshark hoặc tcpdump | Đủ, có hạn chế | Câu hỏi DNS trong ảnh do công cụ gửi, không phải trình duyệt | Phụ lục M1 |
| M2 So sánh 4 phương án theo 5 tiêu chí | Đủ, có hạn chế | Ba phương án kia dựa trên lý thuyết, nhóm không cài và đo | Phụ lục M2 |
| M3 Từ 7 đường vòng, có kết quả thử thật | **Chưa đủ** | Đã thử 10 cách, nhưng trong 9 cách đề nêu tên mới thử 5. Còn VPN, Safe Mode, USB, tài khoản Windows khác | Phụ lục M3 |
| M4 CPU, RAM, DNS p50/p95, độ trễ chính sách, từ 30 mẫu | Đủ, có hạn chế | Đo ngày 24/12, sau đó agent đã thay đổi. Lúc đo màn hình của trẻ đang khóa | Phụ lục M4, `docs/so-lieu/` |
| M5 Ba kịch bản lỗi | Đủ | Mỗi kịch bản thử 3 đến 5 lần | Phụ lục M5 |
| M6 Chống chỉnh đồng hồ, đối chiếu giờ server, ngưỡng | Đủ, có hạn chế | Mất mạng rồi chỉnh giờ trong BIOS thì được tính sang ngày mới, tới khi có mạng | Phụ lục M6 |

## Mục 8. Sản phẩm phải nộp
| Đề yêu cầu | Đúng, đủ chưa | Lệch hoặc hạn chế | Nằm ở |
|---|---|---|---|
| `/agent`: mã nguồn, requirements, hướng dẫn cài, chạy trên Windows sạch | Đủ, có hạn chế | Chưa thử trên máy chưa có Python | `docs/CAI_AGENT.md` |
| `/server`: FastAPI, migration, seed, tài khoản demo trong README | Đủ, có hạn chế | README có email, còn mật khẩu sinh ngẫu nhiên và in ra lúc chạy | `server/migrations/`, `README.md` |
| `/dashboard`: web phụ huynh và màn hình cho trẻ | Đủ, có hạn chế | Chưa thử điện thoại thật | `dashboard/` |
| `/tests`: từ 15 unit test và 5 kịch bản tích hợp, kèm ảnh | Đủ | Windows 11 ngày 29/12: 508 đạt (396 phần chung, 112 phần cửa sổ) | `tests/`, `docs/anh/` |
| `BaoCao.docx` 20–30 trang, có phân công và phần trăm | **Chưa đủ** | Đã viết lại, 29 trang khi đếm bằng OnlyOffice, cần mở Word xem lại. Tên, giảng viên, phân công, phần trăm còn trống | `docs/BaoCao.docx` |
| `BaoCaoKyThuatMang.pdf` M1–M6 | Đủ, có hạn chế | Đủ sáu mục, 11 trang. M3 còn thiếu phép thử | `docs/BaoCaoKyThuatMang.pdf` |
| `PRIVACY.md` và bản cho trẻ đọc | Đủ |  | `docs/PRIVACY_CHO_TRE.md` |
| `THREATMODEL.md`: STRIDE và checklist ASVS | Đủ, có hạn chế | Đã thêm HSTS và `__Host-`. Còn mật khẩu 12 ký tự, danh sách mật khẩu lộ, xóa tài khoản. AI tự đánh giá, chờ sinh viên rà | `docs/THREATMODEL.md` |
| `AI_USAGE.md` | Đủ, có hạn chế | Phần lớn dòng còn ghi "chờ sinh viên kiểm". `docs/ai-chat/` chưa commit | `docs/AI_USAGE.md` |
| `demo/video.mp4` 5–7 phút, tiếng Việt | **Thiếu** | Chưa quay. Kịch bản đầy đủ 9:15, bản rút gọn 6:51 | `docs/KICH_BAN_VIDEO.md` |
| `README.md`: cài trong 15 phút trên máy sạch | **Chưa đủ** | Chưa thử. Kho GitHub đang riêng tư nên thầy chưa tải được | `README.md` |

## Phụ lục. Bộ dữ liệu kiểm thử
| Đề yêu cầu | Đúng, đủ chưa | Lệch hoặc hạn chế | Nằm ở |
|---|---|---|---|
| Giáo dục 20, giải trí 10, trò chơi 7, mô phỏng 10 | Đủ | Đúng số lượng | `tests/bo_ten_mien.csv` |
| Mạng xã hội 8, điểm cuối DoH 5 | Đủ | Nhiều hơn đề: 30 và 10, để đủ 50 tên phải chặn | `tests/bo_ten_mien.csv` |
