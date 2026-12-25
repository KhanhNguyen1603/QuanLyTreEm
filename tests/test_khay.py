import queue
from datetime import datetime, timedelta

import pytest

from agent.khay import noi_dung as nd
from agent.khay.nguon_gia import KIEU, NguonGia
from server.kho_gia import KhoGia


@pytest.mark.parametrize("con", [1, 2])
def test_khay_va_web_cung_mot_so(con):
    t, web = NguonGia(con).tinh_trang(), KhoGia().tinh_hinh(1, con)
    assert all(t[k] == web[k] for k in ("da_dung", "tong", "con_lai", "trang_thai", "moc_lich"))
    assert f"còn {nd.chu_phut(web['con_lai'])}" in nd.chu_khay(t)


@pytest.mark.parametrize("kieu,trang_thai,chu", [
    ("binh_thuong", "mo", "Em dùng máy vui"), ("sap_het", "mo", "Sắp tới giờ nghỉ"), ("het_gio", "het_gio", "hết giờ hôm nay"),
    ("khoa", "khoa", "Mẹ Lan đang khóa máy"), ("ngoai_lich", "ngoai_lich", "giờ nghỉ máy"), ("mat_mang", "mo", "Em dùng máy vui")])
def test_loi_noi_moi_tinh_huong(kieu, trang_thai, chu):
    t = NguonGia(1, kieu).tinh_trang()
    assert t["trang_thai"] == trang_thai and chu in nd.loi_noi(t)[0]
    assert t["co_mang"] == (kieu != "mat_mang")
    assert set(KIEU) == {"binh_thuong", "sap_het", "het_gio", "khoa", "ngoai_lich", "mat_mang"}


def test_luc_khoa_lay_cai_toi_truoc():
    nay = datetime(2026, 12, 24, 20, 0)
    t = {"bay_gio": nay, "con_lai": 40, "moc_lich": nay + timedelta(minutes=30), "trang_thai": "mo"}
    assert nd.luc_khoa(t) == (nay + timedelta(minutes=30), True) and nd.con_dung_duoc(t) == 30
    assert nd.luc_khoa({**t, "con_lai": 5}) == (nay + timedelta(minutes=5), False)
    assert nd.con_dung_duoc({**t, "moc_lich": None}) == 40
    assert nd.con_dung_duoc({**t, "trang_thai": "khoa"}) == 0


def test_vong_gio_dung_mau():
    pytest.importorskip("tkinter")
    ve = pytest.importorskip("agent.khay.ve")
    xam = lambda p: min(p[:3]) > 200
    xanh = lambda p: p[1] > 150 and p[0] < 60
    phai, trai = (190, 100), (9, 100)  # 3 giờ và 9 giờ trên mặt vòng 200 điểm ảnh
    nua = ve.anh_vong(200, .5)
    assert xam(nua.getpixel(phai)) and xanh(nua.getpixel(trai)) and nua.getpixel((100, 100))[3] == 0  # còn lại mới có màu
    assert xanh(ve.anh_vong(200, 0).getpixel(phai)) and xam(ve.anh_vong(200, 1.4).getpixel(trai))
    assert xam(ve.anh_vong(200, .5, nghi=True).getpixel(trai))


def test_menu_khay_du_muc_va_chi_gui_viec():
    bt = pytest.importorskip("agent.khay.bieu_tuong")
    if not bt.pystray.Icon.HAS_MENU:
        pytest.skip("hệ khay của máy này không có menu")
    q = queue.Queue()
    ds = [m for m in bt.BieuTuong(q.put, "OGK").icon.menu.items if m is not bt.pystray.Menu.SEPARATOR]
    assert [m.text for m in ds] == ["Mở trang của em", "Còn bao nhiêu giờ", "Xin thêm giờ", "Báo chặn nhầm", "Nhắn cho ba mẹ",
                                    "Ứng dụng này ghi nhận gì về em"]  # bản thật không có mục Thoát cho bé bấm
    assert [m.default for m in ds] == [True, False, False, False, False, False]
    for m in ds:
        m(None)
    assert [q.get_nowait() for _ in ds] == ["mo_web", "con_gio", "xin_gio", "bao_chan", "nhan_ba_me", "ghi_nhan"]
    assert "Bản thử: thoát" in str([getattr(m, "text", "") for m in bt.BieuTuong(q.put, "OGK", ban_thu=True).icon.menu.items])


