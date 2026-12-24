"""Đo M5 trong máy ảo Windows đã cài agent: agent bị kết thúc đột ngột, và mất mạng. CHỈ chạy trong máy ảo, quyền quản trị.

    python -m tools.do_phuc_hoi --giet 5 --mat-mang 3 --ra phuc_hoi.csv

Giết: kết thúc thẳng tiến trình dịch vụ, đo tới khi trang bị chặn lại bị chặn và trang thường mở lại được.
Mất mạng: tắt card mạng 20 giây, xem lúc đó bộ lọc còn chặn không, rồi bật lại và đo tới khi trang thường mở được.
"""

import argparse
import csv
import socket
import struct
import subprocess
import time

import psutil

from agent import goi_dns as g

CHAN, MO = "tiktok.com", "vi.wikipedia.org"


def hoi(ten):
    """Mã trả lời của OGK, hoặc None nếu không ai trả lời."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(1)
        try:
            s.sendto(g.tao_hoi(1, ten, g.A), ("127.0.0.1", 53))
            return struct.unpack_from("!H", s.recv(4096), 2)[0] & 15
        except OSError:
            return None


def cho(dieu_kien, han=90):
    """Số giây tới khi điều kiện đúng, None nếu quá hạn."""
    t = time.perf_counter()
    while time.perf_counter() - t < han:
        if dieu_kien():
            return round(time.perf_counter() - t, 2)
        time.sleep(.05)
    return None


def card(name, bat):
    subprocess.run(["netsh", "interface", "set", "interface", f"name={name}", f"admin={'enabled' if bat else 'disabled'}"], check=True, capture_output=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--giet", type=int, default=5)
    ap.add_argument("--mat-mang", type=int, default=3)
    ap.add_argument("--card", default="Ethernet")
    ap.add_argument("--ra", required=True)
    a = ap.parse_args()
    dong = []

    def ghi(*d):
        dong.append(d)
        print(*d, flush=True)

    for i in range(a.giet):
        pid = psutil.win_service_get("OGKAgent").pid()
        psutil.Process(pid).kill()
        chan = cho(lambda: hoi(CHAN) == g.KHONG_CO_TEN)
        mo = cho(lambda: hoi(MO) == g.OK)
        ghi("agent bị kết thúc", i + 1, "chặn lại sau (giây)", chan)
        ghi("agent bị kết thúc", i + 1, "mạng dùng lại sau (giây)", None if None in (chan, mo) else round(chan + mo, 2))
        time.sleep(6)
    for i in range(a.mat_mang):
        try:
            card(a.card, False)
            time.sleep(5)
            ghi("mất mạng", i + 1, "lúc mất mạng trang cấm vẫn bị chặn", hoi(CHAN) == g.KHONG_CO_TEN)
            time.sleep(15)
        finally:
            card(a.card, True)
        ghi("mất mạng", i + 1, "mở được trang thường sau khi bật lại (giây)", cho(lambda: hoi(MO) == g.OK))
        ghi("mất mạng", i + 1, "trang cấm vẫn bị chặn", hoi(CHAN) == g.KHONG_CO_TEN)
        time.sleep(3)
    with open(a.ra, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kich_ban", "lan", "do", "ket_qua"])
        w.writerows(dong)


if __name__ == "__main__":
    main()
