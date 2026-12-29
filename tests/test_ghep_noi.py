"""Phiên 5. Nửa đầu gọi thẳng /api. Nửa sau chạy server thật qua TLS, nối với agent giả lập (demo/agent_gia_lap.py)."""

import json
import secrets
import socket
import threading
import time
from datetime import datetime, timedelta

import pytest
import uvicorn
from fastapi.testclient import TestClient
from sqlalchemy import update

from agent import ket_noi
from agent.dieu_phoi import LUAT_NGHI, LUAT_TAM, DieuPhoi, mo_goi
from agent.ket_noi import MayChu, TuChoi, ghep, lay_ca, sach_dia_chi
from agent.kho_may import KhoMay
from agent.may_gia import SID_BE, MayGia
from demo.agent_gia_lap import GiaLap
from server.trang_phu_huynh import HINH
from server import bang as b
from server import chung_chi
from server.app import tao_app
from server.kho import Kho
from tests.ho_tro import cac_dong

VAN_TAY = "ab" * 32


class May:
    """Một máy đã ghép, gọi API bằng token."""

    def __init__(self, app, ma, van_tay=VAN_TAY, **kem):
        self.c = TestClient(app, base_url="https://testserver")
        r = self.c.post("/api/enroll", json={"ma": ma, "ten_may": "Máy thử", "tai_khoan": "Be", "van_tay": van_tay, "dong_y": True, **kem})
        assert r.status_code == 200, r.text
        self.r = r.json()
        self.token = self.r["access"]

    def goi(self, duong, y=None, cach="POST"):
        return self.c.request(cach, "/api" + duong, json=y, headers={"Authorization": f"Bearer {self.token}"})

    def gui(self, *su_kien, khoa=None, **kem):
        return self.goi("/events", {"khoa": khoa or secrets.token_hex(16), "su_kien": list(su_kien), **kem})


def sk(luc, loai="app_stop", ten="Notepad", giay=60):
    return {"ts": luc.isoformat(), "type": loai, "subject": ten, "duration_sec": giay}


@pytest.fixture
def ma(kho):
    return kho.tao_ma_ghep(1, 1, "")["code"]


@pytest.fixture
def may(app, ma):
    return May(app, ma)


# ---------- ghép đôi ----------
def test_ma_ghep_dung_mot_lan_va_het_han(app, kho, dong_ho, ma):
    c = TestClient(app, base_url="https://testserver")
    assert c.post("/api/enroll/check", json={"ma": f"{ma[:4]}-{ma[4:].lower()}"}).json() == {"ten": "An", "hinh": "ho", "hinh_moi": "ho", "ten_ph": "Mẹ Lan"}
    May(app, ma)
    assert c.post("/api/enroll/check", json={"ma": ma}).status_code == 400
    moi = kho.tao_ma_ghep(1, 1, "")["code"]
    dong_ho.them(minutes=10, seconds=1)
    assert c.post("/api/enroll/check", json={"ma": moi}).status_code == 400


def test_khong_dong_y_thi_khong_ghep_va_ma_con_nguyen(app, kho, ma):
    c = TestClient(app, base_url="https://testserver")
    y = {"ma": ma, "ten_may": "x", "tai_khoan": "Be", "van_tay": VAN_TAY, "dong_y": False}
    assert c.post("/api/enroll", json=y).status_code == 400 and cac_dong(kho, "enrollments")
    May(app, ma)
    assert any(d["field"] == "device" and "đồng ý" in d["new"] for d in cac_dong(kho, "audit"))


def test_do_ma_ghep_thi_bi_chan(app):
    c = TestClient(app, base_url="https://testserver")
    ma = [c.post("/api/enroll/check", json={"ma": "AAAA2222"}).status_code for _ in range(31)]
    assert ma[0] == 400 and ma[-1] == 429


