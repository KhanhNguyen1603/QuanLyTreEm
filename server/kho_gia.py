"""Nơi web lấy và ghi dữ liệu. Bản này giữ DỮ LIỆU GIẢ trong bộ nhớ, tắt chương trình là về như cũ.

Phiên 3 viết một lớp khác có cùng tên hàm nhưng dùng database; các trang web không phải đổi.
Mọi hàm đọc dữ liệu của con đều nhận `parent_id` và lọc ngay tại đây, không trông vào việc ẩn nút.
"""

import hashlib
import re
import secrets
from datetime import datetime, timedelta

from demo import du_lieu_gia
from server import tinh


class KhongCo(Exception):
    """Không có dòng đó, hoặc có nhưng không phải của người đang hỏi. Cố ý không phân biệt hai trường hợp."""


class DuLieuSai(Exception):
    """Người dùng nhập chưa đúng. Nội dung lỗi viết bằng tiếng Việt để hiện thẳng lên trang."""


CHU_MA = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # bỏ 0 O 1 I L cho khỏi đọc nhầm


def tao_ma(dai):
    return "".join(secrets.choice(CHU_MA) for _ in range(dai))


def _bam(ma):
    return hashlib.sha256(re.sub(r"[^A-Z0-9]", "", ma.upper()).encode()).hexdigest()


def sach_ten_mien(chu):
    """Lấy riêng tên miền, bỏ phần đường dẫn nếu người dùng dán cả địa chỉ. Không lưu URL đầy đủ (NT2)."""
    chu = re.sub(r"^[a-z]+://", "", chu.strip().lower()).split("/")[0].split("?")[0].split("@")[-1].split(":")[0]
    chu = chu.removeprefix("www.").rstrip(".")
    if len(chu) > 253 or not re.fullmatch(r"([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]*[a-z0-9]", chu):
        raise DuLieuSai("Tên trang chưa đúng. Ví dụ: tro-choi.example")
    return chu


