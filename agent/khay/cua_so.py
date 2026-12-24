"""Khung chung của mọi cửa sổ, và cửa sổ Còn bao nhiêu giờ. Cửa sổ đọc tình trạng từ nguồn dữ liệu, không tự tính giờ."""

import math
import sys
import tkinter as tk

import customtkinter as ctk

from agent.khay import noi_dung as nd
from agent.khay import ve
from agent.khay.ve import GAN, LE, NHOM, Canh

LAM_MOI = 5000  # mili giây
DAI = 24  # chiều cao dải DỮ LIỆU GIẢ


class CuaSo(ctk.CTkToplevel):
    """Mỗi cửa sổ viết hàm `ve`, xếp nội dung từ `self.dau` xuống và trả mép dưới; cửa sổ tự cao theo đó."""

    TIEU_DE, RONG, NEN = "OGK", 400, None
    GHI_CHU_GIA = "không có máy nào bị khóa thật"
    THONG_BAO = False  # True: khung nhỏ không viền ở góc màn hình, không cướp bàn phím của bé
    _deactivate_windows_window_header_manipulation = True  # CustomTkinter ẩn rồi hiện lại để tô thanh tiêu đề, mỗi lần lại giành bàn phím
    HIEN = True  # test bố cục đặt False để khỏi nháy màn hình

    def __init__(self, ung_dung, tu_hien=False, **du_lieu):
        """`tu_hien`: cửa sổ do dịch vụ gọi ra chứ không phải bé bấm, nên không được giành bàn phím (Q28)."""
        super().__init__(ung_dung.goc, fg_color="#f4fdff")
        self.ud, self.nguon, self.canh, self._cu, self._da_dat = ung_dung, ung_dung.nguon, None, None, False
        self.dau = (DAI if self.nguon.la_gia else 0) + LE
        self.withdraw()  # vẽ xong mới hiện, khỏi chớp trắng
        self.bat_dau(**du_lieu)
        self.title(self.TIEU_DE)
        self.resizable(False, False)
        self._dat_hinh()
        self.after(300, self._dat_hinh)  # CustomTkinter tự đặt hình của nó sau 200 mili giây
        self.bind("<Escape>", lambda _: self.destroy())
        if self.THONG_BAO:
            self.overrideredirect(True)
        self._cap_nhat()
        if not self.HIEN:
            return
        self.hien(self.THONG_BAO or tu_hien)

    def hien(self, im=False):
        """Hiện lên trên cùng. `im`: để yên bàn phím cho việc bé đang làm."""
        tra_lai = None
        if im and sys.platform == "win32":
            from agent.may_windows import giu_ban_phim
            tra_lai = giu_ban_phim()
        self.update_idletasks()  # để Tk nhận vị trí trước khi hiện, không thì Windows tự xếp vào góc trên bên trái
        self.state("normal")  # không dùng deiconify: trên Windows nó giành luôn bàn phím
        # Windows không cho chương trình nền nhảy lên trước, nên không có dòng này thì cửa sổ nằm khuất dưới trình duyệt
        self.attributes("-topmost", True)
        self.lift()
        if not im:
            self.after(50, self.focus_force)
        elif tra_lai:
            for cho in (1, 20, 60, 150, 400):  # mili giây
                self.after(cho, tra_lai)

    def destroy(self):
        super().destroy()
        # CustomTkinter 6.0.0 quên xóa cửa sổ đã đóng khỏi bảng này, nên mỗi lần báo chặn khay giữ thêm hơn 2 MB
        ctk.ScalingTracker.window_dpi_scaling_dict.pop(self, None)

    def bat_dau(self):
        """Đặt các biến riêng của cửa sổ, chạy một lần trước khi vẽ."""

    def theo(self, t):
        """Phần của tình trạng mà đổi thì phải vẽ lại. Cửa sổ có ô gõ chữ chỉ theo những gì thật sự cần."""
        return {**t, "bay_gio": t["bay_gio"].strftime("%H:%M")}

    def giu_lai(self):
        """Cất chữ đang gõ trước khi vẽ lại."""

    def ve(self, c, t):
        raise NotImplementedError

    def _dat_hinh(self):
        if sys.platform == "win32":
            self.iconbitmap(str(ve.GOC / "hinh" / "ogk.ico"))
        else:
            self._bt = tk.PhotoImage(file=str(ve.GOC / "hinh" / "ogk.png"), master=self)
            self.iconphoto(False, self._bt)

    def _phong_man_hinh(self):
        return ctk.ScalingTracker.get_window_scaling(self)

    def _cap_nhat(self):
        t = self.nguon.tinh_trang()
        moi = (self.theo(t), self._phong_man_hinh())
        if moi != self._cu:
            self._cu = moi
            self.ve_lai(t)
        self.after(LAM_MOI, self._cap_nhat)

    def ve_lai(self, t=None):
        cu, t = self.canh, t or self.nguon.tinh_trang()
        if cu:
            self.giu_lai()
        phong = self._phong_man_hinh()
        cao = self._ve_canh(t, phong)
        cho = self.winfo_screenheight() - 100  # chừa thanh tiêu đề và thanh tác vụ
        while cao * phong > cho:  # ví dụ laptop 1080 dòng phóng 150%: thu cả cửa sổ cho vừa, không để mất hàng nút
            self.canh.destroy()
            phong = min(cho / cao, phong * .99)
            cao = self._ve_canh(t, phong)
        self.canh.configure(height=round(cao * phong))
        self.canh.place(x=0, y=0)
        self._dat_cho(round(self.RONG * phong), round(cao * phong))
        if cu:
            cu.destroy()

    def _ve_canh(self, t, phong):
        self.canh = c = Canh(self, self.RONG, 1000, phong)
        c.nen(self.NEN)
        cao = self.ve(c, t)
        if self.THONG_BAO:
            c.create_rectangle(1, 1, c._d(self.RONG) - 1, c._d(cao) - 1, outline="#9cc3dc", width=2)
        if self.nguon.la_gia:
            c.the(0, 0, self.RONG, DAI, 0, ve.NAU)
            c.chu(self.RONG / 2, DAI / 2, f"DỮ LIỆU GIẢ, {self.GHI_CHU_GIA}", 13, True, ve.VANG, neo="center")
        return cao

    def _dat_cho(self, rong, cao):
        """Lần đầu nằm ở góc phải dưới, gần khay. Sau đó giữ chỗ bé đã kéo tới, chỉ đổi cỡ."""
        goc = self._phong_man_hinh()  # CustomTkinter sẽ tự nhân lại số này
        co = f"{math.ceil(rong / goc)}x{math.ceil(cao / goc)}"
        x, y = self.winfo_screenwidth() - rong - 24, self.winfo_screenheight() - cao - (64 if self.THONG_BAO else 92)
        if self._da_dat:
            x, y = self.winfo_x(), min(self.winfo_y(), max(0, y))
        self._da_dat = True
        self.geometry(f"{co}+{max(0, x)}+{max(0, y)}")


