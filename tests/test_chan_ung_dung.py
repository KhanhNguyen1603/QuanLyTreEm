"""Chặn ứng dụng (F2) và luật tường lửa, từ danh sách trên server tới lúc tắt tiến trình trên máy giả."""

import hashlib
import ipaddress
import re

import pytest

from agent import tuong_lua
from agent.dieu_phoi import BAO_APP_LAI, LUU_BAI
from agent.tinh_toan.ten_mien import DOH
from tests.ho_tro import cac_dong
from tests.test_agent import Be
from tests.test_ghep_noi import May, doi, ma, nha  # noqa: F401

bam = lambda noi_dung: hashlib.sha256(noi_dung.encode()).hexdigest()
GAME = {"name": "Trò chơi thử", "exe": "game.exe", "sha256": bam("game"), "category": "tro_choi", "action": "block"}


class BeApp(Be):
    """Mỗi giây soát ứng dụng một lần, như luồng riêng của dịch vụ."""

    def chay(self, giay=1):
        for _ in range(giay):
            super().chay()
            self.dp.soat_ung_dung()
        return self

    def doi_luat(self, **luat):
        self.kho.dat("luat", {**self.dp.luat, **luat})
        self.dp.nap()


@pytest.fixture
def be(tmp_path):
    return BeApp(tmp_path, apps=[GAME]).chay(5)


# ---------- trên máy ----------
@pytest.mark.parametrize("duong, noi_dung", [(r"C:\Games\game.exe", "game"), (r"C:\Users\Be\notepad.exe", "game"), (r"C:\Games\GAME.EXE", "ban moi")])
def test_tat_ngay_va_noi_ly_do_ke_ca_khi_doi_ten(be, duong, noi_dung):
    be.may.chay(duong, noi_dung)
    be.chay(3)
    assert not be.may.chuong_trinh and be.su_kien("blocked_app")[0]["subject"] == "Trò chơi thử"
    assert be.lan("mo", "bi_chan")[0][3] == {"ten": "Trò chơi thử", "con": 0}
    (b,) = be.dp.bi_chan()
    assert (b["ten"], b["la_web"], b["ly_do"]) == ("Trò chơi thử", False, "ba mẹ chặn riêng ứng dụng này")


def test_ung_dung_khac_va_tien_trinh_he_thong_khong_bi_dung_toi(be):
    be.may.chay(r"C:\Users\Be\bai-tap.exe")
    be.may.chay(r"C:\Windows\explorer.exe", "game")  # có trùng mã băm đi nữa cũng không tắt đồ của Windows
    be.chay(5)
    assert len(be.may.chuong_trinh) == 2 and not be.su_kien("blocked_app")


def test_dang_mo_ma_ba_me_vua_chan_thi_cho_luu_bai(be):
    be.doi_luat(apps=[{**GAME, "action": "allow"}])
    be.may.chay(r"C:\Games\game.exe", "game")
    be.chay(3)
    be.doi_luat(apps=[GAME])
    be.chay(3)
    assert be.may.chuong_trinh and be.lan("mo", "bi_chan")[0][3]["con"] == LUU_BAI
    be.chay(LUU_BAI)
    assert not be.may.chuong_trinh


def test_ba_me_doi_y_trong_luc_cho_thi_thoi_khong_tat(be):
    be.doi_luat(apps=[{**GAME, "action": "allow"}])
    be.may.chay(r"C:\Games\game.exe", "game")
    be.chay(2)
    be.doi_luat(apps=[GAME])
    be.chay(5)
    be.doi_luat(apps=[{**GAME, "action": "allow"}])
    be.chay(LUU_BAI + 5)
    assert be.may.chuong_trinh


def test_mo_lai_lien_tuc_van_giai_thich_nhung_khong_ngap_su_kien(be):
    for _ in range(3):
        be.may.chay(r"C:\Games\game.exe", "game")
        be.chay(BAO_APP_LAI + 1)
    assert len(be.lan("mo", "bi_chan")) == 3 and len(be.su_kien("blocked_app")) == 1


def test_mo_lai_nhanh_lan_nao_cung_bao_nhung_tu_mo_lien_tuc_thi_thoi(be):
    for lan in range(1, 6):
        be.may.chay(r"C:\Games\game.exe", "game")
        be.chay(4)
        assert len(be.lan("mo", "bi_chan")) == lan
    for _ in range(40):  # ứng dụng tự mở lại mỗi giây
        be.may.chay(r"C:\Games\game.exe", "game")
        be.chay()
    assert len(be.lan("mo", "bi_chan")) <= 12


def test_bao_chan_nham_mot_ung_dung(be):
    be.may.chay(r"C:\Games\game.exe", "game")
    be.chay(2)
    tra = be.dp.khay_goi({"viec": "yeu_cau", "loai": "wrong_block", "ten": "Trò chơi thử", "ly_do": "Cô giáo cho dùng"})
    assert tra == {"ket_qua": "luu"} and be.dp.bi_chan()[0]["da_bao"]


def test_may_chua_ghep_thi_khong_gom_danh_sach_ung_dung(be):
    be.may.chay(r"C:\Users\Be\la.exe")
    be.chay(3)
    assert not be.kho.hang("ung_dung")


# ---------- tường lửa ----------
def test_luat_tuong_lua_khong_chan_dns_cua_chinh_may():
    ds = tuong_lua.luat()
    assert len(ds) == 4 and all(x["ten"].startswith("OGK-") for x in ds)
    for x in ds:
        for khoang in x["dia_chi"].split(","):
            if "-" in khoang:
                dau, cuoi = map(ipaddress.ip_address, khoang.split("-"))
                assert not dau <= ipaddress.ip_address("127.0.0.1") <= cuoi
            else:
                assert ipaddress.ip_address("::1") not in ipaddress.ip_network(khoang) if ":" in khoang else khoang != "127.0.0.1"
    assert {x["cong"] for x in ds} == {"53,853", "443"} and len(DOH) >= 5


