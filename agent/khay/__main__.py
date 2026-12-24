"""Khay OGK trên máy bé.

Bản thật do dịch vụ OGKAgent mở, kèm --ong. Tự chạy không có --ong là bản xem thử: DỮ LIỆU GIẢ, không khóa máy, không chặn gì.

    python -m agent.khay                       biểu tượng khay và menu
    python -m agent.khay --xem ghep_doi        mở thẳng một cửa sổ để xem
    python -m agent.khay --xem con_gio --kieu khoa --con 2
"""

import argparse
import queue
import socket
import sys
import threading
import webbrowser

import customtkinter as ctk

from agent.khay import noi_dung as nd
from agent.khay import ve
from agent.khay.bieu_tuong import BieuTuong
from agent.khay.cua_so import ConGio
from agent.khay.cua_so_be import BaoChan, BiChan, CanhBao, DemNguoc, GhiNhan, KhoiDong, XinGio
from agent.khay.ghep_doi import GhepDoi
from agent.khay.nguon_gia import KIEU, NguonGia

CUA_SO = {  # tên việc: (cửa sổ, tham số)
    "con_gio": (ConGio, {}), "xin_gio": (XinGio, {}), "bao_chan": (BaoChan, {}), "ghi_nhan": (GhiNhan, {}),
    "khoi_dong": (KhoiDong, {}), "bi_chan": (BiChan, {}), "dem_nguoc": (DemNguoc, {}), "ghep_doi": (GhepDoi, {}),
    **{f"canh_bao_{p}": (CanhBao, {"phut": p}) for p in (10, 5, 1)},
}
WEB = ("127.0.0.1", 8443)
CHO_KHAY = 10_000  # mili giây chờ biểu tượng hiện ra


class UngDung:
    def __init__(self, nguon):
        ve.nap_font()
        ctk.set_appearance_mode("light")
        self.nguon, self.viec, self.dang_mo, self.khay, self.khay_hien = nguon, queue.Queue(), {}, None, False
        self.goc = ctk.CTk()
        self.goc.withdraw()

    def mo(self, ten, **kem):
        cu = self.dang_mo.get(ten)
        if cu and cu.winfo_exists() and kem:  # ví dụ báo chặn một thứ khác: mở lại từ đầu
            cu.destroy()
        if cu and cu.winfo_exists():
            cu.deiconify()
            cu.lift()
            cu.focus_force()
        else:
            lop, san = CUA_SO[ten]
            self.dang_mo[ten] = lop(self, **{**san, **kem})

    def mo_web(self):
        """Mở web của bé. Không tới được server thì mở cửa sổ còn giờ (G3), không để trình duyệt báo lỗi."""
        def thu():
            try:
                socket.create_connection(WEB, 1.5).close()
            except OSError:
                self.viec.put("con_gio")
                return
            webbrowser.open(f"https://{WEB[0]}:{WEB[1]}/be")  # phiên 5: kèm vé để tự đăng nhập (Q5)
        if not self.nguon.co_web:
            return self.mo("con_gio")
        threading.Thread(target=thu, daemon=True).start()

    def _doc_viec(self):
        """Luồng khay chỉ bỏ việc vào hàng đợi, ở đây mới mở cửa sổ: Tk chỉ an toàn khi dùng từ một luồng."""
        while not self.viec.empty():
            viec = self.viec.get()
            if isinstance(viec, tuple):  # việc dịch vụ giao: mở một cửa sổ
                self.mo(viec[0], **viec[1])
            elif viec == "dong_dem_nguoc":
                cu = self.dang_mo.get("dem_nguoc")
                if cu and cu.winfo_exists():
                    cu.destroy()
            elif viec == "khay_da_hien":
                self.khay_hien = True
                self.mo("khoi_dong")
            elif viec in ("khay_hong", "thoat"):
                self.dung(1 if viec == "khay_hong" else 0)
                return
            elif viec == "mo_web":
                self.mo_web()
            else:
                self.mo(viec)
        self.goc.after(100, self._doc_viec)

    def _doi_chu_khay(self):
        self.khay.doi_chu(nd.chu_khay(self.nguon.tinh_trang()))
        self.goc.after(5000, self._doi_chu_khay)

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
            self.nguon.theo_doi(self.viec.put, self.hien_that)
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