# ---------- các cửa sổ ----------
@pytest.fixture(scope="module")
def ung_dung():
    tk = pytest.importorskip("tkinter")
    chinh = pytest.importorskip("agent.khay.__main__")
    try:
        ud = chinh.UngDung(NguonGia())
    except tk.TclError:
        pytest.skip("máy này không có màn hình")
    from agent.khay.cua_so import CuaSo
    CuaSo.HIEN = False
    ud.CUA_SO = chinh.CUA_SO
    yield ud
    CuaSo.HIEN = True
    ud.goc.destroy()


def mo(ud, ten, con=1, kieu="binh_thuong", **kem):
    ud.nguon = NguonGia(con, kieu)
    lop, san = ud.CUA_SO[ten]
    return lop(ud, **{**san, **kem})


def loi_bo_cuc(w):
    """Những chỗ chữ đè hoặc chạm nhau, tràn khỏi cửa sổ, hoặc cách mép nút dưới 10 điểm."""
    from tkinter.font import Font
    c, loi = w.canh, []
    cao, rong = int(c.cget("height")), w.RONG * c.s
    o = []
    for m in c.find_all():
        if c.type(m) == "window":
            o.append(("(ô viết)", c.bbox(m)))
        elif c.type(m) == "text":  # font chừa sẵn khoảng trống trên dưới, trừ ra để chỉ còn phần có nét chữ
            f = Font(w, font=c.itemcget(m, "font"))
            du = max(0, f.metrics("linespace") - 1.1 * abs(f.cget("size"))) / 2
            x1, y1, x2, y2 = c.bbox(m)
            o.append((c.itemcget(m, "text"), (x1, y1 + du, x2, y2 - du)))
    for i, (a, (x1, y1, x2, y2)) in enumerate(o):
        if x1 < 0 or y1 < 0 or x2 > rong or y2 > cao:
            loi.append(f"tràn: {a}")
        for b, (u1, v1, u2, v2) in o[i + 1:]:
            if min(x2, u2) - max(x1, u1) > 2 and min(y2, v2) - max(y1, v1) > -5 * c.s:  # phải hở ít nhất 5 điểm
                loi.append(f"đè: {a} / {b}")
    for m, trai, phai in c.trong_nut:
        x1, _, x2, _ = c.bbox(m)
        if min(x1 / c.s - trai, phai - x2 / c.s) < 10:
            loi.append(f"sát mép nút: {c.itemcget(m, 'text')}")
    return loi


def den_buoc(w, buoc):
    w.o.insert(0, "abcd-2345")
    w.kiem_ma()
    if buoc > 1:
        w.tai_khoan = "Be"
        w.toi(2)
    if buoc > 2:
        w.dong_y = True
        w.xong()


TEN_CUA_SO = ["con_gio", "xin_gio", "bao_chan", "ghi_nhan", "khoi_dong", "bi_chan", "dem_nguoc", "ghep_doi",
              "canh_bao_10", "canh_bao_5", "canh_bao_1", "tra_loi", "canh_bao_nhom", "nhac_chan", "loi_nhan", "nghi_mat"]


def test_do_bo_cuc_du_moi_cua_so(ung_dung):
    assert set(TEN_CUA_SO) == set(ung_dung.CUA_SO)


SAU_KHI_BAM = ["xin gio, ly do khac", "bao chan, thieu", "xin gio, mat mang", "ghep doi 1", "ghep doi 2", "ghep doi 3"]


