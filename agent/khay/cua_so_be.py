"""Các cửa sổ còn lại của bé: xin giờ, báo chặn nhầm, ghi nhận gì, bị chặn, cảnh báo, đếm ngược, khởi động."""

import math
import time

from agent.khay import noi_dung as nd
from agent.khay import ve
from agent.khay.cua_so import CuaSo
from agent.khay.nguon_gia import Loi
from agent.khay.ve import DEM, GAN, LE, NHOM

LIEN_KET = "#0b66a8"


class BieuMau(CuaSo):
    """Khung chung cho hai cửa sổ gửi yêu cầu: điền, gửi, rồi đổi sang màn hình kết quả."""

    def bat_dau(self):
        self.ket_qua, self.loi, self.viet, self.o = None, "", "", None

    def theo(self, t):
        return t["ten_ph"]  # giờ có đổi cũng không vẽ lại, để bé yên tâm gõ

    def giu_lai(self):
        if self.o and self.o.winfo_exists():
            self.viet = self.o.get("1.0", "end").strip()

    def gui(self):
        self.giu_lai()
        try:
            self.ket_qua, self.loi = self.gui_di(), ""
        except Loi as loi:
            self.loi = str(loi)
        self.ve_lai()

    def ve(self, c, t):
        self.o = None
        if self.ket_qua:
            vui = self.ket_qua == "gui" and t["hinh"] in ("ho", "gau")
            return self.man_bao(c, t["hinh"] + ("-cuoi" if vui else ""), *nd.da_gui(self.ket_qua, t["ten_ph"]))
        return self.ve_mau(c, t)

    def gui_cuoi(self, k, t):
        if self.loi:
            k.chu(self.loi, 15, 12, dam=True, mau=ve.DO_CHU)
        k.nut((f"Gửi cho {t['ten_ph']}", self.gui, True))

    def man_bao(self, c, hinh, chinh, phu):
        with c.khung(LE, self.dau, self.RONG - 2 * LE, 28) as k:
            k.hinh(hinh, 116, 16)
            k.tieu_de(chinh, 20, giua=True)
            k.chu(phu, 16, NHOM, giua=True)
            k.nut(("Đóng", self.destroy, True))
        return c.day + LE


class XinGio(BieuMau):
    TIEU_DE, RONG = "Xin thêm giờ", 450

    def bat_dau(self):
        super().bat_dau()
        self.phut, self.ly_do = 15, ""

    def gui_di(self):
        return self.nguon.gui_yeu_cau("more_time", phut=self.phut, ly_do=self.viet if self.ly_do == nd.KHAC else self.ly_do)

    def chon_ly_do(self, ly_do):
        can_ve = nd.KHAC in (ly_do, self.ly_do) and ly_do != self.ly_do  # ô viết chỉ hiện khi chọn "Lý do khác"
        self.giu_lai()
        self.ly_do = ly_do
        if can_ve:
            self.ve_lai()
            if self.o:
                self.o.focus_set()

    def ve_mau(self, c, t):
        dang_xin = self.nguon.dang_xin()
        if dang_xin:
            return self.man_bao(c, t["hinh"], "Em đã xin rồi", f"Em xin {dang_xin[0]} phút lúc {dang_xin[1]}. Đợi {t['ten_ph']} trả lời nhé.")
        y = c.thoai(self.dau, t["hinh"], f"{t['ten_ph']} ơi, cho con thêm một chút nhé?")
        with c.khung(LE, y + LE, self.RONG - 2 * LE) as k:
            k.chu("Em cần thêm bao lâu?", 17, GAN, dam=True)
            k.chon([(p, nd.chu_phut(p), "") for p in nd.SO_PHUT], self.phut, lambda p: setattr(self, "phut", p), 2)
            k.chu("Vì sao?", 17, GAN, dam=True)
            k.chon([(l, l, "") for l in (*nd.LY_DO, nd.KHAC)], self.ly_do, self.chon_ly_do, 2)
            if self.ly_do == nd.KHAC:
                self.o = k.o_viet(self.viet)
            self.gui_cuoi(k, t)
        return c.day + LE


