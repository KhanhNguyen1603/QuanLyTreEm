import re
from datetime import date

import pytest
from fastapi.testclient import TestClient

from server import tinh
from server.app import tao_app
from server.kho_gia import DuLieuSai, KhoGia, sach_ten_mien
from tests.test_web import HTMX, vao

MK = {"mat_khau": "x" * 10, "nhap_lai": "x" * 10}


@pytest.fixture
def app():
    return tao_app(KhoGia(date(2026, 12, 24)))


@pytest.fixture
def me(app):
    return vao(app, "me.lan@example.com")


@pytest.fixture
def nguoi_la(app):
    return vao(app, "ba.minh@example.com")


# ---------- quyền ----------
DOC = ["/bao-cao?con=1", "/gio-dung?con=1", "/ung-dung?con=1", "/lich-su?con=1"]
GHI = [
    ("/con/1/gio-dung", {"thuong": 0, "cuoi_tuan": 0, "lich": ["0" * 48] * 7}),
    ("/con/1/nhom", {"muc": "tro_choi", "cho": "false"}), ("/con/1/web", {"muc": "a.example", "cho": "false"}),
    ("/con/1/web/bo", {"muc": "tiktok.com"}), ("/con-va-may/1/ghep-may", {}),
    ("/con-va-may/1/mat-khau", {"mat_khau": "x", "moi": "x" * 10, "nhap_lai": "x" * 10}),
    ("/con-va-may/1/xoa-du-lieu", {"mat_khau": "x"}), ("/may/1/go", {"mat_khau": "x"}),
]


def test_phu_huynh_khac_khong_doc_khong_ghi_duoc(app, nguoi_la):
    truoc = repr(app.state.kho.d)
    assert [nguoi_la.get(d).status_code for d in DOC] == [404] * len(DOC)
    assert [nguoi_la.post(d, data=x).status_code for d, x in GHI] == [404] * len(GHI)
    assert repr(app.state.kho.d) == truoc


def test_be_va_admin_khong_vao_duoc_trang_phu_huynh(app):
    truoc = repr(app.state.kho.d)
    for email in ("be.an@example.com", "quan.tri@example.com"):
        c = vao(app, email)
        assert {c.get(d).status_code for d in DOC + ["/tong-quan", "/yeu-cau", "/con-va-may"]} == {403}
        assert {c.post(d, data=x).status_code for d, x in GHI} == {403}
    assert repr(app.state.kho.d) == truoc


def test_admin_khong_thay_gi_cua_tre(app, me):
    ad = vao(app, "quan.tri@example.com")
    for duong in ("/quan-tri", "/quan-tri/nhat-ky"):
        chu = ad.get(duong).text
        assert "example.com" in chu
        for bi_mat in ("be.an@", "be.binh@", "Bình", "Máy tính của An", "Minecraft"):
            assert bi_mat not in chu
    assert me.get("/quan-tri").status_code == 403
    assert ad.post("/quan-tri/2/khoa").status_code == 404  # tài khoản của bé, không phải của phụ huynh


def test_admin_khoa_thi_phu_huynh_bi_day_ra(app, me):
    vao(app, "quan.tri@example.com").post("/quan-tri/1/khoa")
    assert me.get("/tong-quan", follow_redirects=False).headers["location"] == "/dang-nhap"
    assert me.post("/dang-nhap", data={"email": "me.lan@example.com", "mat_khau": "x"}).status_code == 403


# ---------- mã khôi phục ----------
def lay_ma(html):
    return "-".join(re.findall(r"<span>([A-Z0-9]{4})</span>", html))


def test_ma_khoi_phuc_hien_mot_lan_dung_mot_lan(app):
    c = TestClient(app)
    ma = lay_ma(c.post("/dang-ky", data={"ten": "Bố Nam", "email": "bo.nam@example.com", **MK}).text)
    assert len(ma) == 19
    assert ma not in c.get("/ma-khoi-phuc").text
    assert ma.replace("-", "") not in repr(app.state.kho.d) and ma not in repr(app.state.kho.d)  # chỉ lưu bản băm

    khac = TestClient(app)
    dung = {"email": "bo.nam@example.com", "ma": ma.lower(), **MK}
    assert khac.post("/quen-mat-khau", data={**dung, "ma": "AAAA-AAAA-AAAA-AAAA"}).status_code == 400
    assert khac.post("/quen-mat-khau", data={**dung, "nhap_lai": "khac"}).status_code == 400
    ma_moi = lay_ma(khac.post("/quen-mat-khau", data=dung).text)
    assert ma_moi and ma_moi != ma
    assert c.get("/tong-quan", follow_redirects=False).status_code == 303  # phiên cũ bị đăng xuất
    assert TestClient(app).post("/quen-mat-khau", data=dung).status_code == 400  # mã cũ hết dùng


def test_chua_co_ma_thi_khong_dat_lai_duoc(app):
    for ma in ("", "-"):
        for email in ("me.lan@example.com", "be.an@example.com", "khong.co@example.com"):
            assert TestClient(app).post("/quen-mat-khau", data={"email": email, "ma": ma, **MK}).status_code == 400


# ---------- báo cáo ----------
def test_so_lieu_bao_cao_khop_nhau(app):
    b = app.state.kho.bao_cao(1, 2)
    assert b["tong"] == sum(t["phut"] for t in b["tuan"])
    for t in b["tuan"]:
        ngay = app.state.kho.bao_cao(1, 2, t["ngay"])
        assert ngay["tong"] == t["phut"] and abs(sum(p for _, p in ngay["gio"]) - t["phut"]) <= 2


