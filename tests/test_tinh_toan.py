"""Phần tính toán của agent (phiên 4). Chưa đụng tới Windows."""

import shutil
from datetime import date, datetime, timedelta

import pytest

from agent.tinh_toan import ten_mien, ung_dung
from agent.tinh_toan.luat_gio import BaoGio, tinh_trang, tom_tat
from agent.tinh_toan.ten_mien import BoLoc, bang_phan_loai, cap_hai, nhom_cua
from agent.tinh_toan.thoi_gian import DemGio, DongHoTin
from demo.du_lieu_gia import TEN_MIEN
from server import mac_dinh, tinh

THU_NAM = date(2026, 12, 24)  # lịch ngày thường: 17:00-20:30


def luc(chu, ngay=THU_NAM):
    return datetime.fromisoformat(f"{ngay}T{chu if chu.count(':') == 2 else chu + ':00'}+07:00")


@pytest.fixture
def luat():
    return {"quota_weekday": 90, "quota_weekend": 120, "schedule": list(mac_dinh.LICH), "categories": dict(mac_dinh.NHOM),
            "apps": [], "domains": []}


def tt(luat, gio, dung=0, **kem):
    t = tinh_trang(luat, luc(gio), dung * 60, **kem)
    return t["trang_thai"], t["con_lai"] / 60, t["vi"]


# ---------- hạn mức, lịch ----------
def test_het_phut_hay_het_lich_cai_nao_toi_truoc(luat):
    assert tt(luat, "17:00") == ("mo", 90, "han_muc")
    assert tt(luat, "20:00") == ("mo", 30, "lich")
    assert tt(luat, "19:00", 90) == ("het_gio", 0, "han_muc")
    assert tt(luat, "16:59:59") == ("ngoai_lich", 0, "lich") and tt(luat, "20:30") == ("ngoai_lich", 0, "lich")
    assert tt(luat, "20:29:59")[0] == "mo"


def test_cuoi_tuan_dung_han_muc_rieng(luat):
    assert tinh_trang(luat, luc("14:00", date(2026, 12, 26)), 0)["con_lai"] == 120 * 60


def test_lich_mo_ca_tuan_va_khoa_ca_tuan(luat):
    luat["schedule"] = ["1" * 48] * 7
    assert tt(luat, "03:00") == ("mo", 90, "han_muc")
    luat["schedule"] = ["0" * 48] * 7
    assert tt(luat, "18:00")[0] == "ngoai_lich"


def test_khoa_ngay_thang_tat_ca_ke_ca_cong_gio(luat):
    assert tt(luat, "18:00", khoa=True, cong=[(luc("18:00"), 15)]) == ("khoa", 0, None)


def test_khoa_ngay_khong_doi_so_phut_con_lai(luat):
    """Gặp lúc thử tay: đang khóa thì web ghi còn 8 phút, mở khóa ra lại ghi 15 phút."""
    kem = dict(luat=luat, nay=luc("19:06"), da_dung_giay=97 * 60, cong=[(luc("19:06"), 15)])
    mo, khoa = tom_tat(**kem), tom_tat(**kem, khoa=True)
    assert (mo["trang_thai"], khoa["trang_thai"], mo["con_lai"]) == ("mo", "khoa", 15)
    assert {**mo, "trang_thai": ""} == {**khoa, "trang_thai": ""}


def test_gio_khoa_khong_bi_hut_mot_phut_vi_phan_le_cua_giay(luat):
    """Gặp lúc thử tay: lịch tới 20:30 mà web ghi khóa lúc 20:29."""
    t = tom_tat(luat, luc("19:46:10") + timedelta(milliseconds=700), 82 * 60 + .4, [(luc("18:34"), 30), (luc("19:06"), 15)])
    assert f"{t['moc_lich']:%H:%M}" == "20:30" and t["con_lai"] == 53


