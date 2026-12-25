"""Cài và gỡ dịch vụ OGKAgent. Bấm chuột phải vào cai_agent.bat hoặc go_agent.bat, chọn Run as administrator.

    python tools\\cai_agent.py cai --tai-khoan Be
    python tools\\cai_agent.py go                hỏi mật khẩu phụ huynh nếu máy đã ghép
    python tools\\cai_agent.py go --mat-server   server không còn nữa nên không hỏi được mật khẩu

Mọi thứ nằm ở hai chỗ trên ổ C:, không chạy gì từ thư mục chia sẻ:
    C:\\Program Files\\OGKAgent    bản Python riêng và code, bé chỉ đọc được
    C:\\ProgramData\\OGKAgent      database, nhật ký, DNS cũ; chỉ SYSTEM và Administrators mở được
"""

import argparse
import ctypes
import getpass
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
GOI_SAN = GOC / "goi.zip"  # chỉ có trong bản .exe: Python, thư viện và code đã gom sẵn, nên cài không cần mạng
TEN = "OGKAgent"
# Phần code cần trên máy bé. Không chép phần còn lại của server.
CODE = ["agent", "demo/__init__.py", "demo/du_lieu_gia.py",
        *(f"server/{t}.py" for t in ("__init__", "chung", "tinh", "mac_dinh", "kho_gia"))]
BO_QUA = {"site-packages", "test", "tests", "idlelib", "turtledemo", "__pycache__", "Doc", "Scripts", "include", "libs", "Tools"}
KHOI_DONG_LAI = "restart/1000/restart/1000/restart/5000"  # bị tắt ngang thì Windows chạy lại sau 1 đến 5 giây


class Hong(Exception):
    pass


def noi():
    return Path(os.environ["ProgramFiles"]) / TEN, Path(os.environ["ProgramData"]) / TEN


def chay(*lenh, bo_qua_loi=False, moi_truong=None, dua_vao=""):
    r = subprocess.run([str(x) for x in lenh], capture_output=True, input=dua_vao.encode("utf-8"), env=moi_truong)
    chu = (r.stdout + r.stderr).decode("utf-8", "replace").strip()
    if r.returncode and not bo_qua_loi:
        raise Hong(f"Lệnh không chạy được: {subprocess.list2cmdline([str(x) for x in lenh])}\n{chu[-1500:]}")
    return r.returncode, chu


def buoc(chu):
    print(f"- {chu}...", flush=True)


# ---------- dịch vụ ----------
def trang_thai():
    """1 là đã dừng, 4 là đang chạy, None là chưa cài. Đọc mã số chứ không đọc chữ, vì Windows có nhiều ngôn ngữ."""
    ma, chu = chay("sc.exe", "query", TEN, bo_qua_loi=True)
    if ma:
        return None
    dong = [d for d in chu.splitlines() if ":" in d][2]  # tên dịch vụ, kiểu, rồi tới trạng thái
    return int(dong.split(":")[1].split()[0])


def doi(muon, giay):
    han = time.monotonic() + giay
    while time.monotonic() < han:
        if trang_thai() == muon:
            return True
        time.sleep(.5)
    return False


def dung_dich_vu():
    if trang_thai() in (None, 1):
        return
    buoc("Dừng dịch vụ cũ, DNS được trả lại như trước")
    chay("sc.exe", "stop", TEN, bo_qua_loi=True)
    if not doi(1, 40):
        raise Hong("Dịch vụ không chịu dừng. Khởi động lại máy rồi chạy lại script này.")


def xoa_thu_muc(d):
    """Khay của bé có thể mất vài giây mới thoát và nhả tệp, nên thử lại trong 30 giây."""
    han = time.monotonic() + 30
    while d.exists():
        try:
            shutil.rmtree(d)
        except PermissionError:
            if time.monotonic() > han:
                raise
            time.sleep(1)


# ---------- chép Python và code ----------
def kiem_python():
    goc = Path(sys.base_prefix)
    if sys.version_info < (3, 11):
        raise Hong(f"Cần Python 3.11 trở lên, máy đang có {sys.version.split()[0]}.")
    if sys.maxsize < 2**32:
        raise Hong("Cần Python bản 64 bit.")
    if "WindowsApps" in str(goc) or not (goc / "python.exe").exists():
        raise Hong("Python từ Microsoft Store không chép được. Hãy cài Python từ python.org rồi chạy lại.")
    if not (goc / "tcl").exists():
        raise Hong("Bản Python này thiếu tcl/tk nên không vẽ được cửa sổ. Cài lại Python, chọn đủ mục tcl/tk.")
    return goc


