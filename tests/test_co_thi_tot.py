"""Các mục CÓ THÌ TỐT: nhiệm vụ thưởng giờ (Q36), nghỉ mắt (Q37), tạm nghỉ hai giờ (Q38), xác thực hai bước (Q39)."""

from datetime import datetime, timedelta

import pytest

from agent.dieu_phoi import NGHI_MAT
from agent.tinh_toan.luat_gio import tinh_trang, tom_tat
from server import mac_dinh, totp
from server.chung import KhongCo
from tests.ho_tro import MAT_KHAU, Khach, vao
from tests.test_agent import Be
from tests.test_web import HTMX


# ---------- nhiệm vụ thưởng giờ ----------
def test_nhiem_vu_tu_giao_toi_thuong(app, kho, me, an, binh):
    me.post("/nhiem-vu", data={"con": 1, "chu": "Dọn  phòng", "phut": 10})
    (n,) = kho.nhiem_vu(1)
    assert "Dọn phòng" in an.get("/be").text and "Dọn phòng" not in binh.get("/be").text and "Nhiệm vụ mới: Dọn phòng" in kho.loi_nhan(1)[0]["text"]
    assert binh.post(f"/be/nhiem-vu/{n['id']}").status_code == 404 and kho.nhiem_vu(1)[0]["status"] == "open"  # không báo xong hộ anh em
    cho, truoc = kho.so_cho(1), kho.tinh_hinh(1, 1)["con_lai"]
    an.post(f"/be/nhiem-vu/{n['id']}")
    assert kho.so_cho(1) == cho + 1 and "Thưởng 10 phút" in me.get("/yeu-cau").text
    ba = vao(app, "ba.minh@example.com")
    assert ba.post(f"/nhiem-vu/{n['id']}", data={"viec": "thuong"}).status_code == 404
    for _ in range(2):  # bấm hai lần chỉ cộng một lần
        me.post(f"/nhiem-vu/{n['id']}", data={"viec": "thuong"})
    assert kho.tinh_hinh(1, 1)["con_lai"] == truoc + 10 and kho.so_cho(1) == cho and "Nhiệm vụ của em" not in an.get("/be").text


def test_nhiem_vu_lam_lai_va_nhap_sai(kho, me, an):
    for sai in ({"chu": "", "phut": 15}, {"chu": "x" * 101, "phut": 15}, {"chu": "x", "phut": 999}):
        me.post("/nhiem-vu", data={"con": 1, **sai})
    assert not kho.nhiem_vu(1)
    kho.giao_nhiem_vu(1, 1, "Rửa bát", 15, "")
    id_ = kho.nhiem_vu(1)[0]["id"]
    kho.bao_xong(1, id_)
    me.post(f"/nhiem-vu/{id_}", data={"viec": "lam_lai"})
    assert kho.nhiem_vu(1)[0]["status"] == "open" and "Em làm xong" in an.get("/be").text
    me.post(f"/nhiem-vu/{id_}", data={"viec": "huy"})
    with pytest.raises(KhongCo):
        kho.bao_xong(1, id_)
    kho.xoa_du_lieu(1, 1, "")
    assert not kho.nhiem_vu(1)


# ---------- nghỉ mắt ----------
@pytest.fixture
def be(tmp_path):
    return Be(tmp_path)


def nhac(be):
    return len(be.lan("mo", "nghi_mat"))


def test_hai_muoi_phut_thi_nhac_nghi_mat(be):
    be.dp.luat = {**be.dp.luat, "eye_break": True}
    be.chay(NGHI_MAT - 5)
    assert nhac(be) == 0
    be.chay(30)
    assert nhac(be) == 1
    be.chay(NGHI_MAT)
    assert nhac(be) == 2


def test_tat_nhac_hoac_server_cu_thi_khong_nhac(be):
    be.chay(NGHI_MAT + 60)
    assert nhac(be) == 0


def test_me_bat_tat_nghi_mat(kho, me, an):
    assert kho.luat(1)["eye_break"]
    me.post("/con/1/nghi-mat/tat")
    assert not kho.luat(1)["eye_break"] and '"eye_break": false' in kho.luat_cho_may({"id": 1, "child_id": 1})[0] and "Nhắc nghỉ mắt" in an.get("/be/luat").text


# ---------- tạm nghỉ hai giờ ----------
LUC = datetime.fromisoformat("2026-12-24T19:30:00+07:00")
LUAT = {"quota_weekday": 60, "quota_weekend": 60, "schedule": mac_dinh.LICH}


def test_tam_nghi_mo_may_va_dem_lui_dung():
    het = tinh_trang(LUAT, LUC, 3600, nghi_den=LUC + timedelta(hours=2))
    assert het == {"trang_thai": "mo", "con_lai": 7200, "vi": "lich"}  # 21:30 là ngoài lịch nên hết tạm nghỉ thì khóa
    con = tinh_trang(LUAT, LUC, 1800, nghi_den=LUC + timedelta(minutes=30))
    assert con["con_lai"] == 60 * 60  # 20:00 còn trong lịch tới 20:30
    assert tinh_trang(LUAT, LUC, 3600, nghi_den=LUC)["trang_thai"] == "het_gio"
    t = tom_tat(LUAT, LUC, 3600, nghi_den=LUC + timedelta(hours=2))
    assert t["trang_thai"] == "mo" and t["nghi_den"] == LUC + timedelta(hours=2) and tom_tat(LUAT, LUC, 0, nghi_den=LUC)["nghi_den"] is None