@pytest.mark.parametrize("ten", [*TEN_CUA_SO, *SAU_KHI_BAM])  # mỗi cửa sổ một test, để chạy song song được
@pytest.mark.parametrize("phong", [1, 1.25, 1.5])
def test_chu_khong_de_khong_tran(ung_dung, monkeypatch, phong, ten):
    from agent.khay.cua_so import CuaSo
    monkeypatch.setattr(CuaSo, "_phong_man_hinh", lambda self: phong)
    loi = {}

    def do(nhan, w):
        if ds := loi_bo_cuc(w):
            loi[nhan] = ds
        assert int(w.canh.cget("height")) <= w.winfo_screenheight() - 99, nhan
        w.destroy()

    if ten in TEN_CUA_SO:
        for con, kieu in ([(1, k) for k in KIEU] + [(2, "binh_thuong")] if ten == "con_gio" else [(1, "binh_thuong"), (2, "sap_het")]):
            do((ten, con, kieu), mo(ung_dung, ten, con, kieu))
    elif ten == "xin gio, ly do khac":
        w = mo(ung_dung, "xin_gio", 2)
        w.chon_ly_do(nd.KHAC)
        w.gui()  # chưa viết gì: báo lỗi hoặc gửi, đều phải gọn
        do(ten, w)
    elif ten == "bao chan, thieu":
        w = mo(ung_dung, "bao_chan")
        w.gui()
        do(ten, w)
    elif ten == "xin gio, mat mang":
        w = mo(ung_dung, "xin_gio", 2, "mat_mang")
        w.ly_do = nd.LY_DO[0]
        w.gui()
        do(ten, w)
    else:
        w = mo(ung_dung, "ghep_doi")
        den_buoc(w, int(ten[-1]))
        do(ten, w)
    assert not loi


def chu_tren(w):
    return " ".join(w.canh.itemcget(m, "text") for m in w.canh.find_all() if w.canh.type(m) == "text")


def test_xin_gio(ung_dung):
    w = mo(ung_dung, "xin_gio", 2)
    w.phut = 30
    w.chon_ly_do(nd.KHAC)
    w.o.insert("1.0", "Con làm bài nhóm")
    w.gui()
    assert "Đã gửi cho Mẹ Lan" in chu_tren(w)
    moi = ung_dung.nguon.kho.yeu_cau_cua_be(2)
    assert any(y["status"] == "pending" and y["minutes"] == 30 and y["reason"] == "Con làm bài nhóm" for y in moi)
    w.destroy()
    assert ung_dung.nguon.dang_xin()[0] == 30


def test_mat_mang_khong_noi_da_gui(ung_dung):
    w = mo(ung_dung, "xin_gio", 2, "mat_mang")
    w.gui()
    assert "lý do" in w.loi  # chưa chọn lý do thì chưa gửi
    w.ly_do = nd.LY_DO[0]
    w.gui()
    assert "Đã lưu, sẽ gửi khi có mạng" in chu_tren(w) and "Đã gửi" not in chu_tren(w)
    w.destroy()


def test_bao_chan_phai_chon_va_co_ly_do(ung_dung):
    w = mo(ung_dung, "bao_chan")
    w.gui()
    assert "chọn một thứ" in w.loi
    w.ten = ten = ung_dung.nguon.bi_chan()[0]["ten"]
    w.gui()
    assert "vì sao" in w.loi
    w.o.insert("1.0", "Em học nhóm")
    w.gui()
    assert w.ket_qua == "gui" and next(b for b in ung_dung.nguon.bi_chan() if b["ten"] == ten)["da_bao"]
    w.destroy()


def test_bi_chan_noi_du_ba_dieu(ung_dung):
    w = mo(ung_dung, "bi_chan")
    b = ung_dung.nguon.bi_chan()[0]
    chu = chu_tren(w)
    assert b["ten"] in chu and b["ly_do"][1:] in chu and "Mẹ Lan" in chu  # cái gì, vì sao, ai đặt luật
    w.destroy()


def test_ghep_doi(ung_dung):
    w = mo(ung_dung, "ghep_doi")
    for ma, loi in (("AB", "8 chữ"), ("ZZZZ9999", "chưa đúng"), ("CCCC2222", "hết hạn")):
        w.o.delete(0, "end")
        w.o.insert(0, ma)
        w.kiem_ma()
        assert w.buoc == 0 and loi in w.loi
    w.o.delete(0, "end")
    den_buoc(w, 1)
    assert w.buoc == 1 and w.tai_khoan is None and not w.dong_y  # không chọn sẵn, không đồng ý sẵn
    chon_duoc = {w.canh.itemcget(m, "text") for m, *_ in w.canh.trong_nut}
    assert "Be" in chon_duoc and "BaMe" not in chon_duoc  # tài khoản quản trị không chọn được
    w.tai_khoan = "Be"
    w.toi(2)
    assert "Đồng ý và ghép" not in {w.canh.itemcget(m, "text") for m, *_ in w.canh.trong_nut}  # nút còn tắt
    w.dat("dong_y", True)
    w.xong()
    assert w.buoc == 3 and "Đã ghép xong" in chu_tren(w)
    w.destroy()
