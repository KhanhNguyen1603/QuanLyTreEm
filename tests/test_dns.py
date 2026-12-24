"""DNS proxy chạy thật trên cổng ngẫu nhiên của máy này, hỏi một máy chủ DNS giả. Không đụng DNS của máy."""

import socket
import struct
import threading

import pytest

from agent import dns_proxy, goi_dns as g
from agent.dns_may import DnsMay, lenh_dat
from agent.dns_proxy import KIEM, TTL_TOI_DA, DnsProxy, hoi_may_chu


class MayChuGia:
    """Trả 192.0.2.7 cho mọi tên. Tên bắt đầu bằng "to" thì trả gói lớn, phải hỏi lại bằng TCP."""

    def __init__(self):
        self.da_hoi = []
        self.u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.u.bind(("127.0.0.1", 0))
        self.cong = self.u.getsockname()[1]
        self.t = socket.create_server(("127.0.0.1", self.cong))
        threading.Thread(target=self._udp, daemon=True).start()
        threading.Thread(target=self._tcp, daemon=True).start()

    def _tra(self, goi):
        h = g.doc_hoi(goi)
        self.da_hoi.append(h.ten)
        so = 60 if h.ten.startswith("to") else 1
        return h, g.tao_tra(h, g.OK, [(h.ten, g.A, 3600, bytes([192, 0, 2, 7 + i])) for i in range(so)] if h.loai == g.A else [])

    def _udp(self):
        while True:
            try:
                goi, ai = self.u.recvfrom(4096)
            except OSError:
                return
            h, tra = self._tra(goi)
            if len(tra) > 512:
                tra = struct.pack("!6H", h.ma, 0x8380, 1, 0, 0, 0) + h.cau_hoi
            self.u.sendto(tra, ai)

    def _tcp(self):
        while True:
            try:
                k, _ = self.t.accept()
            except OSError:
                return
            with k:
                dai = struct.unpack("!H", k.recv(2))[0]
                tra = self._tra(k.recv(dai))[1]
                k.sendall(struct.pack("!H", len(tra)) + tra)

    def dong(self):
        self.u.close()
        self.t.close()


@pytest.fixture
def tren():
    m = MayChuGia()
    yield m
    m.dong()


@pytest.fixture
def proxy(tren):
    def hoi(ten):
        if ten.endswith("bo-qua.example"):
            return None
        if ten.endswith("hong.example"):
            raise ValueError
        return {"cho": not ten.endswith("chan.example"), "doi_sang": "an-toan.example" if ten == "tim.example" else None}
    p = DnsProxy(hoi, lambda: ["127.0.0.1"], (("127.0.0.1", 0), ("::1", 0)), tren.cong)
    p.bat()
    yield p
    p.tat()


def hoi(p, ten, loai=g.A, nghe=0):
    tra = hoi_may_chu(g.tao_hoi(0x1234, ten, loai), *p.dang_nghe[nghe], 3)
    return g.doc_hoi(tra).co & 15, [g.chu_dia_chi(x) for x in g.dia_chi(tra, loai)], tra


def test_trang_thuong_qua_duoc_va_thoi_han_nho_bi_ha(proxy, tren):
    ma, ip, tra = hoi(proxy, "binh-thuong.example")
    assert (ma, ip) == (g.OK, ["192.0.2.7"]) and tra[:2] == b"\x12\x34"
    assert struct.unpack_from("!I", tra, len(tra) - 10)[0] == TTL_TOI_DA


def test_trang_bi_chan_va_ten_mien_con(proxy, tren):
    for ten in ("chan.example", "a.b.CHAN.example"):
        for loai in (g.A, g.AAAA, 65):
            assert hoi(proxy, ten, loai)[:2] == (g.KHONG_CO_TEN, [])
    assert not tren.da_hoi  # câu hỏi bị chặn không ra khỏi máy


def test_nghe_ca_ipv6(proxy):
    if len(proxy.dang_nghe) < 2:
        pytest.skip("máy này không có IPv6")
    assert hoi(proxy, "chan.example", nghe=1)[0] == g.KHONG_CO_TEN


