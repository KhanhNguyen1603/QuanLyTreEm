"""Bộ vẽ chung cho các cửa sổ. Tk không có bóng đổ, chuyển màu hay nét mịn, nên những thứ đó vẽ thành ảnh bằng Pillow
rồi đặt lên canvas; chữ viết thẳng lên canvas nên không bị ô vuông màu quanh chữ."""

import math
import sys
import tkinter as tk
from contextlib import contextmanager
from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFilter, ImageTk

GOC = Path(__file__).resolve().parent
CHU, MO, NAU, VANG, XANH, CAM = "#22304a", "#5b6a84", "#5b2c17", "#ffcd35", "#14a866", "#e8710a"
VIEN, TROI, DAO, DAO_VIEN, DO_CHU = "#d3e6f3", "#e6f5ff", "#ffeeda", "#f0b98a", "#a5321a"
TIEU_DE, THUONG = "OGK Baloo", "OGK Nunito"
XAM = "#eaf0f5"
TRO_CHUOT = {VANG: "#f7bf17", "#ffffff": TROI}  # màu nút khi trỏ chuột vào
MIN = 4  # vẽ to gấp 4 rồi thu nhỏ cho nét mịn


def nap_font():
    """Phải gọi trước khi mở cửa sổ đầu tiên. Font chỉ dùng trong chương trình này, không cài vào máy."""
    if sys.platform == "win32":  # trên Linux thì agent/khay/__init__.py đã lo
        for tep in (GOC / "font").glob("*.ttf"):
            ctk.FontManager.load_font(str(tep))


def _rgb(mau):
    return tuple(int(mau[i:i + 2], 16) for i in (1, 3, 5))


