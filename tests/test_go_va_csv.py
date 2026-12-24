"""Q31: gỡ OGK trên máy bé phải có mật khẩu phụ huynh. Và xuất báo cáo tuần ra CSV."""

import csv
import io

import pytest

from agent.ket_noi import DaGo, TuChoi, go_bo
from server import tinh
from tests.ho_tro import MAT_KHAU, cac_dong, chup
from tests.test_ghep_noi import doi, ma, may, nha  # noqa: F401
from tools import cai_agent


# ---------- gỡ: phía server ----------
def test_kiem_mat_khau_dung_thi_chua_go_gi(kho, may):  # noqa: F811
    truoc = chup(kho)
    assert may.goi("/uninstall", {"mat_khau": MAT_KHAU, "viec": "kiem"}).status_code == 200
    assert chup(kho) == truoc


def test_go_thi_ghi_lich_su_va_may_khong_con_goi_duoc(kho, me, may):  # noqa: F811
    assert may.goi("/uninstall", {"mat_khau": MAT_KHAU, "viec": "go"}).status_code == 200
    assert may.goi("/heartbeat").status_code == 410
    trang = me.get("/lich-su?con=1").text
    assert "Gỡ cài đặt OGK" in trang and "đã nhập mật khẩu phụ huynh" in trang


def test_giu_du_lieu_thi_may_van_con_ghep(may):  # noqa: F811
    may.goi("/uninstall", {"mat_khau": MAT_KHAU, "viec": "giu"})
    assert may.goi("/heartbeat").status_code == 200


def test_sai_5_lan_thi_khoa_ke_ca_khi_sau_do_go_dung(kho, may):  # noqa: F811
    ma_tra = [may.goi("/uninstall", {"mat_khau": "sai rồi nhé", "viec": "go"}).status_code for _ in range(5)]
    assert ma_tra == [403] * 4 + [429]
    assert may.goi("/uninstall", {"mat_khau": MAT_KHAU, "viec": "go"}).status_code == 429
    assert may.goi("/heartbeat").status_code == 200 and not cac_dong(kho, "audit", field="uninstall")


@pytest.mark.parametrize("y", [{"mat_khau": MAT_KHAU, "viec": "xoa"}, {"viec": "go"}, {"mat_khau": "x" * 201, "viec": "go"}])
def test_go_sai_dang_thi_tu_choi(may, y):  # noqa: F811
    assert may.goi("/uninstall", y).status_code == 400


def test_mat_khau_cua_phu_huynh_khac_hay_cua_be_khong_go_duoc(kho, may):  # noqa: F811
    kho.dat_lai_mat_khau_con(1, 1, "mat-khau-rieng-cua-be", "")
    assert may.goi("/uninstall", {"mat_khau": "mat-khau-rieng-cua-be", "viec": "go"}).status_code == 403


# ---------- gỡ: agent nối server thật qua TLS ----------
def test_agent_hoi_mat_khau_qua_tls(nha):  # noqa: F811
    kho, bi_mat = nha.kho, nha.g.dp.bi_mat
    with pytest.raises(TuChoi) as loi:
        go_bo(kho, bi_mat, "sai", "kiem")
    assert loi.value.ma == 403
    go_bo(kho, bi_mat, "mat khau de test", "go")
    with pytest.raises(DaGo):
        go_bo(kho, bi_mat, "mat khau de test", "kiem")


# ---------- gỡ: script ----------
def _script(monkeypatch, tra, go=()):
    """`tra`: mã thoát cho từng lần hỏi. Trả (kết quả, các mật khẩu đã đưa đi)."""
    ds, go, da_hoi = iter(tra), iter(go), []
    monkeypatch.setattr(cai_agent.sys.stdin, "isatty", lambda: True, raising=False)
    monkeypatch.setattr(cai_agent.getpass, "getpass", lambda _: next(go))

    def go_bo_(buoc, mk=""):
        da_hoi.append((buoc, mk))
        return next(ds)
    return cai_agent.hoi_mat_khau(go_bo_), da_hoi


def test_script_chua_ghep_thi_khong_hoi(monkeypatch):
    assert _script(monkeypatch, [(2, "")]) == (None, [("can", "")])


def test_script_sai_thi_hoi_lai(monkeypatch):
    mk, da_hoi = _script(monkeypatch, [(0, ""), (3, "chưa đúng"), (0, "")], ["sai", "đúng"])
    assert mk == "đúng" and da_hoi[1:] == [("kiem", "sai"), ("kiem", "đúng")]


@pytest.mark.parametrize("ma, chu", [(4, "Không tới được server"), (3, "đợi 15 phút"), (1, "lỗi lạ")])
def test_script_khong_kiem_duoc_thi_khong_go(monkeypatch, ma, chu):  # noqa: F811
    with pytest.raises(cai_agent.Hong):
        _script(monkeypatch, [(0, ""), (ma, chu)], ["x"])


# ---------- CSV ----------
def _doc(r):
    assert r.content.startswith(b"\xef\xbb\xbf") and "attachment" in r.headers["Content-Disposition"]  # có BOM thì Excel mới đọc đúng dấu
    return list(csv.DictReader(io.StringIO(r.content.decode("utf-8-sig"))))


def test_csv_cung_so_lieu_voi_trang_bao_cao(kho, me):
    ds, b = _doc(me.get("/bao-cao/csv?con=1")), kho.bao_cao(1, 1)
    so = lambda muc: [int(d["Số"]) for d in ds if d["Mục"] == muc]
    assert so("Đã dùng") == [t["phut"] for t in b["tuan"]] and so("Tổng 7 ngày") == [b["tong"]]
    assert so("Ứng dụng dùng nhiều") == [p for _, p, _ in b["ung_dung"]] and so("Tổng số lần bị chặn") == [b["so_lan_chan"]]
    assert "/bao-cao/csv?con=1" in me.get("/bao-cao?con=1").text


def test_csv_chi_phu_huynh_cua_be_tai_duoc(me, an, app):
    from tests.ho_tro import vao
    assert vao(app, "ba.minh@example.com").get("/bao-cao/csv?con=1").status_code == 404
    assert "text/csv" not in an.get("/bao-cao/csv?con=1").headers["content-type"]
    assert "text/csv" not in vao(app, "quan.tri@example.com").get("/bao-cao/csv?con=1").headers["content-type"]


def test_csv_ten_ung_dung_khong_thanh_cong_thuc(kho):
    b = {**kho.bao_cao(1, 1), "ung_dung": [("=HYPERLINK(1)", 5, "tro_choi"), ("a,b\"c", 3, "tro_choi")]}
    ten = [d["Tên"] for d in csv.DictReader(io.StringIO(tinh.bao_cao_csv(b, kho.nay))) if d["Mục"] == "Ứng dụng dùng nhiều"]
    assert ten == ["'=HYPERLINK(1)", 'a,b"c']
