"""Đăng nhập, khóa 15 phút, phiên, CSRF, giới hạn IP, quyền sở hữu, và chạy server thật qua TLS."""

import os
import re
import socket
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from fastapi.routing import APIRoute

from server.app import tao_app
from server.gioi_han import GioiHan, QuaNhieu
from server.kho import DUNG, SAI, TAM_KHOA, Kho
from tests.ho_tro import MAT_KHAU, Khach, cac_dong, chup, vao
from tests.test_web import HTMX

LAN = "me.lan@example.com"


def thu(app, mat_khau, email=LAN):
    return Khach(app).post("/auth/login", data={"email": email, "mat_khau": mat_khau})


# ---------- mật khẩu ----------
def test_sai_mat_khau_khong_vao_duoc_va_khong_noi_email_co_that(app):
    a, b = thu(app, "sai mat khau"), thu(app, "sai mat khau", "khong.co@example.com")
    assert a.status_code == b.status_code == 400
    loi = lambda r: re.search(r'class="bao-loi" role="alert">([^<]+)<', r.text).group(1)
    assert loi(a) == loi(b) == "Email hoặc mật khẩu chưa đúng."


def test_sai_5_lan_thi_khoa_15_phut_ke_ca_khi_go_dung(app, kho, dong_ho):
    assert [thu(app, "sai").status_code for _ in range(5)] == [400] * 4 + [429]
    r = thu(app, MAT_KHAU)
    assert r.status_code == 429 and "khóa 15 phút" in r.text
    assert thu(app, MAT_KHAU, "ba.minh@example.com").status_code == 200  # tài khoản khác không bị lây
    dong_ho.them(minutes=14, seconds=59)
    assert thu(app, MAT_KHAU).status_code == 429
    dong_ho.them(seconds=2)
    assert thu(app, "sai").status_code == 400  # hết khóa thì đếm lại từ đầu
    assert thu(app, MAT_KHAU).status_code == 200


def test_khoa_15_phut_van_con_khi_mo_lai_server(app, kho, dong_ho):
    for _ in range(5):
        thu(app, "sai")
    assert Kho(kho.tep, dong_ho).dang_nhap(LAN, MAT_KHAU) == (TAM_KHOA, None)


def test_dang_nhap_dung_thi_xoa_so_lan_sai(kho):
    for _ in range(3):
        assert [kho.dang_nhap(LAN, "sai")[0] for _ in range(4)] == [SAI] * 4
        assert kho.dang_nhap(LAN, MAT_KHAU)[0] == DUNG


def test_gui_don_dap_cung_luc_cung_chi_thu_duoc_5_lan(kho, monkeypatch):
    from server import mat_ma
    that, da_so = mat_ma.dung_mat_khau, []
    monkeypatch.setattr(mat_ma, "dung_mat_khau", lambda *a: da_so.append(1) or that(*a))
    with ThreadPoolExecutor(12) as ex:
        list(ex.map(lambda i: kho.dang_nhap(LAN, f"doan {i}"), range(24)))
    assert len(da_so) == 5


def test_do_mat_khau_me_qua_form_xoa_du_lieu_cung_bi_khoa(app, kho, me):
    truoc = chup(kho)
    chu = [me.post("/con-va-may/1/xoa-du-lieu", data={"mat_khau": f"doan {i}"}).text for i in range(5)]
    assert "chưa đúng" in chu[0] and "khóa 15 phút" in chu[4]
    assert "khóa 15 phút" in me.post("/con-va-may/1/xoa-du-lieu", data={"mat_khau": MAT_KHAU}).text
    assert chup(kho) == truoc
    assert me.get("/tong-quan").status_code == 200  # mẹ đang đăng nhập thì vẫn xem và khóa máy được


def test_dat_lai_mat_khau_con(app, kho, me, an):
    moi = "ong mat troi nho"
    me.post("/con-va-may/1/mat-khau", data={"mat_khau": MAT_KHAU, "moi": moi, "nhap_lai": moi})
    assert an.get("/be", follow_redirects=False).status_code == 303  # bé bị đăng xuất ở mọi nơi
    assert thu(app, MAT_KHAU, "be.an@example.com").status_code == 400
    assert thu(app, moi, "be.an@example.com").status_code == 200


def test_ma_khoi_phuc_mo_duoc_tai_khoan_dang_khoa(app, kho):
    ma = kho.cap_ma_khoi_phuc(1, "")
    for _ in range(5):
        thu(app, "sai")
    moi = "mat khau moi cua me"
    r = Khach(app).post("/auth/forgot", data={"email": LAN, "ma": ma, "mat_khau": moi, "nhap_lai": moi})
    assert "Mã khôi phục của bạn" in r.text
    assert kho.dang_nhap(LAN, moi)[0] == DUNG and kho.dang_nhap(LAN, MAT_KHAU)[0] == SAI


