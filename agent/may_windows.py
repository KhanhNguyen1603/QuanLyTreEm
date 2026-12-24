"""Phần gọi Windows của dịch vụ. Chỉ lấy số liệu và làm đúng việc được bảo, không tự quyết định gì.

Dịch vụ chạy ở Session 0, tách khỏi màn hình của bé, nên việc cần màn hình (khóa máy, đo chuột phím) là của khay.
"""

import base64
import ctypes
import hashlib
import logging
import os
import subprocess
import sys
import time
import uuid
import winreg
from datetime import datetime
from pathlib import Path

import psutil
import pythoncom
import pywintypes
import win32api
import win32com.client.dynamic
import win32con
import win32crypt
import win32event
import win32gui
import win32net
import win32netcon
import win32process
import win32profile
import win32security
import win32ts

from agent.tinh_toan.ung_dung import bam_tep
from server.tinh import GIO_VN

HE_THONG = Path(win32api.GetSystemDirectory())
THONG_TIN_PHIEN = 25  # WTSSessionInfoEx
KHOA_CUA_MAY = 4  # CRYPTPROTECT_LOCAL_MACHINE
KHONG_SUA_DUOC = tuple(f"{os.environ.get(b, m)}\\".lower() for b, m in (("ProgramFiles", r"C:\Program Files"), ("ProgramFiles(x86)", r"C:\Program Files (x86)")))
log = logging.getLogger("ogk")


# ---------- tài khoản Windows ----------
def sid_cua(ten):
    return win32security.ConvertSidToStringSid(win32security.LookupAccountName(None, ten)[0])


def tai_khoan():
    """[(tên, có phải quản trị không)] của các tài khoản đang dùng được trên máy."""
    quan_tri = win32security.LookupAccountSid(None, win32security.ConvertStringSidToSid("S-1-5-32-544"))[0]
    ds, tiep = [], 0
    while True:
        khuc, _, tiep = win32net.NetUserEnum(None, 1, win32netcon.FILTER_NORMAL_ACCOUNT, tiep)
        for u in khuc:
            if not u["flags"] & win32netcon.UF_ACCOUNTDISABLE:
                nhom = win32net.NetUserGetLocalGroups(None, u["name"], win32netcon.LG_INCLUDE_INDIRECT)
                ds.append((u["name"], quan_tri in nhom))
        if not tiep:
            return ds


# ---------- bí mật của máy ----------
def cat_kin(chu):
    """Mã hóa bằng DPAPI của Windows: chép tệp sang máy khác thì không mở được.

    Dùng khóa của máy (cờ LOCAL_MACHINE), vì lúc ghép là tài khoản quản trị còn lúc chạy là SYSTEM. Khóa này tài khoản nào
    trên máy cũng gọi được, nên thứ ngăn bé là quyền của thư mục OGKAgent trong ProgramData.
    """
    return base64.b64encode(win32crypt.CryptProtectData(chu.encode("utf-8"), "OGK", None, None, None, KHOA_CUA_MAY)).decode("ascii")


def mo_kin(kin):
    try:
        return win32crypt.CryptUnprotectData(base64.b64decode(kin), None, None, None, 0)[1].decode("utf-8")
    except pywintypes.error as loi:
        raise OSError(loi.winerror, loi.strerror) from None


def van_tay():
    """SHA-256 của mã cài đặt Windows, để server nhận ra cùng một máy. Không gửi mã gốc."""
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography") as k:
        return hashlib.sha256(f"OGK {winreg.QueryValueEx(k, 'MachineGuid')[0]}".encode()).hexdigest()


# ---------- DNS ----------
def _so_card(ma):
    """Đổi mã card {GUID} thành số thứ tự. Card đã rút hay đã gỡ thì trả None."""
    ip, guid = ctypes.WinDLL("iphlpapi"), uuid.UUID(ma).bytes_le
    luid, so = ctypes.c_uint64(), ctypes.c_uint32()
    if ip.ConvertInterfaceGuidToLuid(guid, ctypes.byref(luid)) or ip.ConvertInterfaceLuidToIndex(ctypes.byref(luid), ctypes.byref(so)):
        return None
    return so.value


