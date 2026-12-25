"""Phần của kho dành cho máy của bé: ghép đôi, token, nhịp tim, nhận sự kiện. Đặc tả: docs/GIAO_THUC.md.

Mọi hàm nhận `may` là dòng thiết bị đã xác thực bằng token, nên một máy chỉ đụng được tới đúng đứa con nó thuộc về.
"""

import json
import re
import secrets
from datetime import datetime, timedelta

from sqlalchemy import delete, func, insert, select, update

from server import bang as b
from server import mac_dinh, mat_ma, tinh
from server.chung import DuLieuSai, KhongCo, sach_ma
from server.tep import chu_tin

HAN_ACCESS = timedelta(minutes=15)
LECH_TOI_DA = timedelta(minutes=5)  # sự kiện ghi giờ ở tương lai quá chừng này thì bỏ
DAI_TOI_DA = 3600  # giây của một đoạn dùng ứng dụng
APP_TOI_DA = 300  # số ứng dụng nhớ cho mỗi bé
HINH_CU = {"ho", "gau", "gau-truc", "tho"}
TU_MAY = {"app_start", "app_stop", "domain_query", "blocked_app", "blocked_domain", "quota_warning", "locked"}  # hai loại còn lại do server ghi
LA_TEN_MIEN = {"domain_query", "blocked_domain"}


class SaiToken(Exception):
    """Token sai hoặc hết hạn: agent xin token mới."""


class DaGo(Exception):
    """Máy đã bị gỡ, hoặc dữ liệu của con đã bị xóa: agent phải xóa sạch bộ đệm."""


