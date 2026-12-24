"""Đọc và dựng gói DNS (RFC 1035), chỉ phần OGK cần. Không mở mạng, không gọi Windows.

Gói DNS: 12 byte đầu (mã, cờ, bốn số đếm), câu hỏi (tên, loại, lớp), rồi các bản ghi trả lời.
"""

import ipaddress
import struct
from collections import namedtuple

A, CNAME, AAAA, OPT = 1, 5, 28, 41
OK, LOI_MAY_CHU, KHONG_CO_TEN = 0, 2, 3  # mã trả lời: NOERROR, SERVFAIL, NXDOMAIN
CO_TRA_LOI, CO_CAT, CO_XIN_DE_QUY, CO_DE_QUY = 0x8000, 0x0200, 0x0100, 0x0080

Hoi = namedtuple("Hoi", "ma ten loai lop cau_hoi co")  # cau_hoi: nguyên byte của phần câu hỏi


class GoiHong(Exception):
    pass


def _ten(goi, vi_tri):
    """Đọc một tên, theo cả con trỏ nén. Trả (tên, vị trí ngay sau tên)."""
    nhan, sau, nhay = [], None, 0
    while True:
        if vi_tri >= len(goi):
            raise GoiHong
        dai = goi[vi_tri]
        if dai >= 0xC0:  # con trỏ tới một tên đã có ở trước
            if vi_tri + 1 >= len(goi) or nhay > 20:  # con trỏ vòng tròn
                raise GoiHong
            sau = vi_tri + 2 if sau is None else sau
            vi_tri, nhay = (dai & 0x3F) << 8 | goi[vi_tri + 1], nhay + 1
        elif dai >= 0x40 or vi_tri + 1 + dai > len(goi):
            raise GoiHong
        elif dai:
            nhan.append(goi[vi_tri + 1:vi_tri + 1 + dai].decode("latin-1"))
            vi_tri += 1 + dai
        else:
            return ".".join(nhan), vi_tri + 1 if sau is None else sau


def viet_ten(ten):
    return b"".join(bytes([len(n)]) + n.encode("latin-1") for n in ten.split(".") if n) + b"\0"


def doc_hoi(goi):
    """Lấy câu hỏi từ một gói hỏi hoặc trả lời."""
    if len(goi) < 12:
        raise GoiHong
    ma, co, so_hoi = struct.unpack_from("!HHH", goi)
    if so_hoi != 1:
        raise GoiHong
    ten, sau = _ten(goi, 12)
    if sau + 4 > len(goi):
        raise GoiHong
    return Hoi(ma, ten.lower(), *struct.unpack_from("!HH", goi, sau), goi[12:sau + 4], co)


def tao_hoi(ma, ten, loai):
    return struct.pack("!6H", ma, CO_XIN_DE_QUY, 1, 0, 0, 0) + viet_ten(ten) + struct.pack("!HH", loai, 1)


def tao_tra(hoi, ma_loi=OK, ban_ghi=()):
    """`ban_ghi` là [(tên, loại, ttl, dữ liệu)]."""
    co = CO_TRA_LOI | CO_DE_QUY | hoi.co & CO_XIN_DE_QUY | ma_loi
    return struct.pack("!6H", hoi.ma, co, 1, len(ban_ghi), 0, 0) + hoi.cau_hoi + b"".join(
        viet_ten(ten) + struct.pack("!HHIH", loai, 1, ttl, len(du)) + du for ten, loai, ttl, du in ban_ghi)


def _cac_ban_ghi(goi):
    """[(loại, vị trí TTL, dữ liệu, số thứ tự)] của mọi bản ghi trong gói trả lời."""
    so_hoi, *dem = struct.unpack_from("!4H", goi, 4)
    vi_tri = 12
    for _ in range(so_hoi):
        vi_tri = _ten(goi, vi_tri)[1] + 4
    for i in range(sum(dem)):
        vi_tri = _ten(goi, vi_tri)[1]
        if vi_tri + 10 > len(goi):
            raise GoiHong
        loai, _, _, dai = struct.unpack_from("!HHIH", goi, vi_tri)
        if vi_tri + 10 + dai > len(goi):
            raise GoiHong
        yield loai, vi_tri + 4, goi[vi_tri + 10:vi_tri + 10 + dai], i
        vi_tri += 10 + dai


def ep_ttl(goi, toi_da):
    """Hạ thời hạn nhớ của mọi bản ghi, để trang vừa bị chặn không còn mở được nhờ bộ nhớ cũ."""
    moi = bytearray(goi)
    for loai, cho, _, _ in _cac_ban_ghi(goi):
        if loai != OPT:  # ở bản ghi OPT, bốn byte này không phải thời hạn
            struct.pack_into("!I", moi, cho, min(toi_da, struct.unpack_from("!I", goi, cho)[0]))
    return bytes(moi)


def dia_chi(goi, loai):
    """Các địa chỉ IP (dạng byte) trong gói trả lời."""
    so_tra = struct.unpack_from("!H", goi, 6)[0]
    return [du for l, _, du, i in _cac_ban_ghi(goi) if l == loai and i < so_tra]


def chu_dia_chi(du):
    return str(ipaddress.ip_address(du))
