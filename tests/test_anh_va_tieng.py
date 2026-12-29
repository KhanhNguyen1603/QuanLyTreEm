"""Ảnh và giọng nói trong tin nhắn (Q35), ảnh con nộp khi làm xong nhiệm vụ (Q40)."""

import re
from datetime import timedelta

import pytest

from server import tep
from server.chung import DuLieuSai
from server.kho import TEP_MOT_NGAY
from tests.ho_tro import Khach, cac_dong, vao


def doan(ma, noi_dung):
    return bytes([0xFF, ma]) + (len(noi_dung) + 2).to_bytes(2, "big") + noi_dung


DIEM = b"\x12\xff\x00\x34\xff\xd0\x56"  # điểm ảnh có cả FF00 và dấu RST, không được hiểu nhầm là hết ảnh
SACH = b"\xff\xd8" + doan(0xE0, b"JFIF\0") + doan(0xDB, b"bang") + doan(0xDA, b"dau") + DIEM + b"\xff\xd9"
ANH = b"\xff\xd8" + doan(0xE0, b"JFIF\0") + doan(0xE1, b"Exif\0\0GPS 10.77,106.69") + doan(0xFE, b"may chup cua An") + SACH[11:] + b"ANH THU HAI GPS"
WEBM = b"\x1aE\xdf\xa3" + bytes(range(200))


def gui(c, duong, anh=None, tieng=None, **chu):
    tep_ = {ten: (ten, d) for ten, d in (("anh", anh), ("tieng", tieng)) if d is not None}
    return c.post(duong, data=chu, files=tep_)


def id_tep(trang):
    return sorted({int(x) for x in re.findall(r'src="/tep/(\d+)"', trang)})


# ---------- làm sạch ----------
def test_bo_noi_chup_va_phan_ghi_kem():
    assert tep.sach_anh(ANH) == SACH
    assert tep.sach_anh(SACH) == SACH


@pytest.mark.parametrize("hong", [b"", b"<svg onload=alert(1)>", b"\x89PNG\r\n", b"\xff\xd8\xff", SACH[:-2], b"\xff\xd8\xff\xd9", b"\xff\xd8\xff\xdb\xff\xff12",
                                  b"\xff\xd8\xff\xe0\x00\x00", SACH + b"x" * tep.ANH_TOI_DA])
def test_khong_phai_anh_thi_tu_choi(hong):
    with pytest.raises(DuLieuSai):
        tep.sach_anh(hong)


def test_tieng_chi_nhan_dung_loai():
    assert [tep.kieu_tieng(d) for d in (WEBM, b"OggS12", b"\0\0\0\x20ftypM4A ")] == ["audio/webm", "audio/ogg", "audio/mp4"]
    for hong in (b"<html>", b"MZ\x90", WEBM + b"x" * tep.TIENG_TOI_DA):
        with pytest.raises(DuLieuSai):
            tep.kieu_tieng(hong)


# ---------- tin nhắn ----------
def test_gui_anh_va_tieng_hai_chieu(app, kho, me, an, binh):
    assert gui(me, "/nhan-con", ANH, con="1", chu="").status_code == 200
    assert gui(an, "/be/nhan", None, WEBM, chu="Con nói nè").status_code == 200
    anh, tieng = id_tep(me.get("/yeu-cau?con=1").text)
    assert id_tep(an.get("/be/yeu-cau").text) == [anh, tieng] and "Mở một ảnh" in an.get("/be").text
    for c in (me, an):
        r = c.get(f"/tep/{anh}")
        assert r.content == SACH and r.headers["content-type"] == "image/jpeg" and r.headers["cache-control"] == "no-store" and r.headers["x-content-type-options"] == "nosniff"
        assert c.get(f"/tep/{tieng}").content == WEBM
    r = me.get(f"/tep/{tieng}", headers={"Range": "bytes=4-7"})  # iPhone phát tiếng theo từng khúc
    assert r.status_code == 206 and r.content == WEBM[4:8] and r.headers["content-range"] == f"bytes 4-7/{len(WEBM)}"
    assert me.get(f"/tep/{tieng}", headers={"Range": "bytes=9999-"}).status_code == 200
    # người khác: anh em, phụ huynh nhà khác, quản trị, người chưa đăng nhập
    for c in (binh, vao(app, "ba.minh@example.com"), vao(app, "quan.tri@example.com")):
        assert [c.get(f"/tep/{i}").status_code for i in (anh, tieng, 999)] == [404] * 3
    assert Khach(app).get(f"/tep/{anh}", follow_redirects=False).status_code == 303
    (nhan,) = kho.nhip({**kho.may_cua_con(1)[0], "child_id": 1})["nhan"]
    assert nhan["chu"] == "Gửi em một ảnh. Bấm Trả lời để mở nhé."  # khung trên máy con chỉ hiện chữ


def test_con_gui_chi_co_anh_thi_me_thay_o_tong_quan(kho, me, an):
    gui(an, "/be/nhan", ANH, WEBM, chu="")
    assert "Có một ảnh và giọng nói" in me.get("/tong-quan").text