def test_ghep_lai_dung_may_cu_thi_ban_cu_bi_thu_hoi(app, kho, may):
    moi = May(app, kho.tao_ma_ghep(1, 1, "")["code"])
    assert may.goi("/heartbeat").status_code == 410 and moi.goi("/heartbeat").status_code == 200
    khac = May(app, kho.tao_ma_ghep(1, 1, "")["code"], "cd" * 32)
    assert moi.goi("/heartbeat").status_code == 200 == khac.goi("/heartbeat").status_code


def test_bi_mat_khong_nam_tran_trong_database(app, kho, may):
    kho.engine.dispose()
    tep = kho.tep.read_bytes() + b"".join(p.read_bytes() for p in kho.tep.parent.glob("ogk.db-wal"))
    for x in (may.r["refresh"], may.r["khoa_luat"], VAN_TAY, "Máy thử"):
        assert x.encode() not in tep


# ---------- token ----------
def test_token_15_phut_va_lam_moi(may, dong_ho):
    dong_ho.them(minutes=14, seconds=59)
    assert may.goi("/heartbeat").status_code == 200
    dong_ho.them(seconds=2)
    assert may.goi("/heartbeat").status_code == 401
    id_ = may.r["device_id"]
    may.token = may.c.post("/api/token", json={"device_id": id_, "refresh": may.r["refresh"]}).json()["access"]
    assert may.goi("/heartbeat").status_code == 200
    assert may.c.post("/api/token", json={"device_id": id_, "refresh": "sai"}).status_code == 401
    assert may.c.post("/api/token", json={"device_id": 1, "refresh": may.r["refresh"]}).status_code == 401  # bí mật của máy này, tên máy khác


def test_token_bi_sua_thi_khong_dung_duoc(may):
    id_, han, ky = may.token.split(".")
    for t in ("", "abc", f"1.{han}.{ky}", f"{id_}.{int(han) + 9999}.{ky}", f"{id_}.{han}.{'0' * 64}"):
        may.token = t
        for cach, duong in (("POST", "/heartbeat"), ("GET", "/policy"), ("POST", "/ticket")):
            assert may.goi(duong, cach=cach).status_code == 401


def test_go_may_thi_token_con_han_cung_bi_tu_choi_ngay(kho, may):
    kho.go_may(1, may.r["device_id"], "")
    assert may.goi("/heartbeat").status_code == 410 and may.gui().status_code == 410
    assert may.c.post("/api/token", json={"device_id": may.r["device_id"], "refresh": may.r["refresh"]}).status_code == 410


# ---------- luật ----------
def test_luat_co_chu_ky_va_moi_may_mot_khoa(app, kho, may):
    r = may.goi("/policy", cach="GET").json()
    luat = mo_goi(r["goi"], r["chu_ky"], may.r)
    assert luat["version"] == kho.luat(1)["version"] and any(m["domain"] == "tongdai111.vn" for m in luat["luon_mo"])
    assert mo_goi(r["goi"].replace('"quota_weekday": ', '"quota_weekday": 9'), r["chu_ky"], may.r) is None
    khac = May(app, kho.tao_ma_ghep(1, 1, "")["code"], "cd" * 32)
    assert mo_goi(r["goi"], r["chu_ky"], khac.r) is None


# ---------- sự kiện ----------
def test_gui_lai_cung_mot_lo_chi_tinh_mot_lan(kho, may, dong_ho):
    truoc, khoa = len(cac_dong(kho, "events")), secrets.token_hex(16)
    assert [may.gui(sk(dong_ho.luc), khoa=khoa).json()["ket_qua"] for _ in range(3)] == ["nhan", "trung", "trung"]
    assert len(cac_dong(kho, "events")) == truoc + 1


def test_su_kien_la_bi_bo_ma_khong_mat_ca_lo(kho, may, dong_ho):
    nay = dong_ho.luc
    r = may.gui(sk(nay, "domain_query", "vnexpress.net", 0), sk(nay, "domain_query", "https://a.example/tim?q=bi+mat", 0),
                sk(nay, "override_granted", "", 3600), sk(nay, "chup_man_hinh"), sk(nay + timedelta(hours=1)),
                sk(nay - timedelta(days=91)), sk(nay, giay=-5), sk(nay, giay=10**6), {**sk(nay), "ts": "hôm qua"})
    assert r.status_code == 200
    assert [d["subject"] for d in cac_dong(kho, "events", device_id=may.r["device_id"])] == ["vnexpress.net"]


