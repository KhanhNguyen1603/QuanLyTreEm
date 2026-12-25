"""Mật mã của server.

- Mật khẩu: băm Argon2id, không lấy lại được.
- Trường nhạy cảm (tên, email, lời nhắn, tên trang web...): mã hóa AES-256-GCM, đọc lại được khi có khóa.
- Mã khôi phục, mã ghép máy, mã phiên, bí mật thiết bị: chỉ lưu dấu vân HMAC-SHA256.

Khóa gốc lấy từ biến môi trường OGK_KHOA. Mỗi việc dùng một khóa con riêng, suy ra bằng HKDF.
"""

import base64
import hashlib
import hmac
import os
from functools import lru_cache

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from sqlalchemy import LargeBinary
from sqlalchemy.types import TypeDecorator

from server.cau_hinh import LoiCauHinh

_argon2 = PasswordHasher()  # mặc định của thư viện là Argon2id, 64 MiB


class SaiKhoa(Exception):
    """Khóa không khớp, hoặc dữ liệu đã bị sửa."""


@lru_cache
def _khoa_con(goc, viec):
    try:
        khoa = base64.b64decode(goc, validate=True)
    except ValueError:
        khoa = b""
    if len(khoa) != 32:
        raise LoiCauHinh("OGK_KHOA phải là 32 byte viết dạng base64.")
    return HKDF(algorithm=SHA256(), length=32, salt=None, info=b"ogk:" + viec.encode()).derive(khoa)


def _khoa(viec):
    return _khoa_con(os.environ.get("OGK_KHOA", ""), viec)


# ---------- mã hóa đọc lại được ----------
def ma_hoa_byte(du_lieu, nhan):
    """`nhan` là tên cột: chép bản mã sang cột khác thì giải mã sẽ hỏng."""
    so_mot_lan = os.urandom(12)
    return so_mot_lan + AESGCM(_khoa("aes")).encrypt(so_mot_lan, du_lieu, nhan.encode())


def ma_hoa(chu, nhan):
    return ma_hoa_byte(chu.encode(), nhan)


def giai_ma(goi, nhan):
    return giai_ma_byte(goi, nhan).decode()


def giai_ma_byte(goi, nhan):
    try:
        return AESGCM(_khoa("aes")).decrypt(goi[:12], goi[12:], nhan.encode())
    except InvalidTag:
        raise SaiKhoa(f"Không giải mã được {nhan}: sai OGK_KHOA hoặc dữ liệu đã bị sửa.") from None


class MaHoa(TypeDecorator):
    """Kiểu cột tự mã hóa khi ghi, tự giải mã khi đọc. Trong tệp database chỉ thấy byte lộn xộn."""

    impl = LargeBinary
    cache_ok = True

    def __init__(self, nhan):
        super().__init__()
        self.nhan = nhan

    def process_bind_param(self, value, dialect):
        return None if value is None else ma_hoa(value, self.nhan)

    def process_result_value(self, value, dialect):
        return None if value is None else giai_ma(value, self.nhan)


class MaHoaTep(MaHoa):
    """Như MaHoa nhưng cho nội dung tệp (ảnh, giọng nói)."""

    cache_ok = True

    def process_bind_param(self, value, dialect):
        return None if value is None else ma_hoa_byte(value, self.nhan)

    def process_result_value(self, value, dialect):
        return None if value is None else giai_ma_byte(value, self.nhan)


# ---------- dấu vân: so khớp được, không đọc ngược được ----------
def dau_van(chu, viec):
    return hmac.new(_khoa(viec), chu.encode(), hashlib.sha256).hexdigest()


def hmac_chu(khoa, chu):
    """Chữ ký trên một đoạn chữ bằng khóa cho trước, dùng để ký luật gửi xuống máy."""
    return hmac.new(khoa.encode(), chu.encode(), hashlib.sha256).hexdigest()


def khop(a, b):
    return hmac.compare_digest(a or "", b or "") and bool(a)


# ---------- mật khẩu ----------
def bam_mat_khau(mat_khau):
    return _argon2.hash(mat_khau)


@lru_cache
def _bam_gia():
    return _argon2.hash(os.urandom(16).hex())


def dung_mat_khau(bam, mat_khau):
    """Tài khoản không có thì `bam` là None: vẫn băm một lần, để đo thời gian trả lời không đoán ra email nào có thật."""
    try:
        return _argon2.verify(bam or _bam_gia(), mat_khau) and bam is not None
    except (VerificationError, InvalidHashError):
        return False


def can_bam_lai(bam):
    return _argon2.check_needs_rehash(bam)
