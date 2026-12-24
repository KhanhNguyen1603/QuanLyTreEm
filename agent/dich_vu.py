"""Dịch vụ Windows OGKAgent và các lệnh quản lý nó. Mọi lệnh cần PowerShell mở bằng Run as administrator.

    ogk trang-thai              đang áp luật gì, đã dùng bao lâu, DNS đang trỏ đi đâu
    ogk khoa | ogk mo-khoa      khóa máy của bé ngay, hoặc gỡ lệnh khóa đó
    ogk cong 15                 cộng thêm 15 phút
    ogk han-muc 3               đặt hạn mức 3 phút mỗi ngày
    ogk chan TEN | ogk bo-chan TEN   chặn hoặc bỏ chặn một trang
    ogk tai-khoan Be            chọn tài khoản Windows của bé
    ogk khoi-phuc-dns           trả DNS như cũ khi dịch vụ đã dừng
    ogk chay-thu                chạy ngay trong cửa sổ này để xem lỗi (KHÔNG mở được khay)

Bốn lệnh khoa, cong, han-muc, chan chỉ để thử khi máy chưa ghép với server.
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
from agent import ong
from agent.dieu_phoi import LUAT_THU, DieuPhoi
from agent.dns_may import MINH, DnsMay
from agent.dns_proxy import DnsProxy
from agent.kho_may import KhoMay
from server.chung import DuLieuSai, sach_ten_mien

TEN = "OGKAgent"
NHA = Path(os.environ.get("ProgramData", r"C:\ProgramData")) / TEN
PHAT_TRIEN = ("anthropic.com", "claude.ai", "claude.com")  # chỉ dùng khi cài với --phat-trien, không có ở bản nộp
DNS_MOI = 5         # giây giữa hai lần xem DNS của máy có bị đổi không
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
        ten_ong = ong.ten_moi()
        lenh = subprocess.list2cmdline([str(Path(sys.executable).with_name("pythonw.exe")), "-I", "-m", "agent.khay", "--ong", ten_ong])
        self.may = mw.MayWindows(lenh, Path(sys.executable).parent)
        self.dp = DieuPhoi(self.may, self.kho, PHAT_TRIEN if self.kho.doc("phat_trien") else ())
        self.dns_may, self.dns, self._thu_dns = mo_dns_may(), None, 0
        self.ong = ong.MayChuOng(ten_ong, self.dp.cau_hinh["sid"], self.may.pid_khay, self.dp.khay_goi) if self.dp.cau_hinh.get("sid") else None

    def chay(self, da_dung):
        """`da_dung(giây)` đợi tối đa chừng đó giây, trả True nếu có lệnh dừng."""
        if not self.ong:
            log.error("Chưa chọn tài khoản Windows của bé. Chạy: ogk tai-khoan TEN")
            return
        try:
            self.ong.bat()
            self.dp.don_cu()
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
        for viec in (self.dns_may.tra, lambda: self.dns and self.dns.tat(), self.dp.ket_thuc, self.may.xoa_dem_dns):
            try:
                viec()
            except Exception:
                log.exception("Lỗi lúc dừng")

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


def tai_khoan(a):
    """Chọn tài khoản của bé. Tài khoản quản trị thì từ chối: nó tắt được OGK, và khóa nhầm luôn ba mẹ."""
    ds = {ten.lower(): (ten, qt) for ten, qt in mw.tai_khoan()}
    if a.ten.lower() not in ds:
        sys.exit(f"Không có tài khoản Windows tên {a.ten}. Đang có: {', '.join(t for t, _ in ds.values())}")
    ten, quan_tri = ds[a.ten.lower()]
    if quan_tri:
        sys.exit(f"{ten} là tài khoản quản trị nên không dùng cho bé được. Hãy tạo một tài khoản thường.")
    kho = KhoMay(NHA / "agent.db")
    kho.dat("cau_hinh", {**kho.doc("cau_hinh", {}), "sid": mw.sid_cua(ten), "tai_khoan": ten, "ten": ten})
    if a.phat_trien:
        kho.dat("phat_trien", True)
    kho.dong()
    print(f"OGK sẽ áp luật cho tài khoản {ten}. Các tài khoản khác không bị ảnh hưởng.")


def trang_thai(_):
    ten = {1: "đã dừng", 2: "đang bật", 3: "đang dừng", 4: "đang chạy"}
    print("Dịch vụ:       ", ten.get(win32serviceutil.QueryServiceStatus(TEN)[1], "không rõ"))
    kho = KhoMay(NHA / "agent.db")
    luat, dem = kho.doc("luat", LUAT_THU), kho.doc("dem", {})
    print("Tài khoản bé:  ", kho.doc("cau_hinh", {}).get("tai_khoan", "chưa chọn"))
    print("Hạn mức:       ", luat["quota_weekday"], "phút ngày thường,", luat["quota_weekend"], "phút cuối tuần")
    print("Đã dùng (giây):", dem or "chưa có")
    print("Khóa ngay:     ", "có" if kho.doc("khoa") else "không")
    print("Trang chặn riêng:", ", ".join(d["domain"] for d in luat["domains"] if d["action"] == "block") or "không có")
    kho.dong()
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
    a.viec(a)


if __name__ == "__main__":
    main()
