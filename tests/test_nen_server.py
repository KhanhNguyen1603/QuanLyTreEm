"""Phần nền: mật mã, database, migration, chứng chỉ, cấu hình."""

import ast
import base64
import os
import ssl
import subprocess
import sys
from pathlib import Path

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from cryptography import x509
from cryptography.hazmat.primitives.asymmetric import ec
from sqlalchemy import select

from server import bang, cau_hinh, chung_chi, mat_ma
from server.cau_hinh import LoiCauHinh
from server.kho import Kho
from tests.ho_tro import ARGON2_THAT

GOC = Path(__file__).resolve().parent.parent


# ---------- mật mã ----------
def test_ma_hoa_doc_lai_duoc_va_moi_lan_moi_khac():
    a, b = mat_ma.ma_hoa("Bé An", "children.name"), mat_ma.ma_hoa("Bé An", "children.name")
    assert a != b and "Bé An".encode() not in a
    assert mat_ma.giai_ma(a, "children.name") == mat_ma.giai_ma(b, "children.name") == "Bé An"


def test_sua_mot_byte_hoac_doi_cot_thi_khong_doc_duoc():
    a = mat_ma.ma_hoa("Bé An", "children.name")
    for goi, nhan in ((a[:-1] + bytes([a[-1] ^ 1]), "children.name"), (a, "accounts.name")):
        with pytest.raises(mat_ma.SaiKhoa):
            mat_ma.giai_ma(goi, nhan)


def test_mat_khau_la_argon2id_va_khong_co_tai_khoan_thi_van_sai():
    bam = mat_ma.bam_mat_khau("con ho an chuoi")
    assert bam.startswith("$argon2id$") and "chuoi" not in bam
    assert mat_ma.dung_mat_khau(bam, "con ho an chuoi") and not mat_ma.dung_mat_khau(bam, "con ho an chuo")
    assert not mat_ma.dung_mat_khau(None, "gi cung duoc") and not mat_ma.khop(None, None) and not mat_ma.khop("", "")


def test_tham_so_argon2_that_du_manh():
    a = ARGON2_THAT
    assert a.type.name == "ID" and a.memory_cost >= 64 * 1024 and a.time_cost >= 3  # mức RFC 9106 khuyên dùng
    assert mat_ma.can_bam_lai(mat_ma.bam_mat_khau("x")) is False and a.check_needs_rehash(mat_ma.bam_mat_khau("x"))


@pytest.mark.parametrize("sai", ["", "khong phai base64", base64.b64encode(b"ngan").decode()])
def test_khoa_sai_dang_thi_bao(monkeypatch, sai):
    monkeypatch.setenv("OGK_KHOA", sai)
    with pytest.raises(LoiCauHinh):
        mat_ma.ma_hoa("a", "b")


# ---------- database ----------
def test_migration_khop_voi_bang_trong_code(kho):
    with kho.engine.connect() as c:
        assert compare_metadata(MigrationContext.configure(c, opts={"compare_type": True}), bang.meta) == []
        assert c.exec_driver_sql("PRAGMA journal_mode").scalar() == "wal" and c.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1


def test_bang_su_kien_dung_7_truong():
    assert [c.name for c in bang.events.c] == ["ts", "device_id", "child_id", "type", "subject", "duration_sec", "policy_id"]


def test_tep_database_khong_lo_chu_nhay_cam(kho):
    kho.engine.dispose()
    tho = b"".join(p.read_bytes() for p in kho.tep.parent.glob("ogk.db*"))
    for chu in ("me.lan@example.com", "Mẹ Lan", "Bình", "Laptop", "wikipedia.org", "vẽ gần xong", "Muộn rồi", "mat khau de test"):
        assert chu.encode() not in tho, chu
    assert b"argon2id" in tho


def test_nhap_nham_khoa_thi_khong_mo_database(kho, monkeypatch):
    monkeypatch.setenv("OGK_KHOA", base64.b64encode(os.urandom(32)).decode())
    with pytest.raises(LoiCauHinh, match="không khớp"):
        Kho(kho.tep)


def test_loi_giua_chung_thi_khong_luu_nua_voi(kho):
    with pytest.raises(ZeroDivisionError):
        with kho.ghi() as c:
            c.execute(bang.children.update().values(age=5))
            1 / 0
    with kho.doc() as c:
        assert c.scalars(select(bang.children.c.age)).all() == [8, 10]


# ---------- cấu hình ----------
def test_env_co_bom_cua_notepad(tmp_path, monkeypatch):
    tep = tmp_path / ".env"
    tep.write_text('# ghi chú\nOGK_THU_A = "một"\nOGK_THU_B=x=y\n', encoding="utf-8-sig")
    monkeypatch.setenv("OGK_THU_B", "đã đặt")
    monkeypatch.delenv("OGK_THU_A", raising=False)
    cau_hinh.nap_env(tep)
    assert os.environ.pop("OGK_THU_A") == "một" and os.environ["OGK_THU_B"] == "đã đặt"


