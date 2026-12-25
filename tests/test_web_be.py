import re

import pytest
from sqlalchemy import insert

from demo.du_lieu_gia import LOAI_SU_KIEN
from server import bang, mac_dinh, tinh
from server.app import GIAO_DIEN
from server.chung import KhongCo
from tests.ho_tro import Khach, cac_dong, chup, vao
from tests.test_web import HTMX

TRANG = ["/be", "/be/tuan", "/be/yeu-cau", "/be/luat"]
XIN = {"loai": "more_time", "phut": 30, "ly_do": "Em vẽ nốt tranh"}


# ---------- báo cáo dễ đọc ----------
def test_man_hinh_windows_gop_thanh_mot_dong(kho, me, an):
    """Bé 6 đến 11 tuổi không cần đọc "Application Frame Host"; số phút vẫn nằm trong tổng."""
    may = kho.may_cua_con(1)[0]["id"]
    with kho.ghi() as c:
        for ten, giay in (("Application Frame Host", 240), ("Windows Explorer", 180), ("Paint", 20)):
            c.execute(insert(bang.events).values(ts="2026-12-24T19:00:00+07:00", device_id=may, child_id=1, type="app_stop", subject=ten, duration_sec=giay, policy_id=kho.luat(1)["id"]))
    for trang in (an.get("/be").text, me.get("/reports?con=1").text):
        assert "Application Frame Host" not in trang and "7 phút" in trang and "màn hình Windows" in trang
    assert all(p for _, p, _ in kho.bao_cao(1, 1)["ung_dung"])


def test_trang_may_tu_goi_khong_ghi_la_be_mo(kho, me, an):
    may, truoc = kho.may_cua_con(1)[0]["id"], kho.bao_cao(1, 1)["so_lan_chan"]
    with kho.ghi() as c:
        for loai, ten in (("domain_query", "windowsupdate.com"), ("blocked_domain", "dns.google"), ("blocked_domain", "cloudflare-dns.com")):
            c.execute(insert(bang.events).values(ts="2026-12-24T19:00:00+07:00", device_id=may, child_id=1, type=loai, subject=ten, duration_sec=0, policy_id=kho.luat(1)["id"]))
    b = kho.bao_cao(1, 1)
    assert (b["mien_nen"], b["chan_nen"], b["so_lan_chan"]) == (1, 2, truoc)  # vẫn đếm, chỉ để riêng
    for trang in (an.get("/be").text, an.get("/be/tuan").text, an.get("/be/yeu-cau").text, me.get("/reports?con=1").text):
        assert "windowsupdate.com" not in trang and "dns.google" not in trang
    assert "1 lượt do Windows và trình duyệt tự gọi" in an.get("/be").text


def test_moi_hinh_deu_co_that_va_ten_la_thi_dung_chu_cai():
    hinh = {f"logo/{h}" for h in [*mac_dinh.LOGO_APP.values(), *mac_dinh.LOGO_WEB.values()]} | {f"nhom-{n}.svg" for n in tinh.TEN_NHOM} | {"web-khac.svg"}
    assert all((GIAO_DIEN / "static" / "hinh" / h).is_file() for h in hinh)
    assert mac_dinh.hinh_app("Phần mềm lạ", "chua_phan_loai") is None and mac_dinh.hinh_app("Trò lạ", "tro_choi") == "nhom-tro_choi.svg"
    assert mac_dinh.hinh_web("trang-la.example", "chua_phan_loai") == "web-khac.svg"
    assert mac_dinh.hinh_app("Krita 5.2.6", "giai_tri") == "logo/krita.svg" and mac_dinh.hinh_app("7-Zip", "giao_duc") == "logo/7zip.svg"  # tên kèm phiên bản


# ---------- quyền ----------
def test_trang_cua_be_chi_danh_cho_be(app, me, an):
    for duong in TRANG:
        assert an.get(duong).status_code == 200, duong
        assert me.get(duong).status_code == 403 and vao(app, "quan.tri@example.com").get(duong).status_code == 403
        assert Khach(app).get(duong, follow_redirects=False).headers["location"] == "/auth/login"
    assert me.post("/be/yeu-cau", data=XIN).status_code == 403


def test_be_khong_thay_gi_cua_anh_em(an, binh):
    chu_an = "".join(an.get(d + duoi).text for d in TRANG for duoi in ("", "?con=2", "?child_id=2"))
    for cua_binh in ("Bình", "Laptop", "kimdong.com.vn", "Muộn rồi, mai con chơi tiếp"):
        assert cua_binh not in chu_an
    assert "kimdong.com.vn" in binh.get("/be").text


