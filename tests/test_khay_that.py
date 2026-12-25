"""Đường thật của khay: dịch vụ giao việc -> NguonThat -> UngDung._doc_viec -> cửa sổ mở ra.

Chỉ thay hai thứ: named pipe (đổi thành một lần qua JSON, đúng như pipe làm) và Windows (MayGia). Cần có màn hình.
"""

import gc
import json
import sys
import time
import weakref
from datetime import timedelta

import pytest

tk = pytest.importorskip("tkinter")
chinh = pytest.importorskip("agent.khay.__main__")

from agent.dieu_phoi import CUA_SO_IM, LUAT_THU, LUU_BAI, DieuPhoi
from agent.khay.bieu_tuong import MUC
from agent.khay.cua_so import CuaSo
from agent.khay.nguon_that import NguonThat
from agent.kho_may import KhoMay
from agent.may_gia import SID_BE, MayGia

TRO_CHOI = r"C:\Users\Be\Desktop\tro-choi.exe"


class BieuTuongGia:
    """Biểu tượng khay hiện được ngay, không đụng tới khay của máy đang chạy test."""

    def __init__(self, gui, chu, ban_thu=False):
        self.gui, self.chu = gui, chu

    def bat(self):
        self.gui("khay_da_hien")

    def that_su_hien(self):
        return True

    def doi_chu(self, chu):
        self.chu = chu

    def tat(self):
        pass


class Tay:
    """Ba việc khay làm trong phiên của bé."""

    def __init__(self, may):
        self.may, self.khoa = may, 0

    def giay_ranh(self):
        return 0

    def pid_truoc_mat(self):
        return 7

    def khoa_man_hinh(self):
        self.khoa += 1
        self.may.khoa = True


class Nha:
    """Dịch vụ và khay thật ghép lại. `nhip()` là một giây: dịch vụ làm một nhịp, khay hỏi một câu, cửa sổ chạy một lúc."""

    def __init__(self, thu_muc):
        self.may, kho = MayGia(), KhoMay(thu_muc / "agent.db")
        kho.dat("cau_hinh", {"sid": SID_BE, "ten": "An", "ten_ph": "Mẹ Lan"})
        kho.dat("luat", LUAT_THU)
        self.kho, self.dp, self.tay = kho, DieuPhoi(self.may, kho), Tay(self.may)
        while not self.may.khay:  # dịch vụ chờ màn hình nền của bé hai giây rồi mới mở khay
            self.may.troi()
            self.dp.nhip()
        self.nguon = NguonThat(lambda y: json.loads(json.dumps(self.dp.khay_goi(json.loads(json.dumps(y))), ensure_ascii=False, default=str)), self.tay)
        self.ud = chinh.UngDung(self.nguon)
        self.ud.khay = BieuTuongGia(self.ud.viec.put, "")
        self.ud.khay.bat()
        self.ud._doc_viec()
        self.nhip()

    def cua_so_chay(self, giay=.15):
        het = time.monotonic() + giay
        while time.monotonic() < het:
            self.ud.goc.update()
            time.sleep(.01)

    def nhip(self, n=1, cua_so=.15):
        for _ in range(n):
            self.may.troi()
            self.dp.nhip()
            self.nguon.mot_nhip(self.ud.viec.put, self.ud.hien_that, self.ud.nhip_cua_so)
            if cua_so:
                self.cua_so_chay(cua_so)

    def dang_mo(self):
        return {ten for ten, w in self.ud.dang_mo.items() if w.winfo_exists()}

    def chu(self, ten):
        c = self.ud.dang_mo[ten].canh
        return " ".join(c.itemcget(m, "text") for m in c.find_all() if c.type(m) == "text")


@pytest.fixture
def nha(tmp_path, monkeypatch, caplog):
    monkeypatch.setattr(CuaSo, "HIEN", False)
    try:
        n = Nha(tmp_path)
    except tk.TclError:
        pytest.skip("máy này không có màn hình")
    n.log = caplog
    yield n
    n.ud.goc.destroy()
    n.kho.dong()


# ---------- đủ mọi loại việc ----------
def trang_bi_chan(n):
    n.dp.hoi_ten_mien("www.example.com")


def doi_luat(n, viec, **kem):
    app = {"sha256": n.may.bam(TRO_CHOI), "name": "Trò chơi", "exe": "tro-choi.exe", "category": "tro_choi", "action": viec}
    n.kho.dat("luat", {**LUAT_THU, "apps": [app], **kem})
    n.dp.nap()


def ung_dung_bi_chan(n):
    n.may.chay(TRO_CHOI)
    doi_luat(n, "block")
    n.dp.soat_ung_dung()


