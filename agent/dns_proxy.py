"""DNS proxy tại 127.0.0.1:53 và [::1]:53, cả UDP lẫn TCP. Trang bị chặn thì trả "không có tên này" (NXDOMAIN).

Trang được phép thì hỏi tiếp DNS sẵn có của mạng, không tự chuyển sang DNS công cộng nào.
"""

import logging
import secrets
import socket
import struct
import threading
from concurrent.futures import ThreadPoolExecutor

from agent import goi_dns as g

CHO = 2.0            # giây chờ mỗi máy chủ DNS của mạng
TTL_TOI_DA = 30      # giây: đổi luật thì bộ nhớ DNS cũ hết hạn trong nửa phút
SO_LUONG = 32
KIEM = "ogk-kiem-tra.invalid"  # hỏi tên này để biết proxy còn sống, không ra khỏi máy
log = logging.getLogger("ogk.dns")


def _nhan_du(s, dai):
    du = b""
    while len(du) < dai:
        khuc = s.recv(dai - len(du))
        if not khuc:
            raise OSError("đứt giữa chừng")
        du += khuc
    return du


def _gui_tcp(s, goi):
    s.sendall(struct.pack("!H", len(goi)) + goi)


def _nhan_tcp(s):
    return _nhan_du(s, struct.unpack("!H", _nhan_du(s, 2))[0])


def hoi_may_chu(goi, may_chu, cong=53, cho=CHO):
    """Hỏi một máy chủ DNS bằng UDP; câu trả lời bị cắt bớt thì hỏi lại bằng TCP. Trả gói trả lời hoặc báo OSError."""
    hoi, ma = g.doc_hoi(goi), secrets.randbelow(65536)  # mã ngẫu nhiên mỗi lần, để khó giả câu trả lời
    ra = struct.pack("!H", ma) + goi[2:]
    kieu = socket.AF_INET6 if ":" in may_chu else socket.AF_INET

    def dung(tra):
        try:
            h = g.doc_hoi(tra)
        except g.GoiHong:
            return False
        return h.ma == ma and (h.ten, h.loai) == (hoi.ten, hoi.loai) and h.co & g.CO_TRA_LOI

    with socket.socket(kieu, socket.SOCK_DGRAM) as s:
        s.settimeout(cho)
        s.connect((may_chu, cong))  # chỉ nhận gói từ đúng máy chủ này
        s.send(ra)
        for _ in range(5):  # bỏ qua vài gói lạ
            tra = s.recv(65535)
            if dung(tra):
                break
        else:
            raise OSError("trả lời không khớp câu hỏi")
    if g.doc_hoi(tra).co & g.CO_CAT:
        with socket.create_connection((may_chu, cong), cho) as s:
            _gui_tcp(s, ra)
            tra = _nhan_tcp(s)
        if not dung(tra):
            raise OSError("trả lời không khớp câu hỏi")
    return goi[:2] + tra[2:]


