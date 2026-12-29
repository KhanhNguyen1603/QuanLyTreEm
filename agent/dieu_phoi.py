"""Bộ điều phối: mỗi giây xem bé đang làm gì, tính giờ, rồi ra lệnh cảnh báo, khóa máy, mở lại khay.

Không gọi Windows trực tiếp. Mọi việc đụng tới máy đi qua `may` (may_windows.py trên Windows, may_gia.py khi thử):
    gio(), mono()            giờ của máy, đồng hồ đơn điệu
    phien(sid)               (số phiên, màn hình đang khóa?) nếu tài khoản của bé đang ở trước máy, không thì None
    co_man_hinh(so)          màn hình nền của phiên đã sẵn sàng chưa
    mo_khay(so), khay_song(), tat_khay()
    ngat_phien(so)           đưa về màn hình đăng nhập, ứng dụng của bé vẫn còn nguyên
    ung_dung(pid)            tên ứng dụng đang ở trước mặt bé
    tien_trinh(sid)          {(PID, lúc mở): đường dẫn} các chương trình của bé, trừ khay
    bam(đường dẫn)           SHA-256 của tệp, None nếu không đọc được
    ten_app(đường dẫn)       tên cho người đọc, ví dụ "Notepad"
    tat_tien_trinh(khóa)     tắt đúng tiến trình đó, trả True nếu tắt được
    xoa_dem_dns()            quên các tên miền Windows đang nhớ
    cat_kin(chữ), mo_kin(chữ)  cất và mở bí mật, chỉ máy này mở được
"""

import hashlib
import hmac
import json
import logging
import ntpath
import threading
from datetime import date, datetime, timedelta

from agent.tinh_toan.luat_gio import BaoGio, tinh_trang, tom_tat
from agent.tinh_toan import ung_dung
from agent.tinh_toan.ten_mien import BoLoc, la_doh, sach
from agent.tinh_toan.thoi_gian import NGUONG_CHINH, DemGio, DemNhom, DongHoTin
from server import mac_dinh, tinh

LAN_MO_KHAY = 3      # Q3: ba lần liền không hiện được biểu tượng thì agent dừng
CHO_KHAY_HIEN = 30   # giây chờ biểu tượng hiện ra ở mỗi lần mở
KHAY_IM = 15         # khay không báo gì quá lâu thì coi như treo
CUA_SO_IM = 30       # khay vẫn báo đều nhưng luồng cửa sổ đứng im chừng này giây thì cũng là treo
CHO_MAN_HINH = 60    # lúc mới đăng nhập, chờ màn hình nền có khay rồi mới mở biểu tượng
DE_DOC = 2           # giây cho bé đọc lý do khi mở khóa lại lúc không được dùng
HAN_KHOA = 3         # ngoài giờ mà màn hình đã mở ra thì tới chừng này giây dịch vụ tự khóa, không chờ khay nữa; đề cho 5 giây (F1), đo thật trễ thêm tới 1,3 giây
CHO_KHOA = 6         # khay không khóa được máy sau chừng này giây thì dịch vụ tự ngắt phiên
LUU_MOI = 5          # giây giữa hai lần ghi số đã dùng
DOAN = 300           # dùng liền một ứng dụng thì cứ 5 phút ghi một đoạn
GHI_LAI = 60         # cùng một tên miền thì mỗi phút ghi nhiều nhất một lần
LON_LAI = 120        # bé mở lại trang bị chặn sau chừng này giây thì hiện lại cửa sổ lớn, sớm hơn thì khung nhỏ
NHAC_LAI = 8         # hai lần báo cùng một trang cách nhau ít nhất chừng này giây; khung nhỏ trước đó vẫn còn trên màn hình
NHAC_NGO = 60        # không chắc bé mở hay trang khác nhúng thì báo thưa hơn
VUA_CHAM = 6         # bé chạm chuột phím trong chừng này giây thì mới có thể là bé tự mở
TRANG_KHAC = 2       # vừa mở một trang khác trong chừng này giây thì có thể là trang đó nhúng tên bị chặn
TRINH_DUYET = {"chrome.exe", "msedge.exe", "firefox.exe", "opera.exe", "brave.exe", "coccoc.exe", "browser.exe", "vivaldi.exe", "iexplore.exe"}
DAU_TRANG = ("", "www.", "m.", "vi-vn.", "web.", "chat.")  # bé mở trang thì trình duyệt hỏi một trong các tên này; analytics., sp., connect. là đồ nhúng
TIM_KIEM = {"google.com", "google.com.vn", "bing.com", "duckduckgo.com", "coccoc.com"}  # gõ địa chỉ thì trình duyệt cũng hỏi máy tìm kiếm
IM_LANG = 3          # im chừng này giây rồi hỏi lại mới tính là bé mở lại; hỏi dồn dập là do trang khác nhúng tên này
BAO_APP_LAI = 2      # mở lại ứng dụng bị chặn thì lần nào cũng phải giải thích
BAO_APP_DON = 10      # nhưng một phút không quá chừng này lần, phòng khi ứng dụng tự mở lại liên tục
LUU_BAI = 30         # ứng dụng đang mở mà ba mẹ vừa chặn: chừng này giây cho bé lưu bài (Q25)
NGHI_MAT, ROI_MAT = 1200, 20  # nhìn màn hình liền 20 phút thì nhắc; rời máy 20 giây là đếm lại (Q37)
BAO_NHOM = 300       # một nhóm còn 5 phút thì báo bé một lần (Q29)
GIU_NGAY = 90
DON_MOI = 6 * 3600   # giây giữa hai lần xóa dữ liệu quá 90 ngày, cho máy bật nhiều tuần không tắt
LOI_DAI = 4000       # chữ cuối của một lỗi do khay báo lên
HAN_LIEN_LAC = timedelta(days=7)  # Q7: mất liên lạc quá lâu thì "Khóa ngay" tự gỡ, luật khác vẫn áp
KHONG_GHI = (".arpa", ".local", ".lan", ".home", ".internal", ".localdomain")  # tên trong mạng nhà, không phải trang web
log = logging.getLogger("ogk")