def test_be_va_me_thay_cung_so_lieu(me, an):
    bo_the = lambda html: re.findall(r"<dd>(.*?)</dd>|<text[^>]*>(.*?)</text>|<b>([^<]*(?:phút|giờ|lượt))</b>", html)
    for ngay in ("", *(f"ngay=2026-12-{i}" for i in range(18, 25))):
        cua_me, cua_be = bo_the(me.get(f"/reports?con=1&{ngay}").text), bo_the(an.get(f"/be/tuan?{ngay}").text)
        assert cua_be == cua_me and len(cua_me) >= 3  # ngày không dùng máy chỉ có ba số
    assert an.get("/be/tuan?ngay=2026-11-01").status_code == 404
    assert "1 giờ 5 phút" in an.get("/be").text and "1 giờ 5 phút" in me.get("/tong-quan").text


# ---------- trạng thái ----------
def test_loi_noi_theo_trang_thai(app, me, an):
    kho = app.state.kho
    assert "Em còn 25 phút" in an.get("/be").text
    me.post("/commands/1/khoa")
    assert "Mẹ Lan đang khóa máy" in an.get("/be").text
    me.post("/commands/1/mo-khoa")
    lich = kho.luat(1)["schedule"]
    kho.dat_gio(1, 1, 30, 120, lich, "")
    assert "Em đã dùng hết giờ hôm nay" in an.get("/be").text
    kho.dat_gio(1, 1, 30, 120, ["0" * 48] * 7, "")
    assert "Bây giờ là giờ nghỉ máy" in an.get("/be").text


def test_be_moi_chua_co_may_van_xem_duoc(app, me):
    me.post("/con-va-may", data={"ten": "Chi", "tuoi": 6, "hinh": "tho", "email": "be.chi@example.com",
                                 "mat_khau": "x" * 10, "nhap_lai": "x" * 10})
    chi = vao(app, "be.chi@example.com", "x" * 10)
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
    truoc = chup(app.state.kho)
    for duong in ("/con/1/gio-dung", "/con/1/web", "/con/1/app", "/con/1/nhom", "/commands/1/cong-gio", "/yeu-cau/5"):
        r = an.post(duong, data={"thuong": 900, "cuoi_tuan": 900, "lich": ["1" * 48] * 7, "muc": "a.example", "cho": "true",
                                 "quyet_dinh": "dong_y"})
        assert r.status_code == 403
    assert chup(app.state.kho) == truoc


def test_ly_do_chan(app):
    luat = app.state.kho.luat(1)
    assert tinh.ly_do_chan(luat, "TikTok") == "thuộc nhóm Mạng xã hội"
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
    y, e = cac_dong(kho, "requests")[-1], cac_dong(kho, "events")[-1]
    assert (y["child_id"], y["minutes"], y["status"]) == (1, 30, "pending")
    assert e["type"] == "unlock_request" and e["type"] in LOAI_SU_KIEN
    assert "Em vẽ nốt tranh" in me.get("/yeu-cau").text
    assert "Em còn 25 phút" in an.get("/be").text  # xin chưa phải là được
    me.post(f"/yeu-cau/{y['id']}", data={"quyet_dinh": "dong_y", "phut": 15})
    assert "Em còn 40 phút" in an.get("/be").text and "Được thêm 15 phút" in an.get("/be/yeu-cau").text


@pytest.mark.parametrize("sai", [{"phut": 600}, {"phut": -15}, {"ly_do": "  "}, {"ly_do": "", "san": "tự chế"}])
def test_xin_gio_sai_thi_khong_gui(app, me, an, sai):
    me.post("/yeu-cau/5", data={"quyet_dinh": "tu_choi"})
    truoc = chup(app.state.kho)
    assert an.post("/be/yeu-cau", data={**XIN, **sai}).status_code == 400
    assert chup(app.state.kho) == truoc


def test_loi_thi_giu_chu_be_da_go(me, an):
    me.post("/yeu-cau/5", data={"quyet_dinh": "tu_choi"})
    r = an.post("/be/yeu-cau", data={**XIN, "phut": 600, "ly_do": "Em <b>vẽ</b> nốt"})
    assert "Em &lt;b&gt;vẽ&lt;/b&gt; nốt" in r.text and "<b>vẽ</b>" not in r.text


