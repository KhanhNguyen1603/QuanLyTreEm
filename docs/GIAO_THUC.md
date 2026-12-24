# Giao thức giữa agent và server

Mọi lời gọi là JSON qua HTTPS (TLS 1.2 trở lên), dưới địa chỉ `/api`. Agent luôn là bên gọi trước, nên máy của bé không phải mở cổng nào.

## 1. Các lời gọi

| Lời gọi | Ai gọi được | Gửi | Nhận |
|---|---|---|---|
| `GET /api/ca` | Ai cũng được | | Chứng chỉ CA của server |
| `POST /api/enroll/check` | Có mã ghép | `ma` | Tên và hình của con, tên phụ huynh |
| `POST /api/enroll` | Có mã ghép | `ma`, `ten_may`, `tai_khoan`, `van_tay`, `dong_y` | `device_id`, `refresh`, `access`, `khoa_luat` |
| `POST /api/token` | Có refresh token | `device_id`, `refresh` | `access` mới |
| `POST /api/heartbeat` | Có access token | `trang_thai`, `da_dung`, `policy_version` | Giờ server, phiên bản luật mới nhất, lệnh đang có |
| `GET /api/policy` | Có access token | | `goi` (luật dạng chữ), `chu_ky` |
| `POST /api/events` | Có access token | `khoa` chống trùng, `su_kien`, `nhat_ky`, `yeu_cau`, `ung_dung` | `nhan` hoặc `trung` |
| `POST /api/uninstall` | Có access token | `mat_khau` của phụ huynh, `viec`: `kiem`, `go` hoặc `giu` | `dung`; sai mật khẩu trả `403`, sai quá 5 lần trả `429` |
| `POST /api/ticket` | Có access token | | Đường dẫn mở web của bé, dùng một lần |
| `WS /api/ws` | Có access token | | Chữ `doi` mỗi khi có gì đó thay đổi |

Token gửi trong header `Authorization: Bearer ...`. Các lời gọi này không dùng cookie nên không dính CSRF.

Mã trả lời: `401` token sai hoặc hết hạn, agent xin token mới. `410` máy đã bị gỡ hoặc dữ liệu đã bị xóa, agent xóa sạch bộ đệm. `400` dữ liệu sai. `429` gọi quá nhanh.

## 2. Ghép đôi
```
Phụ huynh (web)            Server                      Agent (mở bằng quyền quản trị)
  | bấm Ghép thêm máy        |                              |
  |<-- mã 8 ký tự, 10 phút --|                              |
  |                          |<------- GET /api/ca ---------|  ghim CA này
  |                          |<------ enroll/check: mã -----|
  |                          |------- tên con, hình ------->|  chọn tài khoản Windows, đọc và đồng ý
  |                          |<- enroll: mã, vân tay máy ---|
  |                          |-- device_id, token, khóa --->|  cất bằng DPAPI, chạy dịch vụ
```
- Mã dùng một lần, server chỉ lưu dấu vân. Gõ sai nhiều lần bị giới hạn theo IP.
- `dong_y` là lời đồng ý của phụ huynh. Server ghi vào nhật ký kiểm toán: lúc nào, từ IP nào.
- `van_tay` là SHA-256 của mã cài đặt Windows, để nhận ra cùng một máy. Không gửi mã gốc.
- Agent từ chối tài khoản Windows thuộc nhóm Administrators.

## 3. Token và chứng chỉ
- **Access token** sống 15 phút, chứa `device_id`, hạn dùng và mã HMAC. **Refresh token** là 32 byte ngẫu nhiên, server chỉ lưu dấu vân.
- Lần gọi nào server cũng xem máy đã bị gỡ chưa, nên gỡ máy là có hiệu lực ngay, không phải đợi 15 phút.
- Agent chỉ tin đúng CA đã ghim lúc ghép, không tin kho chứng chỉ của Windows. Server lạ có chứng chỉ hợp lệ khác vẫn bị từ chối.
- **Giới hạn:** lần `GET /api/ca` đầu tiên chưa có gì để kiểm. Vì vậy lúc ghép, agent in **dấu vân CA** để phụ huynh so với dòng server in ra khi khởi động. Khác nhau thì dừng, vì có thể có người giả làm server.