LUAT_THU = {  # luật để thử khi máy chưa ghép với server: mở cả ngày, chặn một trang trung tính
    "id": 0, "version": 0, "quota_weekday": 90, "quota_weekend": 90, "schedule": ["1" * 48] * 7, "apps": [],
    "domains": [{"domain": "example.com", "action": "block"}], "categories": mac_dinh.NHOM, "luon_mo": mac_dinh.LUON_MO}
LUAT_TAM = {  # đã ghép nhưng chưa có luật đọc được (mới ghép, hoặc luật trên máy bị sửa): dùng mức mặc định của server
    **LUAT_THU, "version": -1, "quota_weekday": mac_dinh.HAN_THUONG, "quota_weekend": mac_dinh.HAN_CUOI_TUAN,
    "schedule": mac_dinh.LICH, "domains": []}
LUAT_NGHI = {**LUAT_THU, "quota_weekday": 1440, "quota_weekend": 1440, "domains": [], "categories": {}}  # đã bị gỡ: không áp gì


def doc_bi_mat(kho, may):
    """{device_id, refresh, khoa_luat} của máy đã ghép, hoặc None nếu chưa ghép hay không mở được."""
    kin = kho.doc("bi_mat")
    try:
        return json.loads(may.mo_kin(kin)) if kin else None
    except (OSError, ValueError):
        log.error("Không mở được bí mật của máy. Phải ghép lại.")
        return None