# ---------- phiên ----------
def test_hsts_nhung_khong_ep_localhost(app):
    c = Khach(app)
    assert c.get("/auth/login").headers["strict-transport-security"].startswith("max-age=")
    assert "strict-transport-security" not in c.get("https://localhost:8443/auth/login").headers


def test_cookie_va_phien_12_gio(app, kho, dong_ho):
    c = Khach(app)
    r = c.post("/auth/login", data={"email": LAN, "mat_khau": MAT_KHAU}, follow_redirects=False)
    ck = next(x for x in r.headers.get_list("set-cookie") if x.startswith("__Host-ogk_phien="))
    assert all(x in ck for x in ("HttpOnly", "Secure", "SameSite=lax", "Max-Age=43200"))
    assert c.cookies["__Host-ogk_phien"] not in str(cac_dong(kho, "sessions"))  # database chỉ có dấu vân
    dong_ho.them(hours=11, minutes=59)
    assert c.get("/tong-quan", follow_redirects=False).status_code == 200
    dong_ho.them(minutes=2)
    assert c.get("/tong-quan", follow_redirects=False).status_code == 303
    assert c.post("/commands/1/khoa", headers=HTMX).headers["hx-redirect"] == "/auth/login"


def test_moi_lan_dang_nhap_doi_ma_phien_va_huy_ma_cu(app, me):
    cu = me.cookies["__Host-ogk_phien"]
    me.post("/auth/login", data={"email": LAN, "mat_khau": MAT_KHAU})
    assert me.cookies["__Host-ogk_phien"] != cu
    assert Khach(app, cookies={"__Host-ogk_phien": cu}).get("/tong-quan", follow_redirects=False).status_code == 303


def test_tat_server_mo_lai_van_con(app, kho, me, dong_ho):
    """Mẹ đổi luật, thêm con, duyệt yêu cầu; rồi mở một server mới trên cùng tệp database."""
    me.post("/con/1/gio-dung", data={"thuong": 45, "cuoi_tuan": 75, "lich": ["1" * 48] * 7})
    me.post("/con-va-may", data={"ten": "Chi", "tuoi": 6, "hinh": "tho", "email": "be.chi@example.com",
                                 "mat_khau": MAT_KHAU, "nhap_lai": MAT_KHAU})
    me.post("/yeu-cau/5", data={"quyet_dinh": "dong_y", "phut": 30, "loi_nhan": "Vẽ xong nhé"})
    phien = me.cookies["__Host-ogk_phien"]
    kho.engine.dispose()
    moi = Kho(kho.tep, dong_ho)
    app2 = tao_app(moi)
    c = Khach(app2, cookies={"__Host-ogk_phien": phien})  # không phải đăng nhập lại
    assert "45 phút" in c.get("/gio-dung").text and "Chi" in c.get("/con-va-may").text and "Vẽ xong nhé" in c.get("/yeu-cau").text
    assert "Chào Chi!" in vao(app2, "be.chi@example.com").get("/be").text
    moi.engine.dispose()


# ---------- CSRF ----------
def test_form_that_co_o_an_va_gui_duoc(app):
    """Đi đúng như trình duyệt: mở trang, lấy ô ẩn trong form, gửi lại."""
    o = lambda r: re.search(r'name="csrf" value="([0-9a-f]{64})"', r.text).group(1)
    c = Khach(app)
    r = c.post("/auth/login", data={"email": LAN, "mat_khau": MAT_KHAU, "csrf": o(c.get("/auth/login"))}, csrf=False)
    assert "Chào Mẹ Lan!" in r.text
    r = c.post("/commands/1/khoa", data={"csrf": o(c.get("/tong-quan"))}, csrf=False, headers=HTMX)
    assert "Đang khóa" in r.text
    assert c.post("/commands/1/mo-khoa", data={"csrf": o(r)}, csrf=False, headers=HTMX).status_code == 200  # mảnh trang mới cũng có


def test_moi_form_ghi_deu_co_o_an():
    for tep in (Path(__file__).parent.parent / "dashboard/templates").glob("*.html"):
        chu = tep.read_text(encoding="utf-8")
        assert chu.count('method="post"') == chu.count('name="csrf"'), tep.name


