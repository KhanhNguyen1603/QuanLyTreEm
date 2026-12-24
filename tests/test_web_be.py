import re
from datetime import date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from demo.du_lieu_gia import LOAI_SU_KIEN
from server import tinh
from server.app import tao_app
from server.kho_gia import KhoGia
from tests.test_web import HTMX, vao

TRANG = ["/be", "/be/tuan", "/be/yeu-cau", "/be/luat"]
XIN = {"loai": "more_time", "phut": 30, "ly_do": "Em vẽ nốt tranh"}


@pytest.fixture
def app():
    return tao_app(KhoGia(date(2026, 12, 24)))


@pytest.fixture
def me(app):
    return vao(app, "me.lan@example.com")


@pytest.fixture
def an(app):
    return vao(app, "be.an@example.com")


@pytest.fixture
def binh(app):
    return vao(app, "be.binh@example.com")


# ---------- quyền ----------
def test_trang_cua_be_chi_danh_cho_be(app, me, an):
    for duong in TRANG:
        assert an.get(duong).status_code == 200, duong
        assert me.get(duong).status_code == 403 and vao(app, "quan.tri@example.com").get(duong).status_code == 403
        assert TestClient(app).get(duong, follow_redirects=False).headers["location"] == "/dang-nhap"
    assert me.post("/be/yeu-cau", data=XIN).status_code == 403


def test_be_khong_thay_gi_cua_anh_em(an, binh):
    chu_an = "".join(an.get(d + duoi).text for d in TRANG for duoi in ("", "?con=2", "?child_id=2"))
    for cua_binh in ("Bình", "Laptop", "thu-vien-sach.example", "Muộn rồi, mai con chơi tiếp"):
        assert cua_binh not in chu_an
    assert "thu-vien-sach.example" in binh.get("/be").text


def test_be_va_me_thay_cung_so_lieu(me, an):
    bo_the = lambda html: re.findall(r"<dd>(.*?)</dd>|<text[^>]*>(.*?)</text>|<b>([^<]*(?:phút|giờ|lượt))</b>", html)
    for ngay in ("", *(f"ngay=2026-12-{i}" for i in range(18, 25))):
        cua_me, cua_be = bo_the(me.get(f"/bao-cao?con=1&{ngay}").text), bo_the(an.get(f"/be/tuan?{ngay}").text)
        assert cua_be == cua_me and len(cua_me) >= 3  # ngày không dùng máy chỉ có ba số
    assert an.get("/be/tuan?ngay=2026-11-01").status_code == 404
    assert "1 giờ 5 phút" in an.get("/be").text and "1 giờ 5 phút" in me.get("/tong-quan").text


# ---------- trạng thái ----------
def test_loi_noi_theo_trang_thai(app, me, an):
    kho = app.state.kho
    assert "Em còn 25 phút" in an.get("/be").text
    me.post("/con/1/lenh/khoa")
    assert "Mẹ Lan đang khóa máy" in an.get("/be").text
    me.post("/con/1/lenh/mo-khoa")
    kho.luat(1)["quota_weekday"] = 30
    assert "Em đã dùng hết giờ hôm nay" in an.get("/be").text
    kho.luat(1)["schedule"] = ["0" * 48] * 7
    assert "Bây giờ là giờ nghỉ máy" in an.get("/be").text


def test_be_moi_chua_co_may_van_xem_duoc(app, me):
    me.post("/con-va-may", data={"ten": "Chi", "tuoi": 6, "hinh": "tho", "email": "be.chi@example.com",
                                 "mat_khau": "x" * 10, "nhap_lai": "x" * 10})
    chi = vao(app, "be.chi@example.com")
    assert [chi.get(d).status_code for d in TRANG] == [200] * 4
    assert "chưa được ghép" in chi.get("/be").text
    assert chi.post("/be/yeu-cau", data=XIN).status_code == 400


# ---------- luật và lịch sử ----------
def test_be_thay_luat_moi_va_ai_da_doi(me, an, binh):
    lich = ["1" * 48] * 7
    me.post("/con/1/gio-dung", data={"thuong": 45, "cuoi_tuan": 120, "lich": lich})
    chu = an.get("/be/luat").text
    assert "45 phút" in chu and "cả ngày" in chu and "Mẹ Lan" in chu and "192.168.1.20" in chu
    assert "tongdai111.vn" in chu
    assert "thứ Hai cả ngày" not in binh.get("/be/luat").text


def test_be_khong_doi_duoc_luat(app, an):
    truoc = repr(app.state.kho.d)
    for duong in ("/con/1/gio-dung", "/con/1/web", "/con/1/app", "/con/1/nhom", "/con/1/lenh/cong-gio", "/yeu-cau/5"):
        r = an.post(duong, data={"thuong": 900, "cuoi_tuan": 900, "lich": ["1" * 48] * 7, "muc": "a.example", "cho": "true",
                                 "quyet_dinh": "dong_y"})
        assert r.status_code == 403
    assert repr(app.state.kho.d) == truoc


def test_ly_do_chan(app):
    luat = app.state.kho.luat(1)
    assert tinh.ly_do_chan(luat, "Discord") == "thuộc nhóm Mạng xã hội"
    assert tinh.ly_do_chan(luat, "Roblox") == "ba mẹ chặn riêng ứng dụng này"
    assert tinh.ly_do_chan(luat, "m.tiktok.com") == "ba mẹ chặn riêng trang này"
    assert tinh.ly_do_chan(luat, "Minecraft") is None and tinh.ly_do_chan(luat, "khongtiktok.com") is None