def nhom_con(phut):
    """Trò chơi được 45 phút một ngày, bé đang chơi và nhóm còn chừng này phút."""
    def lam(n):
        n.may.chay(TRO_CHOI)
        doi_luat(n, "allow", limits={"tro_choi": 45})
        n.may.chuong_trinh = {(n.tay.pid_truoc_mat(), 1.0): TRO_CHOI}
        n.dp.soat_ung_dung()
        n.dp.dem_nhom.them(n.dp.nay().date(), "tro_choi", (45 - phut) * 60)
        n.nhip(2)
        n.dp.soat_ung_dung()
    return lam


def ung_dung_dang_mo_vua_bi_chan(n):
    n.may.chay(TRO_CHOI)
    n.dp.soat_ung_dung()
    ung_dung_bi_chan(n)


def con_phut(phut):
    def lam(n):
        n.dp.dem.it_nhat(n.dp.nay().date(), (90 - phut) * 60)
    return lam


def ba_me_tra_loi(n):
    n.dp._gui("mo", "tra_loi", {"loai": "more_time", "dong_y": True, "phut": 15, "ten": "", "loi_nhan": "Con làm xong bài nhé."})


def ba_me_tra_loi_bao_nham(n):
    n.dp._gui("mo", "tra_loi", {"loai": "wrong_block", "dong_y": False, "phut": None, "ten": "example.com", "loi_nhan": "Để tối nhé."})


def mo_lai_trang_bi_chan(n):
    trang_bi_chan(n)
    n.nhip(2)
    n.ud.dang_mo["bi_chan"].destroy()  # bé bấm "Em hiểu rồi"
    n.nhip(20, cua_so=.02)
    trang_bi_chan(n)


def nghi_mat(n):
    n.dp._gui("mo", "nghi_mat", {})


def ba_me_nhan(n):
    n.dp._gui("mo", "loi_nhan", {"ds": [["18:30", "Ăn cơm nào con ơi!"]]})


VIEC = {  # tên: (cách làm dịch vụ giao việc đó, cửa sổ phải mở, chữ phải thấy)
    "trang bị chặn": (trang_bi_chan, "bi_chan", "example.com"),
    "mở lại trang bị chặn": (mo_lai_trang_bi_chan, "nhac_chan", "example.com"),
    "ứng dụng bị chặn": (ung_dung_bi_chan, "bi_chan", "Trò chơi"),
    "ứng dụng đang mở vừa bị chặn": (ung_dung_dang_mo_vua_bi_chan, "bi_chan", f"{LUU_BAI} giây nữa"),
    "còn 10 phút": (con_phut(10), "canh_bao_10", "10 phút"),
    "còn 5 phút": (con_phut(5), "canh_bao_5", "5 phút"),
    "còn 1 phút": (con_phut(1), "dem_nguoc", "lưu bài"),
    "trò chơi còn 5 phút": (nhom_con(5), "canh_bao_nhom", "Trò chơi còn 5 phút"),
    "trò chơi hết giờ": (nhom_con(0), "bi_chan", "Đã hết 45 phút Trò chơi hôm nay"),
    "ba mẹ cho thêm giờ": (ba_me_tra_loi, "tra_loi", "15 phút"),
    "nghỉ mắt": (nghi_mat, "nghi_mat", "6 mét"),
    "ba mẹ nhắn": (ba_me_nhan, "loi_nhan", "Ăn cơm nào con ơi!"),
    "ba mẹ trả lời báo nhầm": (ba_me_tra_loi_bao_nham, "tra_loi", "example.com"),
}


@pytest.mark.parametrize("viec", VIEC)
def test_dich_vu_giao_viec_thi_cua_so_mo_that(nha, viec):
    lam, cua_so, chu = VIEC[viec]
    lam(nha)
    nha.nhip(2)
    assert cua_so in nha.dang_mo() and chu in nha.chu(cua_so)
    nha.ud.viec.put("con_gio")  # và khay vẫn còn nghe sau đó
    nha.cua_so_chay()
    assert "con_gio" in nha.dang_mo() and "Khay báo lỗi" not in nha.log.text


def test_viec_nao_dich_vu_giao_cung_co_trong_bang_thu():
    """Thêm việc mới vào dịch vụ mà quên thử ở đây thì test này báo."""
    import re
    from pathlib import Path
    ma = Path(chinh.__file__).parent.parent.joinpath("dieu_phoi.py").read_text(encoding="utf-8")
    giao = set(re.findall(r'_gui\("mo", f?"(\w+?)(?:_\{.*?\})?"', ma))
    assert giao == {"dem_nguoc", "canh_bao", "canh_bao_nhom", "con_gio", "tra_loi", "bi_chan", "nhac_chan", "loi_nhan", "nghi_mat"}
    assert giao - {"con_gio"} <= {re.sub(r"_\d+$", "", c) for _, c, _ in VIEC.values()}  # con_gio thử ở test khóa máy


