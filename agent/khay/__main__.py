"""Khay OGK trên máy bé.

Bản thật do dịch vụ OGKAgent mở, kèm --ong. Tự chạy không có --ong là bản xem thử: DỮ LIỆU GIẢ, không khóa máy, không chặn gì.

    python -m agent.khay                       biểu tượng khay và menu
    python -m agent.khay --xem ghep_doi        mở thẳng một cửa sổ để xem
    python -m agent.khay --xem con_gio --kieu khoa --con 2
"""

import argparse
import queue
import sys
import threading
import time
import traceback
import webbrowser

import customtkinter as ctk

from agent.khay import noi_dung as nd
from agent.khay import ve
from agent.khay.bieu_tuong import BieuTuong
from agent.khay.cua_so import ConGio
from agent.khay.cua_so_be import BaoChan, BiChan, CanhBao, CanhBaoNhom, DemNguoc, GhiNhan, KhoiDong, LoiNhan, NghiMat, NhacChan, TraLoi, XinGio
from agent.khay.ghep_doi import GhepDoi
from agent.khay.nguon_gia import KIEU, NguonGia

CUA_SO = {  # tên việc: (cửa sổ, tham số)
    "con_gio": (ConGio, {}), "xin_gio": (XinGio, {}), "bao_chan": (BaoChan, {}), "ghi_nhan": (GhiNhan, {}),
    "khoi_dong": (KhoiDong, {}), "bi_chan": (BiChan, {}), "dem_nguoc": (DemNguoc, {}), "ghep_doi": (GhepDoi, {}),
    "tra_loi": (TraLoi, {}), "canh_bao_nhom": (CanhBaoNhom, {}), "nhac_chan": (NhacChan, {}), "loi_nhan": (LoiNhan, {}), "nghi_mat": (NghiMat, {}),
    **{f"canh_bao_{p}": (CanhBao, {"phut": p}) for p in (10, 5, 1)},
}
CHO_KHAY = 10_000  # mili giây chờ biểu tượng hiện ra
LOI_LAI = 60       # giây: cùng một lỗi thì chừng này mới ghi lại, khỏi đẩy trôi nhật ký


