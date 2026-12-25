"""Xác thực hai bước bằng mã sáu số đổi mỗi 30 giây (TOTP, RFC 6238). Dùng được với Google Authenticator, Microsoft Authenticator..."""

import base64
import hashlib
import hmac
import secrets
from urllib.parse import quote

NHIP = 30  # giây


def tao():
    return base64.b32encode(secrets.token_bytes(20)).decode()


def ma(khoa, buoc):
    tom = hmac.new(base64.b32decode(khoa), buoc.to_bytes(8, "big"), hashlib.sha1).digest()
    vi_tri = tom[-1] & 15
    return f"{(int.from_bytes(tom[vi_tri:vi_tri + 4], 'big') & 0x7FFFFFFF) % 10**6:06d}"


def kiem(khoa, chu, luc, buoc_cu=None):
    """Trả nhịp của mã nếu đúng, không thì None. Cho lệch một nhịp vì đồng hồ điện thoại có thể sai chút ít; mã đã dùng thì không nhận lại."""
    chu, nay = "".join(chu.split()), int(luc.timestamp()) // NHIP
    dung = [b for b in (nay - 1, nay, nay + 1) if hmac.compare_digest(ma(khoa, b).encode(), chu.encode())]
    return dung[0] if dung and (buoc_cu is None or dung[0] > buoc_cu) else None


def duong(khoa, email):
    """Nội dung của mã QR mà ứng dụng xác thực đọc."""
    return f"otpauth://totp/OGK:{quote(email)}?secret={khoa}&issuer=OGK&digits=6&period={NHIP}"
