import re
from datetime import date

import pytest

from server import tinh
from server.chung import DuLieuSai, sach_ten_mien
from tests.ho_tro import MAT_KHAU, Khach, cac_dong, chup, vao
from tests.test_web import HTMX

MK = {"mat_khau": "x" * 10, "nhap_lai": "x" * 10}


@pytest.fixture
def nguoi_la(app):
    return vao(app, "ba.minh@example.com")


# ---------- quyền ----------
DOC = ["/reports?con=1", "/gio-dung?con=1", "/ung-dung?con=1", "/audit?con=1"]
GHI = [
    ("/con/1/gio-dung", {"thuong": 0, "cuoi_tuan": 0, "lich": ["0" * 48] * 7}),
    ("/con/1/nhom", {"muc": "tro_choi", "cho": "false"}), ("/con/1/web", {"muc": "a.example", "cho": "false"}),
    ("/con/1/web/bo", {"muc": "tiktok.com"}), ("/con-va-may/1/ghep-may", {}),
    ("/con-va-may/1/mat-khau", {"mat_khau": MAT_KHAU, "moi": "x" * 10, "nhap_lai": "x" * 10}),
    ("/con-va-may/1/xoa-du-lieu", {"mat_khau": MAT_KHAU}), ("/may/1/go", {"mat_khau": MAT_KHAU}),
]


def test_phu_huynh_khac_khong_doc_khong_ghi_duoc(app, nguoi_la):
    truoc = chup(app.state.kho)
    assert [nguoi_la.get(d).status_code for d in DOC] == [404] * len(DOC)
    assert [nguoi_la.post(d, data=x).status_code for d, x in GHI] == [404] * len(GHI)
    assert chup(app.state.kho) == truoc


def test_be_va_admin_khong_vao_duoc_trang_phu_huynh(app):
    truoc = chup(app.state.kho)
    for email in ("be.an@example.com", "quan.tri@example.com"):
        c = vao(app, email)
        assert {c.get(d).status_code for d in DOC + ["/tong-quan", "/yeu-cau", "/con-va-may"]} == {403}
        assert {c.post(d, data=x).status_code for d, x in GHI} == {403}
    assert chup(app.state.kho) == truoc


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
    assert me.get("/tong-quan", follow_redirects=False).headers["location"] == "/auth/login"
    assert me.post("/auth/login", data={"email": "me.lan@example.com", "mat_khau": MAT_KHAU}).status_code == 403


# ---------- mã khôi phục ----------
def lay_ma(html):
    return "-".join(re.findall(r"<span>([A-Z0-9]{4})</span>", html))


def test_ma_khoi_phuc_hien_mot_lan_dung_mot_lan(app):
    c = Khach(app)
    ma = lay_ma(c.post("/auth/register", data={"ten": "Bố Nam", "email": "bo.nam@example.com", **MK}).text)
    assert len(ma) == 19
    assert ma not in c.get("/auth/recovery-code").text
    assert ma.replace("-", "") not in str(chup(app.state.kho)) and ma not in str(chup(app.state.kho))  # chỉ lưu dấu vân

    khac = Khach(app)
    dung = {"email": "bo.nam@example.com", "ma": ma.lower(), **MK}
    assert khac.post("/auth/forgot", data={**dung, "ma": "AAAA-AAAA-AAAA-AAAA"}).status_code == 400
    assert khac.post("/auth/forgot", data={**dung, "nhap_lai": "khac"}).status_code == 400
    ma_moi = lay_ma(khac.post("/auth/forgot", data=dung).text)
    assert ma_moi and ma_moi != ma
    assert c.get("/tong-quan", follow_redirects=False).status_code == 303  # phiên cũ bị đăng xuất
    assert Khach(app).post("/auth/forgot", data=dung).status_code == 400  # mã cũ hết dùng


def test_chua_co_ma_thi_khong_dat_lai_duoc(app):
    for ma in ("", "-"):
        for email in ("me.lan@example.com", "be.an@example.com", "khong.co@example.com"):
            assert Khach(app).post("/auth/forgot", data={"email": email, "ma": ma, **MK}).status_code == 400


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
        assert me.get(f"/reports?con=1&ngay=2026-12-{i}").status_code == 200
    assert me.get("/reports?ngay=2026-11-01").status_code == 404


# ---------- luật ----------
def test_luu_gio_dung_tang_phien_ban_va_ghi_nhat_ky(kho, me):
    truoc, so_dong = kho.luat(1), len(cac_dong(kho, "audit"))
    lich = ["1" * 48] + truoc["schedule"][1:]
    r = me.post("/con/1/gio-dung", data={"thuong": 45, "cuoi_tuan": 120, "lich": lich})
    assert "Đã lưu" in r.text and "Đã lưu" not in me.get("/gio-dung").text  # lời báo chỉ hiện một lần
    luat = kho.luat(1)
    assert (luat["quota_weekday"], luat["schedule"], luat["version"]) == (45, lich, truoc["version"] + 2)
    assert len(cac_dong(kho, "audit")) == so_dong + 2
    assert "thứ Hai cả ngày" in me.get("/audit").text


