from datetime import date, datetime, timedelta

import pytest

from demo.du_lieu_gia import LOAI_SU_KIEN, tao
from server import tinh

BAY_TRUONG = {"ts", "device_id", "child_id", "type", "subject", "duration_sec", "policy_id"}
MOT_TUAN = [date(2026, 12, 21) + timedelta(days=i) for i in range(7)]  # thứ Hai tới Chủ nhật


@pytest.mark.parametrize("ngay", MOT_TUAN)
def test_su_kien_dung_luoc_do_cua_de(ngay):
    d = tao(ngay)
    may = {m["id"]: m["child_id"] for m in d["devices"]}
    for e in d["events"]:
        assert set(e) == BAY_TRUONG
        assert e["type"] in LOAI_SU_KIEN
        assert "/" not in e["subject"]
        assert may[e["device_id"]] == e["child_id"]
        assert e["ts"] <= d["now"]


@pytest.mark.parametrize("ngay", MOT_TUAN)
def test_mo_ngay_nao_cung_con_dung_so_phut_va_dung_trong_lich(ngay):
    d = tao(ngay)
    for luat, con_lai in zip(d["policies"], (25, 40)):
        assert tinh.han_muc(luat, ngay) - tinh.phut_da_dung(d["events"], luat["child_id"], ngay) == con_lai
        for e in d["events"]:
            if e["child_id"] == luat["child_id"] and e["type"] == "app_start":
                assert tinh.duoc_dung_theo_lich(luat, datetime.fromisoformat(e["ts"]))


def test_mot_me_hai_be_ba_may():
    d = tao()
    assert [a["role"] for a in d["accounts"]].count("parent") == 1
    assert (len(d["children"]), len(d["devices"])) == (2, 3)
    assert len({e["ts"][:10] for e in d["events"]}) == 7


def test_moc_doi_lich():
    luat = tao()["policies"][0]
    thu_nam = datetime.fromisoformat("2026-12-24T19:30:00+07:00")
    assert tinh.moc_doi_lich(luat, thu_nam).isoformat() == "2026-12-24T20:30:00+07:00"
    assert tinh.moc_doi_lich(luat, thu_nam.replace(hour=22)).isoformat() == "2026-12-25T17:00:00+07:00"
    assert tinh.moc_doi_lich({"schedule": ["1" * 48] * 7}, thu_nam) is None


def test_chu_phut():
    assert [tinh.chu_phut(p) for p in (0, 59, 60, 65)] == ["0 phút", "59 phút", "1 giờ", "1 giờ 5 phút"]
