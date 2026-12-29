import re

from tests.ho_tro import Khach, vao

HTMX = {"HX-Request": "true"}


def test_moi_trang_mo_duoc_va_gia_dinh_mau_ghi_ro_du_lieu_gia(app, me):
    for duong in ("/tong-quan", "/yeu-cau", "/reports", "/gio-dung", "/ung-dung", "/con-va-may", "/audit", "/muc-khac"):
        r = me.get(duong)
        assert r.status_code == 200 and "Dữ liệu mẫu" in r.text, duong
    for duong in ("/auth/login", "/auth/register"):
        r = Khach(app).get(duong)
        assert r.status_code == 200 and "Dữ liệu mẫu" not in r.text  # chưa đăng nhập thì không có số liệu nào


def test_khong_tai_gi_tu_ben_ngoai(app, me):
    for trang in (me.get("/tong-quan"), Khach(app).get("/auth/login")):
        assert not re.search(r'(src|href)="(https?:)?//', trang.text)
        assert "default-src 'self'" in trang.headers["content-security-policy"]


def test_chua_dang_nhap_thi_ve_trang_dang_nhap(app):
    c = Khach(app, follow_redirects=False)
    assert c.get("/tong-quan").headers["location"] == "/auth/login"
    assert c.post("/commands/1/khoa", headers=HTMX).headers["hx-redirect"] == "/auth/login"


def test_be_khong_vao_duoc_trang_va_lenh_cua_phu_huynh(app):
    c = vao(app, "be.an@example.com")
    assert c.get("/tong-quan").status_code == 403
    assert c.post("/commands/1/cong-gio").status_code == 403
    assert c.post("/yeu-cau/5", data={"quyet_dinh": "dong_y"}).status_code == 403


def test_phu_huynh_khac_khong_dung_duoc_vao_con_cua_me_lan(app):
    c = Khach(app)
    r = c.post("/auth/register", data={"ten": "Bố Nam", "email": "bo.nam@example.com", "mat_khau": "x" * 10, "nhap_lai": "x" * 10})
    assert "Mã khôi phục của bạn" in r.text
    trang = c.get("/tong-quan").text
    assert "Chưa có con nào" in trang and "Dữ liệu mẫu" not in trang  # gia đình thật, số liệu thật
    assert c.post("/commands/1/khoa").status_code == 404
    assert c.post("/yeu-cau/5", data={"quyet_dinh": "dong_y"}).status_code == 404


def test_dang_ky_bao_loi(app):
    dung = {"ten": "Bố Nam", "email": "bo.nam@example.com", "mat_khau": "x" * 10, "nhap_lai": "x" * 10}
    for sai in ({"mat_khau": "ngan", "nhap_lai": "ngan"}, {"nhap_lai": "khac"}, {"email": "me.lan@example.com"}, {"ten": " "}):
        assert Khach(app).post("/auth/register", data={**dung, **sai}).status_code == 400


def test_cong_gio_khoa_va_mo_khoa(me):
    assert "Còn 25 phút" in me.get("/tong-quan").text
    r = me.post("/commands/1/cong-gio", headers=HTMX).text
    assert "Còn 40 phút" in r and "<html" not in r
    assert "Đang khóa" in me.post("/commands/1/khoa", headers=HTMX).text
    assert "vẫn đang khóa" in me.post("/commands/1/cong-gio", headers=HTMX).text
    assert "Còn 55 phút" in me.post("/commands/1/mo-khoa", headers=HTMX).text


def test_bot_gio(me, an, kho):
    bam = lambda lenh: me.post(f"/commands/1/{lenh}", headers=HTMX).text
    r = bam("bot-gio")
    assert "Còn 10 phút" in r and "Đã bớt 15 phút" in r and "đã bớt 15 phút" in r
    assert "Mẹ Lan đã bớt 15 phút" in an.get("/be").text and "Bị bớt 15 phút" in an.get("/be/tuan").text and "Bớt 15 phút" in me.get("/audit").text
    assert "Đã bớt 9 phút" in bam("bot-gio") and "Còn 1 phút" in me.get("/tong-quan").text  # chừa một phút để lưu bài
    assert "không còn phút nào để bớt" in bam("bot-gio")
    bam("cong-gio")
    assert "Còn 16 phút" in me.get("/tong-quan").text


def test_bot_gio_go_luon_gio_nghi_da_lui(me, kho, dong_ho):
    """Mẹ lỡ bấm +15 lúc sắp tới giờ nghỉ rồi bớt lại: giờ nghỉ phải về như cũ, cả trên web lẫn máy của bé."""
    dong_ho.them(minutes=50)  # 20:20, giờ nghỉ 20:30
    truoc = kho.tinh_hinh(1, 1)
    me.post("/commands/1/cong-gio")
    assert kho.tinh_hinh(1, 1)["moc_lich"] > truoc["moc_lich"]
    dong_ho.them(seconds=5)
    me.post("/commands/1/bot-gio")
    sau = kho.tinh_hinh(1, 1)
    assert (sau["moc_lich"], sau["con_lai"], sau["cong_them"]) == (truoc["moc_lich"], truoc["con_lai"], 0)


def test_dong_y_hai_lan_chi_cong_gio_mot_lan(me):
    assert "Đã trả lời con" in me.post("/yeu-cau/5", data={"quyet_dinh": "dong_y", "phut": 30, "tu": "tong-quan"}, headers=HTMX).text
    for _ in range(2):
        me.post("/yeu-cau/5", data={"quyet_dinh": "dong_y", "phut": 30}, headers=HTMX)
    assert "Còn 55 phút" in me.get("/tong-quan").text


def test_loi_nhan_khong_chen_duoc_ma(me):
    r = me.post("/yeu-cau/5", data={"quyet_dinh": "tu_choi", "loi_nhan": "<script>1</script>"}, headers=HTMX).text
    assert "<script>" not in r and "&lt;script&gt;" in r


def test_dang_xuat_huy_phien_o_server(me):
    cu = me.cookies["__Host-ogk_phien"]
    me.post("/auth/logout")
    me.cookies.set("__Host-ogk_phien", cu)
    assert me.get("/tong-quan", follow_redirects=False).status_code == 303


def test_go_sai_dia_chi_thi_thay_trang_tieng_viet(app, me):
    from fastapi.testclient import TestClient
    for khach in (me, TestClient(app, base_url="https://127.0.0.1:8443")):
        r = khach.get("/khong-co-trang")
        assert r.status_code == 404 and "Không có trang này." in r.text and "<html" in r.text
    assert me.get("/commands/1/khoa").status_code == 404  # tải lại một địa chỉ chỉ dành để gửi
    assert me.get("/api/khong-co").json() and me.get("/static/khong-co.css").status_code == 404


def test_trang_cua_me_tu_cap_nhat(me):
    """Con xin giờ mà mẹ đang mở sẵn trang thì phải tự hiện. Nút bấm bên trong không được thừa hưởng cách lấy số mới."""
    for duong, khung in (("/tong-quan", "cac-con"), ("/yeu-cau", "ds-yeu-cau")):
        the = re.search(f'<div [^>]*id="{khung}"[^>]*>', me.get(duong).text).group()
        for can in (f'hx-get="{duong}', f'hx-select="#{khung}"', "every 15s", 'hx-disinherit="*"', 'hx-select-oob="#so-cho'):
            assert can in the, (duong, can)