def _gia_tri(khoa, ten, mac_dinh=""):
    try:
        return winreg.QueryValueEx(khoa, ten)[0]
    except OSError:
        return mac_dinh


def doc_card():
    """Đọc DNS của từng card mạng trong registry, xem dns_may.py. DhcpNameServer luôn là DNS mà mạng hiện tại cấp."""
    goc, ds = r"SYSTEM\CurrentControlSet\Services\{}\Parameters\Interfaces", []
    tach = lambda chu: [x for x in str(chu).replace(",", " ").split() if x]
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, goc.format("Tcpip")) as cha:
        for i in range(winreg.QueryInfoKey(cha)[0]):
            ma = winreg.EnumKey(cha, i)
            with winreg.OpenKey(cha, ma) as k:
                dung = _gia_tri(k, "EnableDHCP", 0) or any(_gia_tri(k, "IPAddress", []))
                so = _so_card(ma) if dung and ma.startswith("{") else None
                if not so or so == 1:  # 1 là card nội bộ của máy
                    continue
                ds.append({"id": ma, "so": so, "ho": "ipv4", "tinh": tach(_gia_tri(k, "NameServer")), "tu_dong": tach(_gia_tri(k, "DhcpNameServer"))})
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, goc.format("Tcpip6") + "\\" + ma) as k6:
                    ds.append({"id": ma, "so": so, "ho": "ipv6", "tinh": tach(_gia_tri(k6, "NameServer")), "tu_dong": []})
            except OSError:
                pass  # máy không có IPv6 trên card này
    return ds


def chay(lenh):
    """Chạy một lệnh của Windows, không hiện cửa sổ đen."""
    r = subprocess.run([str(HE_THONG / f"{lenh[0]}.exe"), *lenh[1:]], stdin=subprocess.DEVNULL, capture_output=True, timeout=20,
                       creationflags=subprocess.CREATE_NO_WINDOW)
    if r.returncode:
        log.warning("Lệnh %s trả mã %s: %s", " ".join(lenh), r.returncode, r.stdout.decode("utf-8", "replace").strip())
    return r.returncode == 0


def ai_giu_cong(cong=53):
    """Tên các chương trình đang chiếm cổng, để báo lỗi cho dễ hiểu."""
    ds = set()
    for c in psutil.net_connections("inet"):
        if c.laddr and c.laddr.port == cong and c.pid and (c.type != 1 or c.status == psutil.CONN_LISTEN):
            try:
                ds.add(f"{psutil.Process(c.pid).name()} (PID {c.pid})")
            except psutil.Error:
                ds.add(f"PID {c.pid}")
    return ", ".join(sorted(ds)) or "không rõ chương trình nào"