def test_may_chi_ghi_duoc_cho_dung_con_cua_minh(kho, may, dong_ho):
    may.gui({**sk(dong_ho.luc), "child_id": 2, "device_id": 1, "policy_id": 2})
    (e,) = cac_dong(kho, "events", device_id=may.r["device_id"])
    assert e["child_id"] == 1 and e["policy_id"] == kho.luat(1)["id"]


def test_yeu_cau_trung_khong_lam_ket_hang_cho(kho, may, dong_ho):
    luc = dong_ho.luc.isoformat()
    xin = {"luc": luc, "loai": "more_time", "phut": 15, "ten": "", "ly_do": "a"}
    la = {"luc": luc, "loai": "wrong_block", "phut": None, "ten": "chua-tung-chan.example", "ly_do": "a"}
    assert may.gui(sk(dong_ho.luc), yeu_cau=[xin, xin, la]).status_code == 200
    assert len([y for y in cac_dong(kho, "requests", child_id=1, kind="more_time") if y["status"] == "pending"]) == 1
    assert cac_dong(kho, "events", device_id=may.r["device_id"], type="app_stop")


def test_xin_luc_mat_mang_tu_hom_qua_khong_lam_mat_yeu_cau_hom_nay(kho, may, dong_ho):
    dong_ho.them(days=1)
    hom_qua = dong_ho.luc
    dong_ho.them(days=1)
    may.token = may.c.post("/api/token", json={"device_id": may.r["device_id"], "refresh": may.r["refresh"]}).json()["access"]
    xin = lambda luc, ly_do: {"luc": luc.isoformat(), "loai": "more_time", "phut": 30, "ten": "", "ly_do": ly_do}
    truoc = {y["id"] for y in cac_dong(kho, "requests", child_id=1)}
    assert may.gui(yeu_cau=[xin(hom_qua, "tối qua"), xin(dong_ho.luc, "hôm nay")]).status_code == 200
    moi = {(y["created_at"][:10], y["reason"]) for y in cac_dong(kho, "requests", child_id=1) if y["id"] not in truoc}
    assert moi == {("2026-12-25", "tối qua"), ("2026-12-26", "hôm nay")}


def test_su_kien_truoc_luc_xoa_du_lieu_thi_khong_nhan_lai(app, kho, may, dong_ho):
    cu = dong_ho.luc
    dong_ho.them(minutes=5)
    kho.xoa_du_lieu(1, 1, "")
    moi = May(app, kho.tao_ma_ghep(1, 1, "")["code"])
    dong_ho.them(minutes=1)
    moi.gui(sk(cu), sk(dong_ho.luc, giay=30))
    assert [e["duration_sec"] for e in cac_dong(kho, "events", child_id=1)] == [30]


def test_nhip_tim_gui_trang_thai_quota_va_phien_ban_luat(app, kho, me, may):
    """Mục 4.3 của đề."""
    ban = kho.luat(1)["version"]
    bao = {"trang_thai": "khoa", "da_dung": 2700, "policy_version": ban}
    assert may.goi("/heartbeat", bao).status_code == 200
    trang = me.get("/tong-quan").text
    assert "đã khóa, đã dùng 45 phút" in trang and "đã nhận luật mới nhất" in trang
    may.goi("/heartbeat", {**bao, "policy_version": ban - 1})
    assert "chưa nhận luật mới" in me.get("/tong-quan").text
    for sai in ({"trang_thai": "la"}, {"da_dung": -1}, {"da_dung": 86401}, {"policy_version": "x"}):
        assert may.goi("/heartbeat", {**bao, **sai}).status_code == 400
    kho.go_may(1, may.r["device_id"], "")
    (d,) = cac_dong(kho, "devices", id=may.r["device_id"])
    assert d["state"] is d["used_sec"] is d["policy_version"] is None


