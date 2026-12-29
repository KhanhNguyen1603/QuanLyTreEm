import datetime
import re

import pytest
from sqlalchemy import insert, update

from agent.tinh_toan.ten_mien import BoLoc
from demo.du_lieu_gia import LOAI_SU_KIEN
from server import bang, mac_dinh, tinh
from server.app import GIAO_DIEN
from server.chung import KhongCo
from server.kho import may_tu_goi
from server.trang_phu_huynh import HINH
from tests.ho_tro import Khach, cac_dong, chup, vao
from tests.test_web import HTMX

TRANG = ["/be", "/be/tuan", "/be/yeu-cau", "/be/luat"]
XIN = {"loai": "more_time", "phut": 30, "ly_do": "Em vẽ nốt tranh"}


# ---------- báo cáo dễ đọc ----------
def test_dong_thoi_gian_gop_luot_sat_nhau_va_bo_trang_may_tu_goi():
    def e(gio, loai, ten, giay=0, con=1):
        return {"ts": f"2026-12-24T{gio}+07:00", "child_id": con, "device_id": 1, "type": loai, "subject": ten, "duration_sec": giay}
    ev = [e("19:01:00", "app_stop", "Paint", 60), e("19:02:00", "app_stop", "Paint", 60), e("19:02:10", "domain_query", "gstatic.com"), e("19:03:00", "domain_query", "olm.vn"),
          e("19:08:00", "domain_query", "olm.vn"), e("19:09:00", "blocked_domain", "tiktok.com"), e("19:10:00", "app_stop", "Windows Explorer", 50),
          e("19:30:00", "app_stop", "Paint", 300), e("19:31:00", "app_stop", "Notepad", 3), e("19:31:00", "app_stop", "Paint", 60, con=2)]
    ngay = datetime.date(2026, 12, 24)
    assert [(d["tu"].strftime("%H:%M"), d["kieu"], d["ten"], d["giay"]) for d in tinh.dong_thoi_gian(ev, 1, ngay, may_tu_goi)] == [
        ("19:25", "app", "Paint", 300), ("19:09", "chan", "tiktok.com", 0), ("19:03", "web", "olm.vn", 0), ("19:00", "app", "Paint", 120)]
    assert not tinh.dong_thoi_gian(ev, 1, datetime.date(2026, 12, 23))


def test_xem_duoc_trong_nhom_co_gi_o_ca_hai_web(kho, me, an):
    app, web = mac_dinh.trong_nhom("mang_xa_hoi", kho.luat(1))
    assert {"Zalo", "TikTok"} <= set(app) and {"zalo.me", "facebook.com"} <= set(web) and "fbcdn.net" not in web and len(web) == len(set(web))
    assert mac_dinh.trong_nhom("khong_phu_hop", kho.luat(1))[1] == []  # chỉ có tên thử nghiệm, không liệt kê
    for trang in (me.get("/ung-dung?con=1").text, an.get("/be/luat").text):
        assert trang.count('class="co-gi"') == len(tinh.TEN_NHOM) and "zalo.me" in trang and "poki.com" in trang
    assert "chưa có danh sách trang thật" in me.get("/ung-dung?con=1").text