@pytest.mark.parametrize("sai", [{"thuong": -1}, {"cuoi_tuan": 1441}, {"lich": ["1" * 48] * 6}, {"lich": ["2" * 48] * 7}])
def test_gio_dung_sai_thi_khong_luu(kho, me, sai):
    truoc = chup(kho)
    me.post("/con/1/gio-dung", data={"thuong": 90, "cuoi_tuan": 120, "lich": ["1" * 48] * 7, **sai})
    assert chup(kho) == truoc


def test_chu_lich():
    assert [tinh.chu_lich(s) for s in ("0" * 48, "1" * 48, "0" * 34 + "1" * 7 + "0" * 7, "1" + "0" * 46 + "1")] == [
        "khóa cả ngày", "cả ngày", "17:00–20:30", "00:00–00:30, 23:30–24:00"]


def test_ten_mien_chi_giu_ten_trang():
    assert sach_ten_mien(" https://www.Tro-Choi.example/xem?id=1 ") == "tro-choi.example"
    for sai in ("", "abc", "a b.example", "<script>.example", "1.2.3.4"):
        with pytest.raises(DuLieuSai):
            sach_ten_mien(sai)


def test_khong_chan_duoc_trang_luon_mo(app, me):
    for ten in ("tongdai111.vn", "www.tongdai111.vn", "hcm.edu.vn", "truong-cua-con.hcm.edu.vn"):
        assert "luôn được mở" in me.post("/con/1/web", data={"muc": ten, "cho": "false"}).text
    assert not any("111" in d["domain"] for d in app.state.kho.luat(1)["domains"])


def test_cong_tac(app, me):
    trang_thai = lambda con: next(a for a in app.state.kho.luat(con)["apps"] if a["name"] == "Minecraft")
    app_ = trang_thai(1)
    r = me.post("/con/1/app", data={"muc": app_["sha256"], "cho": "false"}, headers=HTMX)
    assert trang_thai(1)["action"] == "block" and "<html" not in r.text
    assert trang_thai(2)["action"] == "allow"  # luật của Bình không bị đổi theo
    assert me.post("/con/1/nhom", data={"muc": "chua_phan_loai", "cho": "true"}).status_code == 404  # chưa phân loại thì không có nút (Q11)


# ---------- con và máy ----------
def test_them_con_roi_con_dang_nhap_duoc(app, me):
    con = {"ten": "Chi", "tuoi": 6, "hinh": "tho", "email": "be.chi@example.com", **MK}
    for tuoi in (2, 16, 25):  # trẻ em là người dưới 16 tuổi
        assert me.post("/con-va-may", data={**con, "tuoi": tuoi}).status_code == 400
    assert me.post("/con-va-may", data={**con, "email": "be.an@example.com"}).status_code == 400
    assert "Đã thêm Chi" in me.post("/con-va-may", data=con).text
    for duong in ("/tong-quan", "/reports?con=3", "/gio-dung?con=3", "/ung-dung?con=3"):
        assert me.get(duong).status_code == 200
    assert vao(app, "be.chi@example.com", MK["mat_khau"]).get("/tong-quan").status_code == 403


def test_viec_nguy_hiem_phai_go_lai_mat_khau(app, me):
    truoc = chup(app.state.kho)
    for duong, x in GHI[-3:]:
        assert "Bạn cần gõ mật khẩu" in me.post(duong, data={**x, "mat_khau": ""}).text
    assert chup(app.state.kho) == truoc


def test_go_may(kho, me):
    me.post("/may/3/go", data={"mat_khau": MAT_KHAU})
    assert [m["id"] for x in (1, 2) for m in kho.may_cua_con(x)] == [1, 2]
    (may,) = cac_dong(kho, "devices", id=3)
    assert may["revoked_at"] and may["secret_hash"] and not may["name"]  # còn dấu vân để từ chối máy đã gỡ
    assert "Máy bàn phòng khách" in me.get("/audit?con=2").text


def test_ma_ghep_8_ky_tu_han_10_phut(kho, me):
    for _ in range(2):
        r = me.post("/con-va-may/1/ghep-may")
    ma = "".join(re.search(r'class="ma"><span>(\w{4})</span><span>(\w{4})</span>', r.text).groups())
    (dong,) = cac_dong(kho, "enrollments")  # tạo mã mới thì mã cũ của bé đó bị bỏ
    assert re.fullmatch("[A-HJ-NP-Z2-9]{8}", ma) and dong["expires_at"][11:16] == "19:40" and ma not in str(dong)


def test_web_khong_hien_chu_cho_chot(me, an):
    for khach, duong, chu in ((me, "/ung-dung?con=1", "Cho qua, có ghi lại"), (an, "/be/luat", "Được dùng, có ghi lại")):
        trang = khach.get(duong).text
        assert chu in trang and "chốt" not in trang.lower()