class KhoGia:
    la_gia = True

    def __init__(self, ngay=None):
        self.d = du_lieu_gia.tao(ngay)
        self.nay = datetime.fromisoformat(self.d["now"])
        self.ve_khay = {}  # vé vào web từ khay: bản băm -> (tài khoản, hết hạn). Bản thật chốt ở Q5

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
             "email": email.strip().lower(), "name": ten.strip(), "child_id": None, "status": "active",
             "created_at": self.nay.isoformat(), "recovery_hash": None}
        self.d["accounts"].append(a)
        return a

    def cap_ma_khoi_phuc(self, parent_id, ip):
        """Tạo mã mới, chỉ giữ bản băm. Mã cũ hết dùng được."""
        ma = tao_ma(16)
        self.tai_khoan(parent_id)["recovery_hash"] = _bam(ma)
        self._ghi(parent_id, None, "recovery", "", "tạo mã mới", ip)
        return "-".join(ma[i:i + 4] for i in range(0, 16, 4))

    def dung_ma_khoi_phuc(self, email, ma, ip):
        a = self.tai_khoan_theo_email(email)
        dung = a and a["role"] == "parent" and a["recovery_hash"] or ""
        if not secrets.compare_digest(dung, _bam(ma)):
            return None
        a["recovery_hash"] = None
        self._ghi(a["id"], None, "recovery", "", "đặt lại mật khẩu bằng mã khôi phục", ip)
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

    def them_con(self, parent_id, ten, tuoi, hinh, email, ip):
        ten, email = ten.strip(), email.strip().lower()
        if not ten or len(ten) > 40:
            raise DuLieuSai("Cho biết tên của con.")
        if not 3 <= tuoi <= 17:
            raise DuLieuSai("OGK chỉ dùng cho con từ 3 đến 17 tuổi.")
        if "@" not in email.strip("@ ") or len(email) > 254:
            raise DuLieuSai("Email chưa đúng, ví dụ con@example.com.")
        if self.tai_khoan_theo_email(email):
            raise DuLieuSai("Email này đã có người dùng.")
        id_ = max((c["id"] for c in self.d["children"]), default=0) + 1
        self.d["children"].append({"id": id_, "parent_id": parent_id, "name": ten, "age": tuoi, "avatar": hinh})
        self.d["accounts"].append({"id": max(a["id"] for a in self.d["accounts"]) + 1, "role": "child-view", "email": email,
                                   "name": ten, "child_id": id_, "status": "active", "created_at": self.nay.isoformat(),
                                   "recovery_hash": None})
        self.d["policies"].append(du_lieu_gia._luat(max((p["id"] for p in self.d["policies"]), default=0) + 1, id_, 1, 60, 90))
        self._ghi(parent_id, id_, "child", "", "thêm con", ip)

    def email_cua_con(self, child_id):
        return next(a["email"] for a in self.d["accounts"] if a["child_id"] == child_id)

    def dat_lai_mat_khau_con(self, parent_id, child_id, ip):
        self.mot_con(parent_id, child_id)
        self._ghi(parent_id, child_id, "child", "", "đặt lại mật khẩu", ip)
        return next(a["id"] for a in self.d["accounts"] if a["child_id"] == child_id)

    def tao_ma_ghep(self, parent_id, child_id, ip):
        self.mot_con(parent_id, child_id)
        ma = {"code": tao_ma(8), "child_id": child_id, "expires_at": (self.nay + timedelta(minutes=10)).isoformat()}
        self.d["enrollments"] = [m for m in self.d["enrollments"] if m["child_id"] != child_id] + [ma]
        self._ghi(parent_id, child_id, "device", "", "tạo mã ghép máy", ip)
        return ma

    def go_may(self, parent_id, device_id, ip):
        may = next((m for m in self.d["devices"] if m["id"] == device_id), None)
        if not may:
            raise KhongCo
        self.mot_con(parent_id, may["child_id"])
        self.d["devices"].remove(may)
        self._ghi(parent_id, may["child_id"], "device", may["name"], "đã gỡ", ip)
        return may["name"]

    def xoa_du_lieu(self, parent_id, child_id, ip):
        """Bản giả chỉ xóa sự kiện. Xóa tới đâu sẽ chốt ở Q15."""
        self.mot_con(parent_id, child_id)
        self.d["events"] = [e for e in self.d["events"] if e["child_id"] != child_id]
        self._ghi(parent_id, child_id, "data", "", "xóa toàn bộ dữ liệu sử dụng", ip)

    # --- báo cáo và nhật ký ---
    def bao_cao(self, parent_id, child_id, ngay=None):
        """Số liệu một ngày (có `ngay`) hoặc bảy ngày gần nhất."""
        con, luat, ev = self.mot_con(parent_id, child_id), self.luat(child_id), self.d["events"]
        tuan = tinh.theo_ngay(ev, luat, child_id, self.nay)
        tu, den = (ngay, ngay) if ngay else (tuan[0]["ngay"], tuan[-1]["ngay"])
        nhom = {a["name"]: a["category"] for a in luat["apps"]}
        chan = tinh.dem(ev, child_id, tu, den, {"blocked_app", "blocked_domain"}, toi_da=10**6)
        tong = sum(t["phut"] for t in tuan if tu <= t["ngay"] <= den)
        gio = tinh.theo_gio(ev, child_id, ngay) if ngay else None
        return {"con": con, "tuan": tuan, "gio": gio and [(i, gio[i]) for i in tinh.khung_gio(gio)], "tong": tong,
                "trung_binh": tong // len(tuan), "bi_chan": chan[:10], "so_lan_chan": sum(s for _, s in chan),
                "ung_dung": [(t, p, nhom.get(t, "chua_phan_loai"))
                             for t, p in tinh.dem(ev, child_id, tu, den, {"app_stop"}, "phut")],
                "ten_mien": tinh.dem(ev, child_id, tu, den, {"domain_query"}),
                "so_yeu_cau": sum(tu <= datetime.fromisoformat(y["created_at"]).date() <= den
                                  for y in self.d["requests"] if y["child_id"] == child_id)}

    def nhat_ky(self, parent_id, child_id=None):
        con = {c["id"]: c for c in self.con_cua(parent_id)}
        if child_id and child_id not in con:
            raise KhongCo
        ds = []
        for n in self.d["audit"]:
            cua_con = n["child_id"] in con and (not child_id or n["child_id"] == child_id)
            if cua_con or (n["child_id"] is None and n["actor_id"] == parent_id and not child_id):
                muc, cu, moi = tinh.chu_nhat_ky(n)
                ds.append({**n, "child": con.get(n["child_id"]), "actor": self.tai_khoan(n["actor_id"])["name"],
                           "muc": muc, "cu": cu, "moi": moi})
        return sorted(ds, key=lambda n: (n["ts"], n["id"]), reverse=True)

    # --- luật ---
    def _doi_luat(self, parent_id, child_id, muc, cu, moi, ip):
        self.luat(child_id)["version"] += 1
        self._ghi(parent_id, child_id, muc, cu, moi, ip)

    def dat_gio(self, parent_id, child_id, thuong, cuoi_tuan, lich, ip):
        """Lưu hạn mức và lịch tuần. Trả số mục thật sự thay đổi."""
        self.mot_con(parent_id, child_id)
        if not all(0 <= p <= 1440 for p in (thuong, cuoi_tuan)):
            raise DuLieuSai("Hạn mức phải từ 0 phút đến 24 giờ.")
        if len(lich) != 7 or not all(re.fullmatch("[01]{48}", d) for d in lich):
            raise DuLieuSai("Lịch tuần bị thiếu ô. Bạn tải lại trang rồi thử lại.")
        luat, doi = self.luat(child_id), 0
        for muc, moi in (("quota_weekday", thuong), ("quota_weekend", cuoi_tuan)):
            if luat[muc] != moi:
                self._doi_luat(parent_id, child_id, muc, str(luat[muc]), str(moi), ip)
                luat[muc] = moi
                doi += 1
        for i, (cu, moi) in enumerate(zip(list(luat["schedule"]), lich)):
            if cu != moi:
                self._doi_luat(parent_id, child_id, "schedule", f"{tinh.THU[i]} {tinh.chu_lich(cu)}",
                               f"{tinh.THU[i]} {tinh.chu_lich(moi)}", ip)
                luat["schedule"][i] = moi
                doi += 1
        return doi

    def dat_nhom(self, parent_id, child_id, nhom, cho, ip):
        self.mot_con(parent_id, child_id)
        ds = self.luat(child_id)["categories"]
        if ds.get(nhom) is None:
            raise KhongCo
        moi = "allow" if cho else "block"
        if ds[nhom] != moi:
            ds[nhom] = moi
            ten = tinh.TEN_NHOM[nhom]
            self._doi_luat(parent_id, child_id, "categories", f"{'chặn' if cho else 'cho phép'} {ten}",
                           f"{'cho phép' if cho else 'chặn'} {ten}", ip)

    def dat_ung_dung(self, parent_id, child_id, bam, cho, ip):
        self.mot_con(parent_id, child_id)
        app = next((a for a in self.luat(child_id)["apps"] if a["sha256"] == bam), None)
        if not app:
            raise KhongCo
        moi = "allow" if cho else "block"
        if app["action"] != moi:
            app["action"] = moi
            self._doi_luat(parent_id, child_id, "apps", f"{'chặn' if cho else 'cho phép'} {app['name']}",
                           f"{'cho phép' if cho else 'chặn'} {app['name']}", ip)
        return app

    def dat_ten_mien(self, parent_id, child_id, ten, cho, ip):
        self.mot_con(parent_id, child_id)
        ten = sach_ten_mien(ten)
        for m in self.d["always_allowed"]:
            if not cho and (ten == m["domain"] or ten.endswith("." + m["domain"]) or m["domain"].endswith("." + ten)):
                raise DuLieuSai(f"Không chặn được: {m['name']} luôn được mở để con an toàn.")
        luat = self.luat(child_id)
        cu = next((d for d in luat["domains"] if d["domain"] == ten), None)
        moi = "allow" if cho else "block"
        if not cu or cu["action"] != moi:
            luat["domains"] = [d for d in luat["domains"] if d is not cu] + [{"domain": ten, "action": moi}]
            chu = {"allow": "cho phép", "block": "chặn"}
            self._doi_luat(parent_id, child_id, "domains", f"{chu[cu['action']]} {ten}" if cu else "", f"{chu[moi]} {ten}", ip)
        return ten

    def bo_ten_mien(self, parent_id, child_id, ten, ip):
        self.mot_con(parent_id, child_id)
        luat = self.luat(child_id)
        if ten not in {d["domain"] for d in luat["domains"]}:
            raise KhongCo
        luat["domains"] = [d for d in luat["domains"] if d["domain"] != ten]
        self._doi_luat(parent_id, child_id, "domains", ten, "bỏ khỏi danh sách riêng", ip)

    # --- quản trị: chỉ đụng tới tài khoản phụ huynh, không đọc children, devices, events, policies ---
    def ds_phu_huynh(self):
        return [{k: a[k] for k in ("id", "email", "name", "status", "created_at")}
                for a in self.d["accounts"] if a["role"] == "parent"]

    def khoa_tai_khoan(self, admin_id, account_id, khoa, ip):
        a = self.tai_khoan(account_id)
        if not a or a["role"] != "parent":
            raise KhongCo
        a["status"] = "locked" if khoa else "active"
        self.d["admin_log"].append({"id": len(self.d["admin_log"]) + 1, "ts": self.nay.isoformat(), "actor_id": admin_id,
                                    "ip": ip, "account_id": account_id, "action": "lock" if khoa else "unlock"})

    def nhat_ky_quan_tri(self):
        return [{**n, "actor": self.tai_khoan(n["actor_id"])["name"], "email": self.tai_khoan(n["account_id"])["email"]}
                for n in reversed(self.d["admin_log"])]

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

    # --- của bé: chỉ nhận id con lấy từ phiên đăng nhập ---
    def con_cua_be(self, nguoi):
        return next(c for c in self.d["children"] if c["id"] == nguoi["child_id"])

    def yeu_cau_cua_be(self, child_id):
        """Đang chờ đứng trước, rồi tới cái mới nhất."""
        ds = sorted((y for y in self.d["requests"] if y["child_id"] == child_id), key=lambda y: y["created_at"], reverse=True)
        return sorted(ds, key=lambda y: y["status"] != "pending")

    def bi_chan_cua_be(self, child_id, so_ngay):
        """Thứ bị chặn trong mấy ngày gần đây: [{ten, luot, ly_do, da_bao}]. `ly_do` là None nếu nay đã được mở."""
        nay, luat = self.nay.date(), self.luat(child_id)
        da_bao = {y["subject"] for y in self.d["requests"] if y["child_id"] == child_id and y["status"] == "pending"}
        return [{"ten": ten, "luot": luot, "ly_do": tinh.ly_do_chan(luat, ten), "da_bao": ten in da_bao}
                for ten, luot in tinh.dem(self.d["events"], child_id, nay - timedelta(days=so_ngay - 1), nay,
                                          {"blocked_app", "blocked_domain"}, toi_da=20)]

    def gui_yeu_cau(self, child_id, loai, phut, ten, ly_do):
        may = self.may_cua_con(child_id)
        cho = [y for y in self.yeu_cau_cua_be(child_id) if y["status"] == "pending"]
        if loai == "more_time":
            ten = ""
            if phut not in (15, 30, 45, 60) or not may:
                raise DuLieuSai("Chưa gửi được. Em tải lại trang rồi thử lại nhé.")
            if any(y["kind"] == loai for y in cho):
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

    def tao_ve_khay(self, child_id):
        a = next((a for a in self.d["accounts"] if a["child_id"] == child_id and child_id), None)
        if not a:
            raise KhongCo
        ve = secrets.token_urlsafe(32)
        self.ve_khay[hashlib.sha256(ve.encode()).hexdigest()] = (a["id"], datetime.now() + timedelta(seconds=60))
        return ve

    def dung_ve_khay(self, ve):
        """Vé dùng một lần, sống 60 giây. Sai, cũ hay đã dùng đều trả None."""
        id_, han = self.ve_khay.pop(hashlib.sha256(ve.encode()).hexdigest(), (None, datetime.min))
        a = self.tai_khoan(id_)
        return a if a and a["status"] == "active" and datetime.now() < han else None

    # --- yêu cầu ---
    def yeu_cau(self, parent_id, dang_cho=None):
        con = {c["id"]: c for c in self.con_cua(parent_id)}
        ds = [{**y, "child": con[y["child_id"]]} for y in self.d["requests"] if y["child_id"] in con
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
            app = next((a for a in self.luat(y["child_id"])["apps"] if a["name"] == y["subject"]), None)
            if app:
                self.dat_ung_dung(parent_id, y["child_id"], app["sha256"], True, ip)
            else:
                self.dat_ten_mien(parent_id, y["child_id"], y["subject"], True, ip)
        y.update(status="approved" if dong_y else "denied", reply=loi_nhan.strip()[:200],
                 answered_at=self.nay.isoformat(), answered_by=parent_id)
        return True