def test_hoi_bang_tcp_va_tra_loi_dai(proxy, tren):
    assert len(hoi(proxy, "to.example")[1]) == 60
    with socket.create_connection(tuple(proxy.dang_nghe[0]), 3) as s:  # hai câu trên cùng một kết nối
        for ten, muon in (("chan.example", g.KHONG_CO_TEN), ("khac.example", g.OK)):
            goi = g.tao_hoi(9, ten, g.A)
            s.sendall(struct.pack("!H", len(goi)) + goi)
            tra = s.recv(struct.unpack("!H", s.recv(2))[0])
            assert g.doc_hoi(tra).co & 15 == muon


def test_tim_kiem_an_toan_tra_cname(proxy, tren):
    ma, ip, tra = hoi(proxy, "tim.example")
    assert (ma, ip) == (g.OK, ["192.0.2.7"]) and tren.da_hoi == ["an-toan.example"]
    assert g.viet_ten("an-toan.example") in tra
    assert hoi(proxy, "tim.example", 65)[:2] == (g.OK, [])


def test_be_khong_ngoi_may_hay_phan_quyet_dinh_hong_thi_van_co_mang(proxy):
    assert hoi(proxy, "bo-qua.example")[0] == hoi(proxy, "hong.example")[0] == g.OK


def test_mat_mang_thi_bao_loi_may_chu(tren):
    p = DnsProxy(lambda t: None, lambda: [], (("127.0.0.1", 0),))
    p.bat()
    try:
        assert hoi(p, "a.example")[0] == g.LOI_MAY_CHU and p.con_song()
    finally:
        p.tat()
    assert not p.con_song()


def test_rot_mot_goi_thi_hoi_lai(proxy, tren, monkeypatch):
    """Gặp ở máy ảo: DNS của mạng chậm một lần là bé thấy trang lỗi."""
    goc, lan = dns_proxy.hoi_may_chu, []

    def rot_goi_dau(*a):
        lan.append(a)
        if len(lan) == 1:
            raise TimeoutError
        return goc(*a)
    monkeypatch.setattr(dns_proxy, "hoi_may_chu", rot_goi_dau)
    assert hoi(proxy, "binh-thuong.example")[:2] == (g.OK, ["192.0.2.7"]) and len(lan) == 2


def test_mat_mang_han_thi_khong_hoi_mai(proxy, monkeypatch):
    lan = []

    def im(*a):
        lan.append(a)
        raise TimeoutError
    monkeypatch.setattr(dns_proxy, "hoi_may_chu", im)
    assert hoi(proxy, "binh-thuong.example")[0] == g.LOI_MAY_CHU and len(lan) == 2


def test_cong_dang_bi_chiem_thi_bao_loi(tren):
    with pytest.raises(OSError):
        DnsProxy(lambda t: None, lambda: [], (("127.0.0.1", tren.cong),)).bat()


def test_goi_rac_khong_lam_hong(proxy):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    vong = struct.pack("!6H", 1, 256, 1, 0, 0, 0) + b"\xc0\x0c\0\x01\0\x01"  # tên trỏ về chính nó
    for rac in (b"", b"x", b"\0" * 12, vong, g.tao_hoi(1, "a.example", 1)[:-3], bytes(range(256))):
        s.sendto(rac, tuple(proxy.dang_nghe[0]))
        assert proxy.tra_loi(rac) is None
    s.close()
    assert hoi(proxy, "sau-rac.example")[0] == g.OK
    assert hoi(proxy, KIEM)[1] == ["127.0.0.1"]