def test_nhip_tim_cong_ca_gio_dung_o_may_khac(app, kho, may, dong_ho):
    truoc = may.goi("/heartbeat").json()
    may.gui(sk(dong_ho.luc, giay=120))
    khac = May(app, kho.tao_ma_ghep(1, 1, "")["code"], "cd" * 32).goi("/heartbeat").json()
    y = may.goi("/heartbeat").json()
    assert (y["dung_may_nay"], y["dung_noi_khac"]) == (120, truoc["dung_noi_khac"])
    assert (khac["dung_may_nay"], khac["dung_noi_khac"]) == (0, truoc["dung_noi_khac"] + 120)


def test_ve_khay_mo_dung_trang_cua_be_va_chi_mot_lan(app, may):
    duong = may.goi("/ticket").json()["duong"]
    c = TestClient(app, base_url="https://testserver")
    assert "Chào An!" in c.get(duong).text
    assert TestClient(app, base_url="https://testserver").get(duong).status_code == 400


def test_api_khong_nhan_cookie_va_web_khong_nhan_token(app, me, may):
    c = TestClient(app, base_url="https://testserver", cookies=dict(me.cookies))
    assert c.post("/api/heartbeat").status_code == 401
    assert "Tổng quan" not in may.c.get("/tong-quan", headers={"Authorization": f"Bearer {may.token}"}).text


# ---------- phần của agent, không cần mạng ----------
@pytest.mark.parametrize("chu, dung", [("192.168.1.5", "https://192.168.1.5:8443"), ("https://ogk.example:9000/x?y", "https://ogk.example:9000"),
                                       (" https://[::1] ", "https://[::1]:8443")])
def test_dia_chi_server(chu, dung):
    assert sach_dia_chi(chu) == dung


@pytest.mark.parametrize("chu", ["http://192.168.1.5", "", "https://", "https://a:b", "ftp://a"])
def test_dia_chi_server_sai(chu):
    with pytest.raises(TuChoi):
        sach_dia_chi(chu)


def test_lo_dut_giua_chung_thi_giu_nguyen_khoa_va_ranh_gioi(tmp_path):
    k = KhoMay(tmp_path / "a.db")
    them = lambda i: k.xep_hang("su_kien", "2026-12-24T18:00:00+07:00", {"ts": "2026-12-24T18:00:00+07:00", "i": i})
    for i in range(3):
        them(i)
    khoa, den, dong = k.lay_lo(2)
    them(3)
    k.dong()
    k = KhoMay(tmp_path / "a.db")  # dịch vụ bị giết rồi chạy lại
    assert k.lay_lo(2) == (khoa, den, dong) and [nd["i"] for _, nd in dong] == [0, 1]
    k.xong_lo(den, [])
    khoa2, _, dong2 = k.lay_lo(500)
    assert khoa2 != khoa and [nd["i"] for _, nd in dong2] == [2, 3]


def nhip_gia(luc, **kem):
    return {"gio": luc.isoformat(), "ngay": luc.date().isoformat(), "khoa": False, "dung_may_nay": 0, "dung_noi_khac": 0, "phien_ban": 0,
            "cong": [], "cho": [], "tra_loi": [], **kem}


@pytest.fixture
def dp(tmp_path):
    kho, may = KhoMay(tmp_path / "a.db"), MayGia()
    kho.dat("bi_mat", may.cat_kin(json.dumps({"device_id": 5, "refresh": "r", "khoa_luat": "k"})))
    kho.dat("cau_hinh", {"sid": SID_BE, "tai_khoan": "Be", "ten": "An", "server": "https://x", "ca": ""})
    return DieuPhoi(may, kho)


def goi_luat(khoa="k", **kem):
    from server.mat_ma import hmac_chu
    goi = json.dumps({**LUAT_TAM, "device_id": 5, "version": 3, **kem})
    return goi, hmac_chu(khoa, goi)


