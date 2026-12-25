"""Điểm vào của OGK-Server.exe: bấm đúp là chạy web, lần đầu tự tạo dữ liệu mẫu. Có tham số thì giống python -m server."""

import socket
import sys
import threading
import time
import webbrowser

from server import __main__ as lenh
from server import cau_hinh


def mo_trinh_duyet():
    for _ in range(60):
        time.sleep(.5)
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", cau_hinh.cong())) == 0:
                webbrowser.open(f"https://127.0.0.1:{cau_hinh.cong()}")
                return


def bam_dup():
    cau_hinh.nap_env()
    if not cau_hinh.tep_db().exists():
        print("Lần chạy đầu: tạo dữ liệu mẫu và tài khoản demo.\n")
        sys.argv[1:] = ["du-lieu-mau"]
        lenh.main()
        print("\nGhi lại mật khẩu ở trên để đăng nhập, ví dụ bằng me.lan@example.com.\n")
    lan = input("Cho điện thoại và máy khác trong mạng vào? Gõ c rồi Enter là có, chỉ Enter là không: ").strip().lower() == "c"
    sys.argv[1:] = ["--lan"] if lan else []
    threading.Thread(target=mo_trinh_duyet, daemon=True).start()
    lenh.main()


def main():
    for luong in (sys.stdout, sys.stderr):
        luong.reconfigure(encoding="utf-8")
    if sys.argv[1:]:
        return lenh.main()
    try:
        bam_dup()
    except (KeyboardInterrupt, EOFError):
        pass
    except SystemExit as loi:  # giữ cửa sổ lại để người dùng đọc được lỗi
        if loi.code:
            input(f"{loi.code}\n\nBấm Enter để đóng.")


if __name__ == "__main__":
    main()
