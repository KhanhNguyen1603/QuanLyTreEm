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
    cam = lambda p: p[0] > 200 and p[2] < 90
    xanh = lambda p: p[1] > 180 and p[0] < 120
    phai, trai = (190, 100), (9, 100)  # 3 giờ và 9 giờ trên mặt vòng 200 điểm ảnh
    nua = ve.anh_vong(200, .5)
    assert cam(nua.getpixel(phai)) and xanh(nua.getpixel(trai)) and nua.getpixel((100, 100))[3] == 0
    assert xanh(ve.anh_vong(200, 0).getpixel(phai)) and cam(ve.anh_vong(200, 1.4).getpixel(trai))


def test_menu_khay_du_muc_va_chi_gui_viec():
    bt = pytest.importorskip("agent.khay.bieu_tuong")
    if not bt.pystray.Icon.HAS_MENU:
        pytest.skip("hệ khay của máy này không có menu")
    q = queue.Queue()
    ds = [m for m in bt.BieuTuong(q.put, "OGK").icon.menu.items if m is not bt.pystray.Menu.SEPARATOR]
    assert [m.text for m in ds] == ["Mở trang của em", "Còn bao nhiêu giờ", "Xin thêm giờ", "Báo chặn nhầm",
                                    "Ứng dụng này ghi nhận gì về em"]  # bản thật không có mục Thoát cho bé bấm
    assert [m.default for m in ds] == [True, False, False, False, False]
    for m in ds:
        m(None)
    assert [q.get_nowait() for _ in ds] == ["mo_web", "con_gio", "xin_gio", "bao_chan", "ghi_nhan"]
    assert "Thoát" in str([getattr(m, "text", "") for m in bt.BieuTuong(q.put, "OGK", ban_thu=True).icon.menu.items])