class BaoChan(BieuMau):
    TIEU_DE, TOI_DA = "Báo chặn nhầm", 3

    def bat_dau(self, ten=""):
        super().bat_dau()
        self.ten = ten

    def gui_di(self):
        if not self.ten:
            raise Loi("Em chọn một thứ bị chặn nhé.")
        if not self.viet:
            raise Loi("Em nói vì sao cần nó nhé.")
        return self.nguon.gui_yeu_cau("wrong_block", ten=self.ten, ly_do=self.viet)

    def ve_mau(self, c, t):
        ds = [b for b in self.nguon.bi_chan() if not b["da_bao"] and not b["het_gio"]]
        ds.sort(key=lambda b: b["ten"] != self.ten)  # thứ vừa bị chặn đứng đầu
        if not ds:
            return self.man_bao(c, t["hinh"], "Không có gì để báo", "Bảy ngày qua không có gì bị chặn, hoặc em đã báo hết rồi.")
        y = c.thoai(self.dau, t["hinh"], "Có khi OGK chặn nhầm đấy. Em cần cái nào?")
        with c.khung(LE, y + LE, self.RONG - 2 * LE) as k:
            k.chu("Thứ gì bị chặn nhầm?", 17, GAN, dam=True)
            k.chon([(b["ten"], b["ten"], b["ly_do"][0].upper() + b["ly_do"][1:]) for b in ds[:self.TOI_DA]], self.ten,
                   lambda m: setattr(self, "ten", m), cao=60)
            k.chu("Vì sao em cần nó?", 17, GAN, dam=True)
            self.o = k.o_viet(self.viet)
            self.gui_cuoi(k, t)
        return c.day + LE


class GhiNhan(CuaSo):
    TIEU_DE, RONG = "Ứng dụng này ghi nhận gì về em", 460

    def ve(self, c, t):
        y = c.thoai(self.dau, "gau-tim", "OGK giúp em chia giờ dùng máy. OGK chỉ biết mấy điều này.")
        with c.khung(LE, y + LE, self.RONG - 2 * LE) as k:
            k.tieu_de("OGK có ghi", 20, 12, mau="#08683d")
            for chu in nd.CO_GHI:
                k.dong("co", chu)
            k.cach(12)
            k.tieu_de("OGK không bao giờ", 20, 12, mau=ve.DO_CHU)
            for chu in nd.KHONG_GHI:
                k.dong("khong", chu)
        k = ve.Cot(c, LE + DEM, c.day + NHOM, self.RONG - 2 * (LE + DEM))
        k.chu(f"{t['ten_ph']} và em cùng xem được. OGK giữ 90 ngày rồi tự xóa.", 16, NHOM, giua=True)
        k = ve.Cot(c, LE, k.y, self.RONG - 2 * LE)
        k.nut(("Xem trang của em", self.ud.mo_web, False), ("Em hiểu rồi", self.destroy, True))
        return k.day + LE


class BiChan(CuaSo):
    TIEU_DE = "OGK đã chặn"

    def bat_dau(self, ten="", con=0):
        """`con`: ứng dụng đang mở mà vừa bị chặn thì còn chừng này giây để lưu bài."""
        self.ten, self.con, self.dang_chan = ten, con, False

    def _cap_nhat(self):
        """Ba mẹ vừa bỏ chặn thứ này thì tự đóng, không để lời báo cũ nằm đó."""
        truoc, self.dang_chan = self.dang_chan, any(b["ten"] == self.ten for b in self.nguon.bi_chan())
        if truoc and not self.dang_chan:
            return self.destroy()
        super()._cap_nhat()

    def theo(self, t):
        return t["ten_ph"]

    def bao(self):
        ten = self.ten
        self.destroy()
        self.ud.mo("bao_chan", ten=ten)

    def ve(self, c, t):
        ds = self.nguon.bi_chan()
        b = next((b for b in ds if b["ten"] == self.ten), ds[0] if ds else None)
        with c.khung(LE, self.dau, self.RONG - 2 * LE, 24) as k:
            if not b:
                k.tieu_de("Không có gì đang bị chặn", giua=True)
            else:
                self.ten = b["ten"]
                k.hinh("nhom-" + b["nhom"], 76, 12)
                k.tieu_de(b["ten"], 25, 4, giua=True)
                k.chu("Trang này đang bị chặn." if b["la_web"] else "Ứng dụng này đang bị chặn.", 17, 4 if self.con else NHOM, giua=True)
                if self.con:
                    k.chu(f"Em lưu bài ngay nhé, {self.con} giây nữa nó sẽ đóng.", 17, NHOM, dam=True, mau=ve.DO_CHU, giua=True)
                k.chu("Vì sao?", 15, 2, mau=ve.MO)
                k.chu(b["ly_do"][0].upper() + b["ly_do"][1:], 17, 16, dam=True)
                k.chu("Ai đặt luật này?", 15, 2, mau=ve.MO)
                k.chu(t["ten_ph"], 17, 0, dam=True)
        k = ve.Cot(c, LE, c.day + NHOM, self.RONG - 2 * LE)
        if b and not b["het_gio"]:
            k.nut(("Đã báo rồi" if b["da_bao"] else "Báo chặn nhầm", self.bao, False, b["da_bao"]), ("Em hiểu rồi", self.destroy, True))
        else:
            k.nut(("Em hiểu rồi" if b else "Đóng", self.destroy, True))
        return k.day + LE