def test_cua_so_ly_do_con_mo_thi_khong_nhac_them(nha):
    trang_bi_chan(nha)
    nha.nhip(20, cua_so=.02)
    trang_bi_chan(nha)
    nha.nhip(2)
    assert "bi_chan" in nha.dang_mo() and "nhac_chan" not in nha.dang_mo()


def test_khoa_ngay_thi_khoa_va_mo_khoa_lai_thi_thay_ly_do(nha):
    con_phut(1)(nha)
    nha.nhip(2)
    assert "dem_nguoc" in nha.dang_mo()
    nha.dp.dat_khoa(True)
    nha.nhip(3)
    assert nha.tay.khoa and "dem_nguoc" not in nha.dang_mo()  # máy khóa rồi thì thôi đếm ngược
    nha.may.khoa = False
    nha.nhip(2)
    assert "con_gio" in nha.dang_mo() and "Đang khóa" in nha.chu("con_gio")


def test_khay_hien_thi_chao_va_bam_muc_nao_cung_mo(nha):
    assert "khoi_dong" in nha.dang_mo()
    trang_bi_chan(nha)
    nha.nhip()
    for viec in (m[0] for m in MUC if m):
        nha.ud.viec.put(viec)
        nha.cua_so_chay()
        assert ("con_gio" if viec in ("mo_web", "nhan_ba_me") else viec) in nha.dang_mo()  # chưa ghép thì không có web để mở


def test_bam_bao_chan_nham_ngay_tren_cua_so_ly_do(nha):
    trang_bi_chan(nha)
    nha.nhip()
    nha.ud.dang_mo["bi_chan"].bao()
    w = nha.ud.dang_mo["bao_chan"]
    assert w.ten == "example.com" and nha.dang_mo() >= {"bao_chan"}
    w.o.insert("1.0", "Em cần để học")
    w.gui()
    assert w.ket_qua == "luu" and nha.dp.bi_chan()[0]["da_bao"]


def test_cua_so_tu_bat_nam_tren_cung_ma_khong_gianh_ban_phim(nha, monkeypatch):
    """Gặp thật trên Windows: cửa sổ lý do nằm khuất dưới trình duyệt, và cướp phím lúc bé đang gõ (Q28)."""
    da_lam = []
    monkeypatch.setattr(CuaSo, "HIEN", True)
    for ham in ("state", "lift"):  # khỏi nháy màn hình người đang chạy test
        monkeypatch.setattr(CuaSo, ham, lambda self, *a: None)
    monkeypatch.setattr(CuaSo, "attributes", lambda self, *a: da_lam.append((type(self).__name__, *a)))
    for ham in ("deiconify", "focus_force"):  # hai lệnh này đều giành bàn phím trên Windows
        monkeypatch.setattr(CuaSo, ham, lambda self: da_lam.append((type(self).__name__, "ban phim")))
    trang_bi_chan(nha)
    con_phut(1)(nha)
    nha.nhip(3)
    nha.dp._gui("mo", "dem_nguoc", {})  # đang mở sẵn mà dịch vụ gọi lại
    nha.nhip(2)
    assert {("BiChan", "-topmost", True), ("DemNguoc", "-topmost", True)} <= set(da_lam)
    assert not [v for v in da_lam if v[1] == "ban phim"]
    nha.ud.viec.put("con_gio")  # bé tự bấm thì cửa sổ được nhận bàn phím ngay
    nha.cua_so_chay(.8)
    assert {("ConGio", "-topmost", True), ("ConGio", "ban phim")} <= set(da_lam)


@pytest.mark.skipif(sys.platform != "win32", reason="chỉ Windows mới cho biết vị trí thật của cửa sổ")
@pytest.mark.parametrize("ten", ["bi_chan", "canh_bao_10", "xin_gio"])
def test_cua_so_hien_o_goc_phai_duoi(nha, monkeypatch, ten):
    monkeypatch.setattr(CuaSo, "HIEN", True)
    nha.ud.mo(ten, tu_hien=ten != "xin_gio")
    nha.cua_so_chay(.6)
    w = nha.ud.dang_mo[ten]
    assert w.winfo_rootx() > w.winfo_screenwidth() / 2 and w.winfo_rooty() + w.winfo_height() > w.winfo_screenheight() * .8


# ---------- một cửa sổ lỗi ----------
class CuaSoHong:
    def __init__(self, ud, **_):
        raise ValueError("hỏng để thử")


