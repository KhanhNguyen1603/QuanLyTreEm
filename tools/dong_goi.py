"""Đóng gói hai tệp .exe, chạy trên Windows, không cần quyền quản trị:

    python -m pip install -r requirements-build.txt
    python -m tools.dong_goi            thêm chữ server thì chỉ dựng OGK-Server.exe

Kết quả ở thư mục dist: OGK-Server.exe và OGK-CaiMayBe.exe, kèm SHA256.txt.
PyInstaller không đóng gói chéo được, nên không chạy trên Linux.
"""

import hashlib
import os
import shutil
import sys
import tempfile
from pathlib import Path

import PyInstaller.__main__

from tools import cai_agent

GOC = Path(__file__).resolve().parent.parent
RA = GOC / "dist"


def dong(ten, vao, tam, *them):
    PyInstaller.__main__.run([str(GOC / "tools" / vao), "--name", ten, "--onefile", "--console", "--noconfirm", "--clean", "--log-level", "WARN",
                              "--icon", str(GOC / "agent" / "khay" / "hinh" / "ogk.ico"), "--paths", str(GOC),
                              "--distpath", str(RA), "--workpath", str(tam / "build"), "--specpath", str(tam), *them])


def kem(nguon, dich):
    return "--add-data", f"{GOC / nguon}{os.pathsep}{dich}"


def main():
    if sys.platform != "win32":
        sys.exit("Chỉ đóng gói được trên Windows.")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        tam = Path(d)
        if "server" in sys.argv[1:]:  # chỉ sửa web thì khỏi dựng lại bộ cài
            print("Chỉ dựng OGK-Server.exe", flush=True)
            return dung_server(tam)
        print("1/3 Gom Python riêng, thư viện và code của agent (cần mạng)", flush=True)
        cai_agent.gom(cai_agent.kiem_python(), tam / "goi")
        for rac in list((tam / "goi").rglob("__pycache__")):
            shutil.rmtree(rac)
        shutil.make_archive(str(tam / "goi"), "zip", tam / "goi")
        print("2/3 OGK-CaiMayBe.exe", flush=True)
        dong("OGK-CaiMayBe", "exe_may_be.py", tam, "--uac-admin", "--add-data", f"{tam / 'goi.zip'}{os.pathsep}.", *kem("tools/khoi_phuc_dns.bat", "tools"),
             "--exclude-module", "tkinter")
        print("3/3 OGK-Server.exe", flush=True)
        dung_server(tam)


def dung_server(tam):
    dong("OGK-Server", "exe_server.py", tam, *kem("dashboard", "dashboard"), *kem("server/migrations", "server/migrations"),
         *kem("agent/tinh_toan/phan_loai.csv", "agent/tinh_toan"), "--collect-submodules", "uvicorn", "--collect-submodules", "websockets",
         "--collect-submodules", "server", "--exclude-module", "tkinter")
    dong_bam = [f"{hashlib.sha256(t.read_bytes()).hexdigest()}  {t.name}" for t in sorted(RA.glob("OGK-*.exe"))]
    (RA / "SHA256.txt").write_text("\n".join(dong_bam) + "\n", encoding="ascii")
    print("\n".join(["Xong, nằm ở " + str(RA), *dong_bam]))


if __name__ == "__main__":
    main()