def test_luot_dung_vat_qua_hai_gio_duoc_chia_dung():
    ev = [{"ts": "2026-12-24T18:20:00+07:00", "child_id": 1, "type": "app_stop", "duration_sec": 1800, "subject": "a"}]
    gio = tinh.theo_gio(ev, 1, date(2026, 12, 24))
    assert (gio[17], gio[18], sum(gio)) == (10, 20, 30)


def test_bao_cao_mo_duoc_moi_ngay(me):
    for i in range(18, 25):
        assert me.get(f"/bao-cao?con=1&ngay=2026-12-{i}").status_code == 200
    assert me.get("/bao-cao?ngay=2026-11-01").status_code == 404


# ---------- luật ----------
def test_luu_gio_dung_tang_phien_ban_va_ghi_nhat_ky(app, me):
    kho = app.state.kho
    luat, so_dong = kho.luat(1), len(kho.d["audit"])
    phien_ban, lich = luat["version"], list(luat["schedule"])
    lich[0] = "1" * 48
    r = me.post("/con/1/gio-dung", data={"thuong": 45, "cuoi_tuan": 120, "lich": lich})
    assert "Đã lưu" in r.text and "Đã lưu" not in me.get("/gio-dung").text  # lời báo chỉ hiện một lần
    assert (luat["quota_weekday"], luat["schedule"][0], luat["version"]) == (45, "1" * 48, phien_ban + 2)
    assert len(kho.d["audit"]) == so_dong + 2
    assert "thứ Hai cả ngày" in me.get("/lich-su").text


@pytest.mark.parametrize("sai", [{"thuong": -1}, {"cuoi_tuan": 1441}, {"lich": ["1" * 48] * 6}, {"lich": ["2" * 48] * 7}])
def test_gio_dung_sai_thi_khong_luu(app, me, sai):
    truoc = repr(app.state.kho.luat(1))
    me.post("/con/1/gio-dung", data={"thuong": 90, "cuoi_tuan": 120, "lich": ["1" * 48] * 7, **sai})
    assert repr(app.state.kho.luat(1)) == truoc


def test_chu_lich():
    assert [tinh.chu_lich(s) for s in ("0" * 48, "1" * 48, "0" * 34 + "1" * 7 + "0" * 7, "1" + "0" * 46 + "1")] == [
        "khóa cả ngày", "cả ngày", "17:00–20:30", "00:00–00:30, 23:30–24:00"]


def test_ten_mien_chi_giu_ten_trang():
    assert sach_ten_mien(" https://www.Tro-Choi.example/xem?id=1 ") == "tro-choi.example"
    for sai in ("", "abc", "a b.example", "<script>.example", "1.2.3.4"):
        with pytest.raises(DuLieuSai):
            sach_ten_mien(sai)


def test_khong_chan_duoc_trang_luon_mo(app, me):
    for ten in ("tongdai111.vn", "www.tongdai111.vn", "truong-cua-con.example", "a.truong-cua-con.example"):
        assert "luôn được mở" in me.post("/con/1/web", data={"muc": ten, "cho": "false"}).text
    assert not any("111" in d["domain"] for d in app.state.kho.luat(1)["domains"])


def test_cong_tac(app, me):
    app_ = next(a for a in app.state.kho.luat(1)["apps"] if a["name"] == "Minecraft")
    r = me.post("/con/1/app", data={"muc": app_["sha256"], "cho": "false"}, headers=HTMX)
    assert app_["action"] == "block" and "<html" not in r.text
    assert app.state.kho.luat(2)["apps"][1]["action"] == "allow"  # luật của Bình không bị đổi theo
    assert me.post("/con/1/nhom", data={"muc": "chua_phan_loai", "cho": "true"}).status_code == 404  # chờ Q11


# ---------- con và máy ----------
def test_them_con_roi_con_dang_nhap_duoc(app, me):
    con = {"ten": "Chi", "tuoi": 6, "hinh": "tho", "email": "be.chi@example.com", **MK}
    assert me.post("/con-va-may", data={**con, "tuoi": 25}).status_code == 400
    assert me.post("/con-va-may", data={**con, "email": "be.an@example.com"}).status_code == 400
    assert "Đã thêm Chi" in me.post("/con-va-may", data=con).text
    for duong in ("/tong-quan", "/bao-cao?con=3", "/gio-dung?con=3", "/ung-dung?con=3"):
        assert me.get(duong).status_code == 200
    assert vao(app, "be.chi@example.com").get("/tong-quan").status_code == 403


def test_viec_nguy_hiem_phai_go_lai_mat_khau(app, me):
    truoc = repr(app.state.kho.d)
    for duong, x in GHI[-3:]:
        assert "Bạn cần gõ mật khẩu" in me.post(duong, data={**x, "mat_khau": ""}).text
    assert repr(app.state.kho.d) == truoc


def test_go_may_va_xoa_du_lieu(app, me):
    kho = app.state.kho
    me.post("/may/3/go", data={"mat_khau": "x"})
    assert [m["id"] for m in kho.d["devices"]] == [1, 2]
    me.post("/con-va-may/2/xoa-du-lieu", data={"mat_khau": "x"})
    assert {e["child_id"] for e in kho.d["events"]} == {1}
    assert me.get("/bao-cao?con=2").status_code == 200
    assert "xóa toàn bộ dữ liệu sử dụng" in me.get("/lich-su?con=2").text


def test_ma_ghep_8_ky_tu_han_10_phut(app, me):
    for _ in range(2):
        me.post("/con-va-may/1/ghep-may")
    (ma,) = app.state.kho.d["enrollments"]  # tạo mã mới thì mã cũ của bé đó bị bỏ
    assert re.fullmatch("[A-HJ-NP-Z2-9]{8}", ma["code"]) and ma["expires_at"][11:16] == "19:40"