def test_thieu_hoac_sai_ma_trang_thi_khong_lam_gi(app, kho, me, an):
    truoc = chup(kho)
    ma_cua_be = re.search(r'name="csrf" value="(\w+)"', an.get("/be").text).group(1)
    for data in ({}, {"csrf": ""}, {"csrf": "sai"}, {"csrf": "mã có dấu"}, {"csrf": ma_cua_be}):
        assert me.post("/commands/1/khoa", data=data, csrf=False).status_code == 403
    assert Khach(app).post("/auth/login", data={"email": LAN, "mat_khau": MAT_KHAU}, csrf=False).status_code == 403
    assert chup(kho) == truoc and me.get("/tong-quan").status_code == 200


# ---------- quyền sở hữu ----------
MOI_THU = {"thuong": 900, "cuoi_tuan": 900, "lich": ["1" * 48] * 7, "muc": "a.example", "cho": "true", "quyet_dinh": "dong_y",
           "mat_khau": MAT_KHAU, "moi": "x" * 10, "nhap_lai": "x" * 10}


def duong_co_id(app):
    """Mọi địa chỉ có số id, lấy thẳng từ chương trình: thêm trang mới mà quên kiểm quyền thì test này hỏng."""
    ds = []
    for r in app.routes:
        if isinstance(r, APIRoute) and "{" in r.path and not r.path.startswith("/be/"):  # trang của bé: test_web_be.py
            for lenh in (("khoa", "mo-khoa", "cong-gio", "bot-gio") if "/con/" in r.path else ("khoa", "mo")) if "{lenh}" in r.path else ("",):
                for loai in ("nhom", "app", "web") if "{loai}" in r.path else ("",):
                    duong = re.sub(r"\{(child_id|device_id)\}", "1", r.path).replace("{id_}", "5").replace("{account_id}", "1").replace("{viec}", "them")
                    ds.append((next(iter(r.methods)), duong.replace("{lenh}", lenh).replace("{loai}", loai)))
    assert len(ds) >= 14
    return ds


@pytest.mark.parametrize("email,ma", [("ba.minh@example.com", 404), ("be.an@example.com", 403), ("be.binh@example.com", 403),
                                      ("quan.tri@example.com", 403), (None, 303)])
def test_nguoi_ngoai_khong_dung_duoc_vao_con_cua_me_lan(app, kho, email, ma):
    c = vao(app, email) if email else Khach(app)
    truoc = chup(kho)
    for cach, duong in duong_co_id(app):
        muon = 403 if "/quan-tri/" in duong and email == "ba.minh@example.com" else ma
        if duong.startswith("/tep/") and email:
            muon = 404  # mọi vai đều hỏi được, nhưng không phải của mình thì thấy như không có
        if "/quan-tri/" in duong and email == "quan.tri@example.com":
            continue
        assert c.request(cach, duong, follow_redirects=False).status_code != 200
        r = c.post(duong, data=MOI_THU, follow_redirects=False) if cach == "POST" else c.get(duong, follow_redirects=False)
        assert r.status_code == muon, (cach, duong)
    assert chup(kho) == truoc


@pytest.mark.parametrize("ham,them", [
    ("mot_con", ()), ("tinh_hinh", ()), ("bao_cao", ()), ("nhat_ky", ()), ("dat_gio", (0, 0, ["0" * 48] * 7, "")),
    ("dat_nhom", ("tro_choi", False, "")), ("dat_ung_dung", ("x", False, "")), ("dat_ten_mien", ("a.example", False, "")),
    ("bo_ten_mien", ("tiktok.com", "")), ("cong_gio", (15, "")), ("bot_gio", (15, "")), ("dat_khoa", (True, "")), ("doi_hinh", ("meo", {"meo": "Mèo"}, "")), ("dat_nhom_web", ("a.example", "tro_choi", True, "")), ("nhan_con", ("x",)), ("giao_nhiem_vu", ("x", 15, "")), ("tam_nghi", (True, "")), ("dat_nghi_mat", (False, "")), ("tao_ma_ghep", ("",)),
    ("dat_lai_mat_khau_con", ("x" * 10, "")), ("xoa_du_lieu", ("",))])
def test_kho_tu_kiem_quyen_khong_trong_vao_trang_web(kho, ham, them):
    from server.chung import KhongCo
    truoc = chup(kho)
    for child_id in (1, 999):  # con của người khác và con không tồn tại: báo y như nhau
        with pytest.raises(KhongCo):
            getattr(kho, ham)(5, child_id, *them)
    assert chup(kho) == truoc


