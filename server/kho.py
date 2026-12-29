"""Kho dữ liệu thật: mọi việc đọc và ghi database của web đều đi qua đây.

Quy tắc về quyền: hàm nào đụng tới dữ liệu của con đều nhận `parent_id` và lọc ngay trong câu truy vấn
(`children.parent_id = :parent_id`). Không phải con của mình thì báo KhongCo, giống hệt như không có dòng đó.
Trang của bé dùng id con lấy từ phiên đăng nhập, không lấy từ địa chỉ trang.
"""

import json
import re
import secrets
import threading
from contextlib import contextmanager
from datetime import datetime, timedelta

from sqlalchemy import and_, delete, func, insert, or_, select, update

from agent.tinh_toan import luat_gio
from agent.tinh_toan.ten_mien import BoLoc, cap_hai, la_doh, nhom_cua
from server import bang as b
from server import co_so, mac_dinh, mat_ma, tinh, totp
from server.chung import DuLieuSai, KhongCo, sach_email, sach_ma, sach_ten_mien, tao_ma
from server.kho_thiet_bi import KhoThietBi

HAN_PHIEN = timedelta(hours=12)
SAI_TOI_DA, KHOA_TAM = 5, timedelta(minutes=15)
GIU_NGAY = 90
TEP_MOT_NGAY = 40  # ảnh và đoạn ghi âm một ngày của một con, tính cả hai chiều
PHUT_THUONG = (5, 10, 15, 30, 45, 60)  # mức thưởng của một nhiệm vụ
MOI_TRANG = 20  # số dòng một trang của danh sách dài

DUNG, SAI, TAM_KHOA = "dung", "sai", "tam_khoa"  # kết quả thử mật khẩu


class DanhSach(list):
    """Một trang của danh sách dài. Dùng như list, có thêm số trang."""

    trang = so_trang = 1


def _dong(r):
    return dict(r._mapping)


def may_tu_goi(loai, ten):
    """Màn hình Windows, trang do Windows và trình duyệt tự gọi: không phải việc bé làm nên không đưa vào dòng thời gian."""
    return mac_dinh.la_he_thong(ten) if loai == "app_stop" else ten in mac_dinh.MIEN_NEN or la_doh(ten)


def _iso(luc):
    return luc.astimezone(tinh.GIO_VN).isoformat(timespec="seconds")