class DnsProxy:
    """`hoi(tên)` trả quyết định như `BoLoc.hoi`, hoặc None nếu không phải lọc. `tren()` trả các máy chủ DNS của mạng."""

    def __init__(self, hoi, tren, dia_chi=(("127.0.0.1", 53), ("::1", 53)), cong_tren=53):
        self.hoi, self.tren, self.dia_chi, self.cong_tren = hoi, tren, dia_chi, cong_tren
        self.o, self.dang_nghe, self._dung = [], [], threading.Event()
        self._viec = ThreadPoolExecutor(SO_LUONG, thread_name_prefix="dns")
        self._cho = threading.Semaphore(SO_LUONG * 8)  # nhận thêm nữa thì bỏ, kẻo một chương trình lỗi ăn hết bộ nhớ

    # ---------- trả lời một câu hỏi ----------
    def tra_loi(self, goi):
        try:
            hoi = g.doc_hoi(goi)
        except g.GoiHong:
            return None
        if hoi.ten == KIEM:
            return g.tao_tra(hoi, g.OK, [(KIEM, g.A, 0, b"\x7f\0\0\1")] if hoi.loai == g.A else [])
        try:
            q = self.hoi(hoi.ten)
        except Exception:  # phần quyết định hỏng thì cho qua: mất mạng cả máy còn tệ hơn lọt một trang
            log.exception("Không quyết định được một tên miền")
            q = None
        if q and not q["cho"]:
            return g.tao_tra(hoi, g.KHONG_CO_TEN)
        if q and q["doi_sang"]:
            return self._tim_kiem_an_toan(hoi, q["doi_sang"])
        tra = self._hoi_tren(goi)
        return tra or g.tao_tra(hoi, g.LOI_MAY_CHU)

    def _hoi_tren(self, goi):
        """Hỏi lần lượt các DNS của mạng. Cái nào quá giờ thì được hỏi thêm một lượt: UDP rớt một gói là chuyện thường,
        mà báo lỗi ngay thì trình duyệt không tự hỏi lại."""
        con = list(self.tren())
        for _ in range(2):
            qua_gio = []
            for may_chu in con:
                try:
                    return g.ep_ttl(hoi_may_chu(goi, may_chu, self.cong_tren), TTL_TOI_DA)
                except TimeoutError:
                    qua_gio.append(may_chu)
                except (OSError, g.GoiHong, struct.error):
                    pass
            con = qua_gio
        return None

    def _tim_kiem_an_toan(self, hoi, dich):
        """Trả lời "www.google.com chính là forcesafesearch.google.com", kèm địa chỉ của tên sau."""
        ghi = [(hoi.ten, g.CNAME, TTL_TOI_DA, g.viet_ten(dich))]
        if hoi.loai in (g.A, g.AAAA):
            tra = self._hoi_tren(g.tao_hoi(0, dich, hoi.loai))
            if not tra:
                return g.tao_tra(hoi, g.LOI_MAY_CHU)
            ghi += [(dich, hoi.loai, TTL_TOI_DA, du) for du in g.dia_chi(tra, hoi.loai)]
        return g.tao_tra(hoi, g.OK, ghi)

    # ---------- mở cổng ----------
    def _mo(self, dc, kieu):
        s = socket.socket(socket.AF_INET6 if ":" in dc[0] else socket.AF_INET, kieu)
        try:
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):  # Windows: không cho chương trình khác chiếm chung cổng này
                s.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            elif kieu == socket.SOCK_STREAM:
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(dc)
            if kieu == socket.SOCK_STREAM:
                s.listen(16)
        except OSError:
            s.close()
            raise
        return s

    def bat(self):
        """Mở cổng. Trả các địa chỉ nghe được cả UDP lẫn TCP. IPv4 không mở được thì báo OSError; thiếu IPv6 vẫn chạy."""
        for dc in self.dia_chi:
            cap = []
            try:
                cap.append(self._mo(dc, socket.SOCK_DGRAM))
                cap.append(self._mo((dc[0], cap[0].getsockname()[1]), socket.SOCK_STREAM))
            except OSError as loi:
                for s in cap:
                    s.close()
                if ":" not in dc[0]:
                    self.tat()
                    raise
                log.warning("Không nghe được ở %s: %s", dc[0], loi)
                continue
            self.o += cap
            self.dang_nghe.append(cap[0].getsockname()[:2])
            threading.Thread(target=self._nghe_udp, args=(cap[0],), daemon=True).start()
            threading.Thread(target=self._nghe_tcp, args=(cap[1],), daemon=True).start()
        return self.dang_nghe

    def con_song(self):
        """Tự hỏi mình một câu. Chỉ khi trả lời được mới đổi DNS của máy sang đây."""
        try:
            return g.dia_chi(hoi_may_chu(g.tao_hoi(0, KIEM, g.A), *self.dang_nghe[0]), g.A) == [b"\x7f\0\0\1"]
        except (OSError, IndexError, g.GoiHong):
            return False

    def tat(self):
        self._dung.set()
        for s in self.o:
            s.close()
        self.o, self.dang_nghe = [], []
        self._viec.shutdown(wait=False, cancel_futures=True)

    # ---------- nhận câu hỏi ----------
    def _giao(self, ham, *a):
        """Đưa một câu hỏi cho nhóm luồng làm. Trả False nếu đang quá tải hoặc đang tắt."""
        if not self._cho.acquire(blocking=False):
            return False

        def lam():
            try:
                ham(*a)
            except OSError:
                pass
            except Exception:
                log.exception("Lỗi khi trả lời DNS")
            finally:
                self._cho.release()
        try:
            self._viec.submit(lam)
        except RuntimeError:  # đang tắt
            self._cho.release()
            return False
        return True

    def _nghe_udp(self, s):
        while not self._dung.is_set():
            try:
                goi, ai = s.recvfrom(4096)
            except ConnectionResetError:  # Windows báo lỗi này khi chương trình hỏi đã đóng cổng trước lúc nhận trả lời
                continue
            except OSError:
                if self._dung.wait(.05):
                    return
                continue

            def lam(goi=goi, ai=ai):
                tra = self.tra_loi(goi)
                if tra:
                    s.sendto(self._cat(goi, tra), ai)
            self._giao(lam)

    @staticmethod
    def _cat(goi, tra):
        """Quá cỡ mà bên hỏi nhận được qua UDP thì chỉ trả cờ "bị cắt", bên hỏi sẽ hỏi lại bằng TCP."""
        co = 512
        try:
            for loai, cho, _, _ in g._cac_ban_ghi(goi):
                if loai == g.OPT:
                    co = max(co, struct.unpack_from("!H", goi, cho - 2)[0])
        except (g.GoiHong, struct.error):
            pass
        if len(tra) <= co:
            return tra
        hoi = g.doc_hoi(goi)
        return struct.pack("!6H", hoi.ma, g.doc_hoi(tra).co | g.CO_CAT, 1, 0, 0, 0) + hoi.cau_hoi

    def _nghe_tcp(self, s):
        while not self._dung.is_set():
            try:
                ket, _ = s.accept()
            except OSError:
                if self._dung.wait(.05):
                    return
                continue
            if not self._giao(self._phuc_vu_tcp, ket):
                ket.close()

    def _phuc_vu_tcp(self, ket):
        with ket:
            ket.settimeout(5)
            while not self._dung.is_set():  # một kết nối có thể hỏi nhiều câu
                tra = self.tra_loi(_nhan_tcp(ket))
                if not tra:
                    return
                _gui_tcp(ket, tra)
