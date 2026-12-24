"""Dịch vụ Windows OGKAgent và các lệnh quản lý nó. Mọi lệnh cần PowerShell mở bằng Run as administrator.

    ogk ghep DIA_CHI_SERVER     ghép máy này với web, mở cửa sổ để nhập mã
    ogk trang-thai              đang áp luật gì, đã dùng bao lâu, DNS đang trỏ đi đâu
    ogk khoa | ogk mo-khoa      khóa máy của bé ngay, hoặc gỡ lệnh khóa đó
    ogk cong 15                 cộng thêm 15 phút
    ogk han-muc 3               đặt hạn mức 3 phút mỗi ngày
    ogk chan TEN | ogk bo-chan TEN   chặn hoặc bỏ chặn một trang
    ogk tai-khoan Be            chọn tài khoản Windows của bé
    ogk khoi-phuc-dns           trả DNS như cũ khi dịch vụ đã dừng
    ogk chay-thu                chạy ngay trong cửa sổ này để xem lỗi (KHÔNG mở được khay)

Các lệnh khoa, cong, han-muc, chan chỉ để thử khi máy chưa ghép. Ghép rồi thì ba mẹ đổi trên web.
"""

import argparse
import json
import logging
import logging.handlers
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

import servicemanager
import win32event
import win32service
import win32serviceutil

from agent import may_windows as mw
from agent import ong, tuong_lua
from agent.dieu_phoi import DieuPhoi, doc_bi_mat, doc_luat
from agent.dns_may import MINH, DnsMay
from agent.dns_proxy import DnsProxy
from agent.ket_noi import DaGo, KetNoi, TuChoi, dau_van_ca, lay_ca, sach_dia_chi
from agent.ket_noi import ghep as ghep_may
from agent.ket_noi import go_bo as go_bo_may
from agent.kho_may import KhoMay
from server.chung import DuLieuSai, sach_ten_mien

TEN = "OGKAgent"
NHA = Path(os.environ.get("ProgramData", r"C:\ProgramData")) / TEN
PHAT_TRIEN = ("anthropic.com", "claude.ai", "claude.com")  # chỉ dùng khi cài với --phat-trien, không có ở bản nộp
DNS_MOI = 5         # giây giữa hai lần xem DNS của máy có bị đổi không
KIEM_TUONG_LUA = 60  # giây giữa hai lần xem luật tường lửa còn đủ không
THU_CONG_LAI = 30   # cổng 53 bị chiếm thì chừng này giây thử lại một lần
log = logging.getLogger("ogk")


def ghi_log(ra_man_hinh=False):
    goc = logging.getLogger("ogk")
    goc.setLevel(logging.INFO)
    kieu = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    ds = [logging.handlers.RotatingFileHandler(NHA / "ogk.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8")]
    for h in ds + ([logging.StreamHandler()] if ra_man_hinh else []):
        h.setFormatter(kieu)
        goc.addHandler(h)


def mo_dns_may():
    return DnsMay(mw.doc_card, mw.chay, NHA / "dns_cu.json")


