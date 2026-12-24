"""DỮ LIỆU GIẢ cho các cửa sổ, lấy từ cùng một chỗ với web (demo/du_lieu_gia.py).

Chỉ còn dùng để xem thử cửa sổ. Khay thật dùng nguon_that.py, cùng tên hàm và hình dạng dữ liệu.
"""

import copy
import socket
import sys
from datetime import timedelta

from server import tinh
from server.chung import DuLieuSai
from server.kho_gia import KhoGia

WEB = ("127.0.0.1", 8443)
MA_THU, MA_HET_HAN = "ABCD2345", "CCCC2222"  # mã ghép đôi để bấm thử ở bản giả
KIEU = ["binh_thuong", "sap_het", "het_gio", "khoa", "ngoai_lich", "mat_mang"]  # để xem thử từng tình huống


class Loi(Exception):
    """Lỗi viết sẵn bằng lời để hiện lên cửa sổ."""


class NguonGia:
    la_gia, co_web = True, True

    def duong_web(self):
        """Địa chỉ trang của bé. Bản giả chỉ mở được khi server đang chạy trên chính máy này."""
        socket.create_connection(WEB, 1.5).close()
        return f"https://{WEB[0]}:{WEB[1]}/be"

    def theo_doi(self, gui, hien, nhip_cua_so):
        """Bản giả không có dịch vụ nào để nghe."""

    def bao_loi(self, chu):
        print(chu, file=sys.stderr)

    def __init__(self, child_id=1, kieu="binh_thuong"):
        self.kho, self.child_id, self.kieu = KhoGia(), child_id, kieu

    def tinh_trang(self):
        kho = copy.deepcopy(self.kho)
        con = next(c for c in kho.d["children"] if c["id"] == self.child_id)
        luat = kho.luat(self.child_id)
        if self.kieu == "sap_het":
            kho.nay += timedelta(minutes=52)
        elif self.kieu == "ngoai_lich":
            kho.nay += timedelta(minutes=75)
        elif self.kieu == "het_gio":
            luat["quota_weekday"] = luat["quota_weekend"] = 60
        elif self.kieu == "khoa":
            kho.may_cua_con(self.child_id)[0]["locked_by_parent"] = True
        s = kho.tinh_hinh(con["parent_id"], self.child_id)
        khung, dau = [], None
        for i, o in enumerate(luat["schedule"][kho.nay.weekday()] + "0"):
            if o == "1" and dau is None:
                dau = i
            elif o == "0" and dau is not None:
                khung.append((dau * 30, i * 30))
                dau = None
        return {"ten": con["name"], "hinh": con["avatar"], "ten_ph": kho.tai_khoan(con["parent_id"])["name"],
                "da_dung": s["da_dung"], "tong": s["tong"], "con_lai": s["con_lai"], "cong_them": s["cong_them"], "nhom": s["nhom"],
                "trang_thai": s["trang_thai"], "bay_gio": kho.nay, "moc_lich": tinh.moc_doi_lich(luat, kho.nay),
                "khung": khung, "co_mang": self.kieu != "mat_mang"}

    def bi_chan(self):
        """Thứ bị chặn trong 7 ngày và hiện vẫn bị chặn: [{ten, ly_do, nhom, da_bao}]."""
        nhom = {a["name"]: a["category"] for a in self.kho.luat(self.child_id)["apps"]}
        return [{**b, "nhom": nhom.get(b["ten"], "chua_phan_loai"), "la_web": b["ten"] not in nhom}
                for b in self.kho.bi_chan_cua_be(self.child_id, 7) if b["ly_do"]]

    def dang_xin(self):
        """Yêu cầu xin giờ hôm nay còn chờ ba mẹ trả lời: (số phút, lúc gửi) hoặc None."""
        y = tinh.dang_xin(self.kho.yeu_cau_cua_be(self.child_id), self.kho.nay.isoformat())
        return y and (y["minutes"], tinh.chu_ngay(y["created_at"], self.kho.nay))

    def gui_yeu_cau(self, loai, phut=None, ten="", ly_do=""):
        """Trả "gui" nếu ba mẹ nhận được, "luu" nếu đang mất mạng. Nhập thiếu thì báo Loi."""
        try:
            self.kho.gui_yeu_cau(self.child_id, loai, phut, ten, ly_do.strip())
        except DuLieuSai as loi:
            raise Loi(str(loi)) from None
        return "luu" if self.kieu == "mat_mang" else "gui"

    # ---------- ghép đôi ----------
    def kiem_ma(self, ma):
        """Tên con ứng với mã ghép đôi, hoặc Loi nói rõ sai, hết hạn hay mất mạng."""
        if self.kieu == "mat_mang":
            raise Loi("Không tới được server. Bạn kiểm tra mạng rồi thử lại.")
        if ma == MA_HET_HAN:
            raise Loi("Mã này đã hết hạn. Bạn tạo mã mới trên web.")
        if ma != MA_THU:
            raise Loi("Mã chưa đúng. Bạn xem lại trên web, mục Con và máy.")
        con = next(c for c in self.kho.d["children"] if c["id"] == self.child_id)
        return con["name"], con["avatar"]

    def tai_khoan_windows(self):
        return [("Be", False), ("Khach", False), ("BaMe", True)]  # (tên, có phải quản trị không)

    def ghep(self, ma, tai_khoan):
        self.kiem_ma(ma)
