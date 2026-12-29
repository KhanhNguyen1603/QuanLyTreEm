"""Agent giả lập: chạy đúng phần điều phối và kết nối của agent thật trên một máy giả, để thử với server mà không cần Windows.

KHÔNG khóa máy, không đổi DNS. Lấy mã trên web, mục Con và máy, bấm Ghép thêm máy, rồi:

    python -m demo.agent_gia_lap --ma ABCD2345
    python -m demo.agent_gia_lap                 chạy lại máy đã ghép

Gõ lệnh trong lúc chạy:
    mo TEN          bé mở một trang web, ví dụ: mo example.com
    app TEN         bé chuyển sang ứng dụng khác
    chay TEP        bé mở một chương trình, ví dụ: chay game.exe
    xin 15          bé xin thêm 15 phút
    bao TEN         bé báo chặn nhầm một trang
    web             in đường dẫn tự đăng nhập, như khi bấm vào khay
    ngat | noi      ngắt mạng | nối lại
    dong-ho 60      bé chỉnh đồng hồ Windows đi 60 phút (số âm là lùi)
    tat-khay        bé tắt biểu tượng khay
    thoat
"""

import argparse
import logging
import sys
import threading
import time
from datetime import datetime, timedelta

from agent.dieu_phoi import DieuPhoi
from agent.ket_noi import DaGo, KetNoi, TuChoi, dau_van_ca, ghep, lay_ca, sach_dia_chi
from agent.kho_may import KhoMay
from agent.may_gia import SID_BE, MayGia
from server import cau_hinh
from server.tinh import GIO_VN


class GiaLap:
    """Ghép khay giả vào bộ điều phối thật. `bao(chữ)` nhận từng việc xảy ra."""

    def __init__(self, kho, bao=print):
        self.bao, self.lech, self.ngat, self.pid = bao, timedelta(), False, 1
        self.xong = 0  # đã làm tới việc số mấy, như khay thật
        self.may = MayGia(gio=lambda: datetime.now(GIO_VN) + self.lech, mono=time.monotonic)
        self.dp = DieuPhoi(self.may, kho)
        self.noi = self.dp.noi = KetNoi(self.dp)
        goc = self.noi.may_chu.goi

        def goi(*a, **kem):
            if self.ngat:
                raise OSError("giả lập ngắt mạng")
            return goc(*a, **kem)
        self.noi.may_chu.goi = goi

    def nhip(self):
        self.dp.nhip()
        cu = len(self.may.da_lam)
        self.dp.soat_ung_dung()
        for x in self.may.da_lam[cu:]:
            if x[0] == "tat":
                self.bao(f"đã tắt {x[1]}")
        if not self.may.khay:
            return
        tra = self.dp.khay_goi({"viec": "nhip", "hien": True, "ranh": 0, "pid": self.pid, "cua_so": self.dp.may.mono(), "xong": self.xong})
        # Dịch vụ giao lại việc nào khay chưa báo xong; việc đã làm rồi thì bỏ qua (giống agent/khay/nguon_that.py)
        moi, self.xong = max(0, tra["so"] - self.xong), tra["so"]
        for v in tra["viec"][-moi:] if moi else []:
            if v[0] == "khoa":
                self.may.khoa = True
                self.bao("MÁY KHÓA")
            else:
                self.bao(f"cửa sổ {v[1]} {v[2] or ''}".rstrip())
        if self.may.khoa and tra["t"]["trang_thai"] == "mo":
            self.may.khoa = False
            self.bao("Máy mở lại")
        return tra["t"]

    def lenh(self, chu):
        ten, _, so = chu.strip().partition(" ")
        if ten == "mo":
            q = self.dp.hoi_ten_mien(so)
            self.bao("không lọc" if not q else "mở được" if q["cho"] else f"bị chặn: {q['ly_do']}")
        elif ten == "app":
            self.may.app = so or "Notepad"
        elif ten == "chay":
            self.pid = self.may.chay(f"C:\\Users\\Be\\{so or 'game.exe'}")[0]
        elif ten == "xin":
            self.bao(self.dp.khay_goi({"viec": "yeu_cau", "loai": "more_time", "phut": int(so or 15), "ly_do": "Em chưa xong bài"}))
        elif ten == "bao":
            self.bao(self.dp.khay_goi({"viec": "yeu_cau", "loai": "wrong_block", "ten": so, "ly_do": "Em cần để học"}))
        elif ten == "web":
            self.bao(self.dp.khay_goi({"viec": "mo_web"}))
        elif ten in ("ngat", "noi"):
            self.ngat = ten == "ngat"
            if self.ngat and self.noi._ws:
                self.noi._ws.close_socket()
            self.noi.goi_day()
        elif ten == "dong-ho":
            self.lech += timedelta(minutes=int(so))
        elif ten == "tat-khay":
            self.may.khay = False
        elif ten:
            self.bao("Không có lệnh này. Các lệnh: mo app chay xin bao web ngat noi dong-ho tat-khay thoat")


def main():
    for luong in (sys.stdout, sys.stderr):
        if hasattr(luong, "reconfigure"):
            luong.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="python -m demo.agent_gia_lap", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--server", default="https://127.0.0.1:8443")
    p.add_argument("--ma", help="mã ghép máy 8 ký tự")
    p.add_argument("--ten", default="Máy giả lập")
    a = p.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    logging.getLogger("websockets").setLevel(logging.WARNING)
    cau_hinh.nap_env()
    kho = KhoMay(cau_hinh.thu_muc() / "agent-gia-lap.db")
    if a.ma:
        try:
            dia_chi = sach_dia_chi(a.server)
            ca = lay_ca(dia_chi)
            print("Dấu vân CA của server:", dau_van_ca(ca))
            con = ghep(kho, MayGia(), dia_chi, ca, a.ma, a.ten, SID_BE, "Be")
        except (OSError, TuChoi, DaGo) as loi:
            sys.exit(f"Chưa ghép được: {loi}")
        print(f"Đã ghép máy giả lập cho {con['ten']}.")
    elif not kho.doc("cau_hinh", {}).get("server"):
        sys.exit("Máy giả lập chưa ghép. Lấy mã trên web rồi chạy lại kèm --ma")
    g, dung = GiaLap(kho, lambda x: print("  >", x, flush=True)), threading.Event()

    def nghe():
        for dong in sys.stdin:
            if dong.strip() == "thoat":
                break
            try:
                g.lenh(dong)
            except ValueError:
                print("  > Số không đúng")
        else:
            return  # chạy không có bàn phím thì vẫn chạy tiếp
        dung.set()
    threading.Thread(target=nghe, daemon=True).start()
    g.noi.bat()
    cu = None
    try:
        while not dung.wait(1):
            t = g.nhip()
            moi = t and (t["trang_thai"], t["da_dung"], t["tong"], t["co_mang"], t["da_ghep"])
            if moi and moi != cu:
                cu = moi
                print(f"{datetime.now():%H:%M:%S} {t['trang_thai']}, đã dùng {t['da_dung']}/{t['tong']} phút, còn {t['con_lai']}"
                      + ("" if t["da_ghep"] else " (chưa ghép)" ) + ("" if t["co_mang"] else " (mất mạng)"), flush=True)
    except KeyboardInterrupt:
        pass
    g.noi.tat()
    g.dp.ket_thuc()


if __name__ == "__main__":
    main()
