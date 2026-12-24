"""DỮ LIỆU GIẢ cho các cửa sổ, lấy từ cùng một chỗ với web (demo/du_lieu_gia.py).

Phiên 2 thay bằng nguồn thật hỏi dịch vụ OGKAgent, giữ nguyên tên hàm và hình dạng dữ liệu.
"""

import copy
from datetime import timedelta

from server import tinh
from server.kho_gia import KhoGia

KIEU = ["binh_thuong", "sap_het", "het_gio", "khoa", "ngoai_lich", "mat_mang"]  # để xem thử từng tình huống


class NguonGia:
    la_gia = True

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
                "da_dung": s["da_dung"], "tong": s["tong"], "con_lai": s["con_lai"], "cong_them": s["cong_them"],
                "trang_thai": s["trang_thai"], "bay_gio": kho.nay, "moc_lich": tinh.moc_doi_lich(luat, kho.nay),
                "khung": khung, "co_mang": self.kieu != "mat_mang"}
