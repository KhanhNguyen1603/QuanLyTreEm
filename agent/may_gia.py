"""Máy Windows giả, cùng tên hàm với MayWindows. Dùng cho test và cho agent giả lập: KHÔNG khóa máy, không đụng DNS."""

import base64
import hashlib
import ntpath
from datetime import datetime, timedelta

from server.tinh import GIO_VN

SID_BE = "S-1-5-21-1-2-3-1001"


class MayGia:
    """Đồng hồ chỉ chạy khi gọi `troi`, trừ khi truyền `gio` và `mono` thật."""

    def __init__(self, luc=None, gio=None, mono=None):
        self._luc = luc or datetime(2026, 12, 24, 18, 0, tzinfo=GIO_VN)
        self._mono, self._gio_that, self._mono_that = 1000.0, gio, mono
        self.ngoi, self.khoa, self.co_explorer = True, False, True
        self.khay, self.khay_mo_duoc = None, True  # None: chưa mở; True: đang chạy; False: đã tắt
        self.app, self.da_lam = "Notepad", []
        self.chuong_trinh, self.tep = {}, {}  # {(PID, lúc mở): đường dẫn} đang chạy, {đường dẫn: nội dung tệp}

    def troi(self, giay=1.0):
        self._luc += timedelta(seconds=giay)
        self._mono += giay

    def chinh_dong_ho(self, **lech):
        """Bé chỉnh đồng hồ Windows. Đồng hồ đơn điệu không đổi."""
        self._luc += timedelta(**lech)

    def gio(self):
        return self._gio_that() if self._gio_that else self._luc

    def mono(self):
        return self._mono_that() if self._mono_that else self._mono

    def phien(self, sid):
        return (1, self.khoa) if self.ngoi and sid == SID_BE else None

    def co_man_hinh(self, so):
        return self.co_explorer

    def mo_khay(self, so):
        self.da_lam.append("mo_khay")
        self.khay = self.khay_mo_duoc

    def khay_song(self):
        return bool(self.khay)

    def tat_khay(self):
        self.khay = False

    def ngat_phien(self, so):
        self.da_lam.append("ngat_phien")
        self.khoa = True

    def ung_dung(self, pid):
        return self.app

    def chay(self, duong, noi_dung=None):
        """Bé mở một chương trình. Trả khóa của tiến trình."""
        self.tep.setdefault(duong, noi_dung or duong)
        khoa = (max([100, *(p for p, _ in self.chuong_trinh)]) + 1, self.mono())
        self.chuong_trinh[khoa] = duong
        return khoa

    def tien_trinh(self, sid):
        return dict(self.chuong_trinh) if sid == SID_BE else {}

    def bam(self, duong):
        return hashlib.sha256(self.tep[duong].encode()).hexdigest()

    @staticmethod
    def ten_app(duong):
        return ntpath.basename(duong).rsplit(".", 1)[0].capitalize()

    def tat_tien_trinh(self, khoa):
        self.da_lam.append(("tat", self.chuong_trinh[khoa]))
        return bool(self.chuong_trinh.pop(khoa))

    @staticmethod
    def cat_kin(chu):
        """Chỉ viết lại cho khác, KHÔNG mã hóa. Bản thật dùng DPAPI của Windows."""
        return base64.b64encode(chu.encode()).decode()

    @staticmethod
    def mo_kin(kin):
        return base64.b64decode(kin).decode()

    @staticmethod
    def van_tay():
        return hashlib.sha256(b"may gia").hexdigest()

    def xoa_dem_dns(self):
        self.da_lam.append("xoa_dem_dns")
