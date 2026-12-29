"""Q29: giới hạn giờ riêng theo nhóm, ví dụ trò chơi 45 phút. Từ web của mẹ tới lúc máy đóng trò chơi."""

from datetime import timedelta

import pytest

from agent.dieu_phoi import LUU_BAI
from agent.tinh_toan.thoi_gian import DemNhom
from server import tinh
from tests.ho_tro import chup
from tests.test_chan_ung_dung import GAME, BeApp, bam

CHOI = {**GAME, "action": "allow"}
VO = {"name": "Vở bài tập", "exe": "vo.exe", "sha256": bam("vo"), "category": "giao_duc", "action": "allow"}


class BeChoi(BeApp):
    def mo(self, duong, noi_dung):
        """Mở một ứng dụng và đưa nó ra trước mặt. Khay giả luôn báo PID 7."""
        self.may.tep[duong] = noi_dung
        self.may.chuong_trinh = {k: v for k, v in self.may.chuong_trinh.items() if k[0] != 7} | {(7, self.may.mono()): duong}

    def choi(self):
        self.mo(r"C:\Games\game.exe", "game")
        return self

    def nhom(self):
        return {n["ma"]: n for n in self.dp.tinh_trang()["nhom"]}


@pytest.fixture
def be(tmp_path):
    b = BeChoi(tmp_path, apps=[CHOI, VO], limits={"tro_choi": 15}, quota_weekday=600, quota_weekend=600).chay(5)
    b.i = 0
    return b


# ---------- trên máy của bé ----------
def test_hai_bo_dem_doc_lap(be):
    be.choi().chay(5 * 60)
    be.mo(r"C:\Hoc\vo.exe", "vo")
    be.chay(10 * 60)
    assert be.nhom()["tro_choi"]["da_dung"] in (4, 5) and be.dp.tinh_trang()["da_dung"] in (14, 15)
    assert set(be.nhom()) == {"tro_choi"}  # học tập không giới hạn


def test_het_gio_thi_bao_truoc_cho_luu_bai_roi_dong_va_chan_ca_web(be):
    be.choi().chay(9 * 60)
    assert not be.lan("mo", "canh_bao_nhom") and be.dp.hoi_ten_mien("roblox.com")["cho"]
    be.chay(2 * 60)
    (b,) = be.lan("mo", "canh_bao_nhom")
    assert b[3] == {"nhom": "Trò chơi", "phut": 5} and be.su_kien("quota_warning")[0]["subject"] == be.may.app  # tên ứng dụng, không phải tên nhóm
    be.chay(4 * 60 + 10)
    assert be.may.chuong_trinh and be.lan("mo", "bi_chan")[0][3] == {"ten": "Trò chơi thử", "con": LUU_BAI}
    be.chay(LUU_BAI)
    assert not be.may.chuong_trinh and be.nhom()["tro_choi"]["con"] == 0
    q = be.dp.hoi_ten_mien("roblox.com")
    assert not q["cho"] and q["ly_do"] == "đã hết 15 phút Trò chơi hôm nay"
    assert be.dp.hoi_ten_mien("wikipedia.org")["cho"] and be.dp.tinh_trang()["trang_thai"] == "mo"
    assert all(b["het_gio"] for b in be.dp.bi_chan())
    be.choi().chay(2)  # mở lại thì đóng ngay
    assert not be.may.chuong_trinh


def test_het_gio_thi_ung_dung_nhom_khac_van_chay_va_mai_mo_lai(be):
    be.dp.dem_nhom.them(be.dp.nay().date(), "tro_choi", 15 * 60)
    be.mo(r"C:\Hoc\vo.exe", "vo")
    be.chay(LUU_BAI + 5)
    assert be.may.chuong_trinh and not be.dp.hoi_ten_mien("roblox.com")["cho"]
    be.dp.dong_ho._goc += timedelta(days=1)
    be.chay(2)
    assert be.dp.hoi_ten_mien("roblox.com")["cho"] and be.nhom()["tro_choi"]["da_dung"] == 0


def test_khoi_dong_lai_khong_duoc_choi_lai_tu_dau(be):
    be.choi().chay(14 * 60)
    be.mo_lai()
    be.chay(2 * 60 + LUU_BAI)
    assert not be.may.chuong_trinh


