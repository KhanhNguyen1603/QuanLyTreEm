"""Xóa dữ liệu của con (Q15), ghi nhận từ máy bé (Q9), tự xóa sau 90 ngày, danh sách dài."""

import re
from datetime import timedelta

import pytest
from sqlalchemy import insert

from server import bang
from server.chung import DuLieuSai, KhongCo
from tests.ho_tro import MAT_KHAU, cac_dong, vao

XOA = "/con-va-may/{}/xoa-du-lieu"


# ---------- Q15 ----------
def test_xoa_du_lieu_dung_nhu_q15(app, kho, me, an):
    me.post("/con-va-may/1/ghep-may")
    luat = kho.luat(1)
    r = me.post(XOA.format(1), data={"mat_khau": MAT_KHAU})
    assert "Đã xóa toàn bộ" in r.text
    for ten in ("events", "requests", "enrollments"):
        assert cac_dong(kho, ten, child_id=1) == [], ten
    assert kho.may_cua_con(1) == [] and kho.luat(1) == luat            # máy bị gỡ, luật còn nguyên
    assert "xóa toàn bộ dữ liệu sử dụng" in me.get("/lich-su?con=1").text
    assert vao(app, "be.an@example.com").get("/be").status_code == 200  # tài khoản của bé còn
    assert cac_dong(kho, "events", child_id=2) and len(kho.may_cua_con(2)) == 2  # Bình không bị ảnh hưởng
    assert "Mẹ Lan đã xóa chi tiết" in an.get("/be").text


def test_xoa_du_lieu_khong_cho_be_them_gio(kho, dong_ho):
    truoc = kho.tinh_hinh(1, 1)
    assert truoc["da_dung"] == 65
    kho.cong_gio(1, 1, 15, "")
    for _ in range(2):  # xóa hai lần liền cũng vậy
        kho.xoa_du_lieu(1, 1, "")
    sau = kho.tinh_hinh(1, 1)
    assert (sau["da_dung"], sau["cong_them"], sau["con_lai"]) == (65, 15, truoc["con_lai"] + 15)
    dong_ho.them(days=1)
    mai = kho.tinh_hinh(1, 1)
    assert (mai["da_dung"], mai["cong_them"]) == (0, 0)  # sang ngày mới thì hết tác dụng


def test_sai_mat_khau_thi_khong_xoa(kho, me):
    so = len(cac_dong(kho, "events"))
    assert "chưa đúng" in me.post(XOA.format(1), data={"mat_khau": "sai roi"}).text
    assert len(cac_dong(kho, "events")) == so


def test_khong_con_may_thi_cong_gio_bao_ro(kho, me):
    kho.go_may(1, 1, "")
    r = me.post("/yeu-cau/5", data={"quyet_dinh": "dong_y", "phut": 15})
    assert r.status_code == 400 and "chưa có máy nào" in r.text
    assert cac_dong(kho, "requests", id=5)[0]["status"] == "pending"


# ---------- Q9 ----------
def test_may_bao_chinh_dong_ho_vao_nhat_ky_va_ca_hai_deu_thay(kho, me, an, binh):
    kho.ghi_tu_may(1, "clock", "19:30", "16:30", "192.168.1.50")
    kho.ghi_tu_may(1, "tray", "", "bị tắt, đã mở lại", "192.168.1.50")
    for trang in (me.get("/lich-su?con=1").text, an.get("/be/luat").text):
        assert "Đồng hồ máy" in trang and "16:30" in trang and "Máy tính của An" in trang and "Biểu tượng khay" in trang
    assert "16:30" not in binh.get("/be/luat").text
    so_loai = {e["type"] for e in cac_dong(kho, "events")}
    assert not so_loai & {"clock", "tray"}  # không thêm vào 9 loại sự kiện của đề
    with pytest.raises(DuLieuSai):
        kho.ghi_tu_may(1, "quota_weekday", "90", "900", "")  # máy bé không mạo được dòng đổi luật
    kho.go_may(1, 1, "")
    with pytest.raises(KhongCo):
        kho.ghi_tu_may(1, "clock", "", "", "")