# ---------- danh sách trên server ----------
def app_(ten, exe, noi_dung):
    return {"name": ten, "exe": exe, "sha256": bam(noi_dung)}


@pytest.fixture
def may(app, ma):  # noqa: F811
    return May(app, ma)


def dong(kho, noi_dung):
    return next(a for a in kho.luat(1)["apps"] if a["sha256"] == bam(noi_dung))


def test_ung_dung_moi_vao_danh_sach_va_ba_me_thay_chu_moi(kho, me, may):
    truoc = kho.luat(1)["version"]
    assert may.gui(ung_dung=[app_("Đua xe", "duaxe.exe", "a"), app_("Zalo", "Zalo.exe", "z")]).status_code == 200
    assert (dong(kho, "a")["action"], dong(kho, "a")["category"]) == ("allow", "chua_phan_loai")  # Q14: cho chạy và báo
    assert (dong(kho, "z")["action"], dong(kho, "z")["category"]) == ("block", "mang_xa_hoi")  # nhóm này đang bị chặn
    assert kho.luat(1)["version"] == truoc + 1
    assert 'Đua xe <span class="nhan cho">Mới</span>' in me.get("/ung-dung?con=1").text and "Đua xe" not in me.get("/ung-dung?con=2").text
    may.gui(ung_dung=[app_("Tên khác", "duaxe.exe", "a")])  # gặp lại thì không đổi gì
    assert dong(kho, "a")["name"] == "Đua xe" and kho.luat(1)["version"] == truoc + 1


def test_ban_moi_cua_ung_dung_theo_lua_chon_cu_va_bat_tat_ca_hai(kho, me, may):
    may.gui(ung_dung=[app_("Đua xe", "duaxe.exe", "ban 1")])
    me.post("/con/1/app", data={"muc": bam("ban 1"), "cho": "false"})
    may.gui(ung_dung=[app_("Đua xe", "DuaXe.exe", "ban 2"), app_("Đua xe", "duaxe.exe", "ban 3")])
    assert dong(kho, "ban 2")["action"] == dong(kho, "ban 3")["action"] == "block"
    me.post("/con/1/app", data={"muc": bam("ban 1"), "cho": "true"})
    assert dong(kho, "ban 3")["action"] == "allow" and re.sub(r'<details class="co-gi".*?</details>', "", me.get("/ung-dung?con=1").text, flags=re.S).count("Đua xe") == 2  # khác tên tệp thì hai dòng


def test_chan_ca_nhom_thi_ung_dung_trong_nhom_cung_bi_chan(kho, me):
    la = lambda ten: next(a["action"] for a in kho.luat(1)["apps"] if a["name"] == ten)
    r = me.post("/con/1/nhom", data={"muc": "tro_choi", "cho": "false"}, headers={"HX-Request": "true"})
    assert la("Minecraft") == "block" and la("Notepad") == "allow" and r.headers["HX-Refresh"] == "true"
    me.post("/con/1/app", data={"muc": next(a["sha256"] for a in kho.luat(1)["apps"] if a["name"] == "Minecraft"), "cho": "true"})
    assert la("Minecraft") == "allow" and la("Cờ vua") == "block"  # vẫn mở riêng một cái được


@pytest.mark.parametrize("sai", [{"exe": r"C:\Users\Be\bi-mat\a.exe"}, {"sha256": "abc"}, {"name": "x" * 81}, {"exe": ""}])
def test_khong_nhan_duong_dan_hay_ma_bam_hong(kho, may, sai):
    truoc = kho.luat(1)
    assert may.gui(ung_dung=[{**app_("A", "a.exe", "a"), **sai}]).status_code == 400 and kho.luat(1) == truoc


def test_danh_sach_ung_dung_co_gioi_han(kho, may):
    for i in range(3):
        may.gui(ung_dung=[app_("x", f"x{i}-{j}.exe", f"{i}-{j}") for j in range(150)])
    assert len(kho.luat(1)["apps"]) == 300


# ---------- từ đầu tới cuối ----------
def test_be_mo_game_me_chan_roi_be_bao_nham_me_mo_lai(nha):  # noqa: F811
    k, g = nha.sv.kho, nha.g
    g.lenh("chay game.exe")
    doi(lambda: any(a["exe"] == "game.exe" for a in k.luat(nha.con)["apps"]), 8)
    a = next(a for a in k.luat(nha.con)["apps"] if a["exe"] == "game.exe")
    k.dat_ung_dung(nha.me, nha.con, a["sha256"], False, "")
    doi(lambda: any(f"'con': {LUU_BAI}" in x for x in nha.bao))
    g.may.chuong_trinh.clear()  # bé tự đóng, rồi mở lại
    g.lenh("chay game.exe")
    doi(lambda: not g.may.chuong_trinh)
    g.lenh(f"bao {a['name']}")
    (y,) = k.yeu_cau(nha.me, True)
    k.tra_loi(nha.me, y["id"], True, None, "", "")
    doi(lambda: next(x for x in g.dp.luat["apps"] if x["exe"] == "game.exe")["action"] == "allow")
    g.lenh("chay game.exe")
    doi(lambda: g.dp._app_dang_chay)
    assert g.may.chuong_trinh and [e["subject"] for e in cac_dong(k, "events", type="blocked_app")] == [a["name"]]