class DichVu:
    """Ghép các phần lại và chạy mỗi giây một nhịp, tới khi có lệnh dừng hoặc không giữ được biểu tượng khay."""

    def __init__(self):
        self.kho = KhoMay(NHA / "agent.db")
        self._nghi_ung_dung, self._luong_ung_dung = threading.Event(), None
        ten_ong = ong.ten_moi()
        lenh = subprocess.list2cmdline([str(Path(sys.executable).with_name("pythonw.exe")), "-I", "-m", "agent.khay", "--ong", ten_ong])
        self.may = mw.MayWindows(lenh, Path(sys.executable).parent)
        self.dp = DieuPhoi(self.may, self.kho, PHAT_TRIEN if self.kho.doc("phat_trien") else ())
        if self.dp.cau_hinh.get("server"):
            self.dp.noi = KetNoi(self.dp)
        self.dns_may, self.dns, self._thu_dns = mo_dns_may(), None, 0
        self.ong = ong.MayChuOng(ten_ong, self.dp.cau_hinh["sid"], self.may.pid_khay, self.dp.khay_goi) if self.dp.cau_hinh.get("sid") else None

    def chay(self, da_dung):
        """`da_dung(giây)` đợi tối đa chừng đó giây, trả True nếu có lệnh dừng."""
        if not self.ong:
            log.error("Chưa chọn tài khoản Windows của bé. Chạy: ogk tai-khoan TEN")
            return
        try:
            self.ong.bat()
            self._luong_ung_dung = threading.Thread(target=self._vong_ung_dung, daemon=True, name="ung_dung")
            self._luong_ung_dung.start()
            self.dp.don_cu()
            if self.dp.noi:
                self.dp.noi.bat()
            sau = time.monotonic()
            while not da_dung(max(0, sau - time.monotonic())):
                sau = max(sau + 1, time.monotonic())
                self._doc_lenh()
                self.dp.nhip()
                if self.dp.dung:
                    log.error("Không giữ được biểu tượng khay nên OGK dừng hẳn, đúng cam kết không chạy ẩn")
                    return
                self._trong_dns()
        finally:
            self.dung()

    def dung(self):
        """Luôn trả DNS trước, rồi mới tắt proxy, để máy không có lúc nào mất mạng."""
        noi = self.dp.noi
        for viec in (self.dns_may.tra, lambda: self.dns and self.dns.tat(), lambda: noi and noi.tat(), self._go_tuong_lua, self.dp.ket_thuc,
                     self.may.tat_khay, self.may.xoa_dem_dns):
            try:
                viec()
            except Exception:
                log.exception("Lỗi lúc dừng")

    # ---------- ứng dụng và tường lửa ----------
    def _vong_ung_dung(self):
        """Luồng riêng: băm tệp và sửa tường lửa có thể mất vài giây, không được làm chậm nhịp khóa máy."""
        tuong_lua_luc = 0
        while not self._nghi_ung_dung.wait(1):
            try:
                self.dp.soat_ung_dung()
                if time.monotonic() >= tuong_lua_luc:
                    tuong_lua_luc = time.monotonic() + KIEM_TUONG_LUA
                    self._trong_tuong_lua()
            except Exception:
                log.exception("Lỗi khi soát ứng dụng")

    def _trong_tuong_lua(self):
        ds = [] if self.dp.nghi else tuong_lua.luat()
        if mw.dem_tuong_lua() != len(ds):
            mw.dat_tuong_lua(ds, self.dp.cau_hinh["sid"])
            log.info("Tường lửa: %s luật OGK-", len(ds))

    def _go_tuong_lua(self):
        self._nghi_ung_dung.set()
        if self._luong_ung_dung:
            self._luong_ung_dung.join(10)
        mw.dat_tuong_lua([], "")

    # ---------- DNS ----------
    def _trong_dns(self):
        nay = time.monotonic()
        if nay < self._thu_dns:
            return
        self._thu_dns = nay + DNS_MOI
        if self.dns and not self.dns.con_song():
            log.error("DNS proxy không trả lời, trả DNS cũ rồi mở lại")
            self.dns_may.tra()
            self.dns.tat()
            self.dns = None
        if not self.dns:
            dns = DnsProxy(self.dp.hoi_ten_mien, self.dns_may.tren)
            try:
                dns.bat()
            except OSError as loi:
                log.error("Chưa lọc web được: cổng 53 đang bị chiếm bởi %s (%s)", mw.ai_giu_cong(), loi)
            if not dns.con_song():
                dns.tat()
                self._thu_dns = nay + THU_CONG_LAI
                return
            self.dns = dns
            log.info("DNS proxy nghe ở %s", dns.dang_nghe)
        ho = ["ipv6" if ":" in dc[0] else "ipv4" for dc in self.dns.dang_nghe]
        for card in self.dns_may.ap(ho):
            log.warning("DNS của card %s bị đổi, đã đặt lại", card)

    # ---------- lệnh của người quản trị máy ----------
    def _doc_lenh(self):
        """Lệnh là tệp trong một thư mục mà chỉ Administrators ghi được, nên bé không tự ra lệnh được."""
        for tep in sorted((NHA / "lenh").glob("*.json")):
            try:
                y = json.loads(tep.read_text(encoding="utf-8"))
                log.info("Nhận lệnh %s", y)
                self._lam(y)
            except Exception:
                log.exception("Lệnh hỏng: %s", tep.name)
            tep.unlink(missing_ok=True)

    def _lam(self, y):
        if self.dp.cau_hinh.get("server"):
            return log.warning("Máy đã ghép nên bỏ qua lệnh gõ tay")
        viec, luat = y["viec"], dict(self.dp.luat)
        if viec in ("khoa", "mo-khoa"):
            return self.dp.dat_khoa(viec == "khoa")
        if viec == "cong":
            return self.dp.cong_gio(y["phut"])
        if viec == "han-muc":
            luat["quota_weekday"] = luat["quota_weekend"] = y["phut"]
        elif viec in ("chan", "bo-chan"):
            luat["domains"] = [d for d in luat["domains"] if d["domain"] != y["ten"]]
            if viec == "chan":
                luat["domains"].append({"domain": y["ten"], "action": "block"})
        self.kho.dat("luat", luat)
        self.dp.nap()


