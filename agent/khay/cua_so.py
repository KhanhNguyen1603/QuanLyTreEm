"""Các cửa sổ nhỏ trên máy bé. Mỗi cửa sổ đọc tình trạng từ nguồn dữ liệu, không tự tính giờ."""

import sys
import tkinter as tk

import customtkinter as ctk

from agent.khay import noi_dung as nd
from agent.khay import ve
from agent.khay.ve import Canh

LAM_MOI = 5000  # mili giây


class CuaSo(ctk.CTkToplevel):
    """Khung chung: nền trời, dải DỮ LIỆU GIẢ, tự vẽ lại khi số đổi hoặc khi kéo sang màn hình có độ phóng khác."""

    TIEU_DE, RONG, CAO = "OGK", 400, 600

    def __init__(self, ung_dung):
        super().__init__(ung_dung.goc, fg_color="#f4fdff")
        self.ud, self.canh, self._cu = ung_dung, None, None
        self.withdraw()  # vẽ xong mới hiện, khỏi chớp trắng
        self.title(self.TIEU_DE)
        self.resizable(False, False)
        self._dat_hinh()
        self.after(300, self._dat_hinh)  # CustomTkinter tự đặt hình của nó sau 200 mili giây
        self.bind("<Escape>", lambda _: self.destroy())
        self._cap_nhat()
        self._dat_cho()
        self.deiconify()
        self.lift()
        self.after(50, self.focus_force)

    def _dat_hinh(self):
        if sys.platform == "win32":
            self.iconbitmap(str(ve.GOC / "hinh" / "ogk.ico"))
        else:
            self._bt = tk.PhotoImage(file=str(ve.GOC / "hinh" / "ogk.png"), master=self)
            self.iconphoto(False, self._bt)

    def _dat_cho(self):
        """Góc phải dưới, gần khay, chừa chỗ cho thanh tác vụ."""
        s = ctk.ScalingTracker.get_window_scaling(self)
        x = self.winfo_screenwidth() - round((self.RONG + 24) * s)
        y = self.winfo_screenheight() - round((self.CAO + 100) * s)
        self.geometry(f"{self.RONG}x{self.CAO}+{max(0, x)}+{max(0, y)}")

    def _cap_nhat(self):
        t = self.ud.nguon.tinh_trang()
        moi = (t, ctk.ScalingTracker.get_window_scaling(self))
        if moi != self._cu:
            self._cu, cu = moi, self.canh
            self.canh = Canh(self, self.RONG, self.CAO)
            self.canh.hinh(0, 0, "nen", 400)
            self.ve(self.canh, t)
            if self.ud.nguon.la_gia:
                self.canh.the(0, 0, self.RONG, 24, 0, ve.NAU)
                self.canh.chu(self.RONG / 2, 12, "DỮ LIỆU GIẢ, không có máy nào bị khóa thật", 13, True, ve.VANG, neo="center")
            self.canh.place(x=0, y=0)
            if cu:
                cu.destroy()
        self.after(LAM_MOI, self._cap_nhat)

    def ve(self, c, t):
        raise NotImplementedError


class ConGio(CuaSo):
    TIEU_DE, CAO = "Còn bao nhiêu giờ", 676

    def ve(self, c, t):
        mo = t["trang_thai"] == "mo"
        # Vòng giờ
        c.anh(200, 156, ve.anh_vong(c._d(222), t["da_dung"] / t["tong"] if t["tong"] else 1, not mo), "center")
        if mo:
            gio, phut = divmod(t["con_lai"], 60)
            c.chu(200, 104, "Còn", 20, ho=ve.TIEU_DE, neo="center")
            c.chu(200, 158, f"{gio}:{phut:02d}" if gio else str(phut), 62 if gio else 76, True, ho=ve.TIEU_DE, neo="center")
            c.chu(200, 209, "giờ" if gio else "phút", 20, ho=ve.TIEU_DE, neo="center")
        else:
            for y, chu in zip((138, 182), {"khoa": ("Đang", "khóa"), "ngoai_lich": ("Giờ", "nghỉ"), "het_gio": ("Hết", "giờ")}[t["trang_thai"]]):
                c.chu(200, y, chu, 42, True, ve.DO_CHU, ve.TIEU_DE, "center")
        # Số liệu
        c.the(20, 290, 360, 178, 24, bong=14)
        for y, hinh, ten, phut in ((302, "dong-ho-cat", "Đã dùng", t["da_dung"]), (338, "may-tinh", "Được dùng", t["tong"])):
            c.hinh(36, y, hinh, 28)
            c.chu(74, y + 14, ten, 17, neo="w")
            c.chu(364, y + 14, nd.chu_phut(phut), 19, True, ho=ve.TIEU_DE, neo="e")
        self._ve_khung_gio(c, t)
        # Lời nhắn của con vật
        chinh, phu = nd.loi_noi(t)
        if not t["co_mang"]:
            chinh, phu = "Đang mất mạng.", "Giờ vẫn được đếm trên máy này."
        c.the(20, 484, 360, 98, 24, ve.DAO, ve.DAO_VIEN, 2)
        c.hinh(32, 500, t["hinh"], 68)
        c.chu(112, 490, chinh, 18, True, ho=ve.TIEU_DE, rong=258)
        c.chu(112, 524, phu, 15, rong=256)
        # Nút
        c.nut(20, 606, 174, "+  Xin thêm giờ", lambda: self.ud.mo("xin_gio"))
        c.nut(206, 606, 174, "Mở trang của em", self.ud.mo_web, "#ffffff", ve.VIEN)

    def _ve_khung_gio(self, c, t):
        c.hinh(36, 376, "lich", 28)
        if not t["khung"]:
            c.chu(74, 390, "Hôm nay máy nghỉ cả ngày", 17, neo="w")
            return
        c.chu(74, 390, "Giờ mở máy", 17, neo="w")
        dau, cuoi, rong = t["khung"][0][0], t["khung"][-1][1], 328
        x = lambda phut: 36 + rong * (phut - dau) / (cuoi - dau)
        c.the(36, 414, rong, 14, 7, "#dfe8ef")
        for a, b in t["khung"]:
            c.the(x(a), 414, x(b) - x(a), 14, 7, "#37d08a")
        for phut, neo in ((dau, "nw"), (cuoi, "ne")):
            c.chu(x(phut), 433, f"{phut // 60}:{phut % 60:02d}", 15, mau=ve.MO, neo=neo)
        nay = t["bay_gio"].hour * 60 + t["bay_gio"].minute
        if dau <= nay <= cuoi:
            c.the(x(nay) - 10, 411, 20, 20, 10, ve.CAM, "#ffffff", 3)
            if 40 < x(nay) - 36 < rong - 40:
                c.chu(x(nay), 433, "bây giờ", 15, True, neo="n")


class ChuaVe(CuaSo):
    """Chỗ giữ cho các cửa sổ làm sau khi sinh viên duyệt cửa sổ đầu tiên."""

    TIEU_DE, CAO = "OGK", 260

    def ve(self, c, t):
        c.hinh(200, 104, "gau-tim", 92, "center")
        c.chu(200, 176, "Cửa sổ này chưa vẽ", 22, True, ho=ve.TIEU_DE, neo="center")


CUA_SO = {"con_gio": ConGio, "xin_gio": ChuaVe, "bao_chan": ChuaVe, "ghi_nhan": ChuaVe}