class Kho(KhoThietBi):
    def __init__(self, tep, dong_ho=None):
        self.engine = co_so.mo(tep)
        self._doc_engine = self.engine.execution_options(ghi=False)
        self.dong_ho = dong_ho or (lambda: datetime.now(tinh.GIO_VN))
        self._luong = threading.local()
        self.khi_doi = None  # có .bao(child_id): gọi sau khi lưu xong, để máy của con cập nhật ngay
        self.ve_khay = {}  # vé vào web từ khay: dấu vân -> (tài khoản, hết hạn), xem Q5

    @property
    def nay(self):
        return self.dong_ho()

    # --- giao dịch ---
    @contextmanager
    def _mo(self, engine):
        """Hàm gọi lồng nhau thì dùng chung một giao dịch: hoặc lưu hết, hoặc không lưu gì."""
        dang_co = getattr(self._luong, "conn", None)
        if dang_co is not None:
            yield dang_co
            return
        self._luong.doi = set()
        with engine.begin() as conn:
            self._luong.conn = conn
            try:
                yield conn
            finally:
                self._luong.conn = None
        for child_id in self._luong.doi if self.khi_doi else ():
            self.khi_doi.bao(child_id)

    def _bao_may(self, child_id):
        """Hẹn báo cho máy của con khi giao dịch này lưu xong. Báo sớm hơn thì máy hỏi lại sẽ thấy số cũ."""
        self._luong.doi.add(child_id)

    def doc(self):
        return self._mo(self._doc_engine)

    def ghi(self):
        return self._mo(self.engine)

    def _phan_trang(self, c, lenh, trang, moi_trang=MOI_TRANG):
        """`trang` là None thì lấy hết."""
        if trang is None:
            return DanhSach(_dong(r) for r in c.execute(lenh))
        so_dong = c.scalar(select(func.count()).select_from(lenh.order_by(None).subquery()))
        ds = DanhSach()
        ds.so_trang = max(1, -(-so_dong // moi_trang))
        ds.trang = min(max(1, trang), ds.so_trang)
        ds.extend(_dong(r) for r in c.execute(lenh.limit(moi_trang).offset((ds.trang - 1) * moi_trang)))
        return ds

    # --- tài khoản ---
    def _lenh_tai_khoan(self):
        t = b.accounts.c
        return select(t.id, t.role, t.email, t.name, t.status, t.created_at, b.children.c.id.label("child_id")).select_from(
            b.accounts.outerjoin(b.children, b.children.c.account_id == t.id))

    def tai_khoan(self, id_):
        with self.doc() as c:
            r = c.execute(self._lenh_tai_khoan().where(b.accounts.c.id == id_)).first()
            return r and _dong(r)

    def la_mau(self, nguoi):
        """Gia đình trong dữ liệu mẫu: trang phải ghi rõ số liệu là giả."""
        with self.doc() as c:
            ds = c.scalar(select(b.settings.c.value).where(b.settings.c.name == "tai_khoan_mau"))
        return bool(nguoi and ds and nguoi["id"] in json.loads(ds))

    def _them_tai_khoan(self, c, role, ten, email, mat_khau):
        dau = mat_ma.dau_van(sach_email(email), "email")
        if c.scalar(select(b.accounts.c.id).where(b.accounts.c.email_hash == dau)):
            return None
        return c.execute(insert(b.accounts).values(
            role=role, email=sach_email(email), email_hash=dau, name=ten.strip(), status="active", created_at=_iso(self.nay),
            password_hash=mat_ma.bam_mat_khau(mat_khau))).inserted_primary_key[0]

    def them_phu_huynh(self, ten, email, mat_khau):
        with self.ghi() as c:
            id_ = self._them_tai_khoan(c, "parent", ten, email, mat_khau)
            return id_ and self.tai_khoan(id_)

    def them_admin(self, ten, email, mat_khau):
        with self.ghi() as c:
            return self._them_tai_khoan(c, "admin", ten, email, mat_khau)

    # --- mật khẩu và khóa 15 phút ---
    def _thu_mat_khau(self, dau, bam, mat_khau):
        return self._thu(dau, lambda: mat_ma.dung_mat_khau(bam, mat_khau))

    def _thu(self, dau, dung):
        """Tính một lần thử TRƯỚC khi so mật khẩu hay mã: gửi dồn trăm lần cùng lúc cũng chỉ thử được năm lần. `dung` là hàm so."""
        nay, t = self.nay, b.login_attempts
        with self.ghi() as c:
            cu = c.execute(select(t).where(t.c.email_hash == dau)).first()
            if cu and cu.locked_until and cu.locked_until > _iso(nay):
                return TAM_KHOA
            lan = 1 if not cu or cu.locked_until else cu.fails + 1  # hết 15 phút thì đếm lại từ đầu
            moi = {"fails": lan, "last_at": _iso(nay), "locked_until": _iso(nay + KHOA_TAM) if lan >= SAI_TOI_DA else None}
            if cu:
                c.execute(update(t).where(t.c.email_hash == dau).values(**moi))
            else:
                c.execute(insert(t).values(email_hash=dau, **moi))
        if dung():
            with self.ghi() as c:
                c.execute(delete(t).where(t.c.email_hash == dau))
            return DUNG
        return TAM_KHOA if lan >= SAI_TOI_DA else SAI

    def dang_nhap(self, email, mat_khau):
        """Trả (kết quả, tài khoản). Tài khoản chỉ có khi mật khẩu đúng."""
        dau = mat_ma.dau_van(sach_email(email), "email")
        with self.doc() as c:
            r = c.execute(select(b.accounts.c.id, b.accounts.c.password_hash).where(b.accounts.c.email_hash == dau)).first()
        ket_qua = self._thu_mat_khau(dau, r and r.password_hash, mat_khau)
        if ket_qua != DUNG:
            return ket_qua, None
        if mat_ma.can_bam_lai(r.password_hash):
            with self.ghi() as c:
                self._dat_mat_khau(c, r.id, mat_khau)
        return DUNG, self.tai_khoan(r.id)

    def kiem_mat_khau(self, account_id, mat_khau):
        """Hỏi lại mật khẩu trước việc khó lấy lại (G5). Dùng chung bộ đếm sai với đăng nhập."""
        with self.doc() as c:
            r = c.execute(select(b.accounts.c.email_hash, b.accounts.c.password_hash).where(b.accounts.c.id == account_id)).one()
        return self._thu_mat_khau(r.email_hash, r.password_hash, mat_khau)

    def _dat_mat_khau(self, c, account_id, mat_khau):
        c.execute(update(b.accounts).where(b.accounts.c.id == account_id).values(password_hash=mat_ma.bam_mat_khau(mat_khau)))
        dau = select(b.accounts.c.email_hash).where(b.accounts.c.id == account_id).scalar_subquery()
        c.execute(delete(b.login_attempts).where(b.login_attempts.c.email_hash == dau))

    # --- xác thực hai bước (Q39) ---
    def co_totp(self, account_id):
        with self.doc() as c:
            return c.scalar(select(b.accounts.c.totp_secret).where(b.accounts.c.id == account_id)) is not None

    def dat_totp(self, account_id, khoa, buoc, ip):
        """Bật với `khoa`, hoặc tắt khi `khoa` là None. `buoc` là nhịp của mã vừa gõ để bật, không cho dùng lại."""
        with self.ghi() as c:
            c.execute(update(b.accounts).where(b.accounts.c.id == account_id).values(totp_secret=khoa, totp_step=buoc))
            self._nhat_ky(c, account_id, None, "totp", "", "bật" if khoa else "tắt", ip)

    def thu_totp(self, account_id, chu):
        """So mã sáu số lúc đăng nhập. Sai năm lần thì khóa 15 phút, đếm riêng với mật khẩu."""
        def dung():
            with self.ghi() as c:
                t = b.accounts.c
                r = c.execute(select(t.totp_secret, t.totp_step).where(t.id == account_id)).one()
                buoc = r.totp_secret and totp.kiem(r.totp_secret, chu, self.nay, r.totp_step)
                if buoc:
                    c.execute(update(b.accounts).where(t.id == account_id).values(totp_step=buoc))
                return bool(buoc)
        return self._thu(mat_ma.dau_van(str(account_id), "totp"), dung)

    # --- mã khôi phục (Q16) ---
    def cap_ma_khoi_phuc(self, parent_id, ip):
        """Tạo mã mới, chỉ giữ dấu vân. Mã cũ hết dùng được."""
        ma = tao_ma(16)
        with self.ghi() as c:
            c.execute(update(b.accounts).where(b.accounts.c.id == parent_id).values(recovery_hash=mat_ma.dau_van(ma, "khoi-phuc")))
            self._nhat_ky(c, parent_id, None, "recovery", "", "tạo mã mới", ip)
        return "-".join(ma[i:i + 4] for i in range(0, 16, 4))

    def dung_ma_khoi_phuc(self, email, ma, mat_khau_moi, ip):
        t = b.accounts.c
        with self.ghi() as c:
            r = c.execute(select(t.id, t.recovery_hash).where(
                t.email_hash == mat_ma.dau_van(sach_email(email), "email"), t.role == "parent", t.status == "active")).first()
            if not mat_ma.khop(r and r.recovery_hash, mat_ma.dau_van(sach_ma(ma), "khoi-phuc")):
                return None
            c.execute(update(b.accounts).where(t.id == r.id).values(recovery_hash=None, totp_secret=None, totp_step=None))  # mất điện thoại thì đây là đường vào lại
            self._dat_mat_khau(c, r.id, mat_khau_moi)
            self.huy_phien(r.id)
            self._nhat_ky(c, r.id, None, "recovery", "", "đặt lại mật khẩu bằng mã khôi phục", ip)
            return self.tai_khoan(r.id)

    # --- phiên đăng nhập: database chỉ giữ dấu vân của mã phiên ---
    def mo_phien(self, account_id):
        ma = secrets.token_urlsafe(32)
        with self.ghi() as c:
            c.execute(insert(b.sessions).values(token_hash=mat_ma.dau_van(ma, "phien"), account_id=account_id,
                                                expires_at=_iso(self.nay + HAN_PHIEN)))
        return ma

    def nguoi_cua_phien(self, ma):
        """Tài khoản đang đăng nhập, hoặc None nếu phiên sai, hết hạn, đã hủy, hoặc tài khoản bị admin khóa."""
        if not ma:
            return None
        with self.doc() as c:
            r = c.execute(self._lenh_tai_khoan().join(b.sessions, b.sessions.c.account_id == b.accounts.c.id).where(
                b.sessions.c.token_hash == mat_ma.dau_van(ma, "phien"), b.sessions.c.expires_at > _iso(self.nay),
                b.accounts.c.status == "active")).first()
            return r and _dong(r)

    def dong_phien(self, ma):
        with self.ghi() as c:
            c.execute(delete(b.sessions).where(b.sessions.c.token_hash == mat_ma.dau_van(ma or "", "phien")))

    def huy_phien(self, account_id):
        """Đăng xuất một tài khoản ở mọi nơi."""
        with self.ghi() as c:
            c.execute(delete(b.sessions).where(b.sessions.c.account_id == account_id))

    # --- con và máy ---
    def _lenh_con(self, parent_id):
        t = b.children.c
        return select(t.id, t.parent_id, t.name, t.age, t.avatar, t.data_deleted_at, t.pause_until).where(t.parent_id == parent_id).order_by(t.id)

    def con_cua(self, parent_id):
        with self.doc() as c:
            return [_dong(r) for r in c.execute(self._lenh_con(parent_id))]

    def mot_con(self, parent_id, child_id):
        with self.doc() as c:
            r = c.execute(self._lenh_con(parent_id).where(b.children.c.id == child_id)).first()
            if not r:
                raise KhongCo
            return _dong(r)

    def con_cua_be(self, nguoi):
        with self.doc() as c:
            return _dong(c.execute(select(b.children).where(b.children.c.account_id == nguoi["id"])).one())

    def may_cua_con(self, child_id):
        t = b.devices.c
        with self.doc() as c:
            return [_dong(r) for r in c.execute(select(t.id, t.child_id, t.name, t.windows_user, t.last_seen, t.locked_by_parent,
                                                       t.state, t.used_sec, t.policy_version)
                                                .where(t.child_id == child_id, t.revoked_at.is_(None)).order_by(t.id))]

    def mot_may(self, parent_id, device_id):
        t = b.devices.c
        with self.doc() as c:
            r = c.execute(select(t.id, t.child_id, t.name).join(b.children, b.children.c.id == t.child_id).where(
                t.id == device_id, t.revoked_at.is_(None), b.children.c.parent_id == parent_id)).first()
            if not r:
                raise KhongCo
            return _dong(r)

    def email_cua_con(self, child_id):
        with self.doc() as c:
            return c.scalar(select(b.accounts.c.email).join(b.children, b.children.c.account_id == b.accounts.c.id)
                            .where(b.children.c.id == child_id))

    def them_con(self, parent_id, ten, tuoi, hinh, email, mat_khau, ip):
        ten = ten.strip()
        if not ten or len(ten) > 40:
            raise DuLieuSai("Cho biết tên của con.")
        if not 3 <= tuoi <= 15:  # Luật Trẻ em: trẻ em là người dưới 16 tuổi
            raise DuLieuSai("OGK chỉ dùng cho con từ 3 đến 15 tuổi.")
        if "@" not in email.strip("@ ") or len(email) > 254:
            raise DuLieuSai("Email chưa đúng, ví dụ con@example.com.")
        with self.ghi() as c:
            account_id = self._them_tai_khoan(c, "child-view", ten, email, mat_khau)
            if not account_id:
                raise DuLieuSai("Email này đã có người dùng.")
            child_id = c.execute(insert(b.children).values(parent_id=parent_id, account_id=account_id, name=ten, age=tuoi,
                                                           avatar=hinh)).inserted_primary_key[0]
            c.execute(insert(b.policies).values(
                child_id=child_id, version=1, timezone=mac_dinh.MUI_GIO, quota_weekday=mac_dinh.HAN_THUONG,
                quota_weekend=mac_dinh.HAN_CUOI_TUAN, schedule=mac_dinh.LICH, categories=mac_dinh.NHOM))
            self._nhat_ky(c, parent_id, child_id, "child", "", "thêm con", ip)
        return child_id

    def doi_hinh(self, parent_id, child_id, hinh, ten_hinh, ip):
        with self.ghi() as c:
            cu = self.mot_con(parent_id, child_id)["avatar"]
            if cu != hinh:
                c.execute(update(b.children).where(b.children.c.id == child_id).values(avatar=hinh))
                self._nhat_ky(c, parent_id, child_id, "child", f"bạn đồng hành {ten_hinh.get(cu, cu)}", ten_hinh[hinh], ip)
                self._bao_may(child_id)

    def dat_lai_mat_khau_con(self, parent_id, child_id, mat_khau, ip):
        """Đổi mật khẩu và đăng xuất bé ở mọi nơi."""
        with self.ghi() as c:
            self.mot_con(parent_id, child_id)
            account_id = c.scalar(select(b.children.c.account_id).where(b.children.c.id == child_id))
            self._dat_mat_khau(c, account_id, mat_khau)
            self.huy_phien(account_id)
            self._nhat_ky(c, parent_id, child_id, "child", "", "đặt lại mật khẩu", ip)

    def tao_ma_ghep(self, parent_id, child_id, ip):
        ma, han = tao_ma(8), _iso(self.nay + timedelta(minutes=10))
        with self.ghi() as c:
            self.mot_con(parent_id, child_id)
            c.execute(delete(b.enrollments).where(b.enrollments.c.child_id == child_id))
            c.execute(insert(b.enrollments).values(child_id=child_id, code_hash=mat_ma.dau_van(ma, "ghep-may"), expires_at=han))
            self._nhat_ky(c, parent_id, child_id, "device", "", "tạo mã ghép máy", ip)
        return {"code": ma, "child_id": child_id, "expires_at": han}

    def go_may(self, parent_id, device_id, ip):
        with self.ghi() as c:
            may = self.mot_may(parent_id, device_id)
            self._thu_hoi(c, b.devices.c.id == device_id)
            self._nhat_ky(c, parent_id, may["child_id"], "device", may["name"], "đã gỡ", ip)
            return may["name"]

    def _thu_hoi(self, c, dieu_kien):
        """Máy bị gỡ thì xóa tên, chỉ giữ id và dấu vân bí mật để từ chối nếu nó còn gọi về."""
        for child_id in c.scalars(select(b.devices.c.child_id).where(dieu_kien, b.devices.c.revoked_at.is_(None))).all():
            self._bao_may(child_id)
        c.execute(update(b.devices).where(dieu_kien, b.devices.c.revoked_at.is_(None)).values(
            revoked_at=_iso(self.nay), name="", windows_user="", locked_by_parent=False, state=None, used_sec=None, policy_version=None))

    def xoa_du_lieu(self, parent_id, child_id, ip):
        """Q15: xóa lịch sử, yêu cầu, ghép đôi. Giữ tài khoản, luật, và số phút đã dùng hôm nay để bé không được thêm giờ."""
        with self.ghi() as c:
            self.mot_con(parent_id, child_id)
            nay = self.nay
            dung, cong = self._giay_hom_nay(c, child_id, nay)
            nhom = self._giay_nhom(c, self.luat(child_id), nay)
            c.execute(delete(b.kept_usage).where(b.kept_usage.c.child_id == child_id))
            c.execute(insert(b.kept_usage).values(child_id=child_id, day=nay.date().isoformat(), used_sec=dung, granted_sec=cong, by_group=nhom))
            for t in (b.events, b.requests, b.files, b.messages, b.tasks, b.enrollments):
                c.execute(delete(t).where(t.c.child_id == child_id))
            self._thu_hoi(c, b.devices.c.child_id == child_id)
            c.execute(update(b.children).where(b.children.c.id == child_id).values(data_deleted_at=_iso(nay)))
            self._nhat_ky(c, parent_id, child_id, "data", "", "xóa toàn bộ dữ liệu sử dụng", ip)

    # --- số liệu ---
    def _su_kien(self, c, child_id, tu_ngay):
        t = b.events.c
        return [_dong(r) for r in c.execute(select(b.events).where(t.child_id == child_id, t.ts >= f"{tu_ngay}T00:00:00").order_by(t.ts))]

    def _giay_hom_nay(self, c, child_id, nay):
        """(số giây đã dùng, số giây được cộng) của hôm nay, gồm cả phần giữ lại sau khi xóa dữ liệu."""
        ngay = nay.date()
        ev = self._su_kien(c, child_id, ngay)
        giu = c.execute(select(b.kept_usage).where(b.kept_usage.c.child_id == child_id, b.kept_usage.c.day == ngay.isoformat())).first()
        return (tinh.giay_cua_ngay(ev, child_id, ngay, "app_stop") + (giu.used_sec if giu else 0),
                tinh.giay_cua_ngay(ev, child_id, ngay, "override_granted") + (giu.granted_sec if giu else 0))

    def _giay_nhom(self, c, luat, nay, device_id=None):
        """{nhóm: số giây đã dùng hôm nay}. Có `device_id` thì chỉ tính máy đó, không thì gồm cả phần giữ lại sau khi xóa dữ liệu."""
        ngay, child_id = nay.date(), luat["child_id"]
        ev = [e for e in self._su_kien(c, child_id, ngay) if device_id in (None, e["device_id"])]
        tong = tinh.giay_nhom(ev, luat, child_id, ngay)
        giu = None if device_id else c.scalar(select(b.kept_usage.c.by_group).where(
            b.kept_usage.c.child_id == child_id, b.kept_usage.c.day == ngay.isoformat()))
        return {ma: tong.get(ma, 0) + (giu or {}).get(ma, 0) for ma in {*tong, *(giu or {})}}

    def _cong_hom_nay(self, c, child_id, nay):
        """[(lúc cộng, số phút)] của hôm nay. Phần giữ lại sau khi xóa dữ liệu thì chỉ còn tổng, tính từ 0 giờ."""
        ngay = nay.date()
        ds = [(datetime.fromisoformat(e["ts"]), e["duration_sec"] // 60) for e in self._su_kien(c, child_id, ngay) if e["type"] == "override_granted"]
        giu = c.scalar(select(b.kept_usage.c.granted_sec).where(b.kept_usage.c.child_id == child_id, b.kept_usage.c.day == ngay.isoformat()))
        return tinh.tru_lan_bot(([(datetime.combine(ngay, datetime.min.time(), tinh.GIO_VN), giu // 60)] if giu else []) + ds)

    def tinh_hinh(self, parent_id, child_id):
        """Mọi thứ trang Tổng quan cần cho một con. Cách tính giờ dùng chung với máy của bé, để hai bên không nói khác nhau."""
        with self.doc() as c:
            nay, con, luat = self.nay, self.mot_con(parent_id, child_id), self.luat(child_id)
            dung, _ = self._giay_hom_nay(c, child_id, nay)
            may = [{**m, "online": nay - (thay := datetime.fromisoformat(m["last_seen"])) < timedelta(minutes=3),
                    "dung": m["used_sec"] // 60 if m["used_sec"] is not None and thay.date() == nay.date() else None,
                    "luat_moi": None if m["policy_version"] is None else m["policy_version"] == luat["version"]}
                   for m in self.may_cua_con(child_id)]
            ev = self._su_kien(c, child_id, nay.date())
            for m in may:
                xem = m["online"] and m["state"] in (None, "mo")
                m["app"], m["trang"], m["trang_luc"] = tinh.dang_dung(ev, m, may_tu_goi) if xem else (None, None, None)
            t = luat_gio.tom_tat(luat, nay, dung, self._cong_hom_nay(c, child_id, nay), any(m["locked_by_parent"] for m in may),
                                  con["pause_until"] and datetime.fromisoformat(con["pause_until"]))
            return {"con": con, "may": may, "nhom_app": {a["name"]: a["category"] for a in luat["apps"]}, "web_groups": luat["web_groups"], "tin_con": self.chua_doc(child_id), "trong_lich": tinh.duoc_dung_theo_lich(luat, nay), **t,
                    "nhom": tinh.gio_nhom(luat, self._giay_nhom(c, luat, nay)),
                    "yeu_cau": [y for y in self.yeu_cau(parent_id, True) if y["child_id"] == child_id]}

    def bao_cao(self, parent_id, child_id, ngay=None):
        """Số liệu một ngày (có `ngay`) hoặc bảy ngày gần nhất."""
        with self.doc() as c:
            nay, con, luat = self.nay, self.mot_con(parent_id, child_id), self.luat(child_id)
            ev = self._su_kien(c, child_id, nay.date() - timedelta(days=6))
            tuan = tinh.theo_ngay(ev, luat, child_id, nay)
            tu, den = (ngay, ngay) if ngay else (tuan[0]["ngay"], tuan[-1]["ngay"])
            t = b.requests.c
            so_yeu_cau = c.scalar(select(func.count()).where(t.child_id == child_id, t.created_at >= f"{tu}T00:00:00",
                                                             t.created_at < f"{den + timedelta(days=1)}T00:00:00"))
        nhom = {a["name"]: a["category"] for a in luat["apps"]}
        chan_het = tinh.dem(ev, child_id, tu, den, {"blocked_app", "blocked_domain"}, toi_da=10**6)
        chan = [x for x in chan_het if not la_doh(x[0])]
        trang = tinh.dem(ev, child_id, tu, den, {"domain_query"}, toi_da=10**6)
        tong = sum(t["phut"] for t in tuan if tu <= t["ngay"] <= den)
        gio = tinh.theo_gio(ev, child_id, ngay) if ngay else None
        app = tinh.dem(ev, child_id, tu, den, {"app_stop"}, "phut", 10**6)
        return {"con": con, "nhom_app": nhom, "web_groups": luat["web_groups"], "tuan": tuan, "gio": gio and [(i, gio[i]) for i in tinh.khung_gio(gio)], "tong": tong,
                "trung_binh": tong // len(tuan), "bi_chan": chan[:10], "so_lan_chan": sum(s for _, s in chan),
                "chan_nen": sum(s for ten, s in chan_het if la_doh(ten)),
                "ung_dung": [(ten, p, nhom.get(ten, "chua_phan_loai")) for ten, p in app if p and not mac_dinh.la_he_thong(ten)][:10],
                "he_thong": sum(p for ten, p in app if mac_dinh.la_he_thong(ten)),
                "ten_mien": [x for x in trang if x[0] not in mac_dinh.MIEN_NEN][:10],
                "mien_nen": sum(s for ten, s in trang if ten in mac_dinh.MIEN_NEN), "so_yeu_cau": so_yeu_cau,
                "dong": tinh.dong_thoi_gian(ev, child_id, ngay or nay.date(), may_tu_goi)}

    # --- nhật ký kiểm toán ---
    def _nhat_ky(self, c, actor_id, child_id, muc, cu, moi, ip, device_id=None, luc=None):
        c.execute(insert(b.audit).values(ts=luc or _iso(self.nay), actor_id=actor_id, device_id=device_id, ip=ip, child_id=child_id,
                                         field=muc, old=cu, new=moi))

    def ghi_tu_may(self, device_id, muc, cu, moi, ip, luc=None):
        """Q9: máy của bé báo chỉnh đồng hồ (clock), tắt khay (tray), gỡ cài đặt (uninstall). `luc` là lúc xảy ra, có thể trước khi có mạng."""
        if muc not in ("clock", "tray", "uninstall"):
            raise DuLieuSai("Loại ghi nhận không đúng.")
        with self.ghi() as c:
            child_id = c.scalar(select(b.devices.c.child_id).where(b.devices.c.id == device_id, b.devices.c.revoked_at.is_(None)))
            if not child_id:
                raise KhongCo
            self._nhat_ky(c, None, child_id, muc, cu, moi, ip, device_id, luc)

    def nhat_ky(self, parent_id, child_id=None, trang=None):
        t = b.audit.c
        with self.doc() as c:
            con = {x["id"]: x for x in self.con_cua(parent_id)}
            if child_id and child_id not in con:
                raise KhongCo
            cua_ai = t.child_id == child_id if child_id else or_(
                t.child_id.in_(select(b.children.c.id).where(b.children.c.parent_id == parent_id)),
                and_(t.child_id.is_(None), t.actor_id == parent_id))
            ds = self._phan_trang(c, select(
                b.audit, b.accounts.c.name.label("actor"), b.devices.c.name.label("may")).select_from(
                b.audit.outerjoin(b.accounts, b.accounts.c.id == t.actor_id).outerjoin(b.devices, b.devices.c.id == t.device_id))
                .where(cua_ai).order_by(t.ts.desc(), t.id.desc()), trang)
        for n in ds:
            n["child"] = con.get(n["child_id"])
            n["actor"] = n["actor"] or n["may"] or "Máy đã gỡ"
            n["muc"], n["cu"], n["moi"] = tinh.chu_nhat_ky(n)
        return ds

    # --- luật ---
    def luat(self, child_id):
        with self.doc() as c:
            luat = _dong(c.execute(select(b.policies).where(b.policies.c.child_id == child_id)).one())
            for khoa, t in (("apps", b.policy_apps), ("domains", b.policy_domains)):
                luat[khoa] = [{k: v for k, v in _dong(r).items() if k != "policy_id"}
                              for r in c.execute(select(t).where(t.c.policy_id == luat["id"]))]
            return luat

    def _doi_luat(self, c, parent_id, child_id, muc, cu, moi, ip, **cot):
        """Mỗi thay đổi tăng số phiên bản và ghi một dòng nhật ký."""
        t = b.policies
        c.execute(update(t).where(t.c.child_id == child_id).values(version=t.c.version + 1, **cot))
        self._nhat_ky(c, parent_id, child_id, muc, cu, moi, ip)
        self._bao_may(child_id)

    def _luat_cua_con(self, parent_id, child_id):
        self.mot_con(parent_id, child_id)
        return self.luat(child_id)

    def dat_gio(self, parent_id, child_id, thuong, cuoi_tuan, lich, ip):
        """Lưu hạn mức và lịch tuần. Trả số mục thật sự thay đổi."""
        with self.ghi() as c:
            luat, doi = self._luat_cua_con(parent_id, child_id), 0
            if not all(0 <= p <= 1440 for p in (thuong, cuoi_tuan)):
                raise DuLieuSai("Hạn mức phải từ 0 phút đến 24 giờ.")
            if len(lich) != 7 or not all(re.fullmatch("[01]{48}", d) for d in lich):
                raise DuLieuSai("Lịch tuần bị thiếu ô. Bạn tải lại trang rồi thử lại.")
            for muc, moi in (("quota_weekday", thuong), ("quota_weekend", cuoi_tuan)):
                if luat[muc] != moi:
                    self._doi_luat(c, parent_id, child_id, muc, str(luat[muc]), str(moi), ip, **{muc: moi})
                    doi += 1
            dang = list(luat["schedule"])
            for i, (cu, moi) in enumerate(zip(luat["schedule"], lich)):
                if cu != moi:
                    dang[i] = moi
                    self._doi_luat(c, parent_id, child_id, "schedule", f"{tinh.THU[i]} {tinh.chu_lich(cu)}",
                                   f"{tinh.THU[i]} {tinh.chu_lich(moi)}", ip, schedule=list(dang))
                    doi += 1
            return doi

    def dat_nhom(self, parent_id, child_id, nhom, cho, ip):
        with self.ghi() as c:
            ds = self._luat_cua_con(parent_id, child_id)["categories"]
            if ds.get(nhom) is None:
                raise KhongCo
            moi = "allow" if cho else "block"
            if ds[nhom] != moi:
                ten = tinh.TEN_NHOM[nhom]
                t = b.policy_apps  # chặn hay mở cả nhóm thì ứng dụng trong nhóm cũng theo; sau đó vẫn chỉnh riêng từng cái được
                c.execute(update(t).where(t.c.policy_id == self.luat(child_id)["id"], t.c.category == nhom).values(action=moi))
                self._doi_luat(c, parent_id, child_id, "categories", f"{'chặn' if cho else 'cho phép'} {ten}",
                               f"{'cho phép' if cho else 'chặn'} {ten}", ip, categories={**ds, nhom: moi})

    def dat_gioi_han(self, parent_id, child_id, nhom, phut, ip):
        """Số phút một ngày của một nhóm, 0 là không giới hạn (Q29)."""
        with self.ghi() as c:
            luat = self._luat_cua_con(parent_id, child_id)
            if luat["categories"].get(nhom) is None:
                raise KhongCo
            if phut and phut not in tinh.GIOI_HAN_NHOM:
                raise DuLieuSai("Bạn chọn một số phút có trong danh sách.")
            cu = luat["limits"].get(nhom, 0)
            if cu != phut:
                chu = lambda p: f"{tinh.TEN_NHOM[nhom]} {tinh.chu_phut(p) + ' một ngày' if p else 'không giới hạn'}"
                moi = {k: v for k, v in luat["limits"].items() if k != nhom} | ({nhom: phut} if phut else {})
                self._doi_luat(c, parent_id, child_id, "limits", chu(cu), chu(phut), ip, limits=moi)

    def dat_ung_dung(self, parent_id, child_id, bam, cho, ip):
        with self.ghi() as c:
            luat = self._luat_cua_con(parent_id, child_id)
            app = next((a for a in luat["apps"] if a["sha256"] == bam), None)
            if not app:
                raise KhongCo
            moi = "allow" if cho else "block"
            if app["action"] != moi:
                t = b.policy_apps
                cung = and_(t.c.name == app["name"], t.c.exe == app["exe"])  # các bản cũ, mới của cùng một ứng dụng
                c.execute(update(t).where(t.c.policy_id == luat["id"], or_(t.c.sha256 == bam, cung)).values(action=moi))
                self._doi_luat(c, parent_id, child_id, "apps", f"{'chặn' if cho else 'cho phép'} {app['name']}",
                               f"{'cho phép' if cho else 'chặn'} {app['name']}", ip)

    def ds_ung_dung(self, child_id):
        """Danh sách cho trang Ứng dụng: mỗi ứng dụng một dòng, dù máy đã gặp nhiều bản. `moi`: máy vừa báo trong 3 ngày."""
        moc, ds = _iso(self.nay - timedelta(days=3)), {}
        apps = self.luat(child_id)["apps"]
        for a in sorted((a for a in apps if not mac_dinh.la_he_thong(a["name"])), key=lambda a: a["added_at"] or ""):
            ds.setdefault((a["name"], a["exe"] or a["sha256"]), {**a, "moi": (a["added_at"] or "") >= moc})
        ten = [n for n, _ in ds]
        return [{**a, "nhan": f"{a['name']} ({a['exe']})" if ten.count(a["name"]) > 1 and a["exe"] else a["name"]} for a in ds.values()]

    def dat_ten_mien(self, parent_id, child_id, ten, cho, ip):
        with self.ghi() as c:
            luat, ten = self._luat_cua_con(parent_id, child_id), sach_ten_mien(ten)
            for m in self.luon_mo():
                if not cho and (ten == m["domain"] or ten.endswith("." + m["domain"]) or m["domain"].endswith("." + ten)):
                    raise DuLieuSai(f"Không chặn được: {m['name']} luôn được mở để con an toàn.")
            cu = next((d for d in luat["domains"] if d["domain"] == ten), None)
            moi = "allow" if cho else "block"
            if not cu or cu["action"] != moi:
                t = b.policy_domains
                c.execute(delete(t).where(t.c.policy_id == luat["id"], t.c.domain == ten))
                c.execute(insert(t).values(policy_id=luat["id"], domain=ten, action=moi))
                chu = {"allow": "cho phép", "block": "chặn"}
                self._doi_luat(c, parent_id, child_id, "domains", f"{chu[cu['action']]} {ten}" if cu else "", f"{chu[moi]} {ten}", ip)
            return ten

    def dat_nhom_web(self, parent_id, child_id, ten, nhom, them, ip):
        """Thêm trang vào một nhóm, hoặc bỏ ra (về nhóm có sẵn của nó, không có thì thành chưa phân loại). Trả tên miền đã làm sạch."""
        with self.ghi() as c:
            luat, ten = self._luat_cua_con(parent_id, child_id), sach_ten_mien(ten)
            if nhom not in tinh.TEN_NHOM:
                raise KhongCo
            if any(ten == m["domain"] or ten.endswith("." + m["domain"]) or m["domain"].endswith("." + ten) for m in self.luon_mo()):
                raise DuLieuSai("Trang này luôn được mở để con an toàn, không xếp vào nhóm nào.")
            rieng, goc = luat["web_groups"], nhom_cua(ten)
            cu, moi = nhom_cua(ten, rieng), nhom if them else goc if goc != nhom else "chua_phan_loai"
            if cu != moi:
                sau = {k: v for k, v in rieng.items() if k != ten}
                if nhom_cua(ten, sau) != moi:
                    sau[ten] = moi
                if len(sau) > 500:
                    raise DuLieuSai("Đã có 500 trang tự xếp. Bạn bỏ bớt rồi thêm tiếp.")
                self._doi_luat(c, parent_id, child_id, "categories", f"{ten}: {tinh.TEN_NHOM[cu]}", f"{ten}: {tinh.TEN_NHOM[moi]}", ip, web_groups=sau)
            return ten

    def web_da_dung(self, child_id, toi_da=20):
        """[(tên miền, số lượt, đang được mở không)] của 7 ngày qua, gồm cả lần bị chặn. Bỏ trang máy tự gọi và trang luôn mở; trang đã có luật riêng thì nằm ở danh sách kia."""
        with self.doc() as c:
            luat, nay = self.luat(child_id), self.nay.date()
            ev = self._su_kien(c, child_id, nay - timedelta(days=6))
        loc, bo = BoLoc(luat, self.luon_mo()), {d["domain"] for d in luat["domains"]} | {cap_hai(m["domain"]) for m in self.luon_mo()}
        ds = [(ten, so) for ten, so in tinh.dem(ev, child_id, nay - timedelta(days=6), nay, {"domain_query", "blocked_domain"}, toi_da=10**6)
              if ten not in bo and not may_tu_goi("domain_query", ten)]
        return [(ten, so, loc.hoi(ten)["cho"]) for ten, so in ds[:toi_da]]

    def bo_ten_mien(self, parent_id, child_id, ten, ip):
        with self.ghi() as c:
            luat, t = self._luat_cua_con(parent_id, child_id), b.policy_domains
            if not c.execute(delete(t).where(t.c.policy_id == luat["id"], t.c.domain == ten)).rowcount:
                raise KhongCo
            self._doi_luat(c, parent_id, child_id, "domains", ten, "bỏ khỏi danh sách riêng", ip)

    def luon_mo(self):
        return mac_dinh.LUON_MO

    # --- lệnh ---
    def cong_gio(self, parent_id, child_id, phut, ip):
        with self.ghi() as c:
            self.mot_con(parent_id, child_id)
            may = self.may_cua_con(child_id)
            if not may:
                raise DuLieuSai("Con chưa có máy nào được ghép nên chưa cộng giờ được.")
            self._them_su_kien(c, child_id, may[0]["id"], "override_granted", "", phut * 60)
            self._nhat_ky(c, parent_id, child_id, "command", "", f"cộng {phut} phút", ip)
            self._bao_may(child_id)

    def bot_gio(self, parent_id, child_id, phut, ip):
        """Bớt giờ hôm nay, trả số phút bớt thật. Luôn chừa một phút để trẻ kịp lưu bài; muốn dừng hẳn thì có Khóa ngay."""
        with self.ghi() as c:
            t = self.tinh_hinh(parent_id, child_id)
            phut = min(phut, t["con_lai"] - 1)
            if not t["may"] or phut < 1:
                raise DuLieuSai("Con không còn phút nào để bớt." if t["may"] else "Con chưa có máy nào được ghép nên chưa bớt giờ được.")
            self._them_su_kien(c, child_id, t["may"][0]["id"], "override_granted", "", -phut * 60)
            self._nhat_ky(c, parent_id, child_id, "command", "", f"bớt {phut} phút", ip)
            self._bao_may(child_id)
            return phut

    def _them_su_kien(self, c, child_id, device_id, loai, subject, giay):
        c.execute(insert(b.events).values(
            ts=_iso(self.nay), device_id=device_id, child_id=child_id, type=loai, subject=subject, duration_sec=giay,
            policy_id=c.scalar(select(b.policies.c.id).where(b.policies.c.child_id == child_id))))

    def dat_khoa(self, parent_id, child_id, khoa, ip):
        with self.ghi() as c:
            self.mot_con(parent_id, child_id)
            c.execute(update(b.devices).where(b.devices.c.child_id == child_id, b.devices.c.revoked_at.is_(None))
                      .values(locked_by_parent=khoa))
            if khoa:  # Khóa ngay thắng tạm nghỉ
                c.execute(update(b.children).where(b.children.c.id == child_id).values(pause_until=None))
            self._nhat_ky(c, parent_id, child_id, "command", "", "khóa ngay" if khoa else "mở khóa", ip)
            self._bao_may(child_id)

    def tam_nghi(self, parent_id, child_id, bat, ip):
        """Tạm dừng mọi kiểm soát trong hai giờ, hoặc kiểm soát lại ngay (Q38)."""
        with self.ghi() as c:
            self.mot_con(parent_id, child_id)
            den = self.nay + timedelta(hours=2)
            c.execute(update(b.children).where(b.children.c.id == child_id).values(pause_until=_iso(den) if bat else None))
            if bat:
                c.execute(update(b.devices).where(b.devices.c.child_id == child_id).values(locked_by_parent=False))
            self._nhat_ky(c, parent_id, child_id, "command", "", f"tạm nghỉ kiểm soát tới {den:%H:%M}" if bat else "kiểm soát lại, hết tạm nghỉ", ip)
            self._bao_may(child_id)

    def dat_nghi_mat(self, parent_id, child_id, bat, ip):
        with self.ghi() as c:
            if self._luat_cua_con(parent_id, child_id)["eye_break"] != bat:
                self._doi_luat(c, parent_id, child_id, "eye_break", "tắt" if bat else "bật", "bật" if bat else "tắt", ip, eye_break=bat)

    # --- nhiệm vụ thưởng giờ (Q36) ---
    def giao_nhiem_vu(self, parent_id, child_id, chu, phut, ip):
        chu = " ".join(chu.split())
        if not 1 <= len(chu) <= 100 or phut not in PHUT_THUONG:
            raise DuLieuSai("Bạn viết nhiệm vụ từ 1 đến 100 chữ cái và chọn số phút thưởng.")
        with self.ghi() as c:
            self.mot_con(parent_id, child_id)
            if len([n for n in self.nhiem_vu(child_id) if n["status"] in ("open", "done")]) >= 10:
                raise DuLieuSai("Con đang có 10 nhiệm vụ. Bạn đợi con làm bớt rồi giao thêm.")
            c.execute(insert(b.tasks).values(child_id=child_id, text=chu, minutes=phut, created_at=_iso(self.nay), status="open"))
            self._nhat_ky(c, parent_id, child_id, "task", "", f"giao: {chu}, thưởng {phut} phút", ip)
            self.nhan_con(parent_id, child_id, f"Nhiệm vụ mới: {chu}. Xong được thưởng {phut} phút!")

    def nhiem_vu(self, child_id, so=20):
        """Việc đang chờ đứng trước, rồi tới cái mới nhất. Nơi gọi phải kiểm con là của ai."""
        t = b.tasks.c
        with self.doc() as c:
            return self._kem_tep(c, "task_id", [_dong(r) for r in c.execute(select(b.tasks).where(t.child_id == child_id).order_by(
                t.status != "done", t.status != "open", t.id.desc()).limit(so))])

    def bao_xong(self, child_id, id_, tep=()):
        """Con bấm "Em làm xong", có thể kèm ảnh cho ba mẹ xem (Q40). Chỉ nhận nhiệm vụ của chính con đó. Nộp lại thì ảnh mới thay ảnh cũ."""
        t = b.tasks.c
        with self.ghi() as c:
            if not c.execute(update(b.tasks).where(t.id == id_, t.child_id == child_id, t.status == "open").values(status="done", done_at=_iso(self.nay))).rowcount:
                raise KhongCo
            c.execute(delete(b.files).where(b.files.c.task_id == id_))
            self._them_tep(c, child_id, tep, task_id=id_)

    def cham_nhiem_vu(self, parent_id, id_, viec, ip):
        """`viec`: thuong (cộng giờ), lam_lai (trả về cho con), huy. Bấm hai lần không cộng giờ hai lần."""
        t = b.tasks.c
        with self.ghi() as c:
            n = c.execute(select(t.child_id, t.status, t.minutes, t.text).join(b.children, b.children.c.id == t.child_id).where(
                t.id == id_, b.children.c.parent_id == parent_id)).first()
            if not n or viec not in ("thuong", "lam_lai", "huy"):
                raise KhongCo
            if n.status not in ("open", "done"):
                return False
            if viec == "thuong":
                self.cong_gio(parent_id, n.child_id, n.minutes, ip)
                self.nhan_con(parent_id, n.child_id, f"Giỏi lắm! Em được thưởng {n.minutes} phút vì: {n.text}.")
            elif viec == "lam_lai":
                self.nhan_con(parent_id, n.child_id, f"Em xem lại nhiệm vụ này nhé: {n.text}.")
            else:
                self._nhat_ky(c, parent_id, n.child_id, "task", f"giao: {n.text}, thưởng {n.minutes} phút", "đã bỏ", ip)
            c.execute(update(b.tasks).where(t.id == id_).values(status={"thuong": "approved", "lam_lai": "open", "huy": "cancelled"}[viec],
                                                                done_at=None if viec == "lam_lai" else t.done_at, answered_at=_iso(self.nay)))
            return True

    # --- yêu cầu ---
    def yeu_cau(self, parent_id, dang_cho=None, trang=None):
        t = b.requests.c
        lenh = select(b.requests).join(b.children, b.children.c.id == t.child_id).where(b.children.c.parent_id == parent_id)
        if dang_cho is not None:
            lenh = lenh.where((t.status == "pending") if dang_cho else (t.status != "pending"))
        with self.doc() as c:
            con = {x["id"]: x for x in self.con_cua(parent_id)}
            ds = self._phan_trang(c, lenh.order_by(func.coalesce(t.answered_at, t.created_at).desc(), t.id.desc()), trang)
        for y in ds:
            y["child"] = con[y["child_id"]]
        return ds

    def so_cho(self, parent_id):
        """Số yêu cầu đang chờ, hiện trên thanh menu."""
        with self.doc() as c:
            dem = lambda bang, cho: c.scalar(select(func.count()).select_from(bang.join(b.children, b.children.c.id == bang.c.child_id))
                                             .where(b.children.c.parent_id == parent_id, bang.c.status == cho))
            tin = c.scalar(select(func.count()).select_from(b.messages.join(b.children, b.children.c.id == b.messages.c.child_id))
                           .where(b.children.c.parent_id == parent_id, b.messages.c.from_child, b.messages.c.shown_at.is_(None)))
            return dem(b.requests, "pending") + dem(b.tasks, "done") + tin

    def yeu_cau_cua_be(self, child_id, trang=None):
        """Đang chờ đứng trước, rồi tới cái mới nhất."""
        t = b.requests.c
        with self.doc() as c:
            return self._phan_trang(c, select(b.requests).where(t.child_id == child_id).order_by(
                (t.status != "pending"), t.created_at.desc(), t.id.desc()), trang)

    # --- ảnh và giọng nói (Q35, Q40) ---
    def _them_tep(self, c, child_id, tep, **cua):
        t = b.files.c
        if tep and c.scalar(select(func.count()).where(t.child_id == child_id, t.created_at >= f"{self.nay.date()}T00:00:00")) + len(tep) > TEP_MOT_NGAY:
            raise DuLieuSai(f"Hôm nay đã gửi {TEP_MOT_NGAY} ảnh và đoạn ghi âm rồi. Mai gửi tiếp nhé.")
        for loai, kieu, noi_dung in tep:
            c.execute(insert(b.files).values(child_id=child_id, kind=loai, mime=kieu, data=noi_dung, created_at=_iso(self.nay), **cua))

    def _kem_tep(self, c, cot, ds):
        """Gắn `tep` = [{id, kind}] vào từng dòng. Không đọc nội dung tệp ở đây, kẻo phải giải mã hết mỗi lần mở trang."""
        t, theo = b.files.c, {}
        for r in c.execute(select(t.id, t.kind, t[cot].label("cua")).where(t[cot].in_([x["id"] for x in ds])).order_by(t.id)):
            theo.setdefault(r.cua, []).append({"id": r.id, "kind": r.kind})
        return [{**x, "tep": theo.get(x["id"], [])} for x in ds]

    def xem_tep(self, account_id, id_):
        """(kiểu, nội dung) của một tệp, chỉ khi người hỏi là phụ huynh của đứa trẻ đó hoặc chính trẻ."""
        t, con = b.files.c, b.children.c
        with self.doc() as c:
            r = c.execute(select(t.mime, t.data).join(b.children, con.id == t.child_id).where(
                t.id == id_, (con.parent_id == account_id) | (con.account_id == account_id))).first()
        if not r:
            raise KhongCo
        return r.mime, r.data

    # --- ba mẹ nhắn cho con (Q35) ---
    def nhan_con(self, parent_id, child_id, chu, tep=()):
        chu = " ".join(chu.split())
        if len(chu) > 200 or not (chu or tep):
            raise DuLieuSai("Bạn viết từ 1 đến 200 chữ cái, hoặc gửi ảnh, giọng nói.")
        with self.ghi() as c:
            self.mot_con(parent_id, child_id)
            id_ = c.execute(insert(b.messages).values(child_id=child_id, text=chu, sent_at=_iso(self.nay))).inserted_primary_key[0]
            self._them_tep(c, child_id, tep, message_id=id_)
            self._bao_may(child_id)

    def con_nhan(self, child_id, chu, tep=()):
        """Con nhắn cho ba mẹ. Id con lấy từ phiên đăng nhập."""
        chu = " ".join(chu.split())
        if len(chu) > 200 or not (chu or tep):
            raise DuLieuSai("Em viết từ 1 đến 200 chữ cái, hoặc gửi ảnh, giọng nói nhé.")
        with self.ghi() as c:
            t = b.messages.c
            if c.scalar(select(func.count()).where(t.child_id == child_id, t.from_child, t.sent_at >= f"{self.nay.date()}T00:00:00")) >= 100:
                raise DuLieuSai("Hôm nay em nhắn nhiều rồi. Mai mình nhắn tiếp nhé.")
            id_ = c.execute(insert(b.messages).values(child_id=child_id, text=chu, sent_at=_iso(self.nay), from_child=True)).inserted_primary_key[0]
            self._them_tep(c, child_id, tep, message_id=id_)

    def chua_doc(self, child_id):
        """Tin của con mà ba mẹ chưa mở xem, cũ đứng trước."""
        t = b.messages.c
        with self.doc() as c:
            return self._kem_tep(c, "message_id", [_dong(r) for r in c.execute(
                select(b.messages).where(t.child_id == child_id, t.from_child, t.shown_at.is_(None)).order_by(t.id))])

    def da_doc(self, parent_id, child_id):
        t = b.messages.c
        with self.ghi() as c:
            self.mot_con(parent_id, child_id)
            c.execute(update(b.messages).where(t.child_id == child_id, t.from_child, t.shown_at.is_(None)).values(shown_at=_iso(self.nay)))

    def loi_nhan(self, child_id, so=10, hom_nay=False, tu_ba_me=False):
        """Trò chuyện với một con, mới nhất đứng trước. Nơi gọi phải kiểm con là của ai."""
        t = b.messages.c
        with self.doc() as c:
            lenh = select(b.messages).where(t.child_id == child_id).order_by(t.id.desc()).limit(so)
            if tu_ba_me:
                lenh = lenh.where(~t.from_child)
            return self._kem_tep(c, "message_id", [_dong(r) for r in c.execute(lenh.where(t.sent_at >= f"{self.nay.date()}T00:00:00") if hom_nay else lenh)])

    def bi_chan_cua_be(self, child_id, so_ngay):
        """Thứ bị chặn trong mấy ngày gần đây: [{ten, luot, ly_do, da_bao}]. `ly_do` là None nếu nay đã được mở.

        `het_gio`: chỉ vì nhóm đã hết giờ hôm nay, nên không phải chặn nhầm.
        """
        with self.doc() as c:
            nay, luat = self.nay.date(), self.luat(child_id)
            het = tinh.ap_gioi_han(luat, self._giay_nhom(c, luat, self.nay))
            tu = nay - timedelta(days=so_ngay - 1)
            ev = self._su_kien(c, child_id, tu)
            da_bao = {y["subject"] for y in self.yeu_cau_cua_be(child_id) if y["status"] == "pending"}
        ds = [x for x in tinh.dem(ev, child_id, tu, nay, {"blocked_app", "blocked_domain"}, toi_da=30) if not la_doh(x[0])][:20]
        chan = {ten: self._ly_do_chan(luat, ten) for ten, _ in ds}
        return [{"ten": ten, "luot": luot, "ly_do": chan[ten] or self._ly_do_chan(het, ten),
                 "het_gio": not chan[ten] and bool(self._ly_do_chan(het, ten)), "da_bao": ten in da_bao} for ten, luot in ds]

    def _luat_chan_rieng(self, luat, ten):
        """Các tên miền con của `ten` đang bị chặn riêng. Sự kiện chỉ ghi tên cấp hai nên phải tìm ngược lại (NT2)."""
        return [d["domain"] for d in luat["domains"] if d["action"] == "block" and (d["domain"] == ten or d["domain"].endswith("." + ten))]

    def _ly_do_chan(self, luat, ten):
        """Vì sao đang bị chặn, theo đúng cách máy của bé quyết định: cả luật riêng lẫn nhóm. Không còn bị chặn thì None."""
        if any(a["name"] == ten for a in luat["apps"]):
            return tinh.ly_do_chan(luat, ten)
        rieng = self._luat_chan_rieng(luat, ten)
        return "ba mẹ chặn riêng trang này" if rieng == [ten] else BoLoc(luat, self.luon_mo()).hoi(ten)["ly_do"] or (
            f"ba mẹ chặn riêng {', '.join(rieng)}" if rieng else None)

    def gui_yeu_cau(self, child_id, loai, phut, ten, ly_do, device_id=None, luc=None):
        """`device_id` có khi bé gửi từ khay; gửi từ web thì không biết máy nào nên lấy máy đầu tiên.

        `luc` là lúc bé bấm gửi, có thể từ hôm trước nếu lúc đó máy mất mạng.
        """
        with self.ghi() as c:
            may, luc = self.may_cua_con(child_id), luc or _iso(self.nay)
            if loai == "more_time":
                ten = ""
                if phut not in (15, 30, 45, 60) or not may:
                    raise DuLieuSai("Chưa gửi được. Em tải lại trang rồi thử lại nhé.")
                if tinh.dang_xin(self.yeu_cau_cua_be(child_id), luc):
                    raise DuLieuSai("Em đã xin rồi. Đợi ba mẹ trả lời nhé.")
            elif loai == "wrong_block":
                phut = None
                x = next((x for x in self.bi_chan_cua_be(child_id, 7) if x["ten"] == ten and x["ly_do"] and not x["het_gio"]), None)
                if not x:
                    raise DuLieuSai("Em chọn một thứ bị chặn nhé.")
                if x["da_bao"]:
                    raise DuLieuSai("Em đã báo rồi. Đợi ba mẹ trả lời nhé.")
            else:
                raise KhongCo
            if not ly_do:
                raise DuLieuSai("Em nói lý do để ba mẹ hiểu nhé.")
            may_id = device_id or (may[0]["id"] if may else None)
            c.execute(insert(b.requests).values(child_id=child_id, device_id=may_id, kind=loai, minutes=phut, subject=ten,
                                                reason=ly_do[:200], created_at=luc, status="pending", reply=""))
            if may:
                self._them_su_kien(c, child_id, may_id, "unlock_request", ten, 0)
            self._bao_may(child_id)

    def tra_loi(self, parent_id, id_, dong_y, phut, loi_nhan, ip):
        """Trả lời một yêu cầu. Đã trả lời rồi thì trả False, để bấm hai lần không cộng giờ hai lần."""
        t = b.requests.c
        with self.ghi() as c:
            y = c.execute(select(t.kind, t.status, t.subject, t.child_id).join(b.children, b.children.c.id == t.child_id).where(
                t.id == id_, b.children.c.parent_id == parent_id)).first()
            if not y:
                raise KhongCo
            if y.status != "pending":
                return False
            if dong_y and y.kind == "more_time":
                self.cong_gio(parent_id, y.child_id, phut, ip)
            elif dong_y:
                luat = self.luat(y.child_id)
                app = [a for a in luat["apps"] if a["name"] == y.subject]
                for a in app:
                    self.dat_ung_dung(parent_id, y.child_id, a["sha256"], True, ip)
                if not app:  # mở đúng những tên đang bị chặn, rồi mở cả tên chính nếu nhóm của nó bị chặn
                    for ten in self._luat_chan_rieng(luat, y.subject):
                        self.dat_ten_mien(parent_id, y.child_id, ten, True, ip)
                    if self._ly_do_chan(self.luat(y.child_id), y.subject) or not self._luat_chan_rieng(luat, y.subject):
                        self.dat_ten_mien(parent_id, y.child_id, y.subject, True, ip)
            c.execute(update(b.requests).where(t.id == id_).values(
                status="approved" if dong_y else "denied", granted_minutes=phut if dong_y and y.kind == "more_time" else None,
                reply=loi_nhan.strip()[:200], answered_at=_iso(self.nay), answered_by=parent_id))
            self._bao_may(y.child_id)
            return True

    # --- vé vào web từ khay ---
    def tao_ve_khay(self, child_id):
        with self.doc() as c:
            account_id = c.scalar(select(b.children.c.account_id).where(b.children.c.id == child_id))
        if not account_id:
            raise KhongCo
        ve = secrets.token_urlsafe(32)
        self.ve_khay[mat_ma.dau_van(ve, "ve-khay")] = (account_id, self.nay + timedelta(seconds=60))
        return ve

    def dung_ve_khay(self, ve):
        """Vé dùng một lần, sống 60 giây. Sai, cũ hay đã dùng đều trả None."""
        id_, han = self.ve_khay.pop(mat_ma.dau_van(ve, "ve-khay"), (None, None))
        a = self.tai_khoan(id_) if id_ and self.nay < han else None
        return a if a and a["status"] == "active" else None

    # --- quản trị: chỉ đụng tới tài khoản phụ huynh, không đọc children, devices, events, policies ---
    def ds_phu_huynh(self, trang=None):
        t = b.accounts.c
        with self.doc() as c:
            return self._phan_trang(c, select(t.id, t.email, t.name, t.status, t.created_at).where(t.role == "parent").order_by(t.id), trang)

    def khoa_tai_khoan(self, admin_id, account_id, khoa, ip):
        t = b.accounts.c
        with self.ghi() as c:
            if not c.execute(update(b.accounts).where(t.id == account_id, t.role == "parent")
                             .values(status="locked" if khoa else "active")).rowcount:
                raise KhongCo
            if khoa:
                self.huy_phien(account_id)
            c.execute(insert(b.admin_log).values(ts=_iso(self.nay), actor_id=admin_id, ip=ip, account_id=account_id,
                                                 action="lock" if khoa else "unlock"))

    def nhat_ky_quan_tri(self, trang=None):
        t, nguoi, bi = b.admin_log.c, b.accounts.alias(), b.accounts.alias()
        with self.doc() as c:
            return self._phan_trang(c, select(b.admin_log, nguoi.c.name.label("actor"), bi.c.email.label("email")).select_from(
                b.admin_log.join(nguoi, nguoi.c.id == t.actor_id).join(bi, bi.c.id == t.account_id)).order_by(t.id.desc()), trang)

    # --- dọn định kỳ ---
    def don_cu(self):
        """Xóa mọi thứ quá 90 ngày và các mã đã hết hạn. Trả số dòng đã xóa của từng bảng."""
        nay = self.nay
        moc = _iso(nay - timedelta(days=GIU_NGAY))
        viec = {
            "events": b.events.c.ts < moc, "requests": b.requests.c.created_at < moc, "files": b.files.c.created_at < moc, "messages": b.messages.c.sent_at < moc, "tasks": b.tasks.c.created_at < moc, "audit": b.audit.c.ts < moc,
            "admin_log": b.admin_log.c.ts < moc, "sessions": b.sessions.c.expires_at <= _iso(nay),
            "enrollments": b.enrollments.c.expires_at <= _iso(nay), "kept_usage": b.kept_usage.c.day < nay.date().isoformat(),
            "batches": b.batches.c.at < moc, "login_attempts": b.login_attempts.c.last_at < _iso(nay - timedelta(days=1)),
        }
        with self.ghi() as c:
            return {ten: c.execute(delete(b.meta.tables[ten]).where(dk)).rowcount for ten, dk in viec.items()}