class OGKAgent(win32serviceutil.ServiceFramework):
    _svc_name_ = TEN
    _svc_display_name_ = "OGK - đồng hành dùng máy tính"

    def __init__(self, args):
        super().__init__(args)
        self._dung = win32event.CreateEvent(None, True, False, None)

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING, waitHint=30000)
        win32event.SetEvent(self._dung)

    SvcShutdown = SvcStop

    def SvcDoRun(self):
        try:
            ghi_log()
            log.info("OGKAgent bắt đầu, phiên bản Python %s", sys.version.split()[0])
            DichVu().chay(lambda giay: win32event.WaitForSingleObject(self._dung, int(giay * 1000)) == win32event.WAIT_OBJECT_0)
            log.info("OGKAgent đã dừng")
        except BaseException:
            # Thoát ngang để Windows coi là hỏng và tự chạy lại. DNS đã được trả ở DichVu.dung.
            log.exception("OGKAgent bị lỗi, Windows sẽ chạy lại")
            logging.shutdown()
            os._exit(1)


# ---------- lệnh gõ tay ----------
def _ra_lenh(viec, **kem):
    kho = KhoMay(NHA / "agent.db")
    da_ghep = kho.doc("cau_hinh", {}).get("server")
    kho.dong()
    if da_ghep:
        sys.exit("Máy này đã ghép với web. Ba mẹ đổi luật trên web, lệnh gõ tay không còn dùng được.")
    if win32serviceutil.QueryServiceStatus(TEN)[1] != win32service.SERVICE_RUNNING:
        sys.exit("Dịch vụ OGKAgent chưa chạy. Chạy: sc start OGKAgent")
    d = NHA / "lenh"
    d.mkdir(exist_ok=True)
    tam = d / f"{time.time_ns()}.tam"
    tam.write_text(json.dumps({"viec": viec, **kem}), encoding="utf-8")
    tam.rename(tam.with_suffix(".json"))
    print("Đã ra lệnh, có hiệu lực trong khoảng 2 giây.")


def _ten_mien(chu):
    try:
        return sach_ten_mien(chu)
    except DuLieuSai as loi:
        sys.exit(str(loi))


def _tai_khoan_be(chu):
    """Tên đúng của tài khoản. Tài khoản quản trị thì từ chối: nó tắt được OGK, và khóa nhầm luôn ba mẹ."""
    ds = {ten.lower(): (ten, qt) for ten, qt in mw.tai_khoan()}
    if chu.lower() not in ds:
        raise TuChoi(0, f"Không có tài khoản Windows tên {chu}. Đang có: {', '.join(t for t, _ in ds.values())}")
    ten, quan_tri = ds[chu.lower()]
    if quan_tri:
        raise TuChoi(0, f"{ten} là tài khoản quản trị nên không dùng cho bé được. Hãy tạo một tài khoản thường.")
    return ten


def _doi_dich_vu(lenh, muon):
    """Ra lệnh cho dịch vụ rồi đợi nó tới trạng thái `muon`, tối đa 40 giây."""
    if win32serviceutil.QueryServiceStatus(TEN)[1] != muon:
        lenh(TEN)
        win32serviceutil.WaitForServiceStatus(TEN, muon, 40)


