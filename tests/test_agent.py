"""Bộ điều phối của agent, chạy trên máy giả: khóa máy, trông khay, đếm giờ, ghi nhận."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from agent.dieu_phoi import CHO_KHAY_HIEN, DON_MOI, HAN_KHOA, LUAT_THU, DieuPhoi
from agent.khay.nguon_gia import Loi
from agent.khay.nguon_that import NguonThat
from agent.kho_may import KhoMay
from agent.may_gia import SID_BE, MayGia

GOC = Path(__file__).resolve().parent.parent


class Be:
    """Máy giả, khay giả và bộ điều phối. Mỗi `chay` là một giây: khay hỏi một câu rồi dịch vụ làm một nhịp."""

    def __init__(self, thu_muc, **luat):
        self.may, self.kho = MayGia(), KhoMay(thu_muc / "agent.db")
        self.kho.dat("cau_hinh", {"sid": SID_BE, "ten": "Be"})
        self.kho.dat("luat", {**LUAT_THU, **luat})
        self.viec, self.khay_hien, self.khay_khoa_duoc, self.ranh, self.i = [], True, True, 0, 0
        self.mo_lai()

    def mo_lai(self):
        """Dịch vụ khởi động lại, kho vẫn còn. Khay cũ gọi vào tên pipe cũ nên tự thoát."""
        self.may.khay = None
        self.dp, self.xong = DieuPhoi(self.may, self.kho), 0

    def chay(self, giay=1):
        for _ in range(giay):
            self.i += 1
            self.may.troi()
            self.dp.nhip()
            if self.may.khay:
                hoi = {"viec": "nhip", "hien": self.khay_hien, "ranh": self.ranh, "pid": 7, "cua_so": self.i, "xong": self.xong}
                tra = json.loads(json.dumps(self.dp.khay_goi(hoi), default=str))
                self.xong = tra["so"]
                for v in tra["viec"]:
                    self.viec.append((self.i, *v))
                    if v[0] == "khoa" and self.khay_khoa_duoc:
                        self.may.khoa = True
        return self

    def lan(self, *dau):
        return [v for v in self.viec if v[1:1 + len(dau)] == dau]

    def su_kien(self, loai=None):
        return [nd for _, _, nd in self.kho.hang("su_kien", 10**6) if loai in (None, nd["type"])]

    def nhat_ky(self):
        return [nd for _, _, nd in self.kho.hang("nhat_ky")]


@pytest.fixture
def be(tmp_path):
    return Be(tmp_path)


# ---------- hạn mức và khóa ----------
def test_han_muc_3_phut_canh_bao_roi_khoa_dung_luc(tmp_path):
    be = Be(tmp_path, quota_weekday=3)
    be.chay(260)
    dem_nguoc, khoa = be.lan("mo", "dem_nguoc")[0][0], be.lan("khoa")[0][0]
    assert abs(khoa - dem_nguoc - 60) <= 1 and abs(khoa - 180) <= 5 and be.may.khoa
    assert be.dp.dem.da_dung(be.dp.nay().date()) == 180
    assert [e["subject"] for e in be.su_kien("locked")] == [""] and "ngat_phien" not in be.may.da_lam  # subject chỉ để tên ứng dụng, tên miền


def test_khoa_ngay_trong_5_giay_va_mo_khoa(be):
    be.chay(20)
    be.dp.dat_khoa(True)
    be.chay(5)
    assert be.may.khoa
    be.dp.dat_khoa(False)
    be.may.khoa = False
    be.viec.clear()
    be.chay(30)
    assert not be.lan("khoa") and not be.may.khoa


def test_be_mo_khoa_lai_thi_thay_ly_do_roi_bi_khoa_tiep(be):
    be.chay(20)
    be.dp.dat_khoa(True)
    be.chay(3)
    be.viec.clear()
    be.may.khoa = False
    be.chay(8)
    (mo, *_), (khoa, *_) = be.lan("mo", "con_gio")[0], be.lan("khoa")[0]
    assert 3 <= khoa - mo <= 5 and be.may.khoa


def test_khay_khong_khoa_duoc_thi_dich_vu_ngat_phien(be):
    be.chay(20)
    be.khay_khoa_duoc = False
    be.dp.dat_khoa(True)
    be.chay(9)
    assert be.may.da_lam.count("ngat_phien") == 1 and be.may.khoa


def test_dang_nhap_luc_khong_duoc_dung_thi_doi_khay_roi_moi_khoa(be):
    be.dp.dat_khoa(True)
    be.chay(12)
    assert be.lan("mo", "con_gio") and be.may.khoa and "ngat_phien" not in be.may.da_lam


def test_dang_nhap_ngoai_gio_thi_khoa_trong_5_giay_ke_ca_khi_khay_len_cham(be):
    be.dp.dat_khoa(True)
    be.chay(5)
    assert be.may.khoa and be.lan("mo", "con_gio") and "ngat_phien" not in be.may.da_lam  # khay lên kịp: có lý do rồi mới khóa
    be.mo_lai()
    be.viec.clear()
    be.may.khoa, be.khay_hien = False, False
    be.chay(5)
    assert be.may.khoa and be.may.da_lam.count("ngat_phien") == 1  # khay chưa lên: dịch vụ tự khóa
    be.khay_hien = True
    be.chay(3)
    be.viec.clear()
    be.may.khoa = False
    be.chay(5)
    assert be.lan("mo", "con_gio") and be.may.khoa  # vào lại thì thấy lý do


def test_man_hinh_nen_chua_hien_thi_chua_tinh_5_giay(be):
    be.dp.dat_khoa(True)
    be.may.co_explorer = be.khay_hien = False
    be.chay(12)
    assert not be.may.khoa
    be.may.co_explorer = True
    be.chay(HAN_KHOA + 1)
    assert be.may.khoa


def test_man_hinh_nen_mai_khong_hien_thi_van_bi_khoa(be):
    be.dp.dat_khoa(True)
    be.may.co_explorer = be.khay_hien = False
    be.chay(CHO_KHAY_HIEN + 2)
    assert be.may.khoa


def test_may_bat_lien_tuc_van_tu_xoa_du_lieu_qua_90_ngay(be):
    be.kho.xep_hang("su_kien", "2026-01-01T10:00:00+07:00", {"type": "app_stop", "subject": "rất cũ"})
    be.chay(5)
    assert any(e["subject"] == "rất cũ" for e in be.su_kien())
    be.dp._don_luc -= DON_MOI
    be.chay(1)
    assert be.su_kien() and not any(e["subject"] == "rất cũ" for e in be.su_kien())


def test_chi_ap_cho_tai_khoan_cua_be(be):
    be.may.ngoi = False
    be.dp.dat_khoa(True)
    be.chay(120)
    assert "mo_khay" not in be.may.da_lam and "ngat_phien" not in be.may.da_lam and not be.su_kien()
    assert be.dp.hoi_ten_mien("example.com") is None


# ---------- đếm giờ ----------
def test_tat_khay_khong_lam_dong_ho_ngung_dem(be):
    be.chay(60)
    truoc = be.dp.dem.da_dung(be.dp.nay().date())
    be.ranh = 9999
    be.chay(1)
    be.may.khay = False
    be.may.khay_mo_duoc = False
    be.chay(40)
    assert be.dp.dem.da_dung(be.dp.nay().date()) - truoc >= 30


def test_ranh_qua_5_phut_hay_khoa_man_hinh_thi_khong_dem(be):
    be.chay(60)
    be.ranh = 301
    be.chay(30)
    be.ranh, be.may.khoa = 0, True
    be.chay(30)
    assert 57 <= be.dp.dem.da_dung(be.dp.nay().date()) <= 62


def test_khoi_dong_lai_mat_nhieu_nhat_5_giay_va_khong_quen_khoa(be):
    be.chay(103)
    be.dp.dat_khoa(True)
    be.mo_lai()
    assert be.dp.dem.da_dung(be.dp.nay().date()) >= 96
    be.chay(10)
    assert be.may.khoa


def test_lui_dong_ho_3_gio_khong_duoc_them_gio_va_co_ghi(be):
    be.chay(60)
    be.may.chinh_dong_ho(hours=-3)
    be.chay(60)
    assert be.dp.dem.da_dung(be.dp.nay().date()) >= 115 and be.dp.nay().hour == 18
    assert [(n["field"], n["old"][:5], n["new"][:5]) for n in be.nhat_ky()] == [("clock", "18:01", "15:01")]


def test_ung_dung_ghi_thanh_doan_va_tong_bang_so_da_dung(be):
    be.chay(400)
    be.may.app = "Paint"
    be.chay(50)
    be.dp.ket_thuc()
    dung = be.su_kien("app_stop")
    assert {e["subject"] for e in dung} == {"Windows", "Notepad", "Paint"} and max(e["duration_sec"] for e in dung) <= 300
    assert abs(sum(e["duration_sec"] for e in dung) - be.dp.dem.da_dung(be.dp.nay().date())) <= 1
    assert [e["subject"] for e in be.su_kien("app_start")] == ["Windows", "Notepad", "Paint"]
    assert set(dung[0]) == {"ts", "type", "subject", "duration_sec", "policy_id"}  # server thêm nốt device_id và child_id


# ---------- trông khay (Q3) ----------
def test_tat_khay_thi_mo_lai_va_ghi_nhat_ky(be):
    be.chay(20)
    for _ in range(5):  # tắt bao nhiêu lần cũng mở lại, miễn là lần nào cũng hiện lên được
        be.may.khay = False
        be.chay(10)
    assert be.may.da_lam.count("mo_khay") == 6 and be.dp.dung is None
    assert len([n for n in be.nhat_ky() if n["field"] == "tray"]) == 5


def test_khay_treo_thi_mo_lai(be):
    be.chay(20)
    goi, be.dp.khay_goi = be.dp.khay_goi, lambda y: {"viec": [], "so": be.xong}
    be.chay(25)
    be.dp.khay_goi = goi
    be.chay(5)
    assert be.may.da_lam.count("mo_khay") == 2 and be.dp.dung is None


def test_ba_lan_khong_hien_duoc_thi_agent_dung(be):
    be.khay_hien = False
    for _ in range(300):
        be.chay()
        if be.dp.dung:
            break
    assert be.dp.dung == "khay" and be.may.da_lam.count("mo_khay") == 3 and 60 <= be.i <= 120
    assert "OGK dừng" in be.nhat_ky()[-1]["new"]


def test_dang_xuat_khong_bi_tinh_la_tat_khay(be):
    be.chay(20)
    be.may.co_explorer, be.may.khay = False, False  # đang đăng xuất
    be.chay(5)
    be.may.ngoi = False
    be.chay(30)
    be.may.ngoi = be.may.co_explorer = True
    be.chay(20)
    assert not be.nhat_ky() and be.may.khay


def test_may_ngu_day_khong_tuong_khay_bi_treo(be):
    be.chay(20)
    be.may.troi(3600)
    be.chay(5)
    assert be.may.da_lam.count("mo_khay") == 1 and be.dp.dem.da_dung(be.dp.nay().date()) <= 26


# ---------- lọc web ----------
def test_chan_trang_thi_hien_ly_do_nhung_khong_hien_don_dap(be):
    be.chay(10)
    for _ in range(10):
        assert not be.dp.hoi_ten_mien("www.example.com")["cho"]
        assert be.dp.hoi_ten_mien("example.org")["cho"]
        be.chay()
    assert [v[3] for v in be.lan("mo", "bi_chan")] == [{"ten": "example.com"}]
    assert [e["subject"] for e in be.su_kien("blocked_domain")] == ["example.com"]
    assert [e["subject"] for e in be.su_kien("domain_query")] == ["example.org"]
    be.may.troi(24 * 3600)
    be.chay()
    be.dp.hoi_ten_mien("example.com")
    be.chay()
    assert len(be.lan("mo", "bi_chan")) == 2  # sang ngày mới thì giải thích lại từ đầu


def test_trinh_duyet_tu_goi_trang_bi_chan_ca_buoi_thi_khong_lam_phien_be(be):
    """Lỗi gặp trên máy thật: bé không mở facebook hay zalo mà cửa sổ cứ bật hai phút một lần."""
    be.ranh = 200  # không chạm chuột phím
    be.chay(10)
    for _ in range(120):  # hai giờ, mỗi phút một lần
        be.dp.hoi_ten_mien("example.com")
        be.may.troi(60)
        be.chay()
    assert not be.lan("mo", "bi_chan") and len(be.lan("mo", "nhac_chan")) == 1


@pytest.mark.parametrize("cach", [9, 15, 45, 130, 400])
def test_be_tu_mo_lai_trang_bi_chan_thi_lan_nao_cung_bao(be, cach):
    """Lỗi do bản sửa trước quá tay: mở lại 100 lần chỉ báo 5 lần."""
    be.dp.luat = {**be.dp.luat, "quota_weekday": 1440}
    be.chay(10)
    for lan in range(1, 31):
        for ten in ("www.example.com", "example.com", "www.example.com"):
            be.dp.hoi_ten_mien(ten)
        be.chay(2)
        assert len(be.lan("mo")) == lan, f"lần {lan} không báo"
        be.may.troi(cach - 3)
        be.chay()
    assert len(be.lan("mo", "bi_chan")) == (30 if cach >= 120 else len(be.lan("mo", "bi_chan")))


def test_do_nhung_va_ung_dung_khac_thi_chi_nhac_nho_mot_lan(be):
    be.chay(10)
    for _ in range(20):  # bé đang bấm chuột đọc báo, trang báo nhúng nút theo dõi
        be.dp.hoi_ten_mien("analytics.example.com")
        be.chay(20)
    assert not be.lan("mo", "bi_chan") and len(be.lan("mo", "nhac_chan")) == 1
    be.dp._duong_app = {(7, 1.0): r"C:\Program Files\Microsoft Office\WINWORD.EXE"}  # đang gõ Word, trình duyệt ở phía sau tự gọi
    be.dp._chan_trang.clear()
    be.dp.hoi_ten_mien("www.example.com")
    be.chay()
    assert not be.lan("mo", "bi_chan")
    be.dp._duong_app = {(7, 1.0): r"C:\Program Files\Google\Chrome\chrome.exe"}
    be.chay(20)
    be.dp.hoi_ten_mien("www.example.com")
    be.chay()
    assert len(be.lan("mo", "bi_chan")) == 1


def test_mo_trang_khac_co_nhung_thi_bao_nho_va_thua(be):
    be.chay(10)
    for _ in range(10):
        be.dp.hoi_ten_mien("bao-moi.example.org")
        be.dp.hoi_ten_mien("www.example.com")
        be.chay(15)
    assert not be.lan("mo", "bi_chan") and 2 <= len(be.lan("mo", "nhac_chan")) <= 3


def test_pipe_dut_giua_chung_thi_viec_duoc_giao_lai(be):
    be.chay(10)
    be.dp._gui("mo", "loi_nhan", {"ds": [["18:30", "Ăn cơm"]]})
    hoi = {"viec": "nhip", "hien": True, "ranh": 0, "pid": 7, "cua_so": 99, "xong": be.xong}
    assert len(be.dp.khay_goi(hoi)["viec"]) == 1  # câu trả lời này coi như rơi mất
    be.chay()
    assert len(be.lan("mo", "loi_nhan")) == 1
    be.chay(3)
    assert len(be.lan("mo", "loi_nhan")) == 1  # đã nhận rồi thì không giao lại


def test_trinh_duyet_tu_thu_doh_thi_chan_ma_khong_lam_phien_be(be):
    be.chay(10)
    assert not be.dp.hoi_ten_mien("dns.google")["cho"]
    be.chay()
    assert not be.lan("mo", "bi_chan") and not be.dp.bi_chan()
    assert [e["subject"] for e in be.su_kien("blocked_domain")] == ["dns.google"]  # vẫn ghi lại


def test_mo_lai_trang_bi_chan_thi_nhac_bang_khung_nho(be):
    be.chay(10)
    be.dp.hoi_ten_mien("example.com")
    be.chay(20)
    for _ in range(4):  # một lần mở thì trình duyệt hỏi vài câu liền
        be.dp.hoi_ten_mien("www.example.com")
    be.chay()
    assert [v[3] for v in be.lan("mo", "nhac_chan")] == [{"ten": "example.com"}] and len(be.lan("mo", "bi_chan")) == 1


def test_trang_khac_nhung_ten_bi_chan_hoi_lien_tuc_thi_khong_nhac(be):
    be.chay(10)
    for _ in range(100):
        be.dp.hoi_ten_mien("example.com")
        be.chay()
    assert not be.lan("mo", "nhac_chan") and len(be.lan("mo", "bi_chan")) == 1


def test_ten_trong_mang_nha_khong_bi_ghi(be):
    be.chay(5)
    for ten in ("wpad", "may-in.local", "1.1.168.192.in-addr.arpa", "wpad.lan"):
        assert be.dp.hoi_ten_mien(ten)["cho"]
    assert not be.su_kien("domain_query")


def test_su_kien_khong_co_ten_mien_day_du(be):
    be.chay(5)
    be.dp.hoi_ten_mien("lop1.bai-tap.example.com")
    be.dp.hoi_ten_mien("lop1.truong.edu.vn")
    assert {e["subject"] for e in be.su_kien()} - {"Windows", "Notepad", ""} == {"example.com", "truong.edu.vn"}


# ---------- khay hỏi, bé xin ----------
@pytest.fixture
def khay(be):
    be.chay(5)
    be.dp.hoi_ten_mien("example.com")
    qua_day = lambda y: json.loads(json.dumps(be.dp.khay_goi(json.loads(json.dumps(y))), ensure_ascii=False, default=str))
    return NguonThat(qua_day, None)


def test_nguon_that_cung_hinh_dang_voi_nguon_gia(khay):
    from agent.khay import noi_dung as nd
    from agent.khay.nguon_gia import NguonGia
    gia, that = NguonGia().tinh_trang(), khay.tinh_trang()
    assert set(gia) <= set(that) and {k: type(v) for k, v in gia.items() if k != "moc_lich"} == {k: type(that[k]) for k in gia if k != "moc_lich"}
    assert set(NguonGia().bi_chan()[0]) - {"luot"} == set(khay.bi_chan()[0])
    assert "Be còn" in nd.chu_khay(that) and nd.loi_noi(that)


def test_xin_gio_va_bao_nham_luc_chua_co_mang(khay):
    assert khay.gui_yeu_cau("more_time", 15, ly_do="Em chưa xong bài") == "luu"
    with pytest.raises(Loi, match="đã xin rồi"):
        khay.gui_yeu_cau("more_time", 30, ly_do="nữa")
    assert khay.gui_yeu_cau("wrong_block", ten="example.com", ly_do="Em cần để học") == "luu"
    with pytest.raises(Loi, match="đã báo rồi"):
        khay.gui_yeu_cau("wrong_block", ten="example.com", ly_do="Em cần")
    for sai in ({"loai": "more_time", "phut": 9999}, {"loai": "xoa_luat"}, {"loai": "wrong_block", "ten": "khong-bi-chan.example"}):
        with pytest.raises(Loi):
            khay.gui_yeu_cau(**sai, ly_do="x")


# ---------- cài đặt ----------
def test_phan_code_duoc_chep_sang_may_be_la_du(tmp_path):
    """Chỉ với những tệp script cài sẽ chép, các phần của agent vẫn nạp được."""
    sys.path.insert(0, str(GOC / "tools"))
    try:
        import cai_agent
    finally:
        sys.path.pop(0)
    cai_agent.chep_code(tmp_path)
    r = subprocess.run([sys.executable, "-c", "import agent.dieu_phoi, agent.dns_proxy, agent.dns_may, agent.kho_may, agent.khay.__main__, agent.khay.nguon_that"],
                       cwd=tmp_path, capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k != "PYTHONPATH"})
    assert r.returncode == 0, r.stderr
    assert not (tmp_path / "server" / "kho.py").exists() and not list(tmp_path.rglob("*.key"))


def test_script_bat_dung_kieu_cua_windows():
    for tep in (GOC / "tools").glob("*.bat"):
        chu = tep.read_bytes()
        assert chu.isascii() and chu.count(b"\n") == chu.count(b"\r\n"), tep.name