def test_bao_chan_nham_ca_trang_va_ung_dung(app, me, binh):
    kho = app.state.kho
    bao = lambda ten: binh.post("/be/yeu-cau", data={"loai": "wrong_block", "ve_cai_gi": ten, "ly_do": "Để học"})
    assert bao("wikipedia.org").status_code == 400          # không hề bị chặn
    assert bao("kimdong.com.vn").status_code == 400  # đã báo, đang chờ
    for ten in ("Roblox", "facebook.com"):
        assert "Đã gửi" in bao(ten).text
        me.post(f"/yeu-cau/{cac_dong(kho, 'requests')[-1]['id']}", data={"quyet_dinh": "dong_y"})
        assert tinh.ly_do_chan(kho.luat(2), ten) is None
        assert bao(ten).status_code == 400
    assert tinh.ly_do_chan(kho.luat(1), "Roblox")  # luật của An không đổi theo


# ---------- mở web từ khay (G5) ----------
def test_ve_khay_dung_mot_lan_va_het_han(app, kho, dong_ho):
    ve = kho.tao_ve_khay(1)
    assert ve not in repr(kho.ve_khay)  # chỉ giữ dấu vân
    assert "Chào An!" in Khach(app).get(f"/tu-khay?vao={ve}").text
    assert Khach(app).get(f"/tu-khay?vao={ve}").status_code == 400
    assert Khach(app).get("/tu-khay").status_code == 400
    cu = kho.tao_ve_khay(1)
    dong_ho.them(seconds=61)
    assert Khach(app).get(f"/tu-khay?vao={cu}").status_code == 400
    with pytest.raises(KhongCo):
        kho.tao_ve_khay(99)


def test_khong_con_duong_vao_gia(app):
    assert Khach(app).get("/gia/bam-khay/1").status_code == 404  # bản giả cho ai cũng vào được trang của bé


def test_bam_khay_luc_me_dang_dang_nhap_thi_hoi_truoc(app, kho, me):
    r = me.get(f"/tu-khay?vao={kho.tao_ve_khay(1)}")
    assert "Mẹ Lan đang đăng nhập ở đây" in r.text and "vao=" not in str(r.url)
    assert 'href="/tong-quan"' not in r.text and 'href="/"' not in r.text  # không mời bé bấm vào trang của mẹ
    assert me.get("/tong-quan").status_code == 200  # chưa bấm thì phiên của mẹ còn nguyên
    phien_me = me.cookies["ogk_phien"]
    assert "Chào An!" in me.post("/doi-tai-khoan").text
    assert me.get("/tong-quan").status_code == 403
    cu = Khach(app, cookies={"ogk_phien": phien_me}, follow_redirects=False)
    assert cu.get("/tong-quan").headers["location"] == "/auth/login"  # phiên của mẹ đã hủy ở server


def test_doi_tai_khoan_khong_qua_khay_thi_khong_duoc(me):
    me.post("/doi-tai-khoan")
    assert me.get("/tong-quan").status_code == 200


def test_tu_cap_nhat_khong_nuot_loi_bao(app, me, an):
    me.post("/yeu-cau/5", data={"quyet_dinh": "tu_choi"})
    an.post("/be/yeu-cau", data=XIN, follow_redirects=False)
    an.get("/be/yeu-cau", headers=HTMX)
    assert "Đã gửi cho Mẹ Lan" in an.get("/be/yeu-cau").text


def test_yeu_cau_hom_qua_chua_tra_loi_van_xin_duoc_hom_nay(app, an, dong_ho):
    assert an.post("/be/yeu-cau", data=XIN).status_code == 400  # An đã xin lúc 19:21 cùng ngày
    dong_ho.them(days=1)
    an = vao(app, "be.an@example.com")
    assert 'value="more_time"' in an.get("/be/yeu-cau").text  # có lại form xin giờ
    assert an.post("/be/yeu-cau", data=XIN).status_code == 200
    assert an.post("/be/yeu-cau", data=XIN).status_code == 400  # nhưng mỗi ngày vẫn chỉ một cái đang chờ
    cho = [y for y in cac_dong(app.state.kho, "requests", child_id=1, kind="more_time") if y["status"] == "pending"]
    assert [y["created_at"][:10] for y in cho] == ["2026-12-24", "2026-12-25"]  # cái cũ vẫn còn cho mẹ trả lời


def test_yeu_cau_moi_nhat_la_cai_gui_sau_cung(app, an, dong_ho):
    """Cái 15 phút từ hôm trước còn chờ, không được che cái 30 phút hôm nay."""
    dong_ho.them(days=1)
    an = vao(app, "be.an@example.com")
    assert an.post("/be/yeu-cau", data={**XIN, "phut": 30}).status_code == 200
    o = an.get("/be").text.split("Yêu cầu mới nhất")[1].split("</section>")[0]
    assert "Xin thêm 30 phút" in o and "Xin thêm 15 phút" not in o