class MayWindows:
    """`lenh_khay` là dòng lệnh mở khay, `thu_muc` là nơi chạy nó."""

    def __init__(self, lenh_khay, thu_muc):
        self.lenh_khay, self.thu_muc = lenh_khay, str(thu_muc)
        self._khay = None  # (handle, pid)
        self._sid, self._ten_app, self._da_bam = {}, {}, {}
        self._nha = str(Path(sys.prefix)).lower() + "\\"  # Python riêng của OGK: khay chạy từ đây

    cat_kin, mo_kin, van_tay = staticmethod(cat_kin), staticmethod(mo_kin), staticmethod(van_tay)

    # ---------- giờ ----------
    def gio(self):
        return datetime.now(GIO_VN)

    def mono(self):
        return time.monotonic()

    # ---------- phiên đăng nhập ----------
    def phien(self, sid):
        """(số phiên, màn hình đang khóa?) nếu tài khoản có SID này đang ngồi trước máy."""
        if not sid:
            return None
        may = win32ts.WTS_CURRENT_SERVER_HANDLE
        for p in win32ts.WTSEnumerateSessions(may):
            so = p["SessionId"]
            if p["State"] != win32ts.WTSActive or not so:
                continue
            try:
                ten = win32ts.WTSQuerySessionInformation(may, so, win32ts.WTSUserName)
                mien = win32ts.WTSQuerySessionInformation(may, so, win32ts.WTSDomainName)
                if ten and self._doi_sid(f"{mien}\\{ten}") == sid:
                    return so, self._dang_khoa(so)
            except pywintypes.error as loi:
                log.debug("Không đọc được phiên %s: %s", so, loi)
        return None

    def _doi_sid(self, ten):
        if ten not in self._sid:
            self._sid[ten] = sid_cua(ten)
        return self._sid[ten]

    @staticmethod
    def _dang_khoa(so):
        w = ctypes.WinDLL("wtsapi32")
        dem, dai = ctypes.POINTER(ctypes.c_int32)(), ctypes.c_uint32()
        if not w.WTSQuerySessionInformationW(None, so, THONG_TIN_PHIEN, ctypes.byref(dem), ctypes.byref(dai)):
            return False
        try:  # WTSINFOEXW: [cấp, đệm, số phiên, trạng thái, cờ]. Cờ 0 là đang khóa, 1 là đang mở.
            return dai.value >= 20 and dem[0] == 1 and dem[4] == 0
        finally:
            w.WTSFreeMemory(dem)

    def co_man_hinh(self, so):
        return any(p[0] == so and str(p[2]).lower() == "explorer.exe" for p in win32ts.WTSEnumerateProcesses(win32ts.WTS_CURRENT_SERVER_HANDLE))

    def ngat_phien(self, so):
        try:
            win32ts.WTSDisconnectSession(win32ts.WTS_CURRENT_SERVER_HANDLE, so, False)
        except pywintypes.error as loi:
            log.error("Không ngắt được phiên %s: %s", so, loi)

    # ---------- khay ----------
    def mo_khay(self, so):
        """Chạy khay bằng chính quyền của bé, trong phiên màn hình của bé. Chỉ SYSTEM mới lấy được quyền này."""
        try:
            quyen = win32ts.WTSQueryUserToken(so)
            try:
                tt = win32process.STARTUPINFO()
                tt.lpDesktop = "winsta0\\default"
                h, luong, pid, _ = win32process.CreateProcessAsUser(
                    quyen, None, self.lenh_khay, None, None, False, win32con.CREATE_UNICODE_ENVIRONMENT,
                    win32profile.CreateEnvironmentBlock(quyen, False), self.thu_muc, tt)
                luong.Close()
                self._khay = h, pid
                log.info("Đã mở khay, PID %s, phiên %s", pid, so)
            finally:
                win32api.CloseHandle(quyen)
        except pywintypes.error as loi:
            log.error("Không mở được khay: %s", loi)

    def pid_khay(self):
        return self._khay and self._khay[1]

    def khay_song(self):
        return bool(self._khay) and win32event.WaitForSingleObject(self._khay[0], 0) == win32event.WAIT_TIMEOUT

    def tat_khay(self):
        """Chỉ tắt đúng tiến trình khay do mình mở."""
        if self.khay_song():
            try:
                win32process.TerminateProcess(self._khay[0], 1)
            except pywintypes.error as loi:
                log.warning("Không tắt được khay cũ: %s", loi)
        if self._khay:
            self._khay[0].Close()
            self._khay = None

    # ---------- khác ----------
    def ung_dung(self, pid):
        """Tên ứng dụng theo PID. Không đọc tiêu đề cửa sổ (NT2)."""
        try:
            duong = psutil.Process(pid).exe()
        except (psutil.Error, OSError, ValueError, TypeError):
            return "Windows"
        if duong not in self._ten_app:
            self._ten_app[duong] = _ten_ung_dung(duong)
        return self._ten_app[duong]

    ten_app = staticmethod(lambda duong: _ten_ung_dung(duong))

    # ---------- chương trình của bé ----------
    def tien_trinh(self, sid):
        """{(PID, lúc mở): đường dẫn} các chương trình chạy bằng tài khoản có SID này. Bỏ qua khay của OGK."""
        ds = {}
        for _, pid, _, chu in win32ts.WTSEnumerateProcesses(win32ts.WTS_CURRENT_SERVER_HANDLE):
            if not chu or win32security.ConvertSidToStringSid(chu) != sid:
                continue
            try:
                p = psutil.Process(pid)
                duong = p.exe()
                if duong and not duong.lower().startswith(self._nha):
                    ds[pid, p.create_time()] = duong
            except (psutil.Error, OSError):
                pass  # vừa tắt xong
        return ds

    def bam(self, duong):
        """SHA-256 của tệp. Chỉ nhớ kết quả cho Program Files và System32, nơi bé không sửa được tệp; chỗ khác thì lần nào cũng băm lại."""
        try:
            khong_sua_duoc = duong.lower().startswith(KHONG_SUA_DUOC)
            t = Path(duong).stat()
            khoa = duong, t.st_size, t.st_mtime_ns
            if not khong_sua_duoc or khoa not in self._da_bam:
                ma = bam_tep(duong)
                if not khong_sua_duoc:
                    return ma
                self._da_bam[khoa] = ma
            return self._da_bam[khoa]
        except OSError as loi:
            log.warning("Không đọc được tệp chương trình: %s", loi)
            return None

    def tat_tien_trinh(self, khoa):
        """Tắt đúng tiến trình đã xét. PID đã được Windows cấp cho chương trình khác thì thôi."""
        try:
            p = psutil.Process(khoa[0])
            if p.create_time() != khoa[1]:
                return False
            p.kill()
            return True
        except psutil.NoSuchProcess:
            return True
        except psutil.Error as loi:
            log.warning("Không tắt được PID %s: %s", khoa[0], loi)
            return False

    def xoa_dem_dns(self):
        ctypes.WinDLL("dnsapi").DnsFlushResolverCache()