def anh_the(rong, cao, bo, mau="#ffffff", vien=None, day_vien=0, bong=0):
    """Thẻ bo góc, có thể có viền và bóng đổ. Ảnh trả về to hơn thẻ `bong` điểm ảnh ở mỗi phía."""
    w, h = rong + 2 * bong, cao + 2 * bong
    anh = Image.new("RGBA", (w, h), (59, 123, 168, 0))
    if bong:
        mo = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mo).rounded_rectangle((bong, bong + bong // 4, w - bong, h - bong + bong // 4), bo, fill=52)
        anh.putalpha(mo.filter(ImageFilter.GaussianBlur(bong / 2.6)))
    to = Image.new("RGBA", (rong * MIN, cao * MIN))
    ImageDraw.Draw(to).rounded_rectangle((0, 0, rong * MIN - 1, cao * MIN - 1), bo * MIN, fill=mau, outline=vien, width=day_vien * MIN)
    anh.alpha_composite(to.resize((rong, cao), Image.LANCZOS), (bong, bong))
    return anh


def _chuyen_mau(canh, tren, duoi):
    """Ảnh vuông chuyển màu từ trên xuống dưới."""
    a, b = _rgb(tren), _rgb(duoi)
    dai = Image.new("RGB", (1, 64))
    dai.putdata([tuple(round(x + (y - x) * i / 63) for x, y in zip(a, b)) for i in range(64)])
    return dai.resize((canh, canh), Image.BILINEAR)


def anh_vong(canh, phan_dung, nghi=False, mau=XANH):
    """Vòng giờ: phần màu là còn lại, xám là đã dùng (0..1), nên khớp với chữ "Còn" ở giữa; `nghi` thì xám cả vòng."""
    c, day = canh * MIN, round(canh * MIN * .088)
    khung = (day // 2, day // 2, c - day // 2, c - day // 2)

    def dai(dau, cuoi, mat_na):
        v = ImageDraw.Draw(mat_na)
        v.arc((0, 0, c - 1, c - 1), dau, cuoi, fill=255, width=day)
        if cuoi - dau < 360:  # bo tròn hai đầu
            r, tam = day / 2, c / 2
            for goc in (dau, cuoi):
                x, y = tam + (tam - r) * math.cos(math.radians(goc)), tam + (tam - r) * math.sin(math.radians(goc))
                v.ellipse((x - r, y - r, x + r, y + r), fill=255)
        return mat_na

    vong = Image.new("RGBA", (c, c))
    nen = dai(0, 360, Image.new("L", (c, c)))
    vong.paste("#d3dee8", (0, 0), nen)
    phan = min(1, max(0, phan_dung))
    if phan < 1 and not nghi:
        vong.paste(mau, (0, 0), dai(-90 + 360 * phan, 270, Image.new("L", (c, c))))
    return vong.resize((canh, canh), Image.LANCZOS)


# Khoảng cách dùng chung cho mọi cửa sổ, để chỗ nào cũng thoáng như nhau
LE, DEM, GAN, NHOM = 20, 20, 10, 24  # lề cửa sổ, đệm trong thẻ, giữa hai thứ cùng nhóm, giữa hai nhóm


class Cot:
    """Xếp nội dung từ trên xuống. Chữ được ĐO sau khi vẽ rồi mới đặt thứ tiếp theo, nên không bao giờ đè lên nhau
    dù font trên mỗi máy cao thấp khác nhau."""

    def __init__(self, c, x, y, rong):
        self.c, self.x, self.y, self.rong, self.day = c, x, y, rong, y

    def cach(self, n):
        self.y += n

    def _xong(self, day, sau):
        self.day, self.y = day, day + sau

    def chu(self, chu, co=16, sau=GAN, giua=False, **kieu):
        neo = dict(neo="n", can="center") if giua else {}
        m = self.c.chu(self.x + (self.rong / 2 if giua else 0), self.y, chu, co, rong=self.rong, **neo, **kieu)
        self._xong(self.c.bbox(m)[3] / self.c.s, sau)
        return m

    def tieu_de(self, chu, co=21, sau=6, **kieu):
        return self.chu(chu, co, sau, dam=True, ho=TIEU_DE, **kieu)

    def hinh(self, ten, rong, sau=GAN):
        m = self.c.hinh(self.x + self.rong / 2, self.y, ten, rong, "n")
        self._xong(self.c.bbox(m)[3] / self.c.s, sau)

    def dong(self, hinh, chu, co=16, co_hinh=26, sau=12, **kieu):
        """Một dòng có hình nhỏ bên trái, hình nằm ngang hàng với giữa đoạn chữ."""
        x = self.x + co_hinh + 14
        m = self.c.chu(x, self.y, chu, co, rong=self.rong - co_hinh - 14, **kieu)
        cao = (self.c.bbox(m)[3] - self.c.bbox(m)[1]) / self.c.s
        hang = max(cao, co_hinh)
        self.c.move(m, 0, self.c._d((hang - cao) / 2))
        self.c.hinh(self.x, self.y + (hang - co_hinh) / 2, hinh, co_hinh)
        self._xong(self.y + hang, sau)

    def chon(self, muc, dang_chon, khi_chon, cot=1, cao=46, sau=NHOM):
        self.c.lua_chon(self.x, self.y, self.rong, cao, muc, dang_chon, khi_chon, cot, GAN)
        hang = math.ceil(len(muc) / cot)
        self._xong(self.y + hang * cao + (hang - 1) * GAN, sau)

    def o_viet(self, chu, cao=68, sau=NHOM, **kieu):
        o = self.c.o_viet(self.x, self.y, self.rong, cao, chu, **kieu)
        self._xong(self.y + cao, sau)
        return o

    def nut(self, *ds, sau=0, cao=48):
        """Một hàng nút, nút chữ dài thì rộng hơn để lề hai bên chữ đều nhau.
        Mỗi nút: (chữ, việc, là nút chính, có đang tắt không)."""
        khe, x = 12, self.x
        chu_rong = [self.c.do_chu(d[0], 17, TIEU_DE, d[2]) for d in ds]
        du = (self.rong - khe * (len(ds) - 1) - sum(chu_rong)) / len(ds)
        for (chu, lenh, chinh, *tat), r in zip(ds, chu_rong):
            rong = r + du
            self.c.nut(x, self.y, rong, chu, lenh, VANG if chinh else "#ffffff", None if chinh else VIEN, cao, bool(tat and tat[0]))
            x += rong + khe
        self._xong(self.y + cao, sau)


class Canh(ctk.CTkCanvas):
    """Canvas biết độ phóng của màn hình: mọi tọa độ đưa vào tính theo cỡ 100%."""

    def __init__(self, cha, rong, cao, phong):
        self.s = phong
        super().__init__(cha, width=round(rong * self.s), height=round(cao * self.s), highlightthickness=0, bd=0, bg="#f4fdff")
        self.rong, self.cao = rong, cao
        self.trong_nut = []  # (chữ, mép trái, mép phải của nút), để test đo lề
        self._anh = []  # Tk không tự giữ ảnh, mất tham chiếu là ảnh biến mất

    def destroy(self):
        super().destroy()
        self._anh.clear()  # trả hình ngay, không đợi Python dọn rác: mỗi cửa sổ có hơn 2 MB hình

    def _d(self, n):
        return round(n * self.s)

    def nen(self, ten=None):
        """Nền trời có mây sao ("nen"), nền trắng, hoặc mặc định là trời trơn để chữ đỡ rối."""
        if ten == "nen":
            self.hinh(0, 0, "nen", max(self.rong, 400))
        else:
            tren, duoi = ("#ffffff", "#ffffff") if ten == "trang" else ("#cfeaff", "#f4fdff")
            self.anh(0, 0, _chuyen_mau(64, tren, duoi).resize((self._d(self.rong), self._d(self.cao)), Image.BILINEAR))

    def anh(self, x, y, anh, neo="nw"):
        self._anh.append(ImageTk.PhotoImage(anh, master=self))
        return self.create_image(self._d(x), self._d(y), image=self._anh[-1], anchor=neo)

    def hinh(self, x, y, ten, rong, neo="nw"):
        tep = GOC / "hinh" / f"{ten}.png"
        a = Image.open(tep if tep.exists() else GOC / "hinh" / "gau.png").convert("RGBA")  # server mới hơn, có con vật máy này chưa có
        w = self._d(rong)
        return self.anh(x, y, a.resize((w, round(a.height * w / a.width)), Image.LANCZOS), neo)

    def the(self, x, y, rong, cao, bo=22, mau="#ffffff", vien=None, day_vien=0, bong=0):
        b = self._d(bong)
        return self.anh(x - b / self.s, y - b / self.s, anh_the(self._d(rong), self._d(cao), self._d(bo), mau, vien, self._d(day_vien), b))

    def chu(self, x, y, chu, co=16, dam=False, mau=CHU, ho=THUONG, neo="nw", rong=0, can="left"):
        return self.create_text(self._d(x), self._d(y), text=chu, fill=mau, anchor=neo, width=self._d(rong),
                                font=(ho, -self._d(co), "bold" if dam else "normal"), justify=can)

    def do_chu(self, chu, co, ho=THUONG, dam=False):
        """Bề rộng của một dòng chữ, tính theo cỡ 100%."""
        m = self.chu(0, 0, chu, co, dam, ho=ho)
        x1, _, x2, _ = self.bbox(m)
        self.delete(m)
        return (x2 - x1) / self.s

    @contextmanager
    def khung(self, x, y, rong, dem=DEM, bo=26, mau="#ffffff", vien=None, bong=14):
        """Thẻ tự cao theo nội dung: vẽ nội dung trước, đo xong mới lót thẻ xuống dưới. Mép dưới thẻ nằm ở `self.day`."""
        truoc = self.find_all()[-1]
        cot = Cot(self, x + dem, y + dem, rong - 2 * dem)
        yield cot
        cao = cot.day + dem - y
        self.tag_raise(self.the(x, y, rong, cao, bo, mau, vien, 2 if vien else 0, bong), truoc)
        self.day = y + cao

    def nut(self, x, y, rong, chu, lenh, mau=VANG, vien=None, cao=46, tat=False):
        """Nút viên thuốc: hai ảnh (thường, đang trỏ chuột) và chữ, bấm vào đâu cũng được."""
        if tat:
            self.the(x, y, rong, cao, cao // 2, XAM)
            self.chu(x + rong / 2, y + cao / 2 + 1, chu, 17, ho=TIEU_DE, mau="#6d7a8f", neo="center")
            return
        the = f"nut{len(self._anh)}"
        thuong, tro = (self.the(x, y, rong, cao, cao // 2, m, vien, 2 if vien else 0) for m in (mau, TRO_CHUOT[mau]))
        nhan = self.chu(x + rong / 2, y + cao / 2 + 1, chu, 17, dam=mau == VANG, ho=TIEU_DE, neo="center")
        self.trong_nut.append((nhan, x, x + rong))
        self.itemconfigure(tro, state="hidden")
        for m in (thuong, tro, nhan):
            self.addtag_withtag(the, m)

        def doi(vao):
            self.itemconfigure(tro, state="normal" if vao else "hidden")
            self.configure(cursor="hand2" if vao else "")

        self.tag_bind(the, "<Enter>", lambda _: doi(True))
        self.tag_bind(the, "<Leave>", lambda _: doi(False))
        self.tag_bind(the, "<ButtonRelease-1>", lambda _: lenh())
        return the

    def lua_chon(self, x, y, rong, cao, muc, dang_chon, khi_chon, cot=1, khe=8):
        """Nhóm nút chọn một. `muc` là [(giá trị, chữ, dòng phụ)]; dòng phụ rỗng thì chữ nằm giữa."""
        rong_o = (rong - khe * (cot - 1)) / cot
        sang = {}

        def chon(gia_tri):
            for ma, (bat, tat) in sang.items():
                self.itemconfigure(bat, state="normal" if ma == gia_tri else "hidden")
                self.itemconfigure(tat, state="hidden" if ma == gia_tri else "normal")
            khi_chon(gia_tri)

        for i, (ma, chu, phu) in enumerate(muc):
            ox, oy, the = x + (i % cot) * (rong_o + khe), y + (i // cot) * (cao + khe), f"chon{len(self._anh)}"
            bo = min(cao // 2, 20)
            tat, bat = self.the(ox, oy, rong_o, cao, bo, XAM), self.the(ox, oy, rong_o, cao, bo, VANG, NAU, 2)
            sang[ma] = (bat, tat)
            if phu:
                nhan = [self.chu(ox + 18, oy + cao / 2 + 2, chu, 16, True, neo="sw"), self.chu(ox + 18, oy + cao / 2 + 1, phu, 14, mau="#46546c", neo="nw")]
            else:
                nhan = [self.chu(ox + rong_o / 2, oy + cao / 2 + 1, chu, 16, ho=TIEU_DE, neo="center")]
            self.trong_nut += [(n, ox, ox + rong_o) for n in nhan]
            for m in (tat, bat, *nhan):
                self.addtag_withtag(the, m)
            self.tag_bind(the, "<ButtonRelease-1>", lambda _, ma=ma: chon(ma))
            self.tag_bind(the, "<Enter>", lambda _: self.configure(cursor="hand2"))
            self.tag_bind(the, "<Leave>", lambda _: self.configure(cursor=""))
        for ma, (bat, _) in sang.items():
            self.itemconfigure(bat, state="normal" if ma == dang_chon else "hidden")

    def o_viet(self, x, y, rong, cao, chu="", co=16, ho=THUONG, mot_dong=False):
        """Ô gõ chữ: khung vẽ bằng ảnh, bên trong là ô nhập của Tk nên gõ dấu tiếng Việt và dán bình thường."""
        self.the(x, y, rong, cao, 16, "#ffffff", "#9cc3dc", 2)
        chung = dict(font=(ho, -self._d(co), "bold" if mot_dong else "normal"), fg=CHU, bg="#ffffff", bd=0, relief="flat",
                     highlightthickness=0, insertbackground=CHU, insertwidth=max(2, self._d(2)))
        if mot_dong:
            o = tk.Entry(self, justify="center", **chung)
            o.insert(0, chu)
        else:
            o = tk.Text(self, wrap="word", undo=True, **chung)
            o.insert("1.0", chu)
        self.create_window(self._d(x + 14), self._d(y + 9), window=o, anchor="nw", width=self._d(rong - 28), height=self._d(cao - 18))
        return o

    def vung_bam(self, x, y, rong, cao, lenh):
        """Vùng trong suốt bấm được, cho chữ liên kết, ô đánh dấu và dấu đóng."""
        m = self.anh(x, y, Image.new("RGBA", (self._d(rong), self._d(cao)), (255, 255, 255, 0)))
        self.tag_bind(m, "<ButtonRelease-1>", lambda _: lenh())
        self.tag_bind(m, "<Enter>", lambda _: self.configure(cursor="hand2"))
        self.tag_bind(m, "<Leave>", lambda _: self.configure(cursor=""))

    def thoai(self, y, hinh, chinh, phu="", co_hinh=84, rong=None):
        """Con vật và bong bóng lời nói của nó, bong bóng tự cao theo chữ. Trả mép dưới."""
        x = LE + co_hinh + 20
        with self.khung(x, y, (rong or self.rong) - x - LE, 16, 20, DAO, DAO_VIEN, 0) as cot:
            cot.chu(chinh, 17, 2 if phu else 0, dam=bool(phu))
            if phu:
                cot.chu(phu, 15, 0)
        cao = max(self.day - y, co_hinh)
        giua = (y + self.day) / 2
        self.create_polygon(*map(self._d, (x + 3, giua - 9, x - 11, giua, x + 3, giua + 9)), fill=DAO, outline="")
        self.create_line(*map(self._d, (x + 1, giua - 9, x - 11, giua, x + 1, giua + 9)), fill=DAO_VIEN, width=max(2, self._d(2)), joinstyle="round")
        self.hinh(LE, giua - co_hinh * .48, hinh, co_hinh)
        return y + cao