# ---------- +15 phút (Q13, tạm chọn) ----------
def test_cong_gio_khi_het_han_muc(luat):
    cong = [(luc("19:00"), 15)]
    assert tt(luat, "19:00", 90, cong=cong) == ("mo", 15, "han_muc")
    assert tt(luat, "19:15", 105, cong=cong)[0] == "het_gio"
    assert tt(luat, "19:40", 100, cong=cong) == ("mo", 5, "han_muc")  # nghỉ giữa chừng thì phần chưa dùng còn trong hạn mức


def test_cong_gio_khi_da_dung_qua_han_muc_moi(luat):
    """Mẹ vừa giảm hạn mức xuống dưới số đã dùng, rồi cộng 15 phút: bé vẫn phải được đủ 15 phút."""
    luat["quota_weekday"] = 30
    assert tt(luat, "19:05", 70, cong=[(luc("19:00"), 15)]) == ("mo", 10, "han_muc")
    assert tt(luat, "19:15", 80, cong=[(luc("19:00"), 15)])[0] == "het_gio"


def test_cong_gio_ngoai_lich(luat):
    cong = [(luc("21:00"), 15)]
    assert tt(luat, "21:05", 20, cong=cong) == ("mo", 10, "lich")
    assert tt(luat, "21:15", 30, cong=cong)[0] == "ngoai_lich"  # hết 15 phút là khóa, dù hạn mức còn nhiều


def test_cong_gio_sat_nua_dem_thi_nghi_luc_0_gio(luat):
    cong = [(luc("23:40"), 15)] * 3
    assert tt(luat, "23:40", cong=cong) == ("mo", 20, "lich")  # không hứa tới 00:25 rồi khóa lúc 0 giờ
    assert tom_tat(luat, luc("23:40"), 0, cong)["moc_lich"] == luc("00:00", date(2026, 12, 25))
    luat["schedule"] = ["1" * 48] * 7
    assert tt(luat, "23:40", cong=cong) == ("mo", 135, "han_muc")


def test_cong_gio_ngay_truoc_gio_nghi_thi_du_15_phut(luat):
    cong = [(luc("20:25"), 15)]
    assert tt(luat, "20:25", 10, cong=cong) == ("mo", 20, "lich")
    assert tt(luat, "20:44", 29, cong=cong)[0] == "mo" and tt(luat, "20:45", 30, cong=cong)[0] == "ngoai_lich"
    # còn 2 phút hạn mức và 5 phút tới giờ nghỉ: được 17 phút, không phải 20
    assert tt(luat, "20:25", 88, cong=cong) == ("mo", 17, "han_muc")


def test_cong_gio_tu_som_khong_lui_gio_nghi(luat):
    assert tt(luat, "20:30", 60, cong=[(luc("18:00"), 15)])[0] == "ngoai_lich"


def test_cong_hai_lan_thi_noi_tiep(luat):
    assert tt(luat, "21:00", 90, cong=[(luc("21:00"), 15), (luc("21:00"), 15)]) == ("mo", 30, "lich")
    assert tt(luat, "20:26", 0, cong=[(luc("20:25"), 15), (luc("20:26"), 15)]) == ("mo", 34, "lich")


# ---------- cảnh báo, ân hạn ----------
def chay(luat, tu, so_giay, dung=0, cong=lambda i: [], khoa=lambda i: False):
    """Bé dùng liên tục, mỗi giây một nhịp. Trả [(giây thứ mấy, việc)]."""
    bao, ra, da = BaoGio(), [], dung * 60
    for i in range(so_giay):
        t = tinh_trang(luat, luc(tu) + timedelta(seconds=i), da, cong(i), khoa(i))
        if v := bao.buoc(t):
            ra.append((i, *v[:2]))
        da += t["trang_thai"] == "mo"
    return ra


def test_han_muc_3_phut_khoa_dung_giay(luat):
    luat["quota_weekday"] = 3
    assert chay(luat, "18:00", 300) == [(0, "canh_bao", 5), (120, "canh_bao", 1), (180, "khoa", "het_gio")]


def test_canh_bao_noi_so_phut_that(luat):
    luat["quota_weekday"] = 3
    assert BaoGio().buoc(tinh_trang(luat, luc("18:00"), 0)) == ("canh_bao", 5, 3)
    assert BaoGio().buoc(tinh_trang(luat, luc("18:00"), 150)) == ("canh_bao", 1, 1)