TEN_DE_HIEU = {"Windows Command Processor": "Cửa sổ lệnh"}


def _ten_ung_dung(duong):
    """Tên trong phần mô tả của tệp exe ("Notepad"), không có thì dùng tên tệp."""
    if duong.lower().startswith(KHONG_SUA_DUOC[0] + "ogkagent\\"):
        return "OGK"  # khay chạy bằng Python đi kèm, để nguyên thì báo cáo ghi là "Python"
    try:
        ngon_ngu = win32api.GetFileVersionInfo(duong, "\\VarFileInfo\\Translation")
        for a, b in ngon_ngu:
            ten = win32api.GetFileVersionInfo(duong, f"\\StringFileInfo\\{a:04X}{b:04X}\\FileDescription")
            if ten and ten.strip():
                return TEN_DE_HIEU.get(ten.strip(), ten.strip()[:80])
    except pywintypes.error:
        pass
    return Path(duong).stem[:80]


# ---------- tường lửa ----------
def dat_tuong_lua(ds, sid):
    """Đặt lại toàn bộ luật OGK-, chỉ áp cho tài khoản có SID này. `ds` rỗng là gỡ hết. Xem tuong_lua.py."""
    pythoncom.CoInitialize()
    try:
        cac_luat = win32com.client.dynamic.Dispatch("HNetCfg.FwPolicy2").Rules
        for ten in [r.Name for r in cac_luat if str(r.Name).startswith("OGK-")]:
            cac_luat.Remove(ten)
        for x in ds:
            r = win32com.client.dynamic.Dispatch("HNetCfg.FWRule")
            r.Name, r.Description, r.Grouping = x["ten"], x["mo_ta"], "OGK"
            r.Protocol = x["giao_thuc"]  # phải đặt trước cổng
            r.RemotePorts, r.RemoteAddresses = x["cong"], x["dia_chi"]
            r.Direction, r.Action, r.Profiles = 2, 0, 0x7FFFFFFF  # chiều đi ra, chặn, mọi loại mạng
            r.LocalUserAuthorizedList = f"D:(A;;CC;;;{sid})"
            r.Enabled = True
            cac_luat.Add(r)
    except pythoncom.com_error as loi:
        raise OSError(f"Tường lửa Windows từ chối: {loi}") from None
    finally:
        pythoncom.CoUninitialize()