## 4. Nhịp tim 60 giây
Trước mỗi nhịp, agent gửi hết sự kiện đang chờ, để số phút trên web khớp với máy. Nhịp tim gửi `trang_thai` (`mo`, `khoa`, `ngoai_lich`, `het_gio`), `da_dung` (số giây hôm nay ở máy này) và `policy_version` đang áp. Áp xong lệnh khóa hay luật mới thì agent gửi thêm một nhịp để web biết máy đã làm theo. Server trả:

| Trường | Agent làm gì |
|---|---|
| `gio` | Chỉnh giờ tin cậy (M6) |
| `phien_ban` | Khác bản đang áp thì gọi `GET /api/policy` |
| `khoa` | Bật hoặc gỡ "Khóa ngay" |
| `cong` | Danh sách lần cộng giờ hôm nay, thay cho danh sách cũ |
| `dung_may_nay`, `dung_noi_khac` | Số giây hôm nay đã dùng ở máy này và ở máy khác. Hạn mức tính chung cho cả hai |
| `nhom_may_nay`, `nhom_noi_khac` | Như trên nhưng tách theo nhóm ứng dụng, để tính giới hạn riêng từng nhóm (Q29) |
| `cho`, `tra_loi` | Yêu cầu đang chờ và câu trả lời của ba mẹ |

Server gửi **trạng thái hiện tại**, không gửi từng lệnh. Mất một nhịp thì nhịp sau vẫn đúng, và nhận hai lần cũng không cộng giờ hai lần.

## 5. Lệnh khẩn
Phụ huynh bấm Khóa ngay, cộng giờ, đổi luật hay trả lời yêu cầu thì server gửi `doi` qua WebSocket, agent gọi nhịp tim ngay. WebSocket đứt thì nối lại sau 1, 2, 4... tối đa 30 giây; trong lúc đó nhịp tim 60 giây vẫn chạy.

## 6. Chính sách
`goi` là chuỗi JSON gồm `device_id`, `version`, hạn mức, lịch, nhóm, giới hạn theo nhóm, danh sách riêng và danh sách luôn mở. `chu_ky` = HMAC-SHA256(`khoa_luat`, `goi`), mỗi máy một khóa. Agent từ chối gói sai chữ ký, sai `device_id`, hoặc có `version` thấp hơn bản đang áp. Gói lưu trên máy cũng được kiểm lại mỗi lần dịch vụ khởi động.

**Danh sách ứng dụng:** ba mẹ không tự biết mã SHA-256, nên máy gửi lên ứng dụng bé vừa dùng mà danh sách chưa có: tên, tên tệp và mã băm, không gửi đường dẫn. Phần này đi ở trường `ung_dung` của gói, không nhét vào 7 trường của sự kiện. Server xếp nhóm, thêm vào luật và tăng phiên bản.

## 7. Mất mạng
- Agent áp luật đã lưu, tiếp tục đếm giờ, xếp sự kiện và yêu cầu vào hàng chờ trong SQLite.
- Có mạng lại thì gửi theo lô, tối đa 500 mục, mỗi lô có một khóa chống trùng ngẫu nhiên. Khóa và ranh giới của lô được ghi xuống đĩa **trước khi gửi**: gửi lại đúng lô đó bằng đúng khóa đó, server thấy khóa cũ thì trả `trung` và không ghi thêm.
- Lô nằm trong một giao dịch: hoặc ghi hết, hoặc không ghi gì.
- Server bỏ các sự kiện cũ hơn lúc phụ huynh xóa dữ liệu, cũ hơn 90 ngày, hoặc ở tương lai.

## 8. Chính sách hết hạn
Mất liên lạc quá 7 ngày: vẫn áp luật cũ (fail-closed), riêng lệnh "Khóa ngay" tự gỡ. Lý do: ngắt mạng không được thành cách để thoát luật, nhưng server hỏng cũng không được khóa máy của bé mãi mãi.

## 9. Gỡ máy và xóa dữ liệu
Phụ huynh gỡ máy hoặc xóa dữ liệu của con thì lần gọi tới của agent nhận `410`. Agent xóa hàng chờ, danh sách bị chặn, luật, token và số phút đã đếm, rồi thôi đếm giờ và thôi lọc web. Biểu tượng khay vẫn hiện và ghi là chưa ghép.