def test_chi_ap_luat_dung_chu_ky_dung_may_va_khong_lui_phien_ban(dp):
    assert dp.luat is LUAT_TAM
    assert not dp.ap_luat(*goi_luat("khoa khac")) and not dp.ap_luat(*goi_luat(device_id=6)) and dp.luat is LUAT_TAM
    assert dp.ap_luat(*goi_luat()) and dp.luat["version"] == 3
    assert not dp.ap_luat(*goi_luat(version=2, quota_weekday=999)) and dp.luat["version"] == 3


def test_luat_luu_tren_may_bi_sua_thi_khong_duoc_ap(dp):
    goi, ky = goi_luat()
    dp.ap_luat(goi, ky)
    dp.kho.dat("goi_luat", [goi.replace('"quota_weekday": 60', '"quota_weekday": 999'), ky])
    moi = DieuPhoi(dp.may, dp.kho)
    assert moi.luat is LUAT_TAM and moi.ap_nhip(nhip_gia(dp.nay(), phien_ban=3))  # và xin lại từ server


def test_khoa_ngay_tu_go_sau_7_ngay_mat_lien_lac(dp):
    goc = dp.nay()
    dp.ap_nhip(nhip_gia(goc, khoa=True))
    assert dp._khoa(goc + timedelta(days=6)) and not dp._khoa(goc + timedelta(days=7, seconds=1))


def test_chinh_dong_ho_luc_mat_mang_thi_so_lieu_duoc_sua_lai(tmp_path, dp):
    that = dp.nay()
    dp.ap_luat(*goi_luat(schedule=["1" * 48] * 7))
    dp.may.chinh_dong_ho(days=1)  # bé tắt máy, chỉnh sang mai rồi bật lại lúc không có mạng
    dp = DieuPhoi(dp.may, dp.kho)
    for _ in range(90):
        dp.may.troi()
        dp.nhip()
        dp.khay_goi({"viec": "nhip", "hien": True, "ranh": 0, "pid": 1})
    dp.chot_doan()
    luc = that + timedelta(seconds=90)
    assert dp._da_dung(that.date()) == 0
    dp.ap_nhip(nhip_gia(luc))
    assert dp._da_dung(that.date()) >= 85  # số phút dùng ở "ngày mai" được dồn về hôm nay
    gio = [datetime.fromisoformat(nd["ts"]) for _, _, nd in dp.kho.hang("su_kien")]
    assert gio and all(that - timedelta(seconds=5) <= g <= luc for g in gio)


def test_dong_ho_windows_sai_san_thi_khong_do_cho_be(dp):
    """Gặp thật trong máy ảo: đồng hồ chậm nửa giờ, mỗi lần dịch vụ chạy lại là lịch sử ghi bé lùi đồng hồ."""
    that = dp.nay() + timedelta(minutes=31)
    dp.ap_nhip(nhip_gia(that))
    for _ in range(2):
        dp.luu()
        dp = DieuPhoi(dp.may, dp.kho)
        assert not dp.kho.hang("nhat_ky") and abs(dp.nay() - that) < timedelta(seconds=2)  # và vẫn nhớ giờ đúng khi chưa có mạng
    dp.luu()
    dp.may.chinh_dong_ho(hours=-3)
    dp = DieuPhoi(dp.may, dp.kho)
    assert len(dp.kho.hang("nhat_ky")) == 1 and dp.nay() >= that - timedelta(seconds=2)  # lùi thật lúc tắt máy thì vẫn bị ghi


def test_mat_database_tren_may_thi_so_da_dung_khong_ve_0(dp):
    dp.ap_nhip(nhip_gia(dp.nay(), dung_may_nay=1200, dung_noi_khac=600))
    assert dp._da_dung(dp.nay().date()) == 1800


def test_cau_tra_loi_cua_ba_me_hien_dung_mot_lan(dp):
    cu = {"id": 1, "loai": "more_time", "dong_y": True, "phut": 15, "ten": "", "loi_nhan": ""}
    dp.ap_nhip(nhip_gia(dp.nay(), tra_loi=[cu]))
    assert not dp._viec  # vừa ghép xong thì không hiện lại chuyện cũ
    for _ in range(2):
        dp.ap_nhip(nhip_gia(dp.nay(), tra_loi=[{**cu, "id": 2, "dong_y": False}, cu]))
    assert [v[1] for v in dp._viec] == ["tra_loi"] and dp._viec[0][2]["dong_y"] is False