def dem_tuong_lua():
    """Số luật OGK- đang bật."""
    pythoncom.CoInitialize()
    try:
        return sum(1 for r in win32com.client.dynamic.Dispatch("HNetCfg.FwPolicy2").Rules if str(r.Name).startswith("OGK-") and r.Enabled)
    except pythoncom.com_error as loi:
        raise OSError(f"Không đọc được tường lửa: {loi}") from None
    finally:
        pythoncom.CoUninitialize()


# ---------- dùng trong khay, chạy bằng quyền của bé ----------
class _LanCham(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint32), ("dwTime", ctypes.c_uint32)]


def giay_ranh():
    """Bao nhiêu giây chưa chạm chuột hay bàn phím. Chỉ biết LÚC chạm, không biết phím nào."""
    x = _LanCham(ctypes.sizeof(_LanCham))
    if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(x)):
        return 0
    return ((ctypes.windll.kernel32.GetTickCount() - x.dwTime) & 0xFFFFFFFF) / 1000


def pid_truoc_mat():
    """PID của ứng dụng đang ở trước mặt.

    Ứng dụng từ Microsoft Store nằm trong một khung chung của Windows (ApplicationFrameHost), nên phải nhìn vào cửa sổ bên trong khung.
    """
    cua_so = win32gui.GetForegroundWindow()
    if cua_so and win32gui.GetClassName(cua_so) == "ApplicationFrameWindow":
        cua_so = win32gui.FindWindowEx(cua_so, None, "Windows.UI.Core.CoreWindow", None) or cua_so
    return win32process.GetWindowThreadProcessId(cua_so)[1] if cua_so else None


def giu_ban_phim():
    """Nhớ cửa sổ bé đang dùng. Trả hàm trao bàn phím lại cho nó nếu Windows lỡ đưa cho khay, hoặc None nếu không có gì để giữ."""
    cu = win32gui.GetForegroundWindow()
    if not cu or pid_truoc_mat() == os.getpid():
        return None

    def tra_lai():
        if pid_truoc_mat() == os.getpid():
            try:
                win32gui.SetForegroundWindow(cu)
            except pywintypes.error:
                pass  # bé vừa đóng cửa sổ đó
    return tra_lai


def ghim_bieu_tuong():
    """NT1: Windows 11 giấu biểu tượng mới sau dấu ^, nên bật sẵn "luôn hiện" cho OGK trong cài đặt thanh tác vụ của bé.

    Bé hay ba mẹ đã tự chọn thì giữ nguyên. Trả False nếu Windows chưa ghi biểu tượng này vào danh sách (hoặc là Windows 10).
    """
    goc, duoi, thay = r"Control Panel\NotifyIconSettings", "\\" + "\\".join(Path(sys.executable).parts[-3:]).lower(), False
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, goc) as cha:
            for i in range(winreg.QueryInfoKey(cha)[0]):
                with winreg.OpenKey(cha, winreg.EnumKey(cha, i), 0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as k:
                    if str(_gia_tri(k, "ExecutablePath")).lower().endswith(duoi):
                        thay = True
                        if _gia_tri(k, "IsPromoted", None) is None:
                            winreg.SetValueEx(k, "IsPromoted", 0, winreg.REG_DWORD, 1)
    except OSError:
        pass
    return thay


def khoa_man_hinh():
    """Giống bấm Win+L: nút khẩn cấp và trợ năng ở màn hình khóa của Windows vẫn dùng được (NT6)."""
    return bool(ctypes.windll.user32.LockWorkStation())