class ConGio(CuaSo):
    TIEU_DE, NEN = "Còn bao nhiêu giờ", "nen"

    def ve(self, c, t):
        mo, giua = t["trang_thai"] == "mo", self.dau + 100
        c.anh(200, giua, ve.anh_vong(c._d(204), t["da_dung"] / t["tong"] if t["tong"] else 1, not mo), "center")
        if mo:
            gio, phut = divmod(t["con_lai"], 60)
            c.chu(200, giua - 50, "Còn", 19, ho=ve.TIEU_DE, neo="center")
            c.chu(200, giua + 2, f"{gio}:{phut:02d}" if gio else str(phut), 56 if gio else 68, True, ho=ve.TIEU_DE, neo="center")
            c.chu(200, giua + 50, "giờ" if gio else "phút", 19, ho=ve.TIEU_DE, neo="center")
        else:
            for y, chu in zip((-21, 23), {"khoa": ("Đang", "khóa"), "ngoai_lich": ("Giờ", "nghỉ"), "het_gio": ("Hết", "giờ")}[t["trang_thai"]]):
                c.chu(200, giua + y, chu, 38, True, ve.DO_CHU, ve.TIEU_DE, "center")
        with c.khung(LE, giua + 102 + NHOM, 360) as k:
            for hinh, ten, phut in (("dong-ho-cat", "Đã dùng", t["da_dung"]), ("may-tinh", "Được dùng", t["tong"])):
                y = k.y
                k.dong(hinh, ten, 17, 28, 14)
                c.chu(k.x + k.rong, y + 14, nd.chu_phut(phut), 18, True, ho=ve.TIEU_DE, neo="e")
            for n in t.get("nhom", []):  # nhóm có giới hạn giờ riêng
                y = k.y
                k.dong(f"nhom-{n['ma']}", n["ten"], 17, 28, 14)
                c.chu(k.x + k.rong, y + 14, f"còn {nd.chu_phut(n['con'])}" if n["con"] else "hết giờ", 18, True,
                      ve.CHU if n["con"] else ve.DO_CHU, ve.TIEU_DE, "e")
            self._ve_khung_gio(c, k, t)
        chinh, phu = nd.loi_noi(t)
        if t["trang_thai"] == "mo" and not t.get("da_ghep", True):
            chinh, phu = "Máy này chưa ghép với web.", "Giờ vẫn được đếm trên máy này."
        elif not t["co_mang"]:
            chinh, phu = "Đang mất mạng.", "Giờ vẫn được đếm trên máy này."
        y = c.thoai(c.day + NHOM, t["hinh"], chinh, phu, 72)
        k = ve.Cot(c, LE, y + NHOM, 360)
        k.nut(("Xin thêm giờ", lambda: self.ud.mo("xin_gio"), True), ("Mở trang của em", self.ud.mo_web, False))
        return k.day + LE

    def _ve_khung_gio(self, c, k, t):
        if not t["khung"]:
            k.dong("lich", "Hôm nay máy nghỉ cả ngày", 17, 28, 0)
            return
        k.dong("lich", "Giờ mở máy", 17, 28, 12)
        dau, cuoi, y = t["khung"][0][0], t["khung"][-1][1], k.y
        x = lambda phut: k.x + k.rong * (phut - dau) / (cuoi - dau)
        c.the(k.x, y, k.rong, 14, 7, "#dfe8ef")
        for a, b in t["khung"]:
            c.the(x(a), y, x(b) - x(a), 14, 7, "#37d08a")
        nay = t["bay_gio"].hour * 60 + t["bay_gio"].minute
        if dau <= nay <= cuoi:
            c.the(x(nay) - 10, y - 3, 20, 20, 10, ve.CAM, "#ffffff", 3)
        hai_dau = [c.chu(x(phut), y + 14 + GAN, f"{phut // 60}:{phut % 60:02d}", 15, mau=ve.MO, neo=neo) for phut, neo in ((dau, "nw"), (cuoi, "ne"))]
        k._xong(c.bbox(hai_dau[0])[3] / c.s, 0)