# ---------- server thật, TLS thật, agent giả lập ----------
class Server:
    def __init__(self, thu_muc, cong=0):
        self.kho = Kho(thu_muc / "ogk.db")
        tep, khoa, ca = chung_chi.chuan_bi(thu_muc, (["localhost"], ["127.0.0.1"]))
        self.thu_muc, self.cong = thu_muc, cong
        if not cong:
            with socket.socket() as s:
                s.bind(("127.0.0.1", 0))
                self.cong = s.getsockname()[1]
        self.sv = uvicorn.Server(uvicorn.Config(tao_app(self.kho, ca), host="127.0.0.1", port=self.cong, log_level="error", ssl_certfile=tep,
                                                ssl_keyfile=khoa, ws="websockets-sansio", timeout_graceful_shutdown=1))
        self.luong = threading.Thread(target=self.sv.run, daemon=True)
        self.luong.start()
        doi(lambda: self.sv.started, 10)
        self.dia_chi = f"https://127.0.0.1:{self.cong}"

    def tat(self):
        self.sv.should_exit = True
        self.luong.join(10)
        self.kho.engine.dispose()


def doi(dieu_kien, giay=5.0):
    """Đợi tới khi đúng, trả số giây đã đợi. Quá hạn thì hỏng."""
    dau = time.monotonic()
    while time.monotonic() - dau < giay:
        if dieu_kien():
            return time.monotonic() - dau
        time.sleep(.02)
    pytest.fail(f"đợi {giay} giây vẫn chưa xong")


class Nha:
    """Mẹ, một bé, server thật và agent giả lập đã ghép, mỗi giây một nhịp như thật."""

    def __init__(self, thu_muc):
        self.d = thu_muc
        (thu_muc / "sv").mkdir()
        self.sv = Server(thu_muc / "sv")
        k = self.sv.kho
        k.them_phu_huynh("Mẹ Thử", "me@example.com", "mat khau de test")
        self.me = cac_dong(k, "accounts", role="parent")[0]["id"]
        k.them_con(self.me, "Bé", 9, "ho", "be@example.com", "mat khau cua be", "")
        self.con = cac_dong(k, "children")[0]["id"]
        with k.ghi() as c:  # mở máy cả ngày, để test chạy giờ nào cũng được
            c.execute(update(b.policies).values(schedule=["1" * 48] * 7, quota_weekday=600, quota_weekend=600))
        self.kho = KhoMay(thu_muc / "agent.db")
        self.ca = lay_ca(self.sv.dia_chi)
        self.ghep()

    def ghep(self):
        ghep(self.kho, MayGia(), self.sv.dia_chi, self.ca, self.sv.kho.tao_ma_ghep(self.me, self.con, "")["code"], "Máy thử", SID_BE, "Be")
        self.bat()

    def bat(self):
        self.bao, self.dung = [], threading.Event()
        self.g = GiaLap(self.kho, lambda x: self.bao.append(str(x)))
        self.g.noi.bat()

        def vong():
            while not self.dung.wait(.2):  # nhanh hơn thật (1 giây) để test đỡ chờ
                self.g.nhip()
        self.luong = threading.Thread(target=vong, daemon=True)
        self.luong.start()
        doi(lambda: self.g.dp.co_mang and self.g.noi._ws and self.g.may.khay)
        doi(lambda: self.g.dp.luat["version"] >= 1)

    def nghi(self):
        self.dung.set()
        self.luong.join(5)
        self.g.noi.tat()

    def tat(self):
        self.nghi()
        self.sv.tat()


@pytest.fixture
def nha(tmp_path, monkeypatch):
    monkeypatch.setattr(ket_noi, "CHO_LAI", 1)
    n = Nha(tmp_path)
    yield n
    n.tat()


