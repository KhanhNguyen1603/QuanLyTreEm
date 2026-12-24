"""Bắt gói DNS (M1) trên Windows ra tệp .pcap mở được bằng Wireshark. Cần quyền quản trị, không phải cài thêm gì.

    python -m tools.bat_goi_dns --ip 192.168.122.188 --giay 10 --ra goi_dns.pcap

Bắt ở hai chỗ: 127.0.0.1 (trình duyệt hỏi OGK) và card mạng (OGK hỏi DNS gốc). Chỉ giữ gói có cổng 53.
Tự hỏi một trang bị chặn và một trang được phép, nên trong tệp luôn có đủ hai trường hợp.
"""

import argparse
import socket
import struct
import threading
import time
from pathlib import Path

from agent import goi_dns as g


def cong(goi):
    """Hai cổng của gói UDP hoặc TCP qua IPv4."""
    dau = (goi[0] & 15) * 4
    return struct.unpack_from("!HH", goi, dau) if goi[0] >> 4 == 4 and goi[9] in (6, 17) and len(goi) >= dau + 4 else ()


def bat(ip, het, ra):
    with socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_IP) as s:
        s.bind((ip, 0))
        s.ioctl(socket.SIO_RCVALL, socket.RCVALL_ON)
        s.settimeout(.2)
        while time.time() < het:
            try:
                goi = s.recv(65535)
            except TimeoutError:
                continue
            if 53 in cong(goi):
                ra.append((time.time(), goi))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ip", required=True, help="địa chỉ card mạng của máy này")
    ap.add_argument("--giay", type=float, default=6)
    ap.add_argument("--chan", default="tiktok.com")
    ap.add_argument("--mo", default="vi.wikipedia.org")
    ap.add_argument("--ra", required=True)
    a = ap.parse_args()
    ds, het = [], time.time() + a.giay
    luong = [threading.Thread(target=bat, args=(ip, het, ds)) for ip in ("127.0.0.1", a.ip)]
    for x in luong:
        x.start()
    time.sleep(1)
    for i, ten in enumerate((a.chan, a.mo)):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(3)
            s.sendto(g.tao_hoi(0x1000 + i, ten, g.A), ("127.0.0.1", 53))
            print(ten, "-> mã trả lời", s.recv(4096)[3] & 15)
        time.sleep(.5)
    for x in luong:
        x.join()
    gon = []
    for luc, goi in sorted(ds):  # gói qua 127.0.0.1 bị bắt hai lần, lúc gửi và lúc nhận
        if not any(goi == cu for _, cu in gon[-6:]):
            gon.append((luc, goi))
    with open(Path(a.ra), "wb") as f:
        f.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 101))  # 101: gói IP trần
        for luc, goi in gon:
            f.write(struct.pack("<IIII", int(luc), int(luc % 1 * 1e6), len(goi), len(goi)) + goi)
    for luc, goi in gon:
        tu, den = (socket.inet_ntoa(goi[k:k + 4]) for k in (12, 16))
        print(time.strftime('%H:%M:%S', time.localtime(luc)) + f"{luc % 1:.4f}"[1:], tu, cong(goi)[0], "->", den, cong(goi)[1], len(goi), "byte")


if __name__ == "__main__":
    main()