# ---------- đổi DNS của máy ----------
class MangGia:
    def __init__(self):
        self.card = {("a", "ipv4"): (["192.0.2.53", "192.0.2.54"], []), ("a", "ipv6"): ([], []), ("b", "ipv4"): ([], ["198.51.100.1"])}
        self.so, self.lenh, self.hong = {"a": 12, "b": 7}, [], set()

    def doc(self):
        return [{"id": i, "so": self.so[i], "ho": ho, "tinh": list(t), "tu_dong": d} for (i, ho), (t, d) in self.card.items()]

    def chay(self, l):
        self.lenh.append(l)
        kem = dict(x.split("=", 1) for x in l if "=" in x)
        id_ = next(i for i, s in self.so.items() if str(s) == kem["name"])
        if (id_, l[2]) in self.hong:
            return False
        t, d = self.card[id_, l[2]]
        self.card[id_, l[2]] = ([] if kem.get("source") == "dhcp" else [kem["address"]] if l[3] == "set" else t + [kem["address"]], d)
        return True

    def dang(self):
        return {k: t for k, (t, _) in self.card.items()}


@pytest.fixture
def mang():
    return MangGia()


def test_doi_roi_tra_dns_dung_nhu_cu(mang, tmp_path):
    cu = mang.dang()
    m = DnsMay(mang.doc, mang.chay, tmp_path / "dns_cu.json")
    assert m.ap() == [] and mang.dang() == {("a", "ipv4"): ["127.0.0.1"], ("a", "ipv6"): ["::1"], ("b", "ipv4"): ["127.0.0.1"]}
    assert m.tren() == ["192.0.2.53", "192.0.2.54", "198.51.100.1"]
    so_lenh = len(mang.lenh)
    m.ap()
    assert len(mang.lenh) == so_lenh  # không đổi gì thì không chạy lệnh nào
    assert m.tra() and mang.dang() == cu and not (tmp_path / "dns_cu.json").exists()


def test_bi_tat_ngang_thi_lan_sau_van_tra_dung(mang, tmp_path):
    cu = mang.dang()
    DnsMay(mang.doc, mang.chay, tmp_path / "dns_cu.json").ap()
    m = DnsMay(mang.doc, mang.chay, tmp_path / "dns_cu.json")  # chạy lại khi DNS còn trỏ về 127.0.0.1
    m.ap()
    assert m.tren()[0] == "192.0.2.53" and m.tra() and mang.dang() == cu


def test_ai_do_doi_dns_thi_dat_lai_va_nho_dns_moi(mang, tmp_path):
    m = DnsMay(mang.doc, mang.chay, tmp_path / "dns_cu.json")
    m.ap()
    mang.card["b", "ipv4"] = (["203.0.113.8"], ["198.51.100.1"])
    assert m.ap() == ["b/ipv4"] and mang.dang()["b", "ipv4"] == ["127.0.0.1"] and "203.0.113.8" in m.tren()
    m.tra()
    assert mang.dang()["b", "ipv4"] == ["203.0.113.8"]


def test_dns_cu_la_127_thi_khong_tu_hoi_chinh_minh(mang, tmp_path):
    mang.card = {("b", "ipv4"): (["127.0.0.1"], ["198.51.100.1"])}
    m = DnsMay(mang.doc, mang.chay, tmp_path / "dns_cu.json")
    m.ap()
    assert m.tren() == ["198.51.100.1"] and m.tra() and mang.dang() == {("b", "ipv4"): []}


def test_card_khong_doi_duoc_thi_khong_thu_mai(mang, tmp_path):
    mang.hong = {("a", "ipv6")}
    m = DnsMay(mang.doc, mang.chay, tmp_path / "dns_cu.json")
    m.ap(), m.ap(), m.ap()
    assert sum(l[2] == "ipv6" for l in mang.lenh) == 1 and m.tra()


def test_lenh_netsh():
    assert lenh_dat(12, "ipv4", ["127.0.0.1"]) == [["netsh", "interface", "ipv4", "set", "dnsservers", "name=12", "source=static", "address=127.0.0.1", "validate=no"]]
    assert lenh_dat(7, "ipv6", []) == [["netsh", "interface", "ipv6", "set", "dnsservers", "name=7", "source=dhcp"]]
    assert lenh_dat(7, "ipv4", ["192.0.2.1", "192.0.2.2"])[1][3:] == ["add", "dnsservers", "name=7", "address=192.0.2.2", "index=2", "validate=no"]