def chep_code(dich):
    """Chép code vào `dich`. Bỏ tệp biên dịch cũ và phần của máy khác."""
    for ten in CODE:
        nguon = GOC / ten
        if nguon.is_dir():
            shutil.copytree(nguon, dich / ten, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            (dich / ten).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(nguon, dich / ten)


def gom(goc, dich):
    """Gom Python riêng, thư viện và code vào `dich`. Script cài và bản .exe (tools/dong_goi.py) dùng chung."""
    py = dich / "python" / "python.exe"
    shutil.copytree(goc, py.parent, ignore=lambda d, ds: [t for t in ds if t in BO_QUA])
    chep_code(dich / "code")
    (py.parent / "Lib" / "site-packages").mkdir(parents=True)
    chay(py, "-I", "-m", "ensurepip", moi_truong=moi_truong_pip())
    chay(py, "-I", "-m", "pip", "install", "--only-binary=:all:", "-r", GOC / "agent" / "requirements.txt", moi_truong=moi_truong_pip())


def moi_truong_pip():
    return {**os.environ, "PYTHONUTF8": "1", "PIP_BREAK_SYSTEM_PACKAGES": "1", "PIP_DISABLE_PIP_VERSION_CHECK": "1"}


def cai(a):
    app, du_lieu = noi()
    goc = None if GOI_SAN.exists() else kiem_python()
    dung_dich_vu()
    # Gỡ bản cũ. Chỉ đụng đúng thư mục của OGK trong Program Files, dữ liệu ở ProgramData giữ nguyên.
    if app.exists():
        buoc(f"Bỏ bản cài cũ ở {app}")
        xoa_thu_muc(app)

    if goc is None:
        buoc(f"Giải nén OGK vào {app}")
        shutil.unpack_archive(GOI_SAN, app)
    else:
        buoc(f"Chép Python {sys.version.split()[0]} vào {app} và cài thư viện, cần mạng (khoảng hai phút)")
        gom(goc, app)
    py = app / "python" / "python.exe"
    goi = py.parent / "Lib" / "site-packages"
    (goi / "ogk.pth").write_text(str(app / "code") + "\n", encoding="utf-8")
    chay(py, "-I", "-m", "compileall", "-q", app / "code", goi, bo_qua_loi=True, moi_truong=moi_truong_pip())
    chay(py, "-I", "-c", "import agent.dich_vu, agent.khay.__main__")
    (app / "ogk.bat").write_bytes(f'@echo off\r\n"%~dp0python\\python.exe" -I -m agent.dich_vu %*\r\n'.encode("ascii"))
    shutil.copyfile(GOC / "tools" / "khoi_phuc_dns.bat", app / "khoi_phuc_dns.bat")

    buoc(f"Khóa quyền thư mục {du_lieu}")
    du_lieu.mkdir(exist_ok=True)
    # Đặt chủ trước: bé có thể đã tạo sẵn thư mục này để giữ quyền sửa. S-1-5-18 là SYSTEM, S-1-5-32-544 là Administrators.
    chay("icacls", du_lieu, "/setowner", "*S-1-5-32-544", "/T", "/C", "/Q")
    chay("icacls", du_lieu, "/inheritance:r", "/grant:r", "*S-1-5-18:(OI)(CI)F", "*S-1-5-32-544:(OI)(CI)F", "/Q")
    if any(du_lieu.iterdir()):
        chay("icacls", du_lieu / "*", "/reset", "/T", "/C", "/Q")

    buoc(f"Chọn tài khoản Windows của bé: {a.tai_khoan}")
    lenh = [py, "-I", "-m", "agent.dich_vu", "tai-khoan", a.tai_khoan]
    print("  " + chay(*lenh, *(["--phat-trien"] if a.phat_trien else []))[1])

    buoc("Đăng ký dịch vụ")
    bin_path = f'"{py}" -I -m agent.dich_vu chay'
    if trang_thai() is None:
        chay("sc.exe", "create", TEN, "binPath=", bin_path, "start=", "auto", "DisplayName=", "OGK - dong hanh dung may tinh")
    else:
        chay("sc.exe", "config", TEN, "binPath=", bin_path, "start=", "auto")
    chay("sc.exe", "description", TEN, "Dem gio, loc web va khoa may theo luat cua ba me. Bieu tuong luon hien o khay.")
    chay("sc.exe", "failure", TEN, "reset=", "86400", "actions=", KHOI_DONG_LAI)
    chay("sc.exe", "failureflag", TEN, "1")

    if a.khong_chay:
        print("\nĐã cài, chưa chạy. Bật bằng: sc start OGKAgent")
        return
    buoc("Bật dịch vụ. Từ lúc này DNS của máy đi qua OGK")
    chay("sc.exe", "start", TEN)
    time.sleep(5)
    if trang_thai() != 4:
        raise Hong(f"Dịch vụ không chạy được. Xem lỗi trong {du_lieu / 'ogk.log'}")
    print(f"""
Cài xong. Đăng nhập tài khoản {a.tai_khoan} để thấy biểu tượng OGK ở khay.
  Xem tình trạng:  "{app / 'ogk.bat'}" trang-thai
  Nhật ký lỗi:     {du_lieu / 'ogk.log'}
  Mất mạng thì chuột phải "{app / 'khoi_phuc_dns.bat'}", chọn Run as administrator.""")


def hoi_mat_khau(go_bo):
    """Q31: hỏi mật khẩu phụ huynh TRƯỚC khi đụng vào thứ gì. Trả mật khẩu đúng, hoặc None nếu máy này không cần hỏi."""
    if go_bo("can")[0] == 2:
        return None
    print("Máy này đã ghép với tài khoản của phụ huynh. Gỡ OGK cần mật khẩu phụ huynh trên web.")
    while True:
        if sys.stdin.isatty():
            mk = getpass.getpass("Mật khẩu phụ huynh (gõ không hiện chữ): ")
        else:
            mk = sys.stdin.buffer.readline().decode("utf-8", "replace").rstrip("\r\n")
        ma, chu = go_bo("kiem", mk)
        if ma == 0:
            return mk
        if ma == 2:
            return None
        if ma != 3:
            raise Hong(f"{chu}\nChưa kiểm được mật khẩu nên chưa gỡ gì. Bật server rồi chạy lại.\n"
                       "Server không còn dùng nữa thì mở cmd bằng quyền quản trị, chạy: go_agent.bat --mat-server")
        print(chu)
        if not sys.stdin.isatty() or "15 phút" in chu:
            raise Hong("Chưa gỡ gì.")


def go(a):
    app, du_lieu = noi()
    go_bo = lambda buoc_, mk="": chay(app / "python" / "python.exe", "-I", "-m", "agent.dich_vu", "go-bo", buoc_, bo_qua_loi=True, dua_vao=mk + "\n")
    mk = None
    if (app / "ogk.bat").exists() and (du_lieu / "agent.db").exists() and not a.mat_server:
        mk = hoi_mat_khau(go_bo)
    dung_dich_vu()
    if mk is not None:
        buoc("Ghi vào lịch sử trên web là OGK đã được gỡ")
        ma, chu = go_bo("giu" if a.giu_du_lieu else "go", mk)
        if ma:
            print(f"  Chưa ghi được: {chu}\n  Vẫn gỡ tiếp vì mật khẩu đã đúng.")
    if trang_thai() is not None:
        buoc("Gỡ dịch vụ")
        chay("sc.exe", "delete", TEN)
    if (du_lieu / "dns_cu.json").exists():
        buoc("DNS chưa trả lại hết, đưa mọi card về tự động")
        chay("powershell", "-NoProfile", "-Command", "Get-NetAdapter | Set-DnsClientServerAddress -ResetServerAddresses")
    chay("powershell", "-NoProfile", "-Command", "Get-NetFirewallRule -DisplayName 'OGK-*' -ErrorAction SilentlyContinue | Remove-NetFirewallRule",
         bo_qua_loi=True)
    for d, giu in ((app, False), (du_lieu, a.giu_du_lieu)):
        if d.exists() and not giu:
            buoc(f"Xóa {d}")
            xoa_thu_muc(d)
    chay("ipconfig", "/flushdns", bo_qua_loi=True)
    print("\nĐã gỡ OGK khỏi máy này." + (f" Dữ liệu còn ở {du_lieu}" if a.giu_du_lieu else " Dữ liệu trên máy này cũng đã xóa."))


def main():
    for luong in (sys.stdout, sys.stderr):
        if hasattr(luong, "reconfigure"):
            luong.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="cai_agent.py")
    con = p.add_subparsers(required=True)
    c = con.add_parser("cai")
    c.add_argument("--tai-khoan", required=True, help="tài khoản Windows của bé")
    c.add_argument("--phat-trien", action="store_true", help="luôn cho qua tên miền của Claude Code, chỉ dùng trong máy ảo của nhóm")
    c.add_argument("--khong-chay", action="store_true", help="cài xong chưa bật dịch vụ")
    c.set_defaults(viec=cai)
    g = con.add_parser("go")
    g.add_argument("--giu-du-lieu", action="store_true")
    g.add_argument("--mat-server", action="store_true", help="server không còn nữa: gỡ mà không hỏi mật khẩu, không báo được cho phụ huynh")
    g.set_defaults(viec=go)
    a = p.parse_args()
    if sys.platform != "win32":
        sys.exit("Script này chỉ chạy trên Windows.")
    if not ctypes.windll.shell32.IsUserAnAdmin():
        sys.exit("Cần quyền quản trị: chuột phải vào tệp .bat, chọn Run as administrator.")
    try:
        a.viec(a)
    except (Hong, OSError) as loi:
        sys.exit(f"\nCHƯA XONG: {loi}")


if __name__ == "__main__":
    main()
