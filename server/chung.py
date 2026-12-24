"""Lỗi và hàm nhỏ dùng chung cho kho dữ liệu và các trang web."""

import re
import secrets


class KhongCo(Exception):
    """Không có dòng đó, hoặc có nhưng không phải của người đang hỏi. Cố ý không phân biệt hai trường hợp."""


class DuLieuSai(Exception):
    """Người dùng nhập chưa đúng. Nội dung lỗi viết bằng tiếng Việt để hiện thẳng lên trang."""


CHU_MA = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # bỏ 0 O 1 I L cho khỏi đọc nhầm


def tao_ma(dai):
    return "".join(secrets.choice(CHU_MA) for _ in range(dai))


def sach_ma(chu):
    """Bỏ gạch, khoảng trắng và chữ thường, để người dùng gõ kiểu nào cũng được."""
    return re.sub(r"[^A-Z0-9]", "", chu.upper())


def sach_email(chu):
    return chu.strip().lower()


def sach_ten_mien(chu):
    """Lấy riêng tên miền, bỏ phần đường dẫn nếu người dùng dán cả địa chỉ. Không lưu URL đầy đủ (NT2)."""
    chu = re.sub(r"^[a-z]+://", "", chu.strip().lower()).split("/")[0].split("?")[0].split("@")[-1].split(":")[0]
    chu = chu.removeprefix("www.").rstrip(".")
    if len(chu) > 253 or not re.fullmatch(r"([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]*[a-z0-9]", chu):
        raise DuLieuSai("Tên trang chưa đúng. Ví dụ: tro-choi.example")
    return chu