def test_doi_id_tren_thanh_dia_chi(app, me):
    ba = vao(app, "ba.minh@example.com")
    for con in ("1", "2", "999", "9" * 30, "-1", "abc", "1 OR 1=1"):
        r = ba.get("/reports", params={"con": con})
        assert r.status_code == 404 and "Không tìm thấy" in r.text and "An" not in re.findall(r">\s*(An|Bình)\s*<", r.text)
    assert me.get("/reports?con=1").status_code == 200


# ---------- giới hạn tần suất ----------
def test_gioi_han_theo_ip():
    nay = [0.0]
    g = GioiHan(3, 60, lambda: nay[0])
    for _ in range(3):
        g.them("a")
    with pytest.raises(QuaNhieu):
        g.them("a")
    g.them("b")
    nay[0] = 61
    g.them("a")


def test_do_nhieu_email_tu_mot_may_thi_bi_chan(app):
    app.state.cham_mat_khau.toi_da = 6
    ma = [thu(app, "sai", f"nguoi{i}@example.com").status_code for i in range(8)]
    assert ma == [400] * 6 + [429] * 2
    r = thu(app, MAT_KHAU)
    assert r.status_code == 429 and int(r.headers["retry-after"]) > 0


def test_mo_trang_qua_nhanh_thi_bi_chan(app, me):
    app.state.cham_moi_thu.toi_da = 3
    assert 429 in [me.get("/tong-quan").status_code for _ in range(6)]


# ---------- chạy server thật, đi qua TLS ----------
@pytest.fixture(scope="module")
def may_chu(tmp_path_factory):
    """Bật đúng lệnh `python -m server` như trên Windows."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        cong = s.getsockname()[1]
    d = tmp_path_factory.mktemp("chay")
    env = {**os.environ, "OGK_THU_MUC": str(d), "OGK_CONG": str(cong), "PYTHONIOENCODING": "cp1252"}
    p = subprocess.Popen([sys.executable, "-m", "server"], cwd=Path(__file__).parent.parent, env=env, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT)
    for _ in range(100):
        try:
            socket.create_connection(("127.0.0.1", cong), .2).close()
            break
        except OSError:
            assert p.poll() is None, p.stdout.read().decode()
            time.sleep(.1)
    yield cong, d / "ogk-ca.crt"
    p.terminate()
    p.wait(10)


def test_tls_xac_thuc_duoc_bang_ca_va_toi_thieu_1_2(may_chu):
    cong, ca = may_chu
    ctx = ssl.create_default_context(cafile=ca)
    for ten in ("127.0.0.1", "localhost"):
        with urllib.request.urlopen(f"https://{ten}:{cong}/auth/login", context=ctx, timeout=5) as r:
            assert r.status == 200 and "Đăng nhập" in r.read().decode()
    with pytest.raises(urllib.error.URLError):  # không có CA thì phải báo không tin được
        urllib.request.urlopen(f"https://127.0.0.1:{cong}/", context=ssl.create_default_context(), timeout=5)

    def ban(toi_thieu, toi_da):
        c = ssl.create_default_context(cafile=ca)
        c.set_ciphers("DEFAULT:@SECLEVEL=0")
        c.minimum_version, c.maximum_version = toi_thieu, toi_da
        with socket.create_connection(("127.0.0.1", cong), 5) as s, c.wrap_socket(s, server_hostname="127.0.0.1") as t:
            return t.version()
    V = ssl.TLSVersion
    assert ban(V.TLSv1_2, V.TLSv1_2) == "TLSv1.2" and ban(V.TLSv1_3, V.TLSv1_3) == "TLSv1.3"
    with pytest.warns(DeprecationWarning), pytest.raises((ssl.SSLError, OSError)):
        ban(V.TLSv1_1, V.TLSv1_1)


def test_tat_server_khong_treo_du_trinh_duyet_con_mo(tmp_path):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        cong = s.getsockname()[1]
    env = {**os.environ, "OGK_THU_MUC": str(tmp_path), "OGK_CONG": str(cong)}
    p = subprocess.Popen([sys.executable, "-m", "server"], cwd=Path(__file__).parent.parent, env=env, stdout=subprocess.PIPE)
    try:
        p.stdout.readline()
        for _ in range(100):
            try:
                giu = socket.create_connection(("127.0.0.1", cong), .2)
                break
            except OSError:
                time.sleep(.1)
        ctx = ssl.create_default_context(cafile=tmp_path / "ogk-ca.crt")
        with ctx.wrap_socket(giu, server_hostname="127.0.0.1") as t:  # giữ kết nối mở như trình duyệt
            t.sendall(b"GET /auth/login HTTP/1.1\r\nHost: x\r\n\r\n")
            assert t.recv(15) == b"HTTP/1.1 200 OK"
            p.terminate()
            p.wait(8)
    finally:
        p.kill()
