"""Lệnh làm mới lịch sử mẫu: đổi lịch sử, không đụng thứ khác."""

import pytest
from sqlalchemy import delete, insert

from server import bang, du_lieu_mau
from server.cau_hinh import LoiCauHinh
from tests.ho_tro import chup


def test_lam_moi_lich_su_giu_may_luat_va_nhat_ky(kho):
    kho.cong_gio(1, 1, 15, "127.0.0.1")
    truoc = chup(kho)
    du_lieu_mau.lam_moi_lich_su(kho)
    sau, tuan = chup(kho), kho.bao_cao(1, 1)["tuan"]
    assert {ten for ten in truoc if truoc[ten] != sau[ten]} <= {"events", "requests", "devices"}
    du_lieu_mau.lam_moi_lich_su(kho)
    assert kho.bao_cao(1, 1)["tuan"] == tuan  # chạy lại không cộng dồn


def test_ung_dung_that_thay_dong_mau_cung_ten(kho):
    with kho.ghi() as c:
        c.execute(insert(bang.policy_apps).values(policy_id=1, sha256="a" * 64, name="Notepad", category="giao_duc", action="block", exe="notepad.exe"))
    du_lieu_mau.lam_moi_lich_su(kho)
    assert [(a["sha256"], a["action"]) for a in kho.luat(1)["apps"] if a["name"] == "Notepad"] == [("a" * 64, "block")]


def test_khong_dung_vao_database_khong_phai_mau(kho):
    with kho.ghi() as c:
        c.execute(delete(bang.settings).where(bang.settings.c.name == "tai_khoan_mau"))
    truoc = chup(kho)
    with pytest.raises(LoiCauHinh):
        du_lieu_mau.lam_moi_lich_su(kho)
    assert chup(kho) == truoc
