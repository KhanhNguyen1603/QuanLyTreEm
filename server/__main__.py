"""Chạy server và các việc quản lý.

    python -m server                  chạy web ở https://127.0.0.1:8443
    python -m server --lan            cho cả điện thoại và máy khác trong mạng vào
    python -m server du-lieu-mau      tạo dữ liệu mẫu và tài khoản demo (--lam-lai: cất database cũ, làm mới)
    python -m server tao-admin EMAIL  tạo tài khoản quản trị
"""

import argparse
import getpass
import logging
import ssl
import sys
from datetime import datetime

from server import cau_hinh, chung_chi
from server.cau_hinh import LoiCauHinh

VAI = {"parent": "phụ huynh", "child-view": "bé", "admin": "quản trị"}


def chay(a):
    import uvicorn

    from agent.ket_noi import dau_van_ca
    from server.app import tao_app
    tep, khoa, ca = chung_chi.chuan_bi(cau_hinh.thu_muc(), them_ip=a.dia_chi)
    app = tao_app(_kho(), ca)
    # proxy_headers tắt: không tin địa chỉ IP do người gửi tự khai, vì IP dùng để giới hạn tần suất và ghi nhật ký.
    ch = uvicorn.Config(app, host="0.0.0.0" if a.lan else "127.0.0.1", port=cau_hinh.cong(), log_level="warning",
                        ssl_certfile=tep, ssl_keyfile=khoa, proxy_headers=False, server_header=False, ws="websockets-sansio",
                        timeout_graceful_shutdown=2)  # trình duyệt còn mở thì Ctrl+C vẫn tắt được sau 2 giây
    # Lời báo này viết như lỗi nhưng chỉ có nghĩa là trình duyệt còn mở lúc tắt server.
    logging.getLogger("uvicorn.error").addFilter(lambda dong: "graceful shutdown exceeded" not in dong.getMessage())
    ch.load()
    ch.ssl.minimum_version = ssl.TLSVersion.TLSv1_2
    print(f"OGK đang chạy, bấm Ctrl+C để dừng.\n  Máy này:  https://127.0.0.1:{cau_hinh.cong()}")
    if a.lan:
        for ip in chung_chi.dia_chi_may()[1]:
            if ":" not in ip and not ip.startswith("127."):
                print(f"  Máy khác: https://{ip}:{cau_hinh.cong()}")
    print(f"  Trình duyệt cảnh báo chứng chỉ là đúng, vì đây là chứng chỉ phòng lab.\n  Hết cảnh báo khi cài CA này: {ca}"
          f"\n  Dấu vân CA, so với dòng hiện ra lúc ghép máy: {dau_van_ca(ca.read_text(encoding='ascii'))}", flush=True)
    uvicorn.Server(ch).run()


def _kho():
    from server.kho import Kho
    cau_hinh.co_khoa()
    return Kho(cau_hinh.tep_db())


def du_lieu_mau(a):
    from server import du_lieu_mau as mau
    tep = cau_hinh.tep_db()
    if tep.exists() and a.lam_lai:
        cat = tep.with_name(f"ogk-cu-{datetime.now():%Y%m%d-%H%M%S}.db")
        _gop_wal(tep)
        try:
            tep.rename(cat)
        except PermissionError:
            raise LoiCauHinh("Server đang chạy nên chưa đổi được database. Bấm Ctrl+C ở cửa sổ server rồi thử lại.") from None
        print(f"Đã cất database cũ vào {cat}")
    elif tep.exists():
        raise LoiCauHinh(f"Đã có database {tep}.\nMuốn làm mới: python -m server du-lieu-mau --lam-lai (database cũ được cất lại, không xóa).")
    mat_khau = mau.mat_khau_mau()
    for email, vai in mau.nap(_kho(), mat_khau):
        print(f"  {email:<26} {VAI[vai]}")
    print(f"Mật khẩu chung: {mat_khau}\n(quên thì xem dòng OGK_MAT_KHAU_MAU trong {cau_hinh.TEP_ENV})")


def _gop_wal(tep):
    """Dồn phần đang nằm ở tệp -wal vào tệp chính trước khi đổi tên, kẻo mất những thay đổi cuối."""
    import sqlite3
    c = sqlite3.connect(tep)
    ban = c.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0]
    c.close()
    if ban:
        raise LoiCauHinh("Server đang chạy. Bấm Ctrl+C ở cửa sổ server rồi thử lại.")


def tao_admin(a):
    mk = getpass.getpass("Mật khẩu (ít nhất 10 ký tự, gõ không hiện chữ): ")
    if len(mk) < 10 or mk != getpass.getpass("Gõ lại: "):
        raise LoiCauHinh("Mật khẩu quá ngắn hoặc hai lần gõ chưa giống nhau.")
    if not _kho().them_admin("Quản trị", a.email, mk):
        raise LoiCauHinh("Email này đã có tài khoản.")
    print("Đã tạo tài khoản quản trị.")


def main():
    for luong in (sys.stdout, sys.stderr):  # Windows: in tiếng Việt ra tệp hay ống dẫn không bị lỗi bảng mã
        if hasattr(luong, "reconfigure"):
            luong.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="python -m server")
    p.add_argument("--lan", action="store_true", help="cho máy khác trong mạng vào")
    p.add_argument("--dia-chi", action="append", default=[], metavar="IP", help="địa chỉ IP khác của máy này mà agent sẽ gọi tới")
    p.set_defaults(viec=chay)
    con = p.add_subparsers()
    m = con.add_parser("du-lieu-mau", help="tạo dữ liệu mẫu và tài khoản demo")
    m.add_argument("--lam-lai", action="store_true", help="cất database cũ rồi tạo mới")
    m.set_defaults(viec=du_lieu_mau)
    q = con.add_parser("tao-admin", help="tạo tài khoản quản trị")
    q.add_argument("email")
    q.set_defaults(viec=tao_admin)
    a = p.parse_args()
    cau_hinh.nap_env()
    try:
        a.viec(a)
    except LoiCauHinh as loi:
        sys.exit(f"Lỗi: {loi}")
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