def _ghep_that(dia_chi, ca, ma, ten):
    """Dừng dịch vụ, ghép, rồi bật lại. Ghép không được thì bật lại như cũ, không mất gì."""
    ten = _tai_khoan_be(ten)
    _doi_dich_vu(win32serviceutil.StopService, win32service.SERVICE_STOPPED)
    try:
        kho = KhoMay(NHA / "agent.db")
        try:
            return ghep_may(kho, mw, dia_chi, ca, ma, os.environ.get("COMPUTERNAME", "Máy tính"), mw.sid_cua(ten), ten)
        finally:
            kho.dong()
    finally:
        _doi_dich_vu(win32serviceutil.StartService, win32service.SERVICE_RUNNING)


def ghep(a):
    try:
        dia_chi = sach_dia_chi(a.server)
        ca = lay_ca(dia_chi)
    except TuChoi as loi:
        sys.exit(str(loi))
    except OSError as loi:
        sys.exit(f"Không tới được {a.server}: {loi}\nServer phải chạy với --lan, và tường lửa trên máy đó phải cho qua cổng 8443.")
    print(f"Dấu vân CA của server: {dau_van_ca(ca)}\nSo với dòng server in ra lúc khởi động. Khác nhau thì DỪNG, có thể có người giả làm server.")
    if a.ma:
        if not a.dong_y:
            sys.exit("Cần cha mẹ hoặc người giám hộ đồng ý cho OGK ghi nhận việc dùng máy của con: thêm --dong-y")
        try:
            con = _ghep_that(dia_chi, ca, a.ma, a.tai_khoan)
        except (TuChoi, OSError) as loi:
            sys.exit(f"Chưa ghép được: {loi}")
        return print(f"Đã ghép máy này cho {con['ten']}.")
    from agent.khay.__main__ import UngDung
    from agent.khay.ghep_that import NguonGhep
    UngDung(NguonGhep(dia_chi, ca, mw.tai_khoan(), lambda ma, ten: _ghep_that(dia_chi, ca, ma, ten))).chay("ghep_doi")


def go_bo(a):
    """Script gỡ gọi lệnh này (Q31). Mật khẩu đi qua stdin, không nằm trên dòng lệnh vì chương trình khác đọc được.

    Mã thoát: 0 được gỡ, 2 không cần mật khẩu vì chưa ghép hoặc đã gỡ trên web, 3 sai mật khẩu, 4 không hỏi được server.
    """
    kho = KhoMay(NHA / "agent.db")
    try:
        if not kho.doc("cau_hinh", {}).get("server"):
            return 2
        if a.buoc == "can":
            return 0
        bi_mat, mat_khau = doc_bi_mat(kho, mw), sys.stdin.buffer.readline().decode("utf-8", "replace").rstrip("\r\n")
        if not bi_mat:
            print("Không mở được bí mật của máy.")
            return 4
        if a.buoc != "kiem":  # dịch vụ đã dừng: gửi nốt những gì còn chờ rồi mới gỡ
            KetNoi(DieuPhoi(mw.MayWindows("", "."), kho)).mot_nhip()
        go_bo_may(kho, bi_mat, mat_khau, a.buoc)
        return 0
    except DaGo:
        return 2
    except TuChoi as loi:
        print(loi)
        return 3 if loi.ma in (403, 429) else 4
    except OSError as loi:
        print(f"Không tới được server: {loi}")
        return 4
    finally:
        kho.dong()


def tai_khoan(a):
    """Chọn tài khoản của bé."""
    try:
        ten = _tai_khoan_be(a.ten)
    except TuChoi as loi:
        sys.exit(str(loi))
    kho = KhoMay(NHA / "agent.db")
    kho.dat("cau_hinh", {**kho.doc("cau_hinh", {}), "sid": mw.sid_cua(ten), "tai_khoan": ten, **({} if kho.doc("bi_mat") else {"ten": ten})})
    if a.phat_trien:
        kho.dat("phat_trien", True)
    kho.dong()
    print(f"OGK sẽ áp luật cho tài khoản {ten}. Các tài khoản khác không bị ảnh hưởng.")