def test_canh_bao_10_5_1_moi_moc_mot_lan(luat):
    assert chay(luat, "18:00", 13 * 60, dung=78) == [(120, "canh_bao", 10), (420, "canh_bao", 5), (660, "canh_bao", 1), (720, "khoa", "het_gio")]
    assert chay(luat, "20:28", 180) == [(0, "canh_bao", 5), (60, "canh_bao", 1), (120, "khoa", "ngoai_lich")]


def test_duoc_cong_gio_thi_canh_bao_lai_tu_dau(luat):
    ra = chay(luat, "18:00", 19 * 60, dung=88, cong=lambda i: [(luc("18:01:30"), 15)] if i >= 90 else [])
    assert ra == [(0, "canh_bao", 5), (60, "canh_bao", 1), (420, "canh_bao", 10), (720, "canh_bao", 5), (960, "canh_bao", 1), (1020, "khoa", "het_gio")]


def test_khoa_ngay_khong_an_han_va_mo_khoa(luat):
    assert chay(luat, "18:00", 30, khoa=lambda i: 10 <= i < 20) == [(10, "khoa", "khoa"), (20, "mo")]


# ---------- đếm giờ ----------
def test_khong_dem_khi_khoa_man_hinh_ranh_hoac_ngu():
    d = DemGio()
    for i in range(61):
        d.nhip(i, THU_NAM)
    assert d.da_dung(THU_NAM) == 60
    d.nhip(61, THU_NAM, dang_mo=False)
    d.nhip(62, THU_NAM, ranh=301)
    assert d.da_dung(THU_NAM) == 60
    d.nhip(63, THU_NAM, ranh=300)
    assert d.da_dung(THU_NAM) == 61  # đúng 5 phút thì vẫn tính
    d.nhip(63 + 3600, THU_NAM)      # máy ngủ một tiếng
    d.nhip(5, THU_NAM)              # khởi động lại, đồng hồ đơn điệu về đầu
    assert d.da_dung(THU_NAM) == 61