def test_me_them_va_bo_trang_trong_nhom(kho, me, an):
    def lam(viec, nhom, ten):
        return me.post(f"/con/1/nhom-web/{viec}", data={"nhom": nhom, "muc": ten}, headers=HTMX).text
    loc = lambda ten: BoLoc(kho.luat(1), kho.luon_mo()).hoi(ten)
    assert "Đã thêm game-moi.example vào nhóm Mạng xã hội" in lam("them", "mang_xa_hoi", "https://www.game-moi.example/choi?x=1").replace("www.", "")
    ten = next(iter(kho.luat(1)["web_groups"]))
    assert loc("m." + ten)["ly_do"] == "thuộc nhóm Mạng xã hội" and ten in an.get("/be/luat").text  # nhóm đang chặn nên trang mới bị chặn theo
    lam("bo", "mang_xa_hoi", ten)
    assert kho.luat(1)["web_groups"] == {} and loc(ten)["cho"]
    # bỏ một trang có sẵn ra khỏi nhóm, rồi trả lại
    assert not loc("zalo.me")["cho"]
    lam("bo", "mang_xa_hoi", "zalo.me")
    assert loc("chat.zalo.me")["cho"] and "zalo.me" in mac_dinh.trong_nhom("chua_phan_loai", kho.luat(1))[1]
    lam("bo", "chua_phan_loai", "zalo.me")
    assert kho.luat(1)["web_groups"] == {} and not loc("zalo.me")["cho"]
    assert "luôn được mở" in lam("them", "tro_choi", "moet.gov.vn") and kho.luat(1)["web_groups"] == {}
    assert "zalo.me: " in me.get("/audit").text
    assert an.post("/con/1/nhom-web/them", data={"nhom": "tro_choi", "muc": "a.example"}).status_code in (303, 403, 404) and kho.luat(1)["web_groups"] == {}


def test_nhan_tin_hai_chieu(app, kho, me, an, binh):
    me.post("/nhan-con", data={"con": 1, "chu": "Ăn cơm nào con"})
    cho = kho.so_cho(1)
    an.post("/be/nhan", data={"chu": "Dạ  con xuống <ngay>"})
    assert kho.so_cho(1) == cho + 1 and "An nhắn" in me.get("/tong-quan").text and "Dạ con xuống &lt;ngay&gt;" in me.get("/tong-quan").text
    assert "Đã gửi" in an.get("/be/yeu-cau").text and "Dạ con xuống" not in binh.get("/be/yeu-cau").text
    ba = vao(app, "ba.minh@example.com")
    assert "Dạ con xuống" not in ba.get("/yeu-cau").text and ba.get("/yeu-cau?con=1").status_code == 404
    kho_cu = kho.so_cho(1)
    assert "Dạ con xuống" not in me.get("/yeu-cau?con=2").text and kho.so_cho(1) == kho_cu  # đang xem bạn khác thì tin của An vẫn chưa đọc
    assert "Dạ con xuống" in me.get("/yeu-cau").text and kho.so_cho(1) == cho and "Đã xem" in an.get("/be/yeu-cau").text  # vào từ menu là mở đúng cuộc có tin mới
    y = kho.nhip({**kho.may_cua_con(1)[0], "child_id": 1})
    assert [n["chu"] for n in y["nhan"]] == ["Ăn cơm nào con"]  # máy con không tự báo lại tin của chính em
    for sai in ("", " ", "x" * 201):
        an.post("/be/nhan", data={"chu": sai})
    assert len(kho.loi_nhan(1)) == 2


def test_tu_khay_toi_thang_cho_nhan_tin(app, kho):
    c = Khach(app)
    assert c.get(f"/tu-khay?vao={kho.tao_ve_khay(1)}&toi=nhan", follow_redirects=False).headers["location"] == "/be/yeu-cau#nhan"


def test_trang_da_mo_hien_ra_de_ba_me_chon(kho, me):
    ds = {ten: cho for ten, _, cho in kho.web_da_dung(1)}
    assert ds["youtube.com"] and "tiktok.com" not in ds and not set(ds) & mac_dinh.MIEN_NEN  # tiktok.com đã có luật riêng
    trang = me.get("/ung-dung?con=1").text
    assert "Đã mở trong 7 ngày qua" in trang and 'id="ct-web-youtube.com-0"' in trang
    me.post("/con/1/web", data={"muc": "youtube.com", "cho": "false"}, headers=HTMX)
    assert "youtube.com" not in {t for t, _, _ in kho.web_da_dung(1)} and not BoLoc(kho.luat(1), kho.luon_mo()).hoi("m.youtube.com")["cho"]


