"""Máy Windows giả, cùng tên hàm với MayWindows. Dùng cho test và cho agent giả lập: KHÔNG khóa máy, không đụng DNS."""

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

    def xoa_dem_dns(self):
        self.da_lam.append("xoa_dem_dns")
