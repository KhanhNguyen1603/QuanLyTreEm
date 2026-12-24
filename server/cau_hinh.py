"""Cấu hình của server, lấy từ biến môi trường hoặc tệp .env. Không có bí mật nào nằm trong code.

Nơi để .env và du_lieu:
    Windows   %LOCALAPPDATA%\\OGKServer: luôn ở ổ C:, và tài khoản Windows khác (của bé) không đọc được
    Linux     thư mục gốc dự án

    OGK_KHOA           khóa mã hóa, 32 byte viết dạng base64. Chưa có thì tự sinh ở lần chạy đầu.
    OGK_THU_MUC        nơi để database và chứng chỉ, mặc định là du_lieu ở nơi nói trên
    OGK_CONG           cổng của web, mặc định 8443
    OGK_MAT_KHAU_MAU   mật khẩu của các tài khoản mẫu, tự sinh khi tạo dữ liệu mẫu
"""

import base64
import os
import secrets
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
NHA = Path(os.environ["LOCALAPPDATA"]) / "OGKServer" if os.name == "nt" else GOC
TEP_ENV = NHA / ".env"


class LoiCauHinh(Exception):
    """Không chạy tiếp được. Nội dung nói rõ người dùng cần làm gì."""


def nap_env(tep=None):
    """Đọc .env. Biến môi trường đã đặt sẵn thì được ưu tiên."""
    tep = tep or TEP_ENV
    if not tep.exists():
        return
    for dong in tep.read_text(encoding="utf-8-sig").splitlines():  # -sig: Notepad trên Windows hay chèn BOM ở đầu tệp
        ten, dau, gia_tri = dong.partition("=")
        if dau and not ten.lstrip().startswith("#"):
            os.environ.setdefault(ten.strip(), gia_tri.strip().strip('"'))


def luu_env(ten, gia_tri, tep=None):
    tep = tep or TEP_ENV
    cu = tep.read_text(encoding="utf-8-sig") if tep.exists() else ""
    ghi_rieng(tep, (cu.rstrip("\n") + "\n" if cu else "") + f"{ten}={gia_tri}\n")
    os.environ[ten] = gia_tri


def ghi_rieng(tep, chu):
    """Ghi tệp bí mật. Linux: chỉ chủ tệp đọc được. Windows: theo quyền của thư mục chứa nó."""
    tep.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with open(os.open(tep, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_BINARY", 0), 0o600), "w", encoding="utf-8", newline="\n") as f:
        f.write(chu)


def thu_muc():
    d = Path(os.environ.get("OGK_THU_MUC") or NHA / "du_lieu")
    d.mkdir(mode=0o700, parents=True, exist_ok=True)
    return d


def tep_db():
    return thu_muc() / "ogk.db"


def cong():
    return int(os.environ.get("OGK_CONG") or 8443)


def co_khoa():
    """Bảo đảm có OGK_KHOA. Chỉ tự sinh khi chưa có database: sinh khóa mới cho database cũ thì không đọc lại được gì."""
    if os.environ.get("OGK_KHOA"):
        return
    if tep_db().exists():
        raise LoiCauHinh(f"Đã có database {tep_db()} nhưng không thấy OGK_KHOA.\n"
                         f"Hãy chép lại tệp {TEP_ENV} đã dùng với database này.")
    luu_env("OGK_KHOA", base64.b64encode(secrets.token_bytes(32)).decode())