def test_sai_so_khong_doi_theo_nhip_le():
    d = DemGio()
    for i in range(3600 * 10 // 11 + 1):
        d.nhip(i * 1.1, THU_NAM)
    assert abs(d.da_dung(THU_NAM) - 3600) <= 2


def test_khoi_dong_lai_van_nho_so_da_dung():
    d = DemGio()
    for i in range(101):
        d.nhip(i, THU_NAM)
    d2 = DemGio(d.luu())
    d2.nhip(0, THU_NAM), d2.nhip(1, THU_NAM)
    assert d2.da_dung(THU_NAM) == 101 and d2.da_dung(THU_NAM + timedelta(days=1)) == 0


# ---------- chống chỉnh đồng hồ (M6) ----------
def test_lui_3_gio_khong_duoc_them_gio_va_bi_ghi():
    dh = DongHoTin(luc("19:00"), 1000)
    assert dh.kiem_gio_may(luc("19:10"), 1600) is None
    assert dh.kiem_gio_may(luc("16:10"), 1600) == (luc("19:10"), luc("16:10"))
    assert dh.bay_gio(1600) == luc("19:10")
    assert dh.kiem_gio_may(luc("16:11"), 1660) is None  # mỗi lần chỉnh chỉ báo một lần
    assert dh.kiem_gio_may(luc("19:12"), 1720) == (luc("16:12"), luc("19:12"))  # chỉnh trả lại cũng ghi


def test_lech_vai_giay_khong_coi_la_chinh():
    dh = DongHoTin(luc("19:00"), 0)
    assert dh.kiem_gio_may(luc("19:10:45"), 600) is None


def test_tat_may_lui_dong_ho_roi_bat_lai():
    dh = DongHoTin(luc("16:00"), 5, luu=luc("19:00").isoformat())
    assert dh.bay_gio(5) == luc("19:00") and dh.lui_khi_tat == (luc("19:00"), luc("16:00"))
    assert dh.kiem_gio_may(luc("16:01"), 65) is None
    assert DongHoTin(luc("20:00"), 5, luu=luc("19:00").isoformat()).lui_khi_tat is None


def test_gio_server_sua_gio_tin_cay():
    dh = DongHoTin(luc("19:00"), 0)
    assert dh.theo_server(luc("18:00"), 60) == 3660
    assert dh.bay_gio(120) == luc("18:01") and dh.kiem_gio_may(luc("19:02"), 120) is None


def test_chinh_sang_ngay_mai_luc_mat_mang_roi_co_mang_lai():
    """Ngày mai có hạn mức mới, nhưng khi có mạng thì phần đã dùng được dồn lại về hôm nay."""
    mai = THU_NAM + timedelta(days=1)
    d = DemGio({THU_NAM.isoformat(): 5400, mai.isoformat(): 1800})
    d.sua_ngay(THU_NAM)
    assert d.da_dung(THU_NAM) == 7200 and d.da_dung(mai) == 0


# ---------- tên miền ----------
def test_bang_phan_loai_hop_le():
    bang = bang_phan_loai()
    assert len(bang) >= 200 and set(bang.values()) == set(tinh.TEN_NHOM) - {"chua_phan_loai"}
    from server.chung import sach_ten_mien
    assert all(sach_ten_mien(t) == t for t in bang)
    assert all(t.endswith(".example") for t, n in bang.items() if n == "khong_phu_hop")  # chỉ dùng tên giả lập


def test_ten_mien_cap_hai():
    for ten, muon in (("m.www.TikTok.com.", "tiktok.com"), ("lop1.truong.edu.vn", "truong.edu.vn"), ("a.b.dantri.com.vn", "dantri.com.vn"),
                      ("x.ox.ac.uk", "ox.ac.uk"), ("localhost", "localhost"), ("vnexpress.net", "vnexpress.net")):
        assert cap_hai(ten) == muon


def test_chan_ca_ten_mien_con_nhung_khong_chan_nham(luat):
    luat["domains"] = [{"domain": "tiktok.com", "action": "block"}]
    loc = BoLoc(luat, mac_dinh.LUON_MO)
    assert not loc.hoi("tiktok.com")["cho"] and not loc.hoi("a.b.TikTok.com.")["cho"]
    assert loc.hoi("khongtiktok.com")["cho"] and loc.hoi("tiktok.com.example")["cho"]


def test_luat_rieng_thang_nhom_va_ten_cu_the_thang(luat):
    luat["domains"] = [{"domain": "facebook.com", "action": "allow"}, {"domain": "tro.wikipedia.org", "action": "block"}]
    loc = BoLoc(luat, mac_dinh.LUON_MO)
    assert loc.hoi("www.facebook.com")["cho"]
    assert loc.hoi("vi.wikipedia.org")["cho"] and not loc.hoi("a.tro.wikipedia.org")["cho"]
    k = loc.hoi("www.instagram.com")
    assert (k["cho"], k["ly_do"], k["ghi"]) == (False, "thuộc nhóm Mạng xã hội", "instagram.com")


def test_luon_mo_thang_moi_luat(luat):
    luat["domains"] = [{"domain": "tongdai111.vn", "action": "block"}, {"domain": "vn", "action": "block"}]
    luat["categories"] = {n: "block" for n in luat["categories"]}
    loc = BoLoc(luat, mac_dinh.LUON_MO)
    assert all(loc.hoi(t)["cho"] for m in mac_dinh.LUON_MO for t in (m["domain"], "www." + m["domain"]))
    assert not loc.hoi("vnexpress.net")["cho"]


def test_chua_phan_loai_cho_qua_va_nhan_ra(luat):
    k = BoLoc(luat, mac_dinh.LUON_MO).hoi("trang-moi.example")
    assert k["cho"] and k["nhom"] == "chua_phan_loai" and k["ghi"] == "trang-moi.example"


def test_20_trang_giao_duc_khong_bi_chan_nham(luat):
    loc = BoLoc(luat, mac_dinh.LUON_MO)
    gd = [t for t, n in bang_phan_loai().items() if n == "giao_duc"]
    assert len(gd) >= 20 and all(loc.hoi(x)["cho"] for t in gd for x in (t, "www." + t))
    assert nhom_cua("docs.google.com") == "giao_duc" and nhom_cua("en.wikipedia.org") == "giao_duc"
    assert all(loc.hoi(t)["cho"] for t in TEN_MIEN)


def test_safesearch(luat):
    loc = BoLoc(luat, mac_dinh.LUON_MO)
    sang = lambda t: loc.hoi(t)["doi_sang"]
    assert sang("www.google.com") == sang("google.com.vn") == sang("www.google.co.jp") == "forcesafesearch.google.com"
    assert sang("www.bing.com") == "strict.bing.com" and sang("m.youtube.com") == "restrictmoderate.youtube.com"
    for ten in ("mail.google.com", "docs.google.com", "google.example.com", "notgoogle.com", "forcesafesearch.google.com"):
        assert sang(ten) is None, ten


def test_doh_va_canary_bi_chan(luat):
    loc = BoLoc(luat, mac_dinh.LUON_MO)
    assert not loc.hoi("use-application-dns.net")["cho"] and not loc.hoi("chrome.cloudflare-dns.com")["cho"]
    assert loc.hoi("cloudflare.com")["cho"] and not ten_mien.DOH & set(bang_phan_loai())


def test_ten_mien_phat_trien_de_trong_o_ban_nop(luat):
    luat["categories"]["chua_phan_loai"] = "block"
    assert not BoLoc(luat, mac_dinh.LUON_MO).hoi("api.anthropic.com")["cho"]
    assert BoLoc(luat, mac_dinh.LUON_MO, ["anthropic.com"]).hoi("api.anthropic.com")["cho"]


# ---------- ứng dụng ----------
@pytest.fixture
def game(tmp_path, luat):
    tep = tmp_path / "game.exe"
    tep.write_bytes(b"MZ tro choi thu nghiem" * 5000)
    luat["apps"] = [{"name": "Trò chơi thử", "exe": "game.exe", "sha256": ung_dung.bam_tep(tep), "category": "tro_choi", "action": "block"},
                    {"name": "Notepad", "exe": "notepad.exe", "sha256": "0" * 64, "category": "giao_duc", "action": "allow"}]
    return tep


def test_doi_ten_tep_van_bi_nhan_ra(tmp_path, luat, game):
    la = shutil.copy(game, tmp_path / "notepad.exe")
    k = ung_dung.xet(luat, r"C:\Users\Be\Desktop\notepad.exe", ung_dung.bam_tep(la))
    assert (k["cho"], k["ten"], k["ly_do"]) == (False, "Trò chơi thử", "ba mẹ chặn riêng ứng dụng này")


def test_sua_mot_byte_nhung_giu_ten_thi_van_chan(luat, game):
    game.write_bytes(game.read_bytes() + b"x")
    k = ung_dung.xet(luat, r"C:\Games\GAME.exe", ung_dung.bam_tep(game))
    assert not k["cho"] and k["moi_gap"]


def test_vua_sua_vua_doi_ten_thi_lot_va_duoc_bao(luat):
    k = ung_dung.xet(luat, r"C:\Users\Be\abc.exe", "f" * 64)
    assert k["cho"] and k["moi_gap"]  # giới hạn phải nêu ở M3; ba mẹ được báo có ứng dụng lạ


def test_tien_trinh_he_thong_chi_tin_khi_dung_thu_muc(luat, game):
    bam = ung_dung.bam_tep(game)
    for that in (r"C:\Windows\explorer.exe", r"c:\windows\System32\svchost.exe", r"C:\Windows\SystemApps\X_cw5\SearchHost.exe"):
        assert ung_dung.xet(luat, that, bam)["cho"]
    for gia in (r"C:\Windows\Temp\explorer.exe", r"C:\Users\Be\explorer.exe", r"C:\Windows\System32\Tasks\svchost.exe",
                r"C:\Windows\System32\..\Temp\svchost.exe", r"D:\Windows\explorer.exe"):
        assert not ung_dung.xet(luat, gia, bam)["cho"], gia
