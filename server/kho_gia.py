"""DỮ LIỆU GIẢ trong bộ nhớ cho các cửa sổ trên máy bé, tới khi khay nối được với dịch vụ OGKAgent.

Web không dùng tệp này nữa, web dùng server/kho.py. Tên hàm hai bên giống nhau.
"""

from datetime import datetime, timedelta

from demo import du_lieu_gia
from server import tinh
from server.chung import DuLieuSai, KhongCo


class KhoGia:
    def __init__(self, ngay=None):
        self.d = du_lieu_gia.tao(ngay)
        self.nay = datetime.fromisoformat(self.d["now"])

    def tai_khoan(self, id_):
        return next((a for a in self.d["accounts"] if a["id"] == id_), None)

    def con_cua(self, parent_id):
        return [c for c in self.d["children"] if c["parent_id"] == parent_id]

    def mot_con(self, parent_id, child_id):
        for c in self.con_cua(parent_id):
            if c["id"] == child_id:
                return c
        raise KhongCo

    def may_cua_con(self, child_id):
        return [m for m in self.d["devices"] if m["child_id"] == child_id]

    def luat(self, child_id):
        return next(p for p in self.d["policies"] if p["child_id"] == child_id)

    def tinh_hinh(self, parent_id, child_id):
        """Mọi thứ trang Tổng quan cần cho một con."""
        con, luat, hom_nay = self.mot_con(parent_id, child_id), self.luat(child_id), self.nay.date()
        ev = self.d["events"]
        cong = tinh.phut_cong_them(ev, child_id, hom_nay)
        tong = tinh.han_muc(luat, hom_nay) + cong
        dung = tinh.phut_da_dung(ev, child_id, hom_nay)
        may = [{**m, "online": self.nay - datetime.fromisoformat(m["last_seen"]) < timedelta(minutes=3)}
               for m in self.may_cua_con(child_id)]
        trong_lich = tinh.duoc_dung_theo_lich(luat, self.nay)
        khoa = any(m["locked_by_parent"] for m in may)
        trang_thai = ("khoa" if khoa else "ngoai_lich" if not trong_lich else "het_gio" if dung >= tong else "mo")
        return {"con": con, "may": may, "da_dung": dung, "tong": tong, "cong_them": cong,
                "nhom": tinh.gio_nhom(luat, tinh.giay_nhom(ev, luat, child_id, hom_nay)),
                "con_lai": max(0, tong - dung), "trang_thai": trang_thai, "moc_lich": tinh.moc_doi_lich(luat, self.nay),
                "yeu_cau": [y for y in self.yeu_cau(parent_id, True) if y["child_id"] == child_id]}

    def yeu_cau(self, parent_id, dang_cho=None):
        con = {c["id"]: c for c in self.con_cua(parent_id)}
        ds = [{**y, "child": con[y["child_id"]]} for y in self.d["requests"] if y["child_id"] in con
              and (dang_cho is None or (y["status"] == "pending") == dang_cho)]
        return sorted(ds, key=lambda y: y["answered_at"] or y["created_at"], reverse=True)

    def yeu_cau_cua_be(self, child_id):
        """Đang chờ đứng trước, rồi tới cái mới nhất."""
        ds = sorted((y for y in self.d["requests"] if y["child_id"] == child_id), key=lambda y: y["created_at"], reverse=True)
        return sorted(ds, key=lambda y: y["status"] != "pending")

    def bi_chan_cua_be(self, child_id, so_ngay):
        """Thứ bị chặn trong mấy ngày gần đây: [{ten, luot, ly_do, da_bao}]. `ly_do` là None nếu nay đã được mở."""
        nay, luat = self.nay.date(), self.luat(child_id)
        da_bao = {y["subject"] for y in self.d["requests"] if y["child_id"] == child_id and y["status"] == "pending"}
        return [{"ten": ten, "luot": luot, "ly_do": tinh.ly_do_chan(luat, ten), "het_gio": False, "da_bao": ten in da_bao}
                for ten, luot in tinh.dem(self.d["events"], child_id, nay - timedelta(days=so_ngay - 1), nay,
                                          {"blocked_app", "blocked_domain"}, toi_da=20)]

    def gui_yeu_cau(self, child_id, loai, phut, ten, ly_do):
        may = self.may_cua_con(child_id)
        if loai == "more_time":
            ten = ""
            if phut not in (15, 30, 45, 60) or not may:
                raise DuLieuSai("Chưa gửi được. Em tải lại trang rồi thử lại nhé.")
            if tinh.dang_xin(self.yeu_cau_cua_be(child_id), self.nay.isoformat()):
                raise DuLieuSai("Em đã xin rồi. Đợi ba mẹ trả lời nhé.")
        elif loai == "wrong_block":
            phut = None
            b = next((b for b in self.bi_chan_cua_be(child_id, 7) if b["ten"] == ten and b["ly_do"]), None)
            if not b:
                raise DuLieuSai("Em chọn một thứ bị chặn nhé.")
            if b["da_bao"]:
                raise DuLieuSai("Em đã báo rồi. Đợi ba mẹ trả lời nhé.")
        else:
            raise KhongCo
        if not ly_do:
            raise DuLieuSai("Em nói lý do để ba mẹ hiểu nhé.")
        may_id = may[0]["id"] if may else None
        self.d["requests"].append({
            "id": max((y["id"] for y in self.d["requests"]), default=0) + 1, "child_id": child_id, "device_id": may_id, "kind": loai,
            "minutes": phut, "subject": ten, "reason": ly_do[:200], "created_at": self.nay.isoformat(), "status": "pending",
            "granted_minutes": None, "reply": "", "answered_at": None, "answered_by": None})
        if may:
            self.d["events"].append({"ts": self.nay.isoformat(), "device_id": may_id, "child_id": child_id, "type": "unlock_request",
                                     "subject": ten, "duration_sec": 0, "policy_id": self.luat(child_id)["id"]})