class UngDung:
    def __init__(self, nguon):
        ve.nap_font()
        ctk.set_appearance_mode("light")
        self.nguon, self.viec, self.dang_mo, self.khay, self.khay_hien = nguon, queue.Queue(), {}, None, False
        self._nhip_cua_so, self._loi_da_bao = 0, {}
        self.goc = ctk.CTk()
        self.goc.withdraw()
        self.goc.report_callback_exception = lambda *loi: self.bao_loi("Lỗi trong cửa sổ", loi[1])  # nút bấm, hẹn giờ

    def bao_loi(self, viec, loi):
        """Khay chạy không có màn hình lệnh nên lỗi in ra là mất. Gửi cho nguồn để ghi vào nhật ký của dịch vụ."""
        chu, nay = f"{viec}\n" + "".join(traceback.format_exception(loi)), time.monotonic()
        if nay - self._loi_da_bao.get(chu, -LOI_LAI) >= LOI_LAI:
            self._loi_da_bao = {**{k: v for k, v in self._loi_da_bao.items() if nay - v < LOI_LAI}, chu: nay}
            self.nguon.bao_loi(chu)

    def nhip_cua_so(self):
        """Số này còn tăng thì luồng cửa sổ còn chạy. Dịch vụ thấy nó đứng im quá lâu thì mở lại khay."""
        return self._nhip_cua_so

    def mo(self, ten, /, tu_hien=False, **kem):
        """Mở cửa sổ `ten`. Dấu / để `kem` có quyền chứa một `ten` khác: tên trang hay ứng dụng bị chặn."""
        cu = self.dang_mo.get(ten)
        if cu and cu.winfo_exists() and kem:  # ví dụ báo chặn một thứ khác: mở lại từ đầu
            cu.destroy()
        if cu and cu.winfo_exists():
            cu.hien(tu_hien or cu.THONG_BAO)
        else:
            lop, san = CUA_SO[ten]
            self.dang_mo[ten] = lop(self, tu_hien=tu_hien, **{**san, **kem})

    def mo_web(self, toi=""):
        """Mở web của bé, `toi` là "nhan" thì tới thẳng chỗ nhắn tin. Không tới được server thì mở cửa sổ còn giờ (G3), không để trình duyệt báo lỗi."""
        def thu():
            try:
                duong = self.nguon.duong_web()
                webbrowser.open(duong + (f"{'&' if '?' in duong else '?'}toi={toi}" if toi else ""))
            except OSError:
                self.viec.put("con_gio")
        if not self.nguon.co_web:
            return self.mo("con_gio")
        threading.Thread(target=thu, daemon=True).start()

    def _doc_viec(self):
        """Luồng khay chỉ bỏ việc vào hàng đợi, ở đây mới mở cửa sổ: Tk chỉ an toàn khi dùng từ một luồng."""
        self._nhip_cua_so += 1
        while not self.viec.empty():
            viec = self.viec.get()
            if viec in ("khay_hong", "thoat"):
                self.dung(1 if viec == "khay_hong" else 0)
                return
            try:
                self._lam(viec)
            except Exception as loi:  # một cửa sổ hỏng không được kéo theo cả khay
                self.bao_loi(f"Không làm được việc {viec if isinstance(viec, str) else viec[0]}", loi)
        self.goc.after(100, self._doc_viec)

    def _lam(self, viec):
        if isinstance(viec, tuple):  # việc dịch vụ giao: mở một cửa sổ
            cu = self.dang_mo.get("bi_chan")
            if viec[0] == "nhac_chan" and cu and cu.winfo_exists() and cu.ten == viec[1]["ten"]:
                return cu.hien(im=True)  # cửa sổ lý do của trang này còn mở thì khỏi nhắc thêm
            if viec[0] == "bi_chan" and cu and cu.winfo_exists() and cu.ten == viec[1]["ten"] and not viec[1].get("con") and not cu.con:
                return cu.hien(im=True)  # cùng một thứ: đưa cửa sổ đang mở lên trên, khỏi đóng rồi vẽ lại
            self.mo(viec[0], tu_hien=True, **viec[1])
        elif viec == "dong_dem_nguoc":
            cu = self.dang_mo.get("dem_nguoc")
            if cu and cu.winfo_exists():
                cu.destroy()
        elif viec == "khay_da_hien":
            self.khay_hien = True
            self.mo("khoi_dong")
        elif viec in ("mo_web", "nhan_ba_me"):
            self.mo_web("nhan" if viec == "nhan_ba_me" else "")
        else:
            self.mo(viec)

    def _doi_chu_khay(self):
        self.goc.after(5000, self._doi_chu_khay)
        self.khay.doi_chu(nd.chu_khay(self.nguon.tinh_trang()))

    def _doi_dong_het(self):
        """Chế độ xem thử: đóng cửa sổ cuối cùng thì thoát."""
        if any(c.winfo_exists() for c in self.dang_mo.values()):
            self.goc.after(300, self._doi_dong_het)
        else:
            self.goc.quit()

    def hien_that(self):
        return bool(self.khay_hien and self.khay and self.khay.that_su_hien())

    def _kiem_khay(self):
        if not self.khay_hien:
            print("Không hiện được biểu tượng khay nên OGK dừng.")
            self.dung(1)

    def dung(self, ma):
        self.ma_thoat = ma
        if self.khay:
            self.khay.tat()
        self.goc.quit()

    def chay(self, xem=None):
        self.ma_thoat = 0
        if xem:
            self.mo(xem)
            self._doi_dong_het()
        else:
            self.khay = BieuTuong(self.viec.put, nd.chu_khay(self.nguon.tinh_trang()), ban_thu=self.nguon.la_gia)
            self.khay.bat()
            self.goc.after(CHO_KHAY, self._kiem_khay)
            self.goc.after(1000, self._doi_chu_khay)
            self.nguon.theo_doi(self.viec.put, self.hien_that, self.nhip_cua_so)
        self._doc_viec()
        self.goc.mainloop()
        return self.ma_thoat


if __name__ == "__main__":
    p = argparse.ArgumentParser(prog="python -m agent.khay")
    p.add_argument("--xem", choices=CUA_SO, help="mở thẳng một cửa sổ, không cần khay")
    p.add_argument("--kieu", choices=KIEU, default="binh_thuong", help="tình huống giả")
    p.add_argument("--ong", help=argparse.SUPPRESS)  # tên named pipe, do dịch vụ đưa
    p.add_argument("--con", type=int, choices=(1, 2), default=1, help="1 là An, 2 là Bình")
    a = p.parse_args()
    if a.ong:
        from agent.khay.nguon_that import khay_that
        sys.exit(khay_that(a.ong, UngDung))
    sys.exit(UngDung(NguonGia(a.con, a.kieu)).chay(a.xem))