def trang_thai(_):
    ten = {1: "đã dừng", 2: "đang bật", 3: "đang dừng", 4: "đang chạy"}
    print("Dịch vụ:       ", ten.get(win32serviceutil.QueryServiceStatus(TEN)[1], "không rõ"))
    kho = KhoMay(NHA / "agent.db")
    ch, luat, dem = kho.doc("cau_hinh", {}), doc_luat(kho, doc_bi_mat(kho, mw)), kho.doc("dem", {})
    print("Tài khoản bé:  ", ch.get("tai_khoan", "chưa chọn"))
    print("Server:        ", f"{ch['server']}, liên lạc lần cuối {kho.doc('lien_lac', 'chưa có')[:19]}" if ch.get("server")
          else "đã bị gỡ trên web" if ch.get("da_go") else "chưa ghép")
    if ch.get("server"):
        print("Luật:           phiên bản", luat["version"], "| chờ gửi:", len(kho.hang(toi_da=100000)), "mục")
    print("Hạn mức:       ", luat["quota_weekday"], "phút ngày thường,", luat["quota_weekend"], "phút cuối tuần")
    print("Đã dùng (giây):", dem or "chưa có")
    print("Khóa ngay:     ", "có" if kho.doc("khoa") else "không")
    print("Trang chặn riêng:", ", ".join(d["domain"] for d in luat["domains"] if d["action"] == "block") or "không có")
    kho.dong()
    print("Tường lửa:     ", mw.dem_tuong_lua(), "luật OGK- đang bật")
    for c in mw.doc_card():
        dang = ", ".join(c["tinh"]) or "tự động " + ", ".join(c["tu_dong"])
        print(f"DNS card {c['so']} {c['ho']}: {dang}" + ("  (đang đi qua OGK)" if c["tinh"] == [MINH[c["ho"]]] else ""))


def khoi_phuc_dns(_):
    if win32serviceutil.QueryServiceStatus(TEN)[1] != win32service.SERVICE_STOPPED:
        sys.exit("Dịch vụ còn chạy thì nó sẽ đổi DNS lại ngay. Chạy trước: sc stop OGKAgent")
    print("Đã trả DNS như cũ." if mo_dns_may().tra() else "Chưa trả được hết. Chạy tools\\khoi_phuc_dns.bat bằng quyền quản trị.")


def chay_thu(_):
    ghi_log(True)
    dung = threading.Event()
    try:
        DichVu().chay(dung.wait)
    except KeyboardInterrupt:
        print("Đã dừng, DNS đã trả lại như cũ.")


def chay(_):
    """Windows gọi lệnh này khi bật dịch vụ. Không gõ tay."""
    servicemanager.Initialize()
    servicemanager.PrepareToHostSingle(OGKAgent)
    servicemanager.StartServiceCtrlDispatcher()


def main():
    for luong in (sys.stdout, sys.stderr):
        if hasattr(luong, "reconfigure"):
            luong.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="ogk", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    con = p.add_subparsers(required=True, metavar="LỆNH")

    def them(ten, ham, *thamso):
        m = con.add_parser(ten)
        for t, kem in thamso:
            m.add_argument(t, **kem)
        m.set_defaults(viec=ham)
    so_phut = ("phut", {"type": int, "choices": range(0, 1441), "metavar": "PHUT"})
    them("ghep", ghep, ("server", {}), ("--ma", {}), ("--tai-khoan", {"default": "Be"}), ("--dong-y", {"action": "store_true"}))
    them("go-bo", go_bo, ("buoc", {"choices": ("can", "kiem", "go", "giu")}))
    them("trang-thai", trang_thai)
    them("khoa", lambda a: _ra_lenh("khoa"))
    them("mo-khoa", lambda a: _ra_lenh("mo-khoa"))
    them("cong", lambda a: _ra_lenh("cong", phut=a.phut), so_phut)
    them("han-muc", lambda a: _ra_lenh("han-muc", phut=a.phut), so_phut)
    them("chan", lambda a: _ra_lenh("chan", ten=_ten_mien(a.ten)), ("ten", {}))
    them("bo-chan", lambda a: _ra_lenh("bo-chan", ten=_ten_mien(a.ten)), ("ten", {}))
    them("tai-khoan", tai_khoan, ("ten", {}), ("--phat-trien", {"action": "store_true"}))
    them("khoi-phuc-dns", khoi_phuc_dns)
    them("chay-thu", chay_thu)
    them("chay", chay)
    a = p.parse_args()
    sys.exit(a.viec(a))


if __name__ == "__main__":
    main()