def test_ba_me_nhan_cho_con(kho, me, an, binh):
    me.post("/nhan-con", data={"con": 1, "chu": "Tắt máy <b>ăn cơm</b> nhé"})
    for trang in (an.get("/be").text, an.get("/be/yeu-cau").text, me.get("/yeu-cau").text):
        assert "Tắt máy &lt;b&gt;ăn cơm&lt;/b&gt; nhé" in trang
    assert "ăn cơm" not in binh.get("/be").text and "Đang gửi tới máy con" in me.get("/yeu-cau").text
    for sai in ("", "   ", "x" * 201):
        me.post("/nhan-con", data={"con": 1, "chu": sai})
    assert an.post("/nhan-con", data={"con": 2, "chu": "x"}).status_code != 200 and len(kho.loi_nhan(1)) == 1 and not kho.loi_nhan(2)
    kho.xoa_du_lieu(1, 1, "")
    assert not kho.loi_nhan(1)


def test_doi_ban_dong_hanh(kho, me, an):
    for h in HINH:  # đủ hình cho cả web lẫn khay trên máy bé
        assert (GIAO_DIEN / "static" / "hinh" / f"{h}.svg").is_file() and (GIAO_DIEN.parent / "agent" / "khay" / "hinh" / f"{h}.png").is_file(), h
    me.post("/con-va-may/1/hinh", data={"hinh": "ky-lan"})
    assert "/hinh/ky-lan.svg" in an.get("/be").text and "Kỳ lân" in an.get("/be/luat").text  # bé thấy cả lịch sử đổi
    me.post("/con-va-may/1/hinh", data={"hinh": "../ogk"})
    assert kho.mot_con(1, 1)["avatar"] == "ky-lan"
    ma = kho.tao_ma_ghep(1, 1, "")["code"].replace("-", "")
    assert kho.con_theo_ma(ma)["hinh"] == "gau"  # agent bản cũ không có hình kỳ lân thì vẫn mở được cửa sổ


def test_dang_dung_hien_o_ca_web_me_va_be(kho, me, an):
    may, nay = kho.may_cua_con(1)[0]["id"], kho.nay.isoformat(timespec="seconds")
    with kho.ghi() as c:
        c.execute(update(bang.devices).where(bang.devices.c.id == may).values(last_seen=nay, state="mo"))
        for loai, ten, giay in (("app_stop", "Phần mềm vẽ", 60), ("domain_query", "olm.vn", 0), ("domain_query", "gstatic.com", 0)):
            c.execute(insert(bang.events).values(ts=nay, device_id=may, child_id=1, type=loai, subject=ten, duration_sec=giay, policy_id=kho.luat(1)["id"]))
    m = kho.tinh_hinh(1, 1)["may"][0]
    assert (m["app"], m["trang"]) == ("Phần mềm vẽ", "olm.vn")
    assert "Đang dùng <b>Phần mềm vẽ</b>" in me.get("/tong-quan").text and "Ba mẹ đang thấy: Phần mềm vẽ, olm.vn" in an.get("/be").text
    for trang in (me.get("/reports?con=1").text, an.get("/be/tuan").text):
        assert "Dòng thời gian hôm nay" in trang and "Phần mềm vẽ" in trang.split("Dòng thời gian hôm nay")[1]
    with kho.ghi() as c:
        c.execute(update(bang.devices).where(bang.devices.c.id == may).values(state="khoa"))
    assert kho.tinh_hinh(1, 1)["may"][0]["app"] is None  # máy khóa thì không ai đang dùng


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
    chu_an = re.sub(r'<details class="co-gi".*?</details>', "", chu_an, flags=re.S)  # danh sách trang của từng nhóm, nhà nào cũng như nhau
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
    phien_me = me.cookies["__Host-ogk_phien"]
    assert "Chào An!" in me.post("/doi-tai-khoan").text
    assert me.get("/tong-quan").status_code == 403
    cu = Khach(app, cookies={"__Host-ogk_phien": phien_me}, follow_redirects=False)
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