def test_tam_nghi_tren_may_be(be):
    be.chay(10)
    da_dung, truoc = be.dp.dem.da_dung(be.dp.nay().date()), len(be.su_kien("domain_query"))
    be.kho.dat("nghi_den", (be.dp.nay() + timedelta(hours=2)).isoformat())
    be.chay(60)
    assert be.dp.hoi_ten_mien("example.com") is None and len(be.su_kien("domain_query")) == truoc  # không lọc, không ghi
    assert be.dp.dem.da_dung(be.dp.nay().date()) - da_dung <= 1 and be.dp.bao_nhip()["trang_thai"] == "mo"
    be.kho.dat("nghi_den", None)
    be.chay(2)
    assert not be.dp.hoi_ten_mien("example.com")["cho"]


def test_tam_nghi_tren_web(kho, me, an):
    me.post("/commands/1/khoa", headers=HTMX)
    r = me.post("/commands/1/tam-nghi", headers=HTMX).text
    assert "Tạm nghỉ tới 21:30" in r and "Kiểm soát lại" in r and "Đang tạm nghỉ tới 21:30" in an.get("/be").text
    assert "tạm nghỉ kiểm soát tới 21:30" in me.get("/audit").text.lower() and not any(m["locked_by_parent"] for m in kho.may_cua_con(1))
    me.post("/commands/1/khoa", headers=HTMX)  # Khóa ngay thắng tạm nghỉ
    t = kho.tinh_hinh(1, 1)
    assert t["trang_thai"] == "khoa" and not t["nghi_den"]


# ---------- xác thực hai bước ----------
def test_ma_totp_theo_vi_du_cua_rfc_6238():
    khoa = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"  # "12345678901234567890"; RFC ghi 8 chữ số, ở đây lấy 6 số cuối
    for giay, dung in ((59, "287082"), (1111111109, "081804"), (1234567890, "005924"), (20000000000, "353130")):
        assert totp.ma(khoa, giay // 30) == dung


def bat(app, dong_ho):
    me = vao(app, "me.lan@example.com")
    trang = me.post("/auth/totp/new", data={"mat_khau": MAT_KHAU}).text
    khoa = trang.split("<code>")[1].split("</code>")[0]
    assert "<svg" in trang and me.post("/auth/totp/on", data={"ma": "000000"}).status_code == 400
    me.post("/auth/totp/on", data={"ma": totp.ma(khoa, int(dong_ho().timestamp()) // 30)})
    return me, khoa


def buoc_mot(app):
    c = Khach(app)
    trang = c.post("/auth/login", data={"email": "me.lan@example.com", "mat_khau": MAT_KHAU})
    return c, trang.text.split('name="ve" value="')[1].split('"')[0]


def test_dang_nhap_hai_buoc(app, kho, dong_ho):
    me, khoa = bat(app, dong_ho)
    assert kho.co_totp(1) and "Đang bật" in me.get("/con-va-may").text
    c, ve = buoc_mot(app)
    assert c.get("/tong-quan").status_code in (200, 303) and "Chào Mẹ Lan" not in c.get("/tong-quan").text  # mật khẩu đúng thôi chưa đủ
    ma = lambda: totp.ma(khoa, int(dong_ho().timestamp()) // 30)
    assert c.post("/auth/2fa", data={"ve": ve, "ma": ma()}).status_code == 400  # mã vừa dùng để bật thì không nhận lại
    dong_ho.them(seconds=60)
    for hong in (ve.replace("1.", "5.", 1), "1.99999999999.abc", "", "x"):
        assert Khach(app).post("/auth/2fa", data={"ve": hong, "ma": ma()}).status_code == 400
    c.post("/auth/2fa", data={"ve": ve, "ma": ma()})
    assert "Chào Mẹ Lan" in c.get("/tong-quan").text
    c2, ve2 = buoc_mot(app)
    dong_ho.them(minutes=6)
    assert "Đợi lâu quá" in c2.post("/auth/2fa", data={"ve": ve2, "ma": ma()}).text


def test_do_ma_sai_nam_lan_thi_khoa_va_ma_khoi_phuc_van_vao_duoc(app, kho, dong_ho):
    _, khoa = bat(app, dong_ho)
    ma_kp = kho.cap_ma_khoi_phuc(1, "")
    dong_ho.them(seconds=60)
    c, ve = buoc_mot(app)
    ma = [c.post("/auth/2fa", data={"ve": ve, "ma": "000000"}).status_code for _ in range(5)]
    assert ma == [400] * 4 + [429]
    assert c.post("/auth/2fa", data={"ve": ve, "ma": totp.ma(khoa, int(dong_ho().timestamp()) // 30)}).status_code == 429
    assert kho.dung_ma_khoi_phuc("me.lan@example.com", ma_kp, "mat khau moi tinh", "") and not kho.co_totp(1)


def test_tat_totp_phai_co_mat_khau(app, kho, dong_ho):
    me, _ = bat(app, dong_ho)
    me.post("/auth/totp/off", data={"mat_khau": "sai mat khau"})
    assert kho.co_totp(1)
    me.post("/auth/totp/off", data={"mat_khau": MAT_KHAU})
    assert not kho.co_totp(1)