# ---------- 90 ngày ----------
def test_tu_xoa_sau_90_ngay(kho, dong_ho):
    moc = kho.nay - timedelta(days=90)
    mau = cac_dong(kho, "events")[0]
    luc = lambda lech: (moc + timedelta(seconds=lech)).isoformat(timespec="seconds")
    with kho.ghi() as c:
        c.execute(insert(bang.events), [{**mau, "ts": luc(-1), "subject": "cũ"}, {**mau, "ts": luc(0), "subject": "vừa đủ"}])
    so = len(cac_dong(kho, "events"))
    assert kho.don_cu()["events"] == 1
    con = {e["subject"] for e in cac_dong(kho, "events")}
    assert "cũ" not in con and "vừa đủ" in con and len(cac_dong(kho, "events")) == so - 1
    dong_ho.them(days=91)
    xoa = kho.don_cu()
    assert xoa["events"] and xoa["requests"] and xoa["audit"] and not cac_dong(kho, "events") + cac_dong(kho, "audit")
    assert kho.dang_nhap("me.lan@example.com", MAT_KHAU)[1] and len(kho.con_cua(1)) == 2 and kho.luat(1)["domains"]


def test_server_tu_don_khi_bat(app, kho):
    from fastapi.testclient import TestClient
    mau = cac_dong(kho, "events")[0]
    with kho.ghi() as c:
        c.execute(insert(bang.events), [{**mau, "ts": "2026-01-01T10:00:00+07:00", "subject": "rất cũ"}])
    with TestClient(app, base_url="https://testserver") as c:  # `with` thì mới chạy việc nền như server thật
        for _ in range(20):
            c.get("/dang-nhap")
            if not any(e["subject"] == "rất cũ" for e in cac_dong(kho, "events")):
                return
    pytest.fail("việc dọn nền không chạy")


# ---------- danh sách dài ----------
def test_phan_trang_khong_mat_dong_nao(kho, me, an):
    for i in range(45):
        kho.dat_ten_mien(1, 1, f"trang{i:02d}.example", False, "")
    thay = []
    for trang in range(1, 4):
        chu = me.get(f"/lich-su?con=1&trang={trang}").text
        thay += re.findall(r"<ins>chặn (trang\d\d\.example)</ins>", chu)
    assert thay == [f"trang{i:02d}.example" for i in reversed(range(45))]
    assert "Trang 1 / 3" in me.get("/lich-su?con=1").text and "Trang 1 / 3" in an.get("/be/luat").text
    assert "Trang 3 / 3" in me.get("/lich-su?con=1&trang=999").text
    for trang in ("0", "-5", "9" * 30):
        assert me.get(f"/lich-su?trang={trang}").status_code in (200, 404)


def test_danh_sach_ngan_thi_giao_dien_nhu_cu(me, an):
    for c, duong in ((me, "/lich-su"), (me, "/yeu-cau"), (an, "/be/luat"), (an, "/be/yeu-cau")):
        assert "chuyen-trang" not in c.get(duong).text


def test_admin_chi_dem_phu_huynh(app, kho):
    for i in range(25):
        with kho.ghi() as c:
            c.execute(insert(bang.accounts).values(role="parent", email=f"p{i}@example.com", email_hash=f"h{i}", name=f"P{i}", status="active",
                                                   created_at="2026-12-01T10:00:00+07:00", password_hash="x"))
    ad = vao(app, "quan.tri@example.com")
    assert "Trang 1 / 2" in ad.get("/quan-tri").text and "p24@example.com" in ad.get("/quan-tri?trang=2").text
    assert "be.an@" not in ad.get("/quan-tri").text + ad.get("/quan-tri?trang=2").text


def test_me_khoa_luc_ngoai_gio_thi_van_ghi_dung_luc_mo_lai(kho, me, dong_ho):
    assert "khóa lúc 20:30" in me.get("/tong-quan").text
    dong_ho.them(hours=2)
    for _ in range(2):
        chu = me.get("/tong-quan").text
        assert "mở lại lúc 17:00 ngày mai" in chu and "khóa lúc" not in chu
        kho.dat_khoa(1, 1, True, "")