def test_khoa_mo_cong_gio_doi_luat_deu_toi_may_duoi_5_giay(nha):
    k, dp = nha.sv.kho, nha.g.dp
    k.dat_khoa(nha.me, nha.con, True, "")
    doi(lambda: nha.g.may.khoa)
    k.dat_khoa(nha.me, nha.con, False, "")
    doi(lambda: not nha.g.may.khoa)
    k.cong_gio(nha.me, nha.con, 15, "")
    doi(lambda: dp.tinh_trang()["cong_them"] == 15)
    k.bot_gio(nha.me, nha.con, 15, "")
    doi(lambda: dp.tinh_trang()["cong_them"] == 0)
    k.tam_nghi(nha.me, nha.con, True, "")
    doi(lambda: dp.tinh_trang()["nghi_den"] and dp.hoi_ten_mien("wikipedia.org") is None)
    k.tam_nghi(nha.me, nha.con, False, "")
    doi(lambda: not dp.tinh_trang()["nghi_den"] and dp.hoi_ten_mien("wikipedia.org"))
    assert dp.luat["eye_break"] is True
    k.doi_hinh(nha.me, nha.con, "ky-lan", HINH, "")
    doi(lambda: dp.tinh_trang()["hinh"] == "ky-lan" and nha.kho.doc("cau_hinh")["hinh_moi"] == "ky-lan")
    k.dat_ten_mien(nha.me, nha.con, "example.org", False, "")
    doi(lambda: not dp.hoi_ten_mien("www.example.org")["cho"])


def test_ba_me_nhan_thi_hien_mot_lan_tren_may_con(nha):
    k = nha.sv.kho
    k.nhan_con(nha.me, nha.con, "Ăn cơm nào  con ơi!")
    doi(lambda: any("Ăn cơm nào con ơi!" in x for x in nha.bao))
    nha.g.noi.gui_ngay()
    doi(lambda: k.loi_nhan(nha.con)[0]["shown_at"])
    nha.g.noi.gui_ngay()
    time.sleep(1)  # năm nhịp nữa cũng không được hiện lại
    assert sum("Ăn cơm nào con ơi!" in x for x in nha.bao) == 1


def test_xin_gio_me_duyet_be_thay_cau_tra_loi(nha):
    k, dp = nha.sv.kho, nha.g.dp
    nha.g.lenh("xin 30")
    assert nha.bao[-1] == "{'ket_qua': 'gui'}"  # server đã nhận thật thì mới được nói là đã gửi
    (y,) = k.yeu_cau(nha.me, True)
    assert y["minutes"] == 30 and dp.dang_xin()[0] == 30
    k.tra_loi(nha.me, y["id"], True, 30, "Con nhớ nghỉ mắt", "")
    doi(lambda: any("tra_loi" in x and "nghỉ mắt" in x for x in nha.bao))
    assert dp.tinh_trang()["cong_them"] == 30 and dp.dang_xin() is None


def test_bao_chan_nham_duoc_duyet_thi_mo_duoc(nha):
    k, dp = nha.sv.kho, nha.g.dp
    k.dat_ten_mien(nha.me, nha.con, "hoc.example.org", False, "")
    doi(lambda: not dp.hoi_ten_mien("hoc.example.org")["cho"])
    nha.g.lenh("bao example.org")  # sự kiện chỉ có tên cấp hai, luật thì chặn tên miền con
    (y,) = k.yeu_cau(nha.me, True)
    k.tra_loi(nha.me, y["id"], True, None, "", "")
    doi(lambda: dp.hoi_ten_mien("hoc.example.org")["cho"])