class ThongBao(CuaSo):
    """Khung nhỏ ở góc màn hình, tự đóng sau `GIAY` giây (0 là không tự đóng)."""

    THONG_BAO, RONG, NEN, GIAY = True, 400, "trang", 15

    def bat_dau(self, **_):
        if self.GIAY:
            self.after(self.GIAY * 1000, self.destroy)

    def theo(self, t):
        return t["ten_ph"]

    def khung_bao(self, c, t, chinh, phu, *nut):
        c.hinh(LE, self.dau, t["hinh"], 72)
        k = ve.Cot(c, LE + 92, self.dau - 6, self.RONG - 2 * LE - 92)
        k.tieu_de(chinh, 20, 2)
        k.chu(phu, 16, 16)
        k.nut(*nut, cao=42)
        return k.day + LE


class KhoiDong(ThongBao):
    """NT1: mỗi lần OGK bắt đầu chạy thì nói cho bé biết."""

    def ghi_nhan(self):
        self.destroy()
        self.ud.mo("ghi_nhan")

    def ve(self, c, t):
        return self.khung_bao(c, t, f"Chào {t['ten']}!", "OGK đang chạy để chia giờ dùng máy.",
                              ("OGK ghi gì?", self.ghi_nhan, False), ("Đã biết", self.destroy, True))


class TraLoi(ThongBao):
    """Ba mẹ vừa trả lời điều bé xin."""

    GIAY = 30

    def bat_dau(self, **y):
        self.y = y or {"loai": "more_time", "dong_y": True, "phut": 15, "ten": "", "loi_nhan": "Con làm xong bài nhé."}  # để xem thử
        super().bat_dau()

    def ve(self, c, t):
        return self.khung_bao(c, t, *nd.tra_loi(self.y, t["ten_ph"]), ("Đã biết", self.destroy, True))


class LoiNhan(ThongBao):
    """Ba mẹ nhắn cho con (Q35). Để yên tới khi con bấm, kẻo lỡ mất."""

    GIAY = 0

    def bat_dau(self, ds=()):
        self.ds = ds or [["18:30", "Ăn cơm nào con ơi!"]]  # để xem thử
        super().bat_dau()

    def ve(self, c, t):
        chu = self.ds[0][1] if len(self.ds) == 1 else "\n".join(f"{luc}  {chu}" for luc, chu in self.ds)
        return self.khung_bao(c, t, f"{t['ten_ph']} nhắn em", chu, ("Trả lời", self.tra_loi, False), ("Em biết rồi", self.destroy, True))

    def tra_loi(self):
        self.destroy()
        self.ud.viec.put("nhan_ba_me")


class CanhBao(ThongBao):
    def bat_dau(self, phut=10):
        self.phut = phut
        self.GIAY = 0 if phut == 1 else 20
        super().bat_dau()

    def xin(self):
        self.destroy()
        self.ud.mo("xin_gio")

    def ve(self, c, t):
        return self.khung_bao(c, t, *nd.canh_bao(self.phut, nd.luc_khoa(t)[1]), ("Xin thêm giờ", self.xin, False), ("Đã biết", self.destroy, True))


