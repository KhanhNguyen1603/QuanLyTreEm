"""Điểm vào của OGK-CaiMayBe.exe: cài, ghép và gỡ OGK trên máy của trẻ mà không cần cài Python."""

import ctypes
import os
import subprocess
import sys

from tools import cai_agent

DE_NGHI = "https://127.0.0.1:8443"


def lam(*tham_so):
    """Gọi lại đúng phần dòng lệnh của cai_agent.py, để hai cách cài chạy cùng một code."""
    cu, sys.argv = sys.argv, ["cai_agent", *tham_so]
    try:
        cai_agent.main()
        return True
    except SystemExit as loi:
        if loi.code:
            print(loi.code)
        return not loi.code
    finally:
        sys.argv = cu


def ghep():
    app, _ = cai_agent.noi()
    py = app / "python" / "python.exe"
    if not py.exists():
        print("Chưa cài OGK trên máy này. Chọn mục 1 trước.")
        return
    dia_chi = input(f"Địa chỉ web của ba mẹ (Enter: {DE_NGHI}): ").strip() or DE_NGHI
    subprocess.run([str(py), "-I", "-m", "agent.dich_vu", "ghep", dia_chi])


def main():
    for luong in (sys.stdout, sys.stderr):
        luong.reconfigure(encoding="utf-8")
    ctypes.windll.kernel32.SetConsoleOutputCP(65001)
    ctypes.windll.kernel32.SetDllDirectoryW(None)  # PyInstaller trỏ chỗ tìm DLL vào thư mục tạm; Python riêng của OGK phải dùng DLL của nó
    if sys.argv[1:]:
        cai_agent.main()
        return
    while True:
        print(f"""
OGK - cài trên máy của trẻ ({"đã cài" if cai_agent.trang_thai() else "chưa cài"})
  1. Cài hoặc cập nhật
  2. Ghép với web của ba mẹ
  3. Gỡ OGK
  4. Mất mạng: trả DNS về tự động
  0. Thoát""")
        chon = input("Chọn số: ").strip()
        if chon == "1":
            print("Từ lúc cài xong, DNS của cả máy đi qua OGK. Mất mạng thì chọn mục 4.")
            ten = input("Tên tài khoản Windows của trẻ, loại thường (ví dụ Be): ").strip()
            if ten and lam("cai", "--tai-khoan", ten):
                print("\nBước tiếp theo: lấy mã trên web của ba mẹ (Con và máy, Ghép thêm máy), rồi chọn mục 2.")
        elif chon == "2":
            ghep()
        elif chon == "3":
            lam("go")
        elif chon == "4":
            subprocess.run([os.environ["COMSPEC"], "/c", str(cai_agent.GOC / "tools" / "khoi_phuc_dns.bat")])
        elif chon == "0":
            return


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        pass
