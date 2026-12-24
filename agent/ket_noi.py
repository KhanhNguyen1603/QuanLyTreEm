"""Nối máy của bé với server: ghép máy, nhịp tim, báo ngay qua WebSocket, gửi bù khi có mạng lại. Đặc tả: docs/GIAO_THUC.md.

Agent luôn là bên gọi ra. Chỉ tin đúng CA đã ghim lúc ghép, không tin kho chứng chỉ của Windows.
"""

import hashlib
import http.client
import json
import logging
import ssl
import threading
import time
from urllib.parse import urlsplit

from websockets.exceptions import WebSocketException
from websockets.sync.client import connect

NHIP = 60        # giây giữa hai nhịp tim
CHO_LAI = 15     # đang mất mạng thì chừng này giây thử lại
WS_CHO_TOI_DA = 30
SONG_ACCESS = 14 * 60  # token sống 15 phút, đổi sớm một phút
HET_GIO = 8      # giây chờ server trả lời
DAI_TOI_DA = 5_000_000
log = logging.getLogger("ogk")


class DaGo(Exception):
    """Server nói máy này đã bị gỡ, hoặc dữ liệu của con đã bị xóa."""


class TuChoi(Exception):
    """Server trả lời nhưng không chịu. `ma` là mã HTTP."""

    def __init__(self, ma, loi):
        super().__init__(loi)
        self.ma = ma


def sach_dia_chi(chu):
    """"192.168.1.5" hay "https://192.168.1.5:8443/x" đều thành "https://192.168.1.5:8443". Chỉ chấp nhận HTTPS."""
    chu = chu.strip()
    try:
        u = urlsplit(chu if "://" in chu else f"https://{chu}")
        ten, cong = u.hostname, u.port or 8443
    except ValueError:
        ten = None
    if not ten or u.scheme != "https":
        raise TuChoi(0, "Địa chỉ server chưa đúng. Ví dụ: https://192.168.1.5:8443")
    return f"https://{f'[{ten}]' if ':' in ten else ten}:{cong}"


def dau_van_ca(pem):
    """Dấu vân ngắn của CA, để người cài so với dòng server in ra."""
    s = hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem)).hexdigest()[:32].upper()
    return " ".join(s[i:i + 4] for i in range(0, 32, 4))


