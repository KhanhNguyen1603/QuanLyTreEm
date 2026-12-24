import re

from tests.ho_tro import Khach, vao

HTMX = {"HX-Request": "true"}


def test_moi_trang_mo_duoc_va_gia_dinh_mau_ghi_ro_du_lieu_gia(app, me):
    for duong in ("/tong-quan", "/yeu-cau", "/bao-cao", "/gio-dung", "/ung-dung", "/con-va-may", "/lich-su", "/muc-khac"):
        r = me.get(duong)
        assert r.status_code == 200 and "DỮ LIỆU GIẢ" in r.text, duong
    for duong in ("/dang-nhap", "/dang-ky"):
        r = Khach(app).get(duong)
        assert r.status_code == 200 and "DỮ LIỆU GIẢ" not in r.text  # chưa đăng nhập thì không có số liệu nào


def test_khong_tai_gi_tu_ben_ngoai(app, me):
    for trang in (me.get("/tong-quan"), Khach(app).get("/dang-nhap")):
        assert not re.search(r'(src|href)="(https?:)?//', trang.text)
        assert "default-src 'self'" in trang.headers["content-security-policy"]


def test_chua_dang_nhap_thi_ve_trang_dang_nhap(app):
    c = Khach(app, follow_redirects=False)
    assert c.get("/tong-quan").headers["location"] == "/dang-nhap"
    assert c.post("/con/1/lenh/khoa", headers=HTMX).headers["hx-redirect"] == "/dang-nhap"


def test_be_khong_vao_duoc_trang_va_lenh_cua_phu_huynh(app):
    c = vao(app, "be.an@example.com")
    assert c.get("/tong-quan").status_code == 403
    assert c.post("/con/1/lenh/cong-gio").status_code == 403
    assert c.post("/yeu-cau/5", data={"quyet_dinh": "dong_y"}).status_code == 403


def test_phu_huynh_khac_khong_dung_duoc_vao_con_cua_me_lan(app):
    c = Khach(app)
    r = c.post("/dang-ky", data={"ten": "Bố Nam", "email": "bo.nam@example.com", "mat_khau": "x" * 10, "nhap_lai": "x" * 10})
    assert "Mã khôi phục của bạn" in r.text
    trang = c.get("/tong-quan").text
    assert "Chưa có con nào" in trang and "DỮ LIỆU GIẢ" not in trang  # gia đình thật, số liệu thật
    assert c.post("/con/1/lenh/khoa").status_code == 404
    assert c.post("/yeu-cau/5", data={"quyet_dinh": "dong_y"}).status_code == 404


def test_dang_ky_bao_loi(app):
    dung = {"ten": "Bố Nam", "email": "bo.nam@example.com", "mat_khau": "x" * 10, "nhap_lai": "x" * 10}
    for sai in ({"mat_khau": "ngan", "nhap_lai": "ngan"}, {"nhap_lai": "khac"}, {"email": "me.lan@example.com"}, {"ten": " "}):
        assert Khach(app).post("/dang-ky", data={**dung, **sai}).status_code == 400


def test_cong_gio_khoa_va_mo_khoa(me):
    assert "Còn 25 phút" in me.get("/tong-quan").text
    r = me.post("/con/1/lenh/cong-gio", headers=HTMX).text
    assert "Còn 40 phút" in r and "<html" not in r
    assert "Đang khóa" in me.post("/con/1/lenh/khoa", headers=HTMX).text
    assert "vẫn đang khóa" in me.post("/con/1/lenh/cong-gio", headers=HTMX).text
    assert "Còn 55 phút" in me.post("/con/1/lenh/mo-khoa", headers=HTMX).text


def test_dong_y_hai_lan_chi_cong_gio_mot_lan(me):
    assert "Đã trả lời con" in me.post("/yeu-cau/5", data={"quyet_dinh": "dong_y", "phut": 30, "tu": "tong-quan"}, headers=HTMX).text
    for _ in range(2):
        me.post("/yeu-cau/5", data={"quyet_dinh": "dong_y", "phut": 30}, headers=HTMX)
    assert "Còn 55 phút" in me.get("/tong-quan").text


def test_loi_nhan_khong_chen_duoc_ma(me):
    r = me.post("/yeu-cau/5", data={"quyet_dinh": "tu_choi", "loi_nhan": "<script>1</script>"}, headers=HTMX).text
    assert "<script>" not in r and "&lt;script&gt;" in r


def test_dang_xuat_huy_phien_o_server(me):
    cu = me.cookies["ogk_phien"]
    me.post("/dang-xuat")
    me.cookies.set("ogk_phien", cu)
    assert me.get("/tong-quan", follow_redirects=False).status_code == 303