# ---------- yêu cầu ----------
def test_xin_gio_mot_vong_day_du(app, me, an):
    kho = app.state.kho
    assert "Đang đợi" in an.get("/be").text
    r = an.post("/be/yeu-cau", data=XIN)
    assert r.status_code == 400 and "Em đã xin rồi" in r.text  # dữ liệu giả có sẵn một yêu cầu đang chờ
    me.post("/yeu-cau/5", data={"quyet_dinh": "tu_choi", "loi_nhan": "Ăn cơm đã nhé"})
    assert "Ăn cơm đã nhé" in an.get("/be/yeu-cau").text

    assert "Đã gửi cho Mẹ Lan" in an.post("/be/yeu-cau", data=XIN).text
    y, e = kho.d["requests"][-1], kho.d["events"][-1]
    assert (y["child_id"], y["minutes"], y["status"]) == (1, 30, "pending")
    assert set(e) == set(kho.d["events"][0]) and e["type"] == "unlock_request" and e["type"] in LOAI_SU_KIEN
    assert "Em vẽ nốt tranh" in me.get("/yeu-cau").text
    assert "Em còn 25 phút" in an.get("/be").text  # xin chưa phải là được
    me.post(f"/yeu-cau/{y['id']}", data={"quyet_dinh": "dong_y", "phut": 15})
    assert "Em còn 40 phút" in an.get("/be").text and "Được thêm 15 phút" in an.get("/be/yeu-cau").text


@pytest.mark.parametrize("sai", [{"phut": 600}, {"phut": -15}, {"ly_do": "  "}, {"ly_do": "", "san": "tự chế"}])
def test_xin_gio_sai_thi_khong_gui(app, me, an, sai):
    me.post("/yeu-cau/5", data={"quyet_dinh": "tu_choi"})
    truoc = repr(app.state.kho.d)
    assert an.post("/be/yeu-cau", data={**XIN, **sai}).status_code == 400
    assert repr(app.state.kho.d) == truoc


def test_loi_thi_giu_chu_be_da_go(me, an):
    me.post("/yeu-cau/5", data={"quyet_dinh": "tu_choi"})
    r = an.post("/be/yeu-cau", data={**XIN, "phut": 600, "ly_do": "Em <b>vẽ</b> nốt"})
    assert "Em &lt;b&gt;vẽ&lt;/b&gt; nốt" in r.text and "<b>vẽ</b>" not in r.text


def test_bao_chan_nham_ca_trang_va_ung_dung(app, me, binh):
    kho = app.state.kho
    bao = lambda ten: binh.post("/be/yeu-cau", data={"loai": "wrong_block", "ve_cai_gi": ten, "ly_do": "Để học"})
    assert bao("wikipedia.org").status_code == 400          # không hề bị chặn
    assert bao("thu-vien-sach.example").status_code == 400  # đã báo, đang chờ
    for ten in ("Roblox", "facebook.com"):
        assert "Đã gửi" in bao(ten).text
        me.post(f"/yeu-cau/{kho.d['requests'][-1]['id']}", data={"quyet_dinh": "dong_y"})
        assert tinh.ly_do_chan(kho.luat(2), ten) is None
        assert bao(ten).status_code == 400
    assert tinh.ly_do_chan(kho.luat(1), "Roblox")  # luật của An không đổi theo


# ---------- mở web từ khay (G5) ----------
def test_bam_khay_khi_chua_ai_dang_nhap(app):
    c = TestClient(app)
    assert "Chào An!" in c.get("/gia/bam-khay/1").text


def test_ve_khay_dung_mot_lan_va_het_han(app):
    kho = app.state.kho
    ve = kho.tao_ve_khay(1)
    assert ve not in repr(kho.ve_khay)  # chỉ giữ bản băm
    assert "Chào An!" in TestClient(app).get(f"/tu-khay?vao={ve}").text
    assert TestClient(app).get(f"/tu-khay?vao={ve}").status_code == 400
    assert TestClient(app).get("/tu-khay").status_code == 400
    cu = kho.tao_ve_khay(1)
    for k, (id_, _) in list(kho.ve_khay.items()):
        kho.ve_khay[k] = (id_, datetime.now() - timedelta(seconds=1))
    assert TestClient(app).get(f"/tu-khay?vao={cu}").status_code == 400
    assert TestClient(app).get("/gia/bam-khay/99").status_code == 404


def test_bam_khay_luc_me_dang_dang_nhap_thi_hoi_truoc(app, me):
    r = me.get("/gia/bam-khay/1")
    assert "Mẹ Lan đang đăng nhập ở đây" in r.text and "vao=" not in str(r.url)
    assert 'href="/tong-quan"' not in r.text and 'href="/"' not in r.text  # không mời bé bấm vào trang của mẹ
    assert me.get("/tong-quan").status_code == 200  # chưa bấm thì phiên của mẹ còn nguyên
    phien_me = me.cookies["ogk_phien"]
    assert "Chào An!" in me.post("/doi-tai-khoan").text
    assert me.get("/tong-quan").status_code == 403
    cu = TestClient(app, cookies={"ogk_phien": phien_me}, follow_redirects=False)
    assert cu.get("/tong-quan").headers["location"] == "/dang-nhap"  # phiên của mẹ đã hủy ở server


def test_doi_tai_khoan_khong_qua_khay_thi_khong_duoc(me):
    me.post("/doi-tai-khoan")
    assert me.get("/tong-quan").status_code == 200


def test_tu_cap_nhat_khong_nuot_loi_bao(app, me, an):
    me.post("/yeu-cau/5", data={"quyet_dinh": "tu_choi"})
    an.post("/be/yeu-cau", data=XIN, follow_redirects=False)
    an.get("/be/yeu-cau", headers=HTMX)
    assert "Đã gửi cho Mẹ Lan" in an.get("/be/yeu-cau").text