def test_gui_sai_thi_khong_luu_gi(kho, me, an):
    for anh, tieng in ((b"khong phai anh", None), (None, b"khong phai tieng"), (b"", b"")):
        gui(an, "/be/nhan", anh, tieng, chu="")
        gui(me, "/nhan-con", anh, tieng, con="1", chu="")
    assert not kho.loi_nhan(1) and not cac_dong(kho, "files")
    r = gui(an, "/be/nhan", b"x" * (tep.THAN_TOI_DA + 1), chu="")
    assert r.status_code == 413 and not cac_dong(kho, "files")


def test_moi_ngay_co_gioi_han(kho, dong_ho):
    for _ in range(TEP_MOT_NGAY):
        kho.con_nhan(1, "", [(tep.ANH, "image/jpeg", SACH)])
    with pytest.raises(DuLieuSai):
        kho.con_nhan(1, "", [(tep.ANH, "image/jpeg", SACH)])
    assert len(cac_dong(kho, "messages", child_id=1)) == TEP_MOT_NGAY  # tin hỏng không để lại dòng trống
    dong_ho.them(days=1)
    kho.con_nhan(1, "", [(tep.ANH, "image/jpeg", SACH)])


# ---------- nhiệm vụ ----------
def test_nop_anh_chung_minh(kho, me, an, binh):
    kho.giao_nhiem_vu(1, 1, "Dọn phòng", 15, "")
    id_ = kho.nhiem_vu(1)[0]["id"]
    assert 'name="anh"' in an.get("/be").text
    assert gui(binh, f"/be/nhiem-vu/{id_}", ANH).status_code == 404 and not cac_dong(kho, "files")
    gui(an, f"/be/nhiem-vu/{id_}", b"hong")
    assert kho.nhiem_vu(1)[0]["status"] == "open"  # ảnh hỏng thì chưa tính là đã nộp
    gui(an, f"/be/nhiem-vu/{id_}", ANH)
    (cu,) = id_tep(me.get("/yeu-cau").text)
    assert me.get(f"/tep/{cu}").content == SACH and "đã nộp ảnh" in an.get("/be").text
    me.post(f"/nhiem-vu/{id_}", data={"viec": "lam_lai"})
    gui(an, f"/be/nhiem-vu/{id_}", ANH)
    (moi,) = id_tep(me.get("/yeu-cau").text)
    assert moi != cu and me.get(f"/tep/{cu}").status_code == 404  # nộp lại thì ảnh cũ bị xóa


def test_thuong_roi_van_xem_lai_duoc_anh_va_tu_cap_nhat(kho, me, an):
    kho.giao_nhiem_vu(1, 1, "Gấp chăn", 15, "")
    id_ = kho.nhiem_vu(1)[0]["id"]
    gui(an, f"/be/nhiem-vu/{id_}", ANH)
    assert "Xem ảnh em nộp" in an.get("/be").text
    me.post(f"/nhiem-vu/{id_}", data={"viec": "thuong"})
    chu = me.get("/yeu-cau").text
    dang_cho, da_thuong = chu.split('id="ds-nhiem-vu"')[1].split('id="ds-da-thuong"')
    assert "Gấp chăn" not in dang_cho and "Gấp chăn" in da_thuong and "đã thưởng 15 phút" in da_thuong
    (tep_cu,) = id_tep(da_thuong)
    assert me.get(f"/tep/{tep_cu}").content == SACH
    assert "#ds-nhiem-vu, #ds-da-thuong" in chu.split("hx-select-oob=")[1][:120]  # 15 giây tự lấy một lần


def test_giao_va_bo_nhiem_vu_co_trong_nhat_ky(me, an):
    me.post("/nhiem-vu", data={"con": 1, "chu": "Lau bàn", "phut": 15})
    for trang in (me.get("/audit?con=1").text, an.get("/be/luat").text):  # con cũng xem được (NT5)
        assert "giao: Lau bàn, thưởng 15 phút" in trang


def test_khong_co_anh_van_bao_xong_duoc(kho, me, an):
    kho.giao_nhiem_vu(1, 1, "Rửa bát", 15, "")
    an.post(f"/be/nhiem-vu/{kho.nhiem_vu(1)[0]['id']}")
    assert kho.nhiem_vu(1)[0]["status"] == "done" and "không kèm ảnh" in me.get("/yeu-cau").text


# ---------- riêng tư ----------
def test_ma_hoa_va_tu_xoa(kho, dong_ho, tmp_path):
    kho.con_nhan(1, "", [(tep.ANH, "image/jpeg", SACH)])
    with kho.doc() as c:
        tho = c.exec_driver_sql("select data from files").scalar()
    assert SACH[10:30] not in tho and len(tho) == len(SACH) + 28  # chỉ thấy bản mã
    dong_ho.them(days=91)
    kho.don_cu()
    assert not cac_dong(kho, "files") and not cac_dong(kho, "messages", child_id=1)


def test_xoa_du_lieu_cua_con_thi_mat_ca_anh(kho):
    kho.con_nhan(1, "", [(tep.TIENG, "audio/webm", WEBM)])
    kho.giao_nhiem_vu(1, 1, "Tưới cây", 5, "")
    kho.bao_xong(1, kho.nhiem_vu(1)[0]["id"], [(tep.ANH, "image/jpeg", SACH)])
    kho.con_nhan(2, "", [(tep.ANH, "image/jpeg", SACH)])
    kho.xoa_du_lieu(1, 1, "")
    assert [f["child_id"] for f in cac_dong(kho, "files")] == [2]