class KhoThietBi:
    # ---------- ghép đôi ----------
    def _ma_con_han(self, c, ma):
        t = b.enrollments.c
        return c.scalar(select(t.child_id).where(t.code_hash == mat_ma.dau_van(sach_ma(ma), "ghep-may"), t.expires_at > self.nay.isoformat(timespec="seconds")))

    def con_theo_ma(self, ma):
        """Tên con ứng với mã ghép, để phụ huynh thấy đúng con trước khi đồng ý."""
        with self.doc() as c:
            id_ = self._ma_con_han(c, ma)
            if not id_:
                raise DuLieuSai("Mã chưa đúng hoặc đã hết hạn. Bạn xem lại trên web, mục Con và máy.")
            r = c.execute(select(b.children.c.name, b.children.c.avatar, b.accounts.c.name.label("ten_ph"))
                          .join(b.accounts, b.accounts.c.id == b.children.c.parent_id).where(b.children.c.id == id_)).one()
            # Bản agent cũ chỉ có bốn hình đầu và đọc "hinh"; bản mới đọc "hinh_moi"
            return {"ten": r.name, "hinh": r.avatar if r.avatar in HINH_CU else "gau", "hinh_moi": r.avatar, "ten_ph": r.ten_ph}

    def ghep_may(self, ma, ten_may, tai_khoan, van_tay, ip):
        """Đổi mã ghép lấy bí mật của máy. Mã dùng xong là mất. Trả (device_id, refresh token)."""
        refresh, nay = secrets.token_urlsafe(32), self.nay.isoformat(timespec="seconds")
        dau = mat_ma.dau_van(van_tay, "van-tay")
        with self.ghi() as c:
            child_id = self._ma_con_han(c, ma)
            if not child_id:
                raise DuLieuSai("Mã chưa đúng hoặc đã hết hạn. Bạn tạo mã mới trên web.")
            c.execute(delete(b.enrollments).where(b.enrollments.c.child_id == child_id))
            parent_id = c.scalar(select(b.children.c.parent_id).where(b.children.c.id == child_id))
            # Ghép lại đúng cái máy đó, kể cả cho đứa con khác trong nhà, thì bản ghép cũ hết hiệu lực.
            self._thu_hoi(c, (b.devices.c.fingerprint == dau) & b.devices.c.child_id.in_(
                select(b.children.c.id).where(b.children.c.parent_id == parent_id)))
            id_ = c.execute(insert(b.devices).values(
                child_id=child_id, name=ten_may.strip()[:40] or "Máy tính", windows_user=tai_khoan.strip()[:60], fingerprint=dau,
                secret_hash=mat_ma.dau_van(refresh, "thiet-bi"), last_seen=nay, locked_by_parent=False)).inserted_primary_key[0]
            self._nhat_ky(c, parent_id, child_id, "device", "", f"ghép {ten_may.strip()[:40]}, đồng ý cho OGK ghi nhận", ip)
        return id_, refresh

    @staticmethod
    def khoa_luat(device_id):
        """Khóa ký luật, mỗi máy một khóa. Suy ra từ OGK_KHOA nên không phải lưu trong database."""
        return mat_ma.dau_van(str(device_id), "ky-luat")

    # ---------- token ----------
    def _ky_access(self, device_id, han):
        return f"{device_id}.{han}.{mat_ma.dau_van(f'{device_id}.{han}', 'access')}"

    def _may(self, c, device_id):
        r = c.execute(select(b.devices).where(b.devices.c.id == device_id)).first()
        if not r:
            raise SaiToken
        if r.revoked_at:
            raise DaGo
        return dict(r._mapping)

    def cap_access(self, device_id, refresh):
        with self.doc() as c:
            r = c.execute(select(b.devices.c.secret_hash).where(b.devices.c.id == device_id)).first()
            if not mat_ma.khop(r and r.secret_hash, mat_ma.dau_van(refresh, "thiet-bi")):
                raise SaiToken
            self._may(c, device_id)
        return self._ky_access(device_id, int((self.nay + HAN_ACCESS).timestamp()))

    def may_cua_token(self, token):
        """Dòng thiết bị ứng với access token. Lần nào cũng đọc database, nên gỡ máy là có hiệu lực ngay."""
        m = re.fullmatch(r"(\d{1,15})\.(\d{1,12})\.[0-9a-f]{64}", token or "")
        if not m or not mat_ma.khop(self._ky_access(m[1], m[2]), token) or int(m[2]) <= self.nay.timestamp():
            raise SaiToken
        with self.doc() as c:
            return {**self._may(c, int(m[1])), "het_han": int(m[2])}

    # ---------- nhịp tim và luật ----------
    def nhip(self, may, bao=None):
        """Ghi lại điều máy vừa báo (`bao`), rồi trả trạng thái hiện tại mà máy cần theo. Gửi trạng thái chứ không gửi lệnh, nên mất một nhịp cũng không sao."""
        with self.ghi() as c:
            nay = self.nay
            ngay, child_id = nay.date(), may["child_id"]
            c.execute(update(b.devices).where(b.devices.c.id == may["id"]).values(
                last_seen=nay.isoformat(timespec="seconds"),
                **({"state": bao["trang_thai"], "used_sec": bao["da_dung"], "policy_version": bao["policy_version"]} if bao else {})))
            if bao and bao.get("nhan_den"):
                t = b.messages.c
                c.execute(update(b.messages).where(t.child_id == child_id, ~t.from_child, t.id <= bao["nhan_den"], t.shown_at.is_(None)).values(shown_at=nay.isoformat(timespec="seconds")))
            tong, _ = self._giay_hom_nay(c, child_id, nay)
            luat = self.luat(child_id)
            nhom, nhom_may = self._giay_nhom(c, luat, nay), self._giay_nhom(c, luat, nay, may["id"])
            cua_may = sum(e["duration_sec"] for e in self._su_kien(c, child_id, ngay) if e["device_id"] == may["id"] and e["type"] == "app_stop")
            t = b.requests.c
            yeu_cau = [dict(r._mapping) for r in c.execute(select(b.requests).where(t.child_id == child_id).order_by(t.id.desc()).limit(30))]
            return {
                "gio": nay.isoformat(), "ngay": ngay.isoformat(), "khoa": may["locked_by_parent"], "dung_may_nay": cua_may, "dung_noi_khac": max(0, tong - cua_may),
                "nhom_may_nay": nhom_may, "nhom_noi_khac": {ma: g - nhom_may.get(ma, 0) for ma, g in nhom.items()},
                "nhan": [{"id": n["id"], "chu": chu_tin(n), "luc": n["sent_at"]} for n in reversed(self.loi_nhan(child_id, 10, True, True))],
                "phien_ban": luat["version"], **dict(c.execute(select(b.children.c.avatar.label("hinh"), b.children.c.pause_until.label("nghi_den"))
                                                               .where(b.children.c.id == child_id)).one()._mapping),
                "cong": [[luc.isoformat(), phut] for luc, phut in self._cong_hom_nay(c, child_id, nay)],
                "cho": [{"loai": y["kind"], "phut": y["minutes"], "ten": y["subject"], "luc": y["created_at"]} for y in yeu_cau if y["status"] == "pending"],
                "tra_loi": [{"id": y["id"], "loai": y["kind"], "dong_y": y["status"] == "approved", "phut": y["granted_minutes"], "ten": y["subject"],
                             "loi_nhan": y["reply"]} for y in yeu_cau if y["status"] != "pending" and y["answered_at"][:10] == ngay.isoformat()]}

    def luat_cho_may(self, may):
        """(gói luật dạng chữ, chữ ký). Ký trên đúng chuỗi chữ được gửi đi, để hai bên không phải dựng lại JSON giống nhau."""
        luat = self.luat(may["child_id"])
        co = {d["domain"] for d in luat["domains"]}
        luat["domains"] += [{"domain": ten, "action": luat["categories"].get(nhom) or "allow", "theo_nhom": True} for ten, nhom in luat["web_groups"].items() if ten not in co]
        goi = json.dumps({"device_id": may["id"], "luon_mo": self.luon_mo(), **{k: luat[k] for k in (
            "id", "version", "quota_weekday", "quota_weekend", "schedule", "categories", "limits", "domains", "web_groups", "eye_break", "apps")}}, ensure_ascii=False)
        return goi, mat_ma.hmac_chu(self.khoa_luat(may["id"]), goi)

    def go_tu_may(self, may, mat_khau, viec, ip):
        """Q31: phụ huynh gõ mật khẩu của mình ngay trên máy bé. `viec`: "kiem" chỉ hỏi, "go" gỡ hẳn, "giu" gỡ nhưng còn ghép."""
        with self.doc() as c:
            parent_id = c.scalar(select(b.children.c.parent_id).where(b.children.c.id == may["child_id"]))
        ket_qua = self.kiem_mat_khau(parent_id, mat_khau)
        if ket_qua == "dung" and viec != "kiem":
            with self.ghi() as c:
                self._nhat_ky(c, parent_id, may["child_id"], "uninstall", "đang cài",
                              f"gỡ khỏi {may['name']}, đã nhập mật khẩu phụ huynh" + (", giữ lại dữ liệu" if viec == "giu" else ""), ip, may["id"])
                if viec == "go":
                    self._thu_hoi(c, b.devices.c.id == may["id"])
        return ket_qua

    # ---------- nhận sự kiện ----------
    def nhan_lo(self, may, khoa, su_kien, nhat_ky, yeu_cau, ip, ung_dung=()):
        """Ghi một lô, hoặc không ghi gì. Khóa đã gặp rồi thì trả False: gửi lại bao nhiêu lần cũng chỉ tính một lần."""
        with self.ghi() as c:
            t, nay = b.batches, self.nay
            if c.scalar(select(func.count()).select_from(t).where(t.c.device_id == may["id"], t.c.key == khoa)):
                return False
            c.execute(insert(t).values(device_id=may["id"], key=khoa, at=nay.isoformat(timespec="seconds")))
            xoa = c.scalar(select(b.children.c.data_deleted_at).where(b.children.c.id == may["child_id"]))
            tu = max(x for x in (xoa, (nay - timedelta(days=90)).isoformat(timespec="seconds")) if x)
            policy_id = c.scalar(select(b.policies.c.id).where(b.policies.c.child_id == may["child_id"]))
            dong = [{**e, "ts": luc, "device_id": may["id"], "child_id": may["child_id"], "policy_id": policy_id}
                    for e in su_kien if (luc := self._gio_hop_le(e["ts"], tu)) and self._su_kien_hop_le(e)]
            if dong:
                c.execute(insert(b.events), dong)
            self._them_ung_dung(c, may["child_id"], ung_dung)
            for n in nhat_ky:
                if (luc := self._gio_hop_le(n["ts"], tu)):
                    self.ghi_tu_may(may["id"], n["field"], n["old"], n["new"], ip, luc)
            for y in yeu_cau:
                if (luc := self._gio_hop_le(y["luc"], tu)):
                    try:
                        self.gui_yeu_cau(may["child_id"], y["loai"], y["phut"], y["ten"], y["ly_do"].strip(), may["id"], luc)
                    except (DuLieuSai, KhongCo):
                        pass  # ví dụ bé đã xin trên điện thoại rồi: bỏ yêu cầu trùng, không bỏ cả lô
            return True

    def _them_ung_dung(self, c, child_id, ds):
        """Thêm ứng dụng máy vừa gặp vào danh sách để ba mẹ chọn (Q14: cho chạy và báo ba mẹ).

        Bản mới của ứng dụng đã biết thì theo đúng lựa chọn cũ. Nhóm đang bị chặn thì ứng dụng mới của nhóm đó cũng bị chặn.
        """
        luat = self.luat(child_id)
        co, them = {a["sha256"] for a in luat["apps"]}, []
        for a in ds:
            if a["sha256"] in co or len(co) >= APP_TOI_DA:
                continue
            co.add(a["sha256"])
            cung = [x for x in luat["apps"] if (x["exe"] or "").lower() == a["exe"].lower()]
            nhom = cung[0]["category"] if cung else mac_dinh.nhom_app(a["exe"])
            chan = any(x["action"] == "block" for x in cung) if cung else luat["categories"][nhom] == "block"
            them.append({"policy_id": luat["id"], "sha256": a["sha256"], "name": a["name"].strip() or a["exe"], "exe": a["exe"], "category": nhom,
                         "action": "block" if chan else "allow", "added_at": self.nay.isoformat(timespec="seconds")})
        if them:
            c.execute(insert(b.policy_apps), them)
            c.execute(update(b.policies).where(b.policies.c.id == luat["id"]).values(version=b.policies.c.version + 1))
            self._bao_may(child_id)

    def _gio_hop_le(self, chu, tu):
        try:
            luc = datetime.fromisoformat(chu)
        except ValueError:
            return None
        if luc.tzinfo is None or luc > self.nay + LECH_TOI_DA:
            return None
        chu = luc.astimezone(tinh.GIO_VN).isoformat(timespec="seconds")
        return chu if chu >= tu else None

    @staticmethod
    def _su_kien_hop_le(e):
        """Chỉ nhận đúng loại, và tên miền phải là tên miền trơn, không phải URL (NT2)."""
        if e["type"] not in TU_MAY or not 0 <= e["duration_sec"] <= DAI_TOI_DA:
            return False
        return e["type"] not in LA_TEN_MIEN or bool(re.fullmatch(r"[a-z0-9_.-]{1,253}", e["subject"]))
