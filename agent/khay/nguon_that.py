"""Nguồn dữ liệu thật của khay: mỗi giây hỏi dịch vụ OGKAgent một lần, nhận tình trạng và việc cần làm.

`goi(câu hỏi)` trả câu trả lời của dịch vụ, báo OSError nếu dịch vụ không còn.
`tay` là các việc phải làm trong phiên của bé: giay_ranh(), pid_truoc_mat(), khoa_man_hinh(), ghim_bieu_tuong().
"""

import threading
import time
import traceback
from datetime import datetime

from agent.khay.nguon_gia import Loi
from server import tinh

MAT_DICH_VU = 4  # nhịp liền không gọi được thì khay tự thoát: không để biểu tượng còn đó khi OGK đã dừng


class NguonThat:
    la_gia = False

    def __init__(self, goi, tay):
        self.goi, self.tay, self._xong = goi, tay, 0
        self._nhan(goi({"viec": "nhip", "hien": False, "ranh": 0, "pid": None, "cua_so": 0, "xong": 0}))
        self._viec_dau = self._viec  # việc nhận được trước khi vòng lặp chạy

    def _nhan(self, tra):
        t = tra["t"]
        self._t = {**t, "bay_gio": datetime.fromisoformat(t["bay_gio"]), "moc_lich": t["moc_lich"] and datetime.fromisoformat(t["moc_lich"]),
                   "khung": [tuple(k) for k in t["khung"]]}
        # Dịch vụ giao lại việc nào khay chưa báo xong; việc đã làm rồi thì bỏ qua
        moi = max(0, tra["so"] - self._xong)
        self._chan, self._xin, self._viec, self._xong = tra["bi_chan"], tra["dang_xin"], tra["viec"][-moi:] if moi else [], tra["so"]

    def _lam(self, ds, gui):
        for viec in ds:
            if viec[0] == "khoa":
                gui("dong_dem_nguoc")
                self.tay.khoa_man_hinh()
            elif viec[0] == "mo":
                gui((viec[1], viec[2]))

    def mot_nhip(self, gui, hien, nhip_cua_so):
        """Hỏi dịch vụ một câu rồi làm những việc nó giao."""
        self._nhan(self.goi({"viec": "nhip", "hien": hien(), "ranh": self.tay.giay_ranh(), "pid": self.tay.pid_truoc_mat(),
                             "cua_so": nhip_cua_so(), "xong": self._xong}))
        self._lam(self._viec, gui)

    def theo_doi(self, gui, hien, nhip_cua_so):
        """Chạy vòng hỏi dịch vụ ở luồng riêng. `gui` xếp việc cho luồng cửa sổ, `hien()` cho biết biểu tượng còn hiện không,
        `nhip_cua_so()` là số vòng luồng cửa sổ đã chạy: luồng này vẫn hỏi đều nên tự nó không cho biết cửa sổ có bị treo không."""
        def vong():
            self._lam(self._viec_dau, gui)
            hong, ghim = 0, 15  # số lần còn thử ghim: Windows cần vài giây mới biết có biểu tượng mới
            while True:
                try:
                    self.mot_nhip(gui, hien, nhip_cua_so)
                    if ghim and hien():
                        ghim = 0 if self.tay.ghim_bieu_tuong() else ghim - 1
                    hong = 0
                except OSError:
                    hong += 1
                    if hong >= MAT_DICH_VU:
                        return gui("thoat")
                except Exception:
                    self.bao_loi("Lỗi trong nhịp của khay\n" + traceback.format_exc())
                    return  # hết nhịp thì dịch vụ mở lại khay
                time.sleep(1)
        threading.Thread(target=vong, daemon=True, name="nhip").start()

    # ---------- cùng tên hàm với NguonGia ----------
    def bao_loi(self, chu):
        """Nhờ dịch vụ ghi lỗi vào ogk.log, vì tài khoản của bé không ghi được vào đó."""
        try:
            self.goi({"viec": "loi", "chu": chu})
        except OSError:
            pass  # dịch vụ không còn thì khay cũng sắp tự thoát

    @property
    def co_web(self):
        return self._t["da_ghep"]

    def duong_web(self):
        """Địa chỉ trang của bé kèm vé dùng một lần (Q5). Không tới được server thì OSError."""
        tra = self.goi({"viec": "mo_web"})
        if "loi" in tra:
            raise OSError(tra["loi"])
        return tra["duong"]

    def tinh_trang(self):
        return self._t

    def bi_chan(self):
        return self._chan

    def dang_xin(self):
        return self._xin and (self._xin[0], tinh.chu_ngay(self._xin[1], self._t["bay_gio"]))

    def gui_yeu_cau(self, loai, phut=None, ten="", ly_do=""):
        try:
            tra = self.goi({"viec": "yeu_cau", "loai": loai, "phut": phut, "ten": ten, "ly_do": ly_do})
        except OSError:
            raise Loi("OGK đang khởi động lại. Em thử lại sau vài giây nhé.") from None
        if "loi" in tra:
            raise Loi(tra["loi"])
        return tra["ket_qua"]


def khay_that(ten_ong, ung_dung):
    """Chạy khay do dịch vụ mở. Trả mã thoát."""
    from agent import may_windows, ong
    for lan in range(5):  # dịch vụ cần một chút để nhớ PID của khay vừa mở
        try:
            nguon = NguonThat(lambda y: ong.goi(ten_ong, y), may_windows)
            break
        except OSError:
            time.sleep(.5)
    else:
        return 1
    try:
        return ung_dung(nguon).chay()
    except Exception:
        nguon.bao_loi("Khay dừng vì lỗi\n" + traceback.format_exc())
        raise