def test_mat_khoa_ma_con_database_thi_khong_tu_sinh_khoa_moi(tmp_path, monkeypatch):
    monkeypatch.setenv("OGK_THU_MUC", str(tmp_path))
    monkeypatch.setattr(cau_hinh, "TEP_ENV", tmp_path / ".env")
    monkeypatch.delenv("OGK_KHOA")
    (tmp_path / "ogk.db").touch()
    with pytest.raises(LoiCauHinh, match="không thấy OGK_KHOA"):
        cau_hinh.co_khoa()
    (tmp_path / "ogk.db").unlink()
    cau_hinh.co_khoa()
    assert len(base64.b64decode(os.environ["OGK_KHOA"])) == 32 and "OGK_KHOA=" in (tmp_path / ".env").read_text(encoding="utf-8")


# ---------- chứng chỉ ----------
def test_chung_chi_co_dia_chi_lan_va_giu_ca_khi_doi_ip(tmp_path):
    tep, khoa, ca = chung_chi.chuan_bi(tmp_path, (["localhost"], ["127.0.0.1", "192.168.1.9"]))
    cu, ca_cu = tep.read_bytes(), ca.read_bytes()
    assert chung_chi.chuan_bi(tmp_path, (["localhost"], ["127.0.0.1"]))[0].read_bytes() == cu  # còn đủ thì dùng lại
    chung_chi.chuan_bi(tmp_path, (["localhost"], ["127.0.0.1", "10.0.0.7"]))
    assert tep.read_bytes() != cu and ca.read_bytes() == ca_cu
    c, k = x509.load_pem_x509_certificate(tep.read_bytes()), x509.load_pem_x509_certificate(ca_cu)
    k.public_key().verify(c.signature, c.tbs_certificate_bytes, ec.ECDSA(c.signature_hash_algorithm))
    assert (c.not_valid_after_utc - c.not_valid_before_utc).days <= 398
    ssl.create_default_context(ssl.Purpose.CLIENT_AUTH).load_cert_chain(tep, khoa)


# ---------- lệnh ----------
def test_lenh_du_lieu_mau(tmp_path):
    """Chạy đúng lệnh sinh viên sẽ gõ, với bảng mã kiểu Windows cũ, để bắt lỗi in tiếng Việt."""
    env = {**os.environ, "OGK_THU_MUC": str(tmp_path), "PYTHONIOENCODING": "cp1252", "OGK_MAT_KHAU_MAU": "ho-gau-tho-1234"}
    lenh = lambda *a: subprocess.run([sys.executable, "-m", "server", "du-lieu-mau", *a], cwd=GOC, env=env, capture_output=True, encoding="utf-8")
    r = lenh()
    assert r.returncode == 0 and "me.lan@example.com" in r.stdout and "ho-gau-tho-1234" in r.stdout, r.stderr
    r = lenh()
    assert r.returncode == 1 and "Đã có database" in r.stderr
    assert lenh("--lam-lai").returncode == 0 and len(list(tmp_path.glob("ogk-cu-*.db"))) == 1


def test_kieu_tep_dung_du_registry_windows_ghi_sai():
    lenh = ("import mimetypes; mimetypes.init(); mimetypes.add_type('text/plain', '.js'); mimetypes.add_type('text/plain', '.svg');"
            "import server.app; print(mimetypes.guess_type('a.js')[0], mimetypes.guess_type('a.svg')[0])")
    r = subprocess.run([sys.executable, "-c", lenh], cwd=GOC, env=os.environ, capture_output=True, text=True, encoding="utf-8")
    assert r.stdout.split() == ["text/javascript", "image/svg+xml"], r.stderr


def test_moi_cho_doc_ghi_tep_deu_ghi_ro_utf8():
    sai = []
    for tep in [p for d in ("server", "agent", "demo", "tools", "tests") for p in (GOC / d).rglob("*.py")]:
        for n in ast.walk(ast.parse(tep.read_text(encoding="utf-8"))):
            ten = n.func.attr if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) else getattr(getattr(n, "func", None), "id", "")
            la_mo = ten in ("read_text", "write_text") or (ten == "open" and isinstance(n.func, ast.Name))
            nhi_phan = any(isinstance(x, ast.Constant) and isinstance(x.value, str) and "b" in x.value for x in n.args[1:2]) if la_mo else False
            if la_mo and not nhi_phan and not any(k.arg == "encoding" for k in n.keywords):
                sai.append(f"{tep.name}:{n.lineno}")
    assert not sai