class MayChu:
    """Gọi /api của server. `ca` để None chỉ khi đi lấy CA lần đầu."""

    def __init__(self, dia_chi, ca):
        u = urlsplit(dia_chi)
        self.dia_chi, self.ten, self.cong = dia_chi, u.hostname, u.port
        self.tls = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self.tls.minimum_version = ssl.TLSVersion.TLSv1_2
        if ca:
            self.tls.load_verify_locations(cadata=ca)
        else:
            self.tls.check_hostname, self.tls.verify_mode = False, ssl.CERT_NONE

    def goi(self, cach, duong, y=None, token=None, het_gio=HET_GIO):
        """Trả nội dung trả lời. Không tới được server, hoặc chứng chỉ lạ, thì báo OSError."""
        c = http.client.HTTPSConnection(self.ten, self.cong, timeout=het_gio, context=self.tls)
        dau = {"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})}
        try:
            c.request(cach, "/api" + duong, None if y is None else json.dumps(y).encode("utf-8"), dau)
            r = c.getresponse()
            chu = r.read(DAI_TOI_DA).decode("utf-8", "replace")
        except http.client.HTTPException as loi:
            raise OSError(f"Server trả lời hỏng: {loi!r}") from None
        finally:
            c.close()
        if r.status == 410:
            raise DaGo
        if "json" not in r.headers.get("Content-Type", ""):
            nd = chu
        else:
            try:
                nd = json.loads(chu)
            except ValueError:
                raise OSError("Server trả lời không đọc được") from None
        if r.status != 200:
            raise TuChoi(r.status, nd.get("loi", "") if isinstance(nd, dict) else f"Server trả mã {r.status}")
        return nd


def lay_ca(dia_chi):
    """Lần đầu chưa có gì để kiểm nên phải tin; gọi lại ngay bằng CA vừa lấy để chắc nó đúng là của server này."""
    ca = MayChu(dia_chi, None).goi("GET", "/ca")
    if not isinstance(ca, str) or "BEGIN CERTIFICATE" not in ca:
        raise TuChoi(0, "Địa chỉ này không phải server OGK.")
    if MayChu(dia_chi, ca).goi("GET", "/ca") != ca:
        raise TuChoi(0, "Server đưa ra hai chứng chỉ khác nhau. Dừng lại và kiểm tra mạng.")
    return ca


def ghep(kho, may, dia_chi, ca, ma, ten_may, sid, tai_khoan):
    """Đổi mã lấy bí mật rồi ghi vào kho. Gọi khi dịch vụ đã dừng, để không ai ghi đè. Trả {ten, hinh, ten_ph} của con."""
    r = MayChu(dia_chi, ca).goi("POST", "/enroll", {
        "ma": ma, "ten_may": ten_may, "tai_khoan": tai_khoan, "van_tay": may.van_tay(), "dong_y": True})
    with kho.ghi():
        phat_trien = kho.doc("phat_trien")
        kho.xoa_het()
        if phat_trien:
            kho.dat("phat_trien", True)
        kho.dat("bi_mat", may.cat_kin(json.dumps({k: r[k] for k in ("device_id", "refresh", "khoa_luat")})))
        kho.dat("cau_hinh", {"sid": sid, "tai_khoan": tai_khoan, **r["con"], "server": dia_chi, "ca": ca})
    return r["con"]


def go_bo(kho, bi_mat, mat_khau, viec):
    """Q31: hỏi server mật khẩu phụ huynh đúng không. `viec` là "kiem", "go" hay "giu", xem docs/GIAO_THUC.md.

    Sai mật khẩu thì TuChoi (403, hoặc 429 khi sai quá 5 lần), không tới được server thì OSError, máy đã gỡ trên web thì DaGo.
    """
    ch = kho.doc("cau_hinh", {})
    may_chu = MayChu(ch["server"], ch["ca"])
    token = may_chu.goi("POST", "/token", {k: bi_mat[k] for k in ("device_id", "refresh")})["access"]
    may_chu.goi("POST", "/uninstall", {"mat_khau": mat_khau, "viec": viec}, token)


class KetNoi:
    """Hai luồng: một luồng gọi nhịp tim, một luồng giữ WebSocket để được báo ngay. `dp` là bộ điều phối."""

    def __init__(self, dp, mono=time.monotonic):
        ch = dp.cau_hinh
        self.dp, self.kho, self.mono = dp, dp.kho, mono
        self.may_chu, self.bi_mat = MayChu(ch["server"], ch["ca"]), dp.bi_mat or {}
        self._access, self._het_luc = None, 0
        self._khoa_token, self._khoa_gui = threading.Lock(), threading.RLock()
        self._goi_day, self._dung, self._ws, self._loi_cu = threading.Event(), threading.Event(), None, None

    def bat(self):
        for viec, ten in ((self._vong_nhip, "nhip_tim"), (self._vong_ws, "ws")):
            threading.Thread(target=viec, daemon=True, name=ten).start()

    def tat(self):
        self._dung.set()
        self._goi_day.set()
        if ws := self._ws:
            try:
                ws.close_socket() if hasattr(ws, "close_socket") else ws.socket.close()
            except OSError:
                pass

    def goi_day(self):
        """Gọi nhịp tim ngay, không đợi hết 60 giây."""
        self._goi_day.set()

    # ---------- token ----------
    def _token(self):
        with self._khoa_token:
            if not self._access or self.mono() >= self._het_luc:
                if not self.bi_mat:
                    raise TuChoi(401, "Không mở được bí mật của máy, phải ghép lại.")
                y = {k: self.bi_mat[k] for k in ("device_id", "refresh")}
                self._access = self.may_chu.goi("POST", "/token", y)["access"]
                self._het_luc = self.mono() + SONG_ACCESS
            return self._access

    def _goi(self, cach, duong, y=None, het_gio=HET_GIO):
        try:
            return self.may_chu.goi(cach, duong, y, self._token(), het_gio)
        except TuChoi as loi:
            if loi.ma != 401:
                raise
            self._access = None  # hết hạn sớm hơn mình tưởng: xin cái mới rồi thử đúng một lần nữa
            return self.may_chu.goi(cach, duong, y, self._token(), het_gio)

    # ---------- nhịp tim ----------
    def mot_nhip(self):
        with self._khoa_gui:
            if not self.dp.co_mang:
                self._nhip_tim()  # vừa có mạng lại: biết giờ đúng trước, rồi mới gửi những gì đã ghi
            self._gui_hang()
            self._nhip_tim()

    def _nhip_tim(self):
        truoc = self.dp.bao_nhip()
        if self.dp.ap_nhip(self._goi("POST", "/heartbeat", truoc)):
            r = self._goi("GET", "/policy")
            self.dp.ap_luat(r["goi"], r["chu_ky"])
        sau = self.dp.bao_nhip()
        if any(sau[k] != truoc[k] for k in ("trang_thai", "policy_version")):  # báo lại ngay, để web biết máy đã làm theo
            self.dp.ap_nhip(self._goi("POST", "/heartbeat", sau))
        self.dp.co_mang = True

    def _gui_hang(self, het_gio=HET_GIO):
        self.dp.chot_doan()
        while lo := self.kho.lay_lo():
            khoa, den, dong = lo
            y = {"khoa": khoa, **{loai: [nd for l, nd in dong if l == loai] for loai in ("su_kien", "nhat_ky", "yeu_cau", "ung_dung")}}
            try:
                self._goi("POST", "/events", y, het_gio)
            except TuChoi as loi:
                if loi.ma != 400:
                    raise
                # Gửi lại bao nhiêu lần cũng bị từ chối, giữ lại thì kẹt hết phần sau
                log.error("Server không nhận một lô %s mục nên phải bỏ: %s", len(dong), loi)
            self.kho.xong_lo(den, y["yeu_cau"])

    def _vong_nhip(self):
        while not self._dung.is_set():
            self._goi_day.clear()  # xóa TRƯỚC khi gọi, để tin báo đến giữa chừng không bị mất
            try:
                self.mot_nhip()
                if self._loi_cu:
                    log.info("Đã nối lại được với server")
                self._loi_cu = None
            except DaGo:
                log.warning("Máy này đã bị gỡ khỏi OGK trên web, xóa hết dữ liệu trên máy")
                self._dung.set()
                self.dp.quen_het()
                return
            except (OSError, TuChoi) as loi:
                self.dp.co_mang = False
                if str(loi) != self._loi_cu:
                    log.warning("Chưa nói chuyện được với server: %s", loi)
                self._loi_cu = str(loi)
            except Exception:
                self.dp.co_mang = False
                log.exception("Lỗi trong nhịp tim")
            self._goi_day.wait(NHIP if self.dp.co_mang else CHO_LAI)

    # ---------- báo ngay ----------
    def _vong_ws(self):
        cho = 1
        while not self._dung.is_set():
            try:
                with connect(self.may_chu.dia_chi.replace("https", "wss", 1) + "/api/ws", ssl=self.may_chu.tls, proxy=None,
                             additional_headers={"Authorization": f"Bearer {self._token()}"}, open_timeout=HET_GIO, close_timeout=1) as ws:
                    self._ws, cho = ws, 1
                    self.goi_day()  # trong lúc chưa nối có thể đã có thay đổi
                    for _ in ws:
                        self.goi_day()
            except DaGo:
                return self.goi_day()  # luồng nhịp tim sẽ gặp cùng câu trả lời và lo việc xóa
            except (OSError, TuChoi, WebSocketException) as loi:
                log.debug("WebSocket đứt: %s", loi)
            except Exception:
                log.exception("Lỗi WebSocket")
            finally:
                self._ws = None
            self.goi_day()  # đứt cũng hỏi lại ngay: có thể server vừa tắt, hoặc máy vừa bị gỡ
            self._dung.wait(cho)
            cho = min(cho * 2, WS_CHO_TOI_DA)

    # ---------- khay nhờ ----------
    def gui_ngay(self):
        """Bé vừa bấm gửi. Trả True chỉ khi server đã nhận thật, để cửa sổ không nói dối bé (G4)."""
        if not self.dp.co_mang or not self._khoa_gui.acquire(timeout=4):
            return False
        try:
            self._gui_hang(4)
            return True
        except (OSError, TuChoi, DaGo):
            return False
        finally:
            self._khoa_gui.release()
            self.goi_day()

    def duong_web(self):
        """Đường dẫn mở web của bé, kèm vé dùng một lần sống 60 giây (Q5). Không tới được server thì None."""
        try:
            return self.may_chu.dia_chi + self._goi("POST", "/ticket", het_gio=4)["duong"]
        except (OSError, TuChoi, DaGo):
            return None