def test_mat_mang_van_ap_luat_va_co_mang_thi_gui_bu_khong_trung(nha):
    k, dp, g = nha.sv.kho, nha.g.dp, nha.g
    nha.sv.kho.dat_ten_mien(nha.me, nha.con, "example.org", False, "")
    doi(lambda: not dp.hoi_ten_mien("example.org")["cho"])
    g.lenh("ngat")
    doi(lambda: not dp.co_mang)
    g.lenh("xin 15")
    assert nha.bao[-1] == "{'ket_qua': 'luu'}"  # mất mạng thì không được nói đã gửi
    assert not dp.hoi_ten_mien("example.org")["cho"] and dp.hoi_ten_mien("example.net")["cho"]
    assert not k.yeu_cau(nha.me, True)

    goc, mat = g.noi.may_chu.goi, []

    def mat_tra_loi(cach, duong, *a, **kem):  # server đã nhận nhưng câu trả lời bị mất trên đường về
        r = goc(cach, duong, *a, **kem)
        if duong == "/events" and len(mat) < 2:
            mat.append(1)
            raise OSError("mất câu trả lời")
        return r
    g.noi.may_chu.goi = mat_tra_loi
    g.lenh("noi")
    doi(lambda: len(mat) == 2 and dp.co_mang and not nha.kho.hang(), 10)
    assert len(k.yeu_cau(nha.me, True)) == 1
    ds = [(e["type"], e["subject"], e["ts"], e["duration_sec"]) for e in cac_dong(k, "events")]
    assert ("domain_query", "example.net") in [d[:2] for d in ds] and len(ds) == len(set(ds))  # đủ và không dòng nào lặp


def test_server_tat_roi_mo_lai_thi_agent_tu_noi(nha):
    nha.sv.tat()
    doi(lambda: not nha.g.dp.co_mang, 8)
    nha.sv = Server(nha.d / "sv", nha.sv.cong)
    doi(lambda: nha.g.dp.co_mang and nha.g.noi._ws, 15)


def test_go_may_va_xoa_du_lieu_thi_may_xoa_sach(nha):
    nha.g.dp.hoi_ten_mien("example.net")
    nha.sv.kho.xoa_du_lieu(nha.me, nha.con, "")
    doi(lambda: nha.g.dp.nghi)
    dp = nha.g.dp
    assert dp.luat is LUAT_NGHI and dp.hoi_ten_mien("example.com") is None and not dp.tinh_trang()["da_ghep"]
    assert not nha.kho.hang() and nha.kho.doc("bi_mat") is None and nha.kho.doc("goi_luat") is None
    tep = b"".join(p.read_bytes() for p in nha.d.glob("agent.db*"))
    assert b"example.net" not in tep and "Mẹ Thử".encode() not in tep
    time.sleep(.6)
    assert nha.g.may.khay and not nha.kho.hang()  # biểu tượng vẫn hiện, nhưng không ghi gì nữa
    nha.nghi()
    nha.ghep()  # ghép lại thì dùng tiếp được
    assert not nha.g.dp.nghi and nha.g.dp.tinh_trang()["ten"] == "Bé"


def test_chi_tin_dung_ca_da_ghim(nha, tmp_path):
    (tmp_path / "la").mkdir()
    ca_la = chung_chi.chuan_bi(tmp_path / "la", (["localhost"], ["127.0.0.1"]))[2].read_text(encoding="ascii")
    with pytest.raises(OSError, match="CERTIFICATE_VERIFY_FAILED"):
        MayChu(nha.sv.dia_chi, ca_la).goi("GET", "/ca")
    with pytest.raises(OSError):  # đúng CA nhưng tên máy không có trong chứng chỉ
        MayChu(f"https://127.0.0.2:{nha.sv.cong}", nha.ca).goi("GET", "/ca")


def test_ws_khong_co_token_thi_bi_tu_choi(nha):
    from websockets.exceptions import InvalidStatus
    from websockets.sync.client import connect
    with pytest.raises(InvalidStatus):
        connect(nha.sv.dia_chi.replace("https", "wss") + "/api/ws", ssl=MayChu(nha.sv.dia_chi, nha.ca).tls, proxy=None, open_timeout=5)


def test_token_het_han_giua_chung_thi_tu_xin_lai(nha):
    nha.g.noi._access = "1.1." + "0" * 64
    nha.g.noi.mot_nhip()
    assert nha.g.dp.co_mang
