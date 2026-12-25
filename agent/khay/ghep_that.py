"""Nguồn dữ liệu thật của cửa sổ ghép đôi: gọi server và đọc tài khoản Windows. Mở bằng `ogk ghep`, cần quyền quản trị."""

import sys
from datetime import datetime

from agent.ket_noi import DaGo, MayChu, TuChoi
from agent.khay.nguon_gia import Loi
from server.tinh import GIO_VN


def noi_loi(ham, *a):
    """Chạy `ham`, đổi mọi lỗi mạng thành câu tiếng Việt để hiện lên cửa sổ."""
    try:
        return ham(*a)
    except (TuChoi, DaGo) as loi:
        raise Loi(str(loi) or "Server không nhận.") from None
    except OSError:
        raise Loi("Không tới được server. Bạn kiểm tra mạng rồi thử lại.") from None


class NguonGhep:
    """Cùng tên hàm với NguonGia. `lam_ghep(mã, tài khoản)` làm việc ghép thật."""

    la_gia, co_web = False, False

    def __init__(self, dia_chi, ca, tai_khoan, lam_ghep):
        self.may_chu, self._tai_khoan, self.lam_ghep = MayChu(dia_chi, ca), tai_khoan, lam_ghep

    def bao_loi(self, chu):
        print(chu, file=sys.stderr)  # người cài đang mở sẵn PowerShell

    def tinh_trang(self):
        """Cửa sổ ghép đôi không hiện giờ, chỉ cần có đủ trường."""
        return {"ten": "", "hinh": "gau", "ten_ph": "", "da_dung": 0, "tong": 0, "con_lai": 0, "cong_them": 0, "trang_thai": "mo",
                "bay_gio": datetime.now(GIO_VN), "moc_lich": None, "khung": [], "co_mang": True, "da_ghep": False}

    def kiem_ma(self, ma):
        con = noi_loi(self.may_chu.goi, "POST", "/enroll/check", {"ma": ma})
        return con["ten"], con.get("hinh_moi") or con["hinh"]

    def tai_khoan_windows(self):
        return self._tai_khoan

    def ghep(self, ma, tai_khoan):
        noi_loi(self.lam_ghep, ma, tai_khoan)