def test_me_tang_gioi_han_thi_mo_lai_ngay(be):
    be.dp.dem_nhom.them(be.dp.nay().date(), "tro_choi", 15 * 60)
    be.chay(2)
    be.doi_luat(limits={"tro_choi": 60})
    assert be.dp.hoi_ten_mien("roblox.com")["cho"] and be.nhom()["tro_choi"]["con"] == 45


def test_cong_15_phut_chi_cong_tong_gio(be):
    """Q30, AI tạm chọn."""
    be.dp.dem_nhom.them(be.dp.nay().date(), "tro_choi", 15 * 60)
    be.dp.cong_gio(15)
    be.chay(2)
    assert be.dp.tinh_trang()["tong"] == 615 and not be.dp.hoi_ten_mien("roblox.com")["cho"]


def test_het_gio_thi_khong_phai_chan_nham(be):
    be.dp.dem_nhom.them(be.dp.nay().date(), "tro_choi", 15 * 60)
    be.chay(2)
    be.dp.hoi_ten_mien("roblox.com")
    assert "loi" in be.dp.nhan_yeu_cau("wrong_block", None, "roblox.com", "Em muốn chơi")


def test_trang_me_cho_phep_rieng_van_mo_khi_nhom_het_gio(be):
    be.doi_luat(domains=[{"domain": "roblox.com", "action": "allow"}])
    be.dp.dem_nhom.them(be.dp.nay().date(), "tro_choi", 15 * 60)
    be.chay(2)
    assert be.dp.hoi_ten_mien("roblox.com")["cho"]


def test_dem_nhom_don_ngay_sai_va_khong_giam():
    d, nay = DemNhom(), tinh.datetime(2026, 12, 24).date()
    d.them(nay, "tro_choi", 100)
    d.them(nay + timedelta(days=1), "tro_choi", 50)
    d.sua_ngay(nay)
    d.it_nhat(nay, {"tro_choi": 20, "giai_tri": 5})
    assert d.da_dung(nay) == {"tro_choi": 150, "giai_tri": 5} and DemNhom(d.luu()).ngay == d.ngay


# ---------- trên web ----------
def test_me_dat_gioi_han_va_be_thay(kho, me):
    v = kho.luat(1)["version"]
    r = me.post("/con/1/gioi-han", data={"muc": "giai_tri", "phut": "60"}, headers={"HX-Request": "true"})
    assert r.status_code == 200 and "Đã lưu" in r.text
    assert kho.luat(1)["limits"] == {"tro_choi": 45, "giai_tri": 60} and kho.luat(1)["version"] == v + 1
    assert "Giải trí 1 giờ một ngày" in me.get("/audit").text
    me.post("/con/1/gioi-han", data={"muc": "tro_choi", "phut": "0"})
    assert kho.luat(1)["limits"] == {"giai_tri": 60}


@pytest.mark.parametrize("con, muc, phut", [(1, "tro_choi", "7"), (1, "tro_choi", "-15"), (1, "bay", "15"), (1, "chua_phan_loai", "15"), (3, "tro_choi", "15"), (1, "tro_choi", "x")])
def test_gioi_han_sai_hay_con_nguoi_khac_thi_khong_luu(kho, me, con, muc, phut):
    truoc = chup(kho)
    me.post(f"/con/{con}/gioi-han", data={"muc": muc, "phut": phut})
    assert chup(kho) == truoc


def test_xoa_du_lieu_khong_cho_choi_lai_tu_dau(kho):
    truoc = {n["ma"]: n["da_dung"] for n in kho.tinh_hinh(1, 1)["nhom"]}
    kho.xoa_du_lieu(1, 1, "127.0.0.1")
    assert truoc["tro_choi"] > 0 and {n["ma"]: n["da_dung"] for n in kho.tinh_hinh(1, 1)["nhom"]} == truoc


def test_server_ke_tung_nhom_cho_may(kho):
    may = next(m for m in kho.may_cua_con(1))
    y = kho.nhip({**may, "child_id": 1})
    g = tinh.giay_nhom(kho._su_kien(kho.engine.connect(), 1, kho.nay.date()), kho.luat(1), 1, kho.nay.date())
    assert {ma: y["nhom_may_nay"].get(ma, 0) + y["nhom_noi_khac"][ma] for ma in y["nhom_noi_khac"]} == g and '"limits"' in kho.luat_cho_may({**may, "child_id": 1})[0]