class CanhBaoNhom(ThongBao):
    """Một nhóm sắp hết giờ riêng, máy thì vẫn dùng tiếp được (Q29)."""

    GIAY = 20

    def bat_dau(self, nhom="Trò chơi", phut=5):
        self.nhom, self.phut = nhom, phut
        super().bat_dau()

    def ve(self, c, t):
        return self.khung_bao(c, t, *nd.canh_bao_nhom(self.nhom, self.phut), ("Đã biết", self.destroy, True))


class NhacChan(ThongBao):
    """Bé mở lại trang vừa bị chặn. Cửa sổ lớn vừa hiện rồi nên lần này chỉ nhắc ngắn."""

    GIAY = 8

    def bat_dau(self, ten=""):
        self.ten = ten
        super().bat_dau()

    def ve(self, c, t):
        ds = self.nguon.bi_chan()
        b = next((b for b in ds if b["ten"] == self.ten), ds[0] if ds else {"ten": self.ten, "ly_do": "trang này không được phép"})
        return self.khung_bao(c, t, *nd.nhac_chan(b["ten"], b["ly_do"], t["ten_ph"]), ("Đã biết", self.destroy, True))


class DemNguoc(CuaSo):
    """60 giây cuối để lưu bài. Đóng cửa sổ này không làm máy thôi khóa."""

    TIEU_DE, NEN, TONG = "Lưu bài ngay nhé", "nen", 60

    def bat_dau(self, con=60):
        self.het = time.monotonic() + con
        self._vua_ve = None
        self.attributes("-topmost", True)
        self.after(200, self._nhip)

    def theo(self, t):
        return t["ten_ph"]

    def con(self):
        return max(0, math.ceil(self.het - time.monotonic()))

    def _nhip(self):
        con = self.con()
        if con != self._vua_ve:
            self.ve_dong_ho(con)
        if con:
            self.after(200, self._nhip)

    def ve_dong_ho(self, con):
        self._vua_ve, c, giua = con, self.canh, self.dau + 100
        c.delete("dong_ho")
        for m in (c.anh(200, giua, ve.anh_vong(c._d(204), 1 - con / self.TONG, mau=ve.CAM), "center"),
                  c.chu(200, giua - 8, str(con), 68, True, ho=ve.TIEU_DE, neo="center"), c.chu(200, giua + 42, "giây", 19, ho=ve.TIEU_DE, neo="center")):
            c.addtag_withtag("dong_ho", m)

    def ve(self, c, t):
        vi = "tới giờ nghỉ máy" if nd.luc_khoa(t)[1] else "hết giờ hôm nay"
        y = c.thoai(self.dau + 202 + NHOM, t["hinh"], "Em lưu bài ngay nhé!", f"Máy sắp khóa vì {vi}.", 72)
        k = ve.Cot(c, LE, y + NHOM, self.RONG - 2 * LE)
        k.nut(("Xin thêm giờ", lambda: self.ud.mo("xin_gio"), False), ("Em lưu xong rồi", self.destroy, True))
        self.ve_dong_ho(self.con())
        return k.day + LE


class NghiMat(DemNguoc):
    """Quy tắc 20-20-20 (Q37): sau 20 phút thì nhìn xa 20 giây. Không khóa gì, em đóng lúc nào cũng được."""

    TIEU_DE, TONG = "Nghỉ mắt chút nào", 20

    def bat_dau(self, con=20):
        super().bat_dau(con)

    def _nhip(self):
        super()._nhip()
        if not self.con():
            self.destroy()

    def ve(self, c, t):
        y = c.thoai(self.dau + 202 + NHOM, t["hinh"], "Nghỉ mắt chút nào!", "Em nhìn ra xa khoảng 6 mét cho tới khi hết giờ nhé.", 72)
        k = ve.Cot(c, LE, y + NHOM, self.RONG - 2 * LE)
        k.nut(("Em nghỉ rồi", self.destroy, True))
        self.ve_dong_ho(self.con())
        return k.day + LE