def test_mot_cua_so_loi_thi_khay_van_song_va_loi_vao_nhat_ky(nha, monkeypatch):
    monkeypatch.setitem(chinh.CUA_SO, "bi_chan", (CuaSoHong, {}))
    trang_bi_chan(nha)
    nha.ud.viec.put("khong_co_viec_nay")
    nha.ud.viec.put("con_gio")
    nha.nhip(2)
    assert "con_gio" in nha.dang_mo()
    assert "hỏng để thử" in nha.log.text and "khong_co_viec_nay" in nha.log.text and "Traceback" in nha.log.text


def test_loi_trong_nut_bam_hay_hen_gio_cung_vao_nhat_ky(nha):
    for _ in range(4):
        nha.ud.goc.after(5, lambda: 1 / 0)
    nha.cua_so_chay()
    assert nha.log.text.count("Traceback") == 1  # lỗi lặp lại thì chỉ ghi một lần, khỏi đẩy trôi nhật ký


# ---------- luồng cửa sổ bị treo ----------
def test_luong_cua_so_treo_thi_dich_vu_mo_lai_khay(nha):
    nha.nhip(CUA_SO_IM + 10, cua_so=.03)
    assert nha.may.da_lam.count("mo_khay") == 1  # chạy bình thường thì không bị mở lại oan
    nha.nhip(CUA_SO_IM + 5, cua_so=0)  # nhịp vẫn gửi đều, biểu tượng vẫn hiện, chỉ cửa sổ đứng im
    assert nha.may.da_lam.count("mo_khay") == 2 and nha.dp.dung is None
    ghi = [nd for _, _, nd in nha.kho.hang("nhat_ky")]
    assert [g["field"] for g in ghi] == ["tray"] and "bị tắt" not in ghi[0]["new"]  # lỗi của OGK, không đổ cho bé


def test_may_ngu_day_thi_khong_tuong_cua_so_bi_treo(nha):
    nha.nhip(3)
    nha.nhip(2, cua_so=0)
    nha.may.troi(3600)
    nha.nhip(8, cua_so=0)  # máy vừa dậy, cửa sổ chưa kịp chạy
    nha.nhip(3)
    assert nha.may.da_lam.count("mo_khay") == 1


def test_ba_me_bo_chan_thi_cua_so_ly_do_tu_dong(nha, monkeypatch):
    monkeypatch.setattr("agent.khay.cua_so.LAM_MOI", 200)  # bình thường là 5 giây
    trang_bi_chan(nha)
    nha.nhip(4, cua_so=.4)
    assert "bi_chan" in nha.dang_mo()  # còn bị chặn thì không tự đóng
    nha.kho.dat("luat", {**LUAT_THU, "domains": []})
    nha.dp.nap()
    nha.nhip(4, cua_so=.4)
    assert not nha.nguon.bi_chan() and "bi_chan" not in nha.dang_mo()


# ---------- xin giờ từ hôm trước ----------
def test_yeu_cau_hom_qua_khong_chan_be_xin_hom_nay(nha):
    from agent.khay import noi_dung as nd
    hom_qua = (nha.dp.nay() - timedelta(days=1)).isoformat(timespec="seconds")
    nha.kho.dat("yeu_cau_cho", [{"loai": "more_time", "phut": 15, "ten": "", "luc": hom_qua}])
    nha.nhip()
    nha.ud.viec.put("xin_gio")
    nha.cua_so_chay()
    w = nha.ud.dang_mo["xin_gio"]
    assert "Em đã xin rồi" not in nha.chu("xin_gio")
    w.ly_do = nd.LY_DO[0]
    w.gui()
    assert w.ket_qua == "luu"
    nha.nhip()
    assert nha.nguon.dang_xin()[0] == 15 and "hôm qua" not in nha.nguon.dang_xin()[1]  # cái hôm nay thì vẫn chỉ được một


def test_cua_so_da_dong_thi_tra_lai_bo_nho(nha):
    """Gặp lúc đo M4: 50 trang bị chặn làm khay giữ thêm gần 100 MB, vì CustomTkinter còn nhớ cửa sổ đã đóng."""
    cu, so_hinh = [], lambda: len(nha.ud.goc.tk.call("image", "names"))
    dau = so_hinh()
    for ten in ("con_gio", "ghi_nhan", "con_gio", "ghi_nhan"):
        nha.ud.mo(ten)
        cu.append(weakref.ref(nha.ud.dang_mo.pop(ten)))
        cu[-1]().destroy()
    assert so_hinh() <= dau + 4  # hình trả ngay, chỉ còn hình nhỏ trên thanh tiêu đề
    gc.collect()
    assert [r() for r in cu] == [None] * 4
