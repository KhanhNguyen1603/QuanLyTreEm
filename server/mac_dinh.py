"""Luật mặc định cho trẻ 6-11 tuổi và danh sách luôn mở (NT6)."""

# TẠM: chỉ tongdai111.vn là tên thật. Hai tên .example giữ chỗ, chờ sinh viên chốt danh sách thật (Q17).
LUON_MO = [
    {"name": "Cổng thông tin của trường", "domain": "truong-cua-con.example"},
    {"name": "Tổng đài bảo vệ trẻ em 111", "domain": "tongdai111.vn"},
    {"name": "Dịch vụ khẩn cấp 113, 114, 115", "domain": "khan-cap.example"},
]

NHOM = {"giao_duc": "allow", "giai_tri": "allow", "tro_choi": "allow", "mang_xa_hoi": "block",
        "khong_phu_hop": "block", "chua_phan_loai": None}  # None: chờ sinh viên chốt Q11

HAN_THUONG, HAN_CUOI_TUAN = 60, 90  # phút một ngày
MUI_GIO = "Asia/Ho_Chi_Minh"


def lich(*khoang):
    """Đổi các khoảng giờ cho phép thành chuỗi 48 ký tự, mỗi ký tự là 30 phút: 1 là cho dùng."""
    o = ["0"] * 48
    for dau, cuoi in khoang:
        for i in range(int(dau * 2), int(cuoi * 2)):
            o[i] = "1"
    return "".join(o)


LICH = [lich((17, 20.5))] * 5 + [lich((8, 11), (14, 20.5))] * 2  # thứ Hai đứng đầu
