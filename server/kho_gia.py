"""Nơi web lấy và ghi dữ liệu. Bản này giữ DỮ LIỆU GIẢ trong bộ nhớ, tắt chương trình là về như cũ.

Phiên 3 viết một lớp khác có cùng tên hàm nhưng dùng database; các trang web không phải đổi.
Mọi hàm đọc dữ liệu của con đều nhận `parent_id` và lọc ngay tại đây, không trông vào việc ẩn nút.
"""

from datetime import datetime, timedelta

from demo import du_lieu_gia
from server import tinh


class KhongCo(Exception):
    """Không có dòng đó, hoặc có nhưng không phải của người đang hỏi. Cố ý không phân biệt hai trường hợp."""


class KhoGia:
    la_gia = True

    def __init__(self, ngay=None):
        self.d = du_lieu_gia.tao(ngay)
        self.nay = datetime.fromisoformat(self.d["now"])

    # --- tài khoản ---
    def tai_khoan_theo_email(self, email):
        email = email.strip().lower()
        return next((a for a in self.d["accounts"] if a["email"] == email), None)

    def tai_khoan(self, id_):
        return next((a for a in self.d["accounts"] if a["id"] == id_), None)

    def them_phu_huynh(self, ten, email):
        if self.tai_khoan_theo_email(email):
            return None
        a = {"id": max(a["id"] for a in self.d["accounts"]) + 1, "role": "parent",
             "email": email.strip().lower(), "name": ten.strip(), "child_id": None}
        self.d["accounts"].append(a)
        return a

    # --- con và máy ---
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
                "con_lai": max(0, tong - dung), "trang_thai": trang_thai, "moc_lich": tinh.moc_doi_lich(luat, self.nay),
                "yeu_cau": [y for y in self.yeu_cau(parent_id, True) if y["child_id"] == child_id]}

    # --- lệnh ---
    def _ghi(self, actor, child_id, field, cu, moi, ip):
        self.d["audit"].append({"id": len(self.d["audit"]) + 1, "ts": self.nay.isoformat(), "actor_id": actor,
                                "ip": ip, "child_id": child_id, "field": field, "old": cu, "new": moi})

    def cong_gio(self, parent_id, child_id, phut, ip):
        self.mot_con(parent_id, child_id)
        may = self.may_cua_con(child_id)
        if not may:
            raise KhongCo
        self.d["events"].append({"ts": self.nay.isoformat(), "device_id": may[0]["id"], "child_id": child_id,
                                 "type": "override_granted", "subject": "", "duration_sec": phut * 60,
                                 "policy_id": self.luat(child_id)["id"]})
        self._ghi(parent_id, child_id, "command", "", f"cộng {phut} phút", ip)

    def dat_khoa(self, parent_id, child_id, khoa, ip):
        self.mot_con(parent_id, child_id)
        for m in self.may_cua_con(child_id):
            m["locked_by_parent"] = khoa
        self._ghi(parent_id, child_id, "command", "", "khóa ngay" if khoa else "mở khóa", ip)

    # --- yêu cầu ---
    def yeu_cau(self, parent_id, dang_cho=None):
        ten = {c["id"]: c["name"] for c in self.con_cua(parent_id)}
        ds = [{**y, "child_name": ten[y["child_id"]]} for y in self.d["requests"] if y["child_id"] in ten
              and (dang_cho is None or (y["status"] == "pending") == dang_cho)]
        return sorted(ds, key=lambda y: y["answered_at"] or y["created_at"], reverse=True)

    def tra_loi(self, parent_id, id_, dong_y, phut, loi_nhan, ip):
        """Trả lời một yêu cầu. Đã trả lời rồi thì trả False, để bấm hai lần không cộng giờ hai lần."""
        if id_ not in {y["id"] for y in self.yeu_cau(parent_id)}:
            raise KhongCo
        y = next(y for y in self.d["requests"] if y["id"] == id_)
        if y["status"] != "pending":
            return False
        if dong_y and y["kind"] == "more_time":
            self.cong_gio(parent_id, y["child_id"], phut, ip)
            y["granted_minutes"] = phut
        elif dong_y:
            luat = self.luat(y["child_id"])
            luat["domains"] = [d for d in luat["domains"] if d["domain"] != y["subject"]]
            luat["domains"].append({"domain": y["subject"], "action": "allow"})
            luat["version"] += 1
            self._ghi(parent_id, y["child_id"], "domains", f"chặn {y['subject']}", f"cho phép {y['subject']}", ip)
        y.update(status="approved" if dong_y else "denied", reply=loi_nhan.strip()[:200],
                 answered_at=self.nay.isoformat(), answered_by=parent_id)
        return True