def mo_goi(goi, chu_ky, bi_mat):
    """Đọc gói luật nếu đúng chữ ký và đúng là gói cho máy này, không thì None."""
    dung = hmac.new(bi_mat["khoa_luat"].encode(), goi.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(dung.encode(), chu_ky.encode()):
        return None
    luat = json.loads(goi)
    return luat if luat["device_id"] == bi_mat["device_id"] else None


def doc_luat(kho, bi_mat):
    """Luật phải áp lúc này. Máy đã ghép thì chỉ tin gói còn đúng chữ ký."""
    ch = kho.doc("cau_hinh", {})
    if ch.get("da_go"):
        return LUAT_NGHI
    if not ch.get("server"):
        return kho.doc("luat", LUAT_THU)
    goi = kho.doc("goi_luat")
    luat = goi and bi_mat and mo_goi(*goi, bi_mat)
    if goi and not luat:
        log.error("Luật trên máy sai chữ ký, có thể đã bị sửa. Tạm dùng luật mặc định và xin lại từ server")
    return luat or LUAT_TAM


class DieuPhoi:
    def __init__(self, may, kho, cho_phat_trien=()):
        self.may, self.kho, self.phat_trien = may, kho, cho_phat_trien
        self._khoa_luong = threading.RLock()  # vòng chính, khay và DNS ở ba luồng khác nhau
        self.noi = None  # KetNoi khi máy đã ghép
        self.dung = None  # có giá trị thì dịch vụ phải dừng, giá trị là lý do
        mono = may.mono()
        self.dong_ho = DongHoTin(may.gio(), mono, kho.doc("gio"))
        self._bat_dau = self.dong_ho.bay_gio(mono)
        self.dem, self.bao, self.co_mang = DemGio(kho.doc("dem")), BaoGio(), False
        self.dem_nhom, self._nhom, self._da_bao_nhom = DemNhom(kho.doc("dem_nhom")), "chua_phan_loai", set()
        self.nghi = False  # True: máy đã bị gỡ khỏi OGK, chỉ còn biểu tượng, không đếm, không lọc, không ghi
        self._viec, self._mono_cu, self._luu_luc = [], mono, mono
        self.phien, self._phien_tu, self._ngat_luc = None, mono, None
        self._man_tu, self._don_luc = None, mono  # lúc màn hình nền của phiên này hiện ra; lần dọn gần nhất
        # khay
        self.khay_hien, self._nhip_khay, self._ranh, self._pid = False, mono, 0, None
        self._mo_khay_luc, self._hong, self._mat_tu = None, 0, None
        self._nhip_cua_so, self._cua_so_luc = None, mono  # số vòng luồng cửa sổ báo lên, và lần cuối số đó đổi
        # khóa máy
        self._sai_tu, self._han_khoa, self._han_ngat, self._gui_khoa_luc, self._trang_thai = None, None, 0, None, None
        # ghi nhận
        self._app, self._app_giay, self._da_ghi, self._da_bao, self._chan_trang = None, 0.0, {}, {}, {}
        self._app_dang_chay, self._app_da_gui = {}, set()
        self._mat_giay, self._mat_cuoi, self._dang_nghi = 0.0, mono, False
        self._duong_app, self._trang_khac, self._so_viec = {}, -TRANG_KHAC, 0
        self.nap()
        if self.dong_ho.lui_khi_tat:
            self._ghi_dong_ho(*self.dong_ho.lui_khi_tat)

    def nap(self):
        """Đọc lại cấu hình và luật từ kho. Gọi mỗi khi luật đổi."""
        with self._khoa_luong:
            self.cau_hinh = self.kho.doc("cau_hinh", {})
            self.nghi, self.bi_mat = bool(self.cau_hinh.get("da_go")), doc_bi_mat(self.kho, self.may)
            self.luat = doc_luat(self.kho, self.bi_mat)
            self._soat_nhom(self.nay().date(), luat_moi=True)

    def _giay_nhom(self, ngay):
        """{nhóm: số giây đã dùng hôm nay}, gồm cả ở máy khác của bé."""
        n, khac = self.kho.doc("nhom_noi_khac", ["", {}])
        day, khac = self.dem_nhom.da_dung(ngay), khac if n == ngay.isoformat() else {}
        return {ma: day.get(ma, 0) + khac.get(ma, 0) for ma in {*day, *khac}}

    def _soat_nhom(self, ngay, luat_moi=False):
        """`luat_ap` là luật của ba mẹ cộng thêm các nhóm đã hết giờ. Chỉ dựng lại khi có gì đổi, vì mỗi bản mới làm mọi ứng dụng bị xét lại."""
        moi = tinh.ap_gioi_han(self.luat, self._giay_nhom(ngay))
        if not luat_moi and moi["het_gio"] == self.luat_ap["het_gio"]:
            return
        self.luat_ap = moi
        self.loc = BoLoc(moi, self.luat.get("luon_mo", mac_dinh.LUON_MO), self.phat_trien)
        if moi["het_gio"]:
            log.info("Nhóm đã hết giờ hôm nay: %s", ", ".join(moi["het_gio"]))
        self.may.xoa_dem_dns()

    # ---------- giờ ----------
    def nay(self):
        return self.dong_ho.bay_gio(self.may.mono())

    def _cong(self, ngay):
        return [(luc, p) for luc, p in ((datetime.fromisoformat(l), p) for l, p in self.kho.doc("cong", [])) if luc.date() == ngay]

    def _da_dung(self, ngay):
        """Số giây đã dùng hôm nay, gồm cả ở máy khác của bé (Q12)."""
        n, giay = self.kho.doc("dung_noi_khac", ["", 0])
        return self.dem.da_dung(ngay) + (giay if n == ngay.isoformat() else 0)

    def _khoa(self, nay):
        """Ba mẹ đang bấm Khóa ngay. Mất liên lạc quá 7 ngày thì thôi, để server hỏng không khóa máy mãi mãi."""
        lan_cuoi = self.kho.doc("lien_lac")
        return self.kho.doc("khoa", False) and not (lan_cuoi and nay - datetime.fromisoformat(lan_cuoi) > HAN_LIEN_LAC)

    def _nghi_den(self, nay):
        """Lúc hết tạm nghỉ nếu ba mẹ đang cho tạm nghỉ mọi kiểm soát (Q38), không thì None."""
        den = self.kho.doc("nghi_den")
        den = den and datetime.fromisoformat(den)
        return den if den and nay < den else None

    def _ghi_dong_ho(self, cu, moi):
        self.nhat_ky("clock", f"{cu:%H:%M %d/%m}", f"{moi:%H:%M %d/%m}")

    # ---------- ghi lại để gửi lên server ----------
    def su_kien(self, loai, subject="", giay=0):
        if self.nghi:
            return
        luc = self.nay().isoformat(timespec="seconds")
        self.kho.xep_hang("su_kien", luc, {"ts": luc, "type": loai, "subject": subject, "duration_sec": int(giay), "policy_id": self.luat["id"]})

    def nhat_ky(self, muc, cu, moi):
        """Q9: chỉnh đồng hồ, tắt khay, gỡ cài đặt."""
        if self.nghi:
            return
        log.info("Ghi nhật ký %s: %s -> %s", muc, cu, moi)
        luc = self.nay().isoformat(timespec="seconds")
        self.kho.xep_hang("nhat_ky", luc, {"ts": luc, "field": muc, "old": cu, "new": moi})

    # ---------- một nhịp, mỗi giây ----------
    def nhip(self):
        with self._khoa_luong:
            mono = self.may.mono()
            if mono - self._mono_cu > KHAY_IM / 2:  # máy vừa ngủ dậy: đừng tưởng khay bị treo
                self._nhip_khay = self._cua_so_luc = mono
            self._mono_cu, nay = mono, self.dong_ho.bay_gio(mono)
            if chinh := self.dong_ho.kiem_gio_may(self.may.gio(), mono):
                self._ghi_dong_ho(*chinh)

            phien = self.may.phien(self.cau_hinh.get("sid"))
            if (phien and phien[0]) != (self.phien and self.phien[0]):
                self._phien_tu, self._man_tu, self._mat_tu, self._hong = mono, None, None, 0
                self.khay_hien = self.khay_hien and self.may.khay_song()  # bé đăng xuất thì khay tắt theo, không phải bị tắt
                self.may.xoa_dem_dns()  # bé vừa ngồi vào hoặc vừa rời đi: luật lọc web đổi theo (Q8)
            self.phien = phien
            self._trong_khay(mono)
            if self.nghi:
                return

            nghi_den = self._nghi_den(nay)
            if bool(nghi_den) != self._dang_nghi:
                self._dang_nghi = bool(nghi_den)
                self.may.xoa_dem_dns()  # trang vừa bị chặn thì mở được ngay, và ngược lại
            t = tinh_trang(self.luat, nay, self._da_dung(nay.date()), self._cong(nay.date()), self._khoa(nay), nghi_den)
            mo_man = bool(phien and not phien[1])
            # Khay im thì coi như bé vẫn đang dùng: tắt khay không làm đồng hồ ngừng đếm.
            ranh = self._ranh if mono - self._nhip_khay < 5 else 0
            troi = self.dem.nhip(mono, nay.date(), mo_man and t["trang_thai"] == "mo" and not nghi_den, ranh)
            self._dem_ung_dung(troi, mo_man)
            self._dem_cua_nhom(troi, nay.date())
            self._nhac_nghi_mat(troi, t, mono)
            if phien:
                self._bao_gio(t)
            self._ep_khoa(t, mono)
            if mono - self._luu_luc >= LUU_MOI:
                self.luu()
            if mono - self._don_luc >= DON_MOI:
                self.don_cu()

    def luu(self):
        with self._khoa_luong, self.kho.ghi():
            mono = self._luu_luc = self.may.mono()
            self.kho.dat("dem", self.dem.luu())
            self.kho.dat("dem_nhom", self.dem_nhom.luu())
            self.kho.dat("gio", self.dong_ho.luu(mono))

    def ket_thuc(self):
        """Gọi khi dịch vụ dừng: ghi nốt phần đang đếm dở."""
        with self._khoa_luong:
            self._dong_ung_dung()
            self.luu()

    # ---------- cảnh báo và khóa ----------
    def _nhac_nghi_mat(self, troi, t, mono):
        """Quy tắc 20-20-20: 20 phút nhìn gần thì nhìn xa 20 giây. Sắp khóa máy thì thôi, đã có cửa sổ đếm ngược."""
        if troi:
            self._mat_giay, self._mat_cuoi = self._mat_giay + troi, mono
        elif mono - self._mat_cuoi >= ROI_MAT:
            self._mat_giay = 0.0
        if self._mat_giay >= NGHI_MAT and self.luat.get("eye_break") and t["con_lai"] > 90:
            self._mat_giay = 0.0
            self._gui("mo", "nghi_mat", {})

    def _bao_gio(self, t):
        viec = self.bao.buoc(t)
        if not viec:
            return
        if viec[0] == "khoa":
            self.su_kien("locked")  # subject chỉ dành cho tên ứng dụng và tên miền (F3), lý do khóa không ghi vào đó
        elif viec[0] == "canh_bao":
            self.su_kien("quota_warning", "", t["con_lai"])
            if viec[1] == 1:
                self._gui("mo", "dem_nguoc", {"con": t["con_lai"]})
            else:
                self._gui("mo", f"canh_bao_{viec[1]}", {"phut": viec[2]})

    def _ep_khoa(self, t, mono):
        """Không được dùng mà màn hình đang mở thì khóa. Khay lo việc khóa; khay không khóa được thì dịch vụ ngắt phiên."""
        cu, self._trang_thai = self._trang_thai, t["trang_thai"]
        if not self.phien or self.phien[1] or t["trang_thai"] == "mo":
            self._sai_tu = self._gui_khoa_luc = None
            return
        if self._sai_tu is None:
            self._sai_tu = mono
            self._han_khoa = mono if cu == "mo" and self._phien_tu != mono else None
            self._han_ngat = mono + (CHO_KHOA if self.khay_hien else 0)
        if self._man_tu is None and self.may.co_man_hinh(self.phien[0]):
            self._man_tu = mono
        if self._han_khoa is None:  # bé vừa mở khóa lại hoặc vừa đăng nhập: nói lý do trước khi khóa (NT4)
            # Đếm từ lúc bé thật sự dùng được máy. Màn hình nền mãi không lên thì chờ tối đa CHO_KHAY_HIEN.
            han = self._phien_tu + CHO_KHAY_HIEN if self._man_tu is None else max(self._sai_tu, self._man_tu) + HAN_KHOA
            if self.khay_hien:
                self._gui("mo", "con_gio", {})
                self._han_khoa = min(mono + DE_DOC, max(mono, han))
                self._han_ngat = max(mono, han)
            elif mono < han:
                return  # khay chưa lên thì chưa có gì để nói
            else:
                self._han_khoa = self._han_ngat = mono  # hết hạn chờ: khóa trước, bé vào lại thì khay đã lên và nói lý do
        if mono < self._han_khoa:
            return
        if self._gui_khoa_luc is None or mono - self._gui_khoa_luc >= 2:
            self._gui("khoa")
            self._gui_khoa_luc = mono
        if mono >= self._han_ngat and (self._ngat_luc is None or mono - self._ngat_luc >= CHO_KHOA):
            log.warning("Khay chưa khóa kịp, dịch vụ tự khóa máy")
            self._ngat_luc = mono
            self.may.ngat_phien(self.phien[0])

    # ---------- trông khay ----------
    def _trong_khay(self, mono):
        """Biểu tượng khay phải luôn hiện khi agent chạy. Mất thì mở lại, mở không được thì agent tự dừng."""
        if not self.phien:
            return
        song = self.may.khay_song()
        cua_so_treo = mono - self._nhip_khay < KHAY_IM and mono - self._cua_so_luc >= CUA_SO_IM
        if song and self.khay_hien and mono - self._nhip_khay < KHAY_IM and not cua_so_treo:
            self._hong, self._mat_tu = 0, None
            return
        if song and not self.khay_hien and mono - self._mo_khay_luc < CHO_KHAY_HIEN:
            return
        so = self.phien[0]
        if self._mat_tu is None:
            self._mat_tu = mono
        cho = mono - self._mat_tu
        if not self.may.co_man_hinh(so):  # đang đăng nhập hoặc đang đăng xuất
            if cho < CHO_MAN_HINH:
                return
        elif cho < 2:
            return
        if self.khay_hien:
            # Cửa sổ treo là lỗi của OGK, không ghi thành bé tắt khay
            self.nhat_ky("tray", "đang hiện", "cửa sổ của OGK bị treo, đang mở lại" if song and cua_so_treo else "bị tắt, đang mở lại")
            self._hong = 0
        elif self._mo_khay_luc is not None and self._mo_khay_luc >= self._phien_tu:
            self._hong += 1
            log.warning("Lần %s không hiện được biểu tượng khay", self._hong)
        self.khay_hien = False
        self.may.tat_khay()
        if self._hong >= LAN_MO_KHAY:
            self.nhat_ky("tray", "đang mở lại", f"{LAN_MO_KHAY} lần không hiện được, OGK dừng")
            self.dung = "khay"
            return
        self._viec, self._mat_tu, self._mo_khay_luc, self._cua_so_luc = [], None, mono, mono
        self.may.mo_khay(so)

    # ---------- khay gọi vào ----------
    def _gui(self, *viec):
        """Xếp việc cho khay làm ở nhịp tới."""
        if viec not in self._viec:
            self._viec.append(viec)
            self._so_viec += 1  # số thứ tự của việc cuối, để khay báo đã làm tới đâu

    def khay_goi(self, y):
        """Trả lời một câu của khay. Khay gọi "nhip" mỗi giây. Phần phải chờ mạng thì không giữ khóa, để nhịp vẫn chạy."""
        viec = y.get("viec")
        noi = self.noi
        if viec == "mo_web":
            duong = noi and noi.duong_web()
            return {"duong": duong} if duong else {"loi": "Chưa tới được server."}
        if viec == "loi":  # lùi dòng để chữ khay gửi lên không giả được một dòng nhật ký khác
            log.error("Khay báo lỗi: %s", str(y.get("chu"))[-LOI_DAI:].replace("\r", "").replace("\n", "\n    "))
            return {}
        with self._khoa_luong:
            if viec == "nhip":
                self._nhip_khay, self.khay_hien = self.may.mono(), bool(y.get("hien"))
                if y.get("cua_so") != self._nhip_cua_so:
                    self._nhip_cua_so, self._cua_so_luc = y.get("cua_so"), self._nhip_khay
                self._ranh, self._pid = max(0, float(y.get("ranh", 0))), y.get("pid")
                # Việc chỉ được bỏ khi khay báo đã nhận: pipe đứt giữa chừng thì nhịp sau giao lại, không mất cửa sổ nào
                self._viec = self._viec[max(0, len(self._viec) - max(0, self._so_viec - int(y.get("xong") or 0))):]
                return {"t": self.tinh_trang(), "bi_chan": self.bi_chan(), "dang_xin": self.dang_xin(), "viec": list(self._viec), "so": self._so_viec}
            if viec != "yeu_cau":
                return {"loi": "Không hiểu yêu cầu."}
            tra = self.nhan_yeu_cau(y.get("loai"), y.get("phut"), str(y.get("ten") or ""), str(y.get("ly_do") or "").strip()[:200])
        return {"ket_qua": "gui"} if "loi" not in tra and noi and noi.gui_ngay() else tra

    def tinh_trang(self):
        """Đúng hình dạng mà các cửa sổ cần, xem agent/khay/noi_dung.py."""
        nay, ch = self.nay(), self.cau_hinh
        t = tom_tat(self.luat, nay, self._da_dung(nay.date()), self._cong(nay.date()), self._khoa(nay), self._nghi_den(nay))
        return {**t, "nhom": tinh.gio_nhom(self.luat, self._giay_nhom(nay.date())), "ten": ch.get("ten", "Em"), "hinh": ch.get("hinh_moi") or ch.get("hinh", "gau"), "ten_ph": ch.get("ten_ph", "Ba mẹ"), "da_ghep": bool(ch.get("server")),
                "bay_gio": nay.isoformat(), "moc_lich": t["moc_lich"] and t["moc_lich"].isoformat(),
                "nghi_den": t["nghi_den"] and t["nghi_den"].isoformat(), "co_mang": self.co_mang}

    # ---------- yêu cầu của bé ----------
    def yeu_cau_cho(self):
        """Yêu cầu bé đã gửi mà ba mẹ chưa trả lời, gồm cả cái còn nằm ở máy."""
        return self.kho.doc("yeu_cau_cho", []) + [nd for _, _, nd in self.kho.hang("yeu_cau")]

    def dang_xin(self):
        """Yêu cầu xin giờ của hôm nay còn chờ. Cái từ hôm trước ba mẹ quên trả lời thì không cản bé xin hôm nay."""
        nay = self.nay().date().isoformat()
        return next(([y["phut"], y["luc"]] for y in self.yeu_cau_cho() if y["loai"] == "more_time" and y["luc"][:10] == nay), None)

    def nhan_yeu_cau(self, loai, phut, ten, ly_do):
        if self.nghi:
            return {"loi": "Máy này chưa ghép với OGK nên chưa gửi được."}
        if loai == "more_time":
            ten = ""
            if phut not in (15, 30, 45, 60):
                return {"loi": "Em chọn số phút nhé."}
            if self.dang_xin():
                return {"loi": "Em đã xin rồi. Đợi ba mẹ trả lời nhé."}
        elif loai == "wrong_block":
            phut, b = None, next((b for b in self.bi_chan() if b["ten"] == ten and not b["het_gio"]), None)
            if not b:
                return {"loi": "Em chọn một thứ bị chặn nhé."}
            if b["da_bao"]:
                return {"loi": "Em đã báo rồi. Đợi ba mẹ trả lời nhé."}
        else:
            return {"loi": "Không hiểu yêu cầu."}
        if not ly_do:
            return {"loi": "Em nói lý do để ba mẹ hiểu nhé."}
        luc = self.nay().isoformat(timespec="seconds")
        self.kho.xep_hang("yeu_cau", luc, {"loai": loai, "phut": phut, "ten": ten, "ly_do": ly_do, "luc": luc})
        return {"ket_qua": "luu"}

    def bi_chan(self):
        """Trang và ứng dụng bị chặn trong 7 ngày và tới giờ vẫn bị chặn."""
        da_bao = {y["ten"] for y in self.yeu_cau_cho() if y["loai"] == "wrong_block"}
        ds = []
        for ten, nd in self.kho.ds_chan((self.nay() - timedelta(days=7)).isoformat(timespec="seconds")):
            la_web = "bam" not in nd
            q = self.loc.hoi(nd["day_du"]) if la_web else ung_dung.xet(self.luat_ap, nd["exe"], nd["bam"])
            if not q["cho"] and not la_doh(ten):
                ds.append({"ten": ten, "ly_do": q["ly_do"], "nhom": q["nhom"], "la_web": la_web, "het_gio": q["het_gio"], "da_bao": ten in da_bao})
        return ds[:20]

    # ---------- DNS proxy hỏi vào ----------
    def hoi_ten_mien(self, ten):
        """Quyết định cho một tên miền. Chỉ lọc khi bé đang ngồi trước máy (Q8); lúc khác trả None và không ghi gì."""
        if not self.phien or self.nghi or self._dang_nghi:
            return None
        q = self.loc.hoi(ten)
        ghi = q["ghi"]
        if "." not in ghi or ("." + ghi).endswith(KHONG_GHI):
            return q
        with self._khoa_luong:
            mono, loai = self.may.mono(), "domain_query" if q["cho"] else "blocked_domain"
            if mono - self._da_ghi.get((loai, ghi), -GHI_LAI) >= GHI_LAI:
                if len(self._da_ghi) > 2000:
                    self._da_ghi = {k: v for k, v in self._da_ghi.items() if mono - v < GHI_LAI}
                self._da_ghi[loai, ghi] = mono
                self.su_kien(loai, ghi)
                if not q["cho"]:
                    # Tên đầy đủ chỉ nằm ở máy này để kiểm lại luật, không gửi đi (NT2)
                    self.kho.ghi_chan(ghi, self.nay().isoformat(timespec="seconds"), {"day_du": ten})
            if not q["cho"] and not la_doh(ghi):  # trình duyệt tự gọi, bé không mở gì nên không hiện cửa sổ
                self._bao_chan_trang(sach(ten), ghi, mono)
            elif q["cho"] and ghi not in TIM_KIEM and ghi not in mac_dinh.MIEN_NEN:
                self._trang_khac = mono
        return q

    def _ai_mo(self, day_du, ghi, mono):
        """"be": bé vừa tự mở trang này; "ngo": có thể trang khác nhúng; "ngam": máy tự gọi. DNS không cho biết ai hỏi nên phải đoán."""
        duong = next((d for (pid, _), d in self._duong_app.items() if pid == self._pid), None)
        if self._ranh + mono - self._nhip_khay >= VUA_CHAM or duong and ntpath.basename(duong).lower() not in TRINH_DUYET:
            return "ngam"
        if day_du.lower().rstrip(".") not in {dau + ghi for dau in DAU_TRANG}:
            return "ngam"
        return "ngo" if mono - self._trang_khac < TRANG_KHAC else "be"

    def _bao_chan_trang(self, day_du, ten, mono):
        """NT4: bé mở trang bị chặn thì lần nào cũng phải thấy lý do. Trình duyệt tự gọi ngầm thì mỗi ngày chỉ nhắc nhỏ một lần, kẻo làm phiền."""
        ai, ngay = self._ai_mo(day_du, ten, mono), self.nay().date()
        x = self._chan_trang.setdefault(ten, {"ngay": None, "lon": None, "bao": None, "hoi": None})
        lien = x["hoi"] is not None and mono - x["hoi"] < IM_LANG  # một lần mở thì trình duyệt hỏi vài câu liền
        x["hoi"] = mono
        if ai == "ngam":
            if x["ngay"] == ngay:
                return
        elif x["bao"] is not None and (lien or mono - x["bao"] < (NHAC_LAI if ai == "be" else NHAC_NGO)):
            return
        lon = ai == "be" and (x["lon"] is None or mono - x["lon"] >= LON_LAI)
        x.update(ngay=ngay, bao=mono, lon=mono if lon else x["lon"])
        if lon:
            self._gui("mo", "bi_chan", {"ten": ten})
        else:
            self._gui("mo", "nhac_chan", {"ten": ten})

    # ---------- chặn ứng dụng ----------
    def soat_ung_dung(self):
        """Gọi mỗi giây ở luồng riêng, vì băm một tệp lớn có thể mất hơn một giây. Chỉ xét chương trình của tài khoản bé."""
        sid = self.cau_hinh.get("sid")
        if not sid or self.nghi:
            self._app_dang_chay = {}
            return
        dang, mono, luat = self.may.tien_trinh(sid), self.may.mono(), self.luat_ap
        if self._dang_nghi:  # hết tạm nghỉ thì ứng dụng bị chặn đang mở vẫn có thời gian lưu bài
            self._app_dang_chay = {k: {"luat": None, "cho": True, "han": None} for k in dang}
            return
        self._duong_app = dang
        self._app_dang_chay = {k: v for k, v in self._app_dang_chay.items() if k in dang}
        for khoa, duong in dang.items():
            a = self._app_dang_chay.setdefault(khoa, {"luat": None, "cho": None, "han": None})
            if a["luat"] is None:
                a["bam"] = self.may.bam(duong)
            if a["luat"] is not luat:
                k, truoc = ung_dung.xet(luat, duong, a["bam"]), a["cho"]
                a.update(luat=luat, cho=k["cho"], k=k)
                if k["cho"]:
                    a["han"] = None
                elif a["han"] is None:
                    a["han"] = mono + (LUU_BAI if truoc else 0)
                    if truoc:
                        self._bao_chan_app(duong, a, LUU_BAI)
            if a["k"]["moi_gap"] and a["bam"] and (khoa[0] == self._pid or not a["cho"]):
                self._bao_app_moi(duong, a["bam"])
            if a["han"] is not None and mono >= a["han"] and self.may.tat_tien_trinh(khoa):
                self._bao_chan_app(duong, a)

    def _bao_chan_app(self, duong, a, con=0):
        """Ghi lại và hiện lý do (NT4). `con` là số giây còn lại để lưu bài, 0 là đã tắt."""
        ten, mono = a["k"]["ten"], self.may.mono()
        with self._khoa_luong:
            self.kho.ghi_chan(ten, self.nay().isoformat(timespec="seconds"), {"bam": a["bam"], "exe": duong})
            if not con and mono - self._da_ghi.get(("blocked_app", ten), -GHI_LAI) >= GHI_LAI:
                self._da_ghi["blocked_app", ten] = mono
                self.su_kien("blocked_app", ten)
            luc = [m for m in self._da_bao.get(ten, []) if mono - m < 60]
            if con or not luc or mono - luc[-1] >= BAO_APP_LAI and len(luc) < BAO_APP_DON:
                self._da_bao[ten] = [*luc, mono]
                self._gui("mo", "bi_chan", {"ten": ten, "con": con})
        log.info("%s ứng dụng %s", "Sắp tắt" if con else "Đã tắt", ten)

    def _bao_app_moi(self, duong, bam):
        """Ứng dụng bé vừa dùng mà danh sách chưa có: gửi tên, tên tệp và mã băm để ba mẹ chọn. Không gửi đường dẫn."""
        if bam in self._app_da_gui or not self.cau_hinh.get("server"):
            return
        self._app_da_gui.add(bam)
        luc, exe = self.nay().isoformat(timespec="seconds"), ntpath.basename(duong)
        self.kho.xep_hang("ung_dung", luc, {"name": self.may.ten_app(duong), "exe": exe, "sha256": bam})
        if self.noi:
            self.noi.goi_day()

    # ---------- ứng dụng đang dùng ----------
    def _dem_ung_dung(self, troi, mo_man):
        """Mỗi giây đã đếm đều thuộc về ứng dụng đang ở trước mặt, nên tổng các đoạn bằng số phút đã dùng."""
        ten = self.may.ung_dung(self._pid) if mo_man and self._pid else self._app or "Windows"
        if (ten != self._app and troi) or not mo_man:
            self._dong_ung_dung()
        if not troi:
            return
        if self._app is None:
            self._app = ten
            self.su_kien("app_start", ten)
        self._app_giay += troi
        if self._app_giay >= DOAN:
            self._ghi_doan()

    def _dem_cua_nhom(self, troi, ngay):
        """Mỗi giây cũng thuộc về nhóm của ứng dụng đang ở trước mặt. Khay im thì tính tiếp cho nhóm trước đó."""
        if self._pid:
            a = next((a for (pid, _), a in list(self._app_dang_chay.items()) if pid == self._pid), {})
            self._nhom = a.get("k", {}).get("nhom", "chua_phan_loai")
        if troi:
            self.dem_nhom.them(ngay, self._nhom, troi)
        self._soat_nhom(ngay)
        han = self.luat.get("limits", {}).get(self._nhom)
        khoa = ngay, self._nhom, han
        if not troi or not han or self.luat["categories"].get(self._nhom) != "allow" or khoa in self._da_bao_nhom:
            return
        con = han * 60 - self._giay_nhom(ngay).get(self._nhom, 0)
        if 0 < con <= BAO_NHOM:
            self._da_bao_nhom = {k for k in self._da_bao_nhom if k[0] == ngay} | {khoa}
            ten = tinh.TEN_NHOM[self._nhom]
            self.su_kien("quota_warning", self._app or "", con)  # ứng dụng đang dùng, không phải tên nhóm (F3)
            self._gui("mo", "canh_bao_nhom", {"nhom": ten, "phut": -int(-con // 60)})

    def _ghi_doan(self):
        giay = int(self._app_giay)
        if giay:
            self.su_kien("app_stop", self._app, giay)
            self._app_giay -= giay

    def _dong_ung_dung(self):
        if self._app:
            self._ghi_doan()
            self._app = None  # phần lẻ dưới một giây để dành cho ứng dụng sau

    def chot_doan(self):
        """Ghi phần đang đếm dở ngay trước khi gửi, để số phút trên web khớp với máy."""
        with self._khoa_luong:
            if self._app:
                self._ghi_doan()

    # ---------- nhịp tim ----------
    def bao_nhip(self):
        """Ba điều máy báo cho server ở mỗi nhịp tim (mục 4.3 của đề)."""
        with self._khoa_luong:
            nay = self.nay()
            ngay = nay.date()
            t = tinh_trang(self.luat, nay, self._da_dung(ngay), self._cong(ngay), self._khoa(nay), self._nghi_den(nay))
            return {"trang_thai": t["trang_thai"], "da_dung": min(86400, int(self.dem.da_dung(ngay))), "policy_version": self.luat["version"],
                    "nhan_den": self.kho.doc("da_nhan", 0)}

    def ap_nhip(self, y):
        """Theo đúng trạng thái server vừa đưa. Trả True nếu phải lấy luật mới."""
        with self._khoa_luong, self.kho.ghi():
            gio, ngay = datetime.fromisoformat(y["gio"]), date.fromisoformat(y["ngay"])
            sai = self.dong_ho.theo_server(gio, self.may.mono())
            if abs(sai) > NGUONG_CHINH:
                log.warning("Giờ tin cậy đã sai %d giây, sửa theo server", sai)
                self.kho.sua_gio(self._bat_dau, sai, gio)
            self._bat_dau = gio
            self.dem.sua_ngay(ngay)
            self.dem.it_nhat(ngay, y["dung_may_nay"])
            self.kho.dat("dung_noi_khac", [y["ngay"], y["dung_noi_khac"]])
            self.dem_nhom.sua_ngay(ngay)
            self.dem_nhom.it_nhat(ngay, y.get("nhom_may_nay", {}))
            self.kho.dat("nhom_noi_khac", [y["ngay"], y.get("nhom_noi_khac", {})])
            self.kho.dat("khoa", y["khoa"])
            self.kho.dat("nghi_den", y.get("nghi_den"))
            self.kho.dat("cong", y["cong"])
            self.kho.dat("yeu_cau_cho", y["cho"])
            self.kho.dat("lien_lac", y["gio"])
            moi = [n for n in y.get("nhan", []) if n["id"] > self.kho.doc("da_nhan", 0)]
            if moi and self.phien and self.khay_hien:  # con chưa đăng nhập thì để dành tới nhịp sau
                self.kho.dat("da_nhan", moi[-1]["id"])
                self._gui("mo", "loi_nhan", {"ds": [[n["luc"][11:16], n["chu"]] for n in moi[-3:]]})
            if y.get("hinh") and y["hinh"] != self.cau_hinh.get("hinh_moi"):  # ba mẹ đổi bạn đồng hành trên web
                self.cau_hinh = {**self.cau_hinh, "hinh_moi": y["hinh"]}
                self.kho.dat("cau_hinh", self.cau_hinh)
            da_biet, ids = self.kho.doc("da_tra_loi"), [t["id"] for t in y["tra_loi"]]
            self.kho.dat("da_tra_loi", ids)
            if da_biet is not None:  # nhịp đầu sau khi ghép thì chỉ ghi nhớ, không hiện lại câu trả lời cũ
                for t in reversed(y["tra_loi"]):
                    if t["id"] not in da_biet:
                        self._gui("mo", "tra_loi", {k: t[k] for k in ("loai", "dong_y", "phut", "ten", "loi_nhan")})
            self.luu()
            return y["phien_ban"] != self.luat["version"]

    def ap_luat(self, goi, chu_ky):
        """Áp gói luật mới. Từ chối gói sai chữ ký, của máy khác, hoặc cũ hơn bản đang áp."""
        luat = mo_goi(goi, chu_ky, self.bi_mat)
        if not luat or luat["version"] < self.luat["version"]:
            log.error("Từ chối luật từ server: %s", "phiên bản cũ hơn" if luat else "sai chữ ký")
            return False
        self.kho.dat("goi_luat", [goi, chu_ky])
        self.nap()
        log.info("Đã áp luật phiên bản %s", luat["version"])
        return True

    def quen_het(self):
        """Ba mẹ đã gỡ máy hoặc xóa dữ liệu của con: xóa sạch trên máy này. Biểu tượng khay vẫn còn, ghi là chưa ghép."""
        with self._khoa_luong:
            with self.kho.ghi():
                ch = self.cau_hinh
                self.kho.xoa_het()
                self.kho.dat("cau_hinh", {"sid": ch["sid"], "tai_khoan": ch.get("tai_khoan", ""), "ten": ch.get("tai_khoan") or "Em", "da_go": True})
            self.kho.don_wal()
            self.dem, self.bao, self.co_mang, self.noi = DemGio(), BaoGio(), False, None
            self.dem_nhom, self._nhom, self._da_bao_nhom = DemNhom(), "chua_phan_loai", set()
            self._app, self._app_giay, self._da_ghi, self._da_bao, self._chan_trang, self._viec = None, 0.0, {}, {}, {}, []
            self._app_dang_chay, self._app_da_gui = {}, set()
            self._sai_tu = self._gui_khoa_luc = self._trang_thai = None
            self.nap()

    # ---------- lệnh của ba mẹ ----------
    def dat_khoa(self, khoa):
        self.kho.dat("khoa", bool(khoa))

    def cong_gio(self, phut, luc=None):
        with self._khoa_luong:
            nay = self.nay()
            self.kho.dat("cong", [(l.isoformat(), p) for l, p in self._cong(nay.date())] + [((luc or nay).isoformat(), int(phut))])

    def don_cu(self):
        self._don_luc = self.may.mono()
        self.kho.don_cu((self.nay() - timedelta(days=GIU_NGAY)).isoformat(timespec="seconds"))
