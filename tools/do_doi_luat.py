"""Đo M4: từ lúc phụ huynh bấm trên web tới lúc máy bé áp luật mới. Chạy trên máy đang chạy server.

    ssh -N -L 15353:127.0.0.1:53 <máy bé>      (để hỏi được DNS của máy bé từ đây)
    python -m tools.do_doi_luat --con 1 --email me.lan@example.com --ra doi_luat.csv

Mỗi mẫu: bấm Chặn (hoặc Bỏ) một tên miền trung tính, rồi hỏi DNS của máy bé liên tục tới khi câu trả lời đổi.
Bấm và hỏi cùng một đồng hồ nên không lo lệch giờ giữa hai máy. Mật khẩu lấy từ OGK_MAT_KHAU_MAU trong .env.
"""

import argparse
import csv
import os
import re
import socket
import statistics
import struct
import time

import httpx

from agent import goi_dns as g
from server import cau_hinh


def dang_chan(ten, cong):
    goi = g.tao_hoi(1, ten, g.A)
    with socket.create_connection(("127.0.0.1", cong), 5) as s:
        s.sendall(struct.pack("!H", len(goi)) + goi)
        s.settimeout(5)
        tra = b""
        while len(tra) < 2 or len(tra) < 2 + struct.unpack_from("!H", tra)[0]:
            khuc = s.recv(4096)
            if not khuc:
                raise OSError("DNS của máy bé đóng kết nối")
            tra += khuc
    return tra[5] & 15 == g.KHONG_CO_TEN


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--web", default="https://127.0.0.1:8443")
    ap.add_argument("--email", required=True)
    ap.add_argument("--con", type=int, required=True)
    ap.add_argument("--ten", default="example.org")
    ap.add_argument("--cong-dns", type=int, default=15353)
    ap.add_argument("--mau", type=int, default=30)
    ap.add_argument("--ra", required=True)
    a = ap.parse_args()
    cau_hinh.nap_env()
    ket_qua = []
    with httpx.Client(base_url=a.web, verify=False, follow_redirects=True, timeout=10) as web:  # chứng chỉ của phòng lab
        ma = lambda r: re.search(r'name="csrf" value="([^"]+)"', r.text).group(1)
        r = web.post("/auth/login", data={"csrf": ma(web.get("/auth/login")), "email": a.email, "mat_khau": os.environ["OGK_MAT_KHAU_MAU"]})
        csrf = ma(web.get(f"/ung-dung?con={a.con}"))
        assert r.url.path == "/tong-quan", "không đăng nhập được"
        assert not dang_chan(a.ten, a.cong_dns), f"{a.ten} đang bị chặn sẵn, chọn tên khác"
        for i in range(a.mau):
            chan = i % 2 == 0
            t = time.perf_counter()
            duong = f"/con/{a.con}/web" if chan else f"/con/{a.con}/web/bo"
            web.post(duong, data={"csrf": csrf, "muc": a.ten, **({"cho": "false"} if chan else {})}).raise_for_status()
            web_xong = time.perf_counter() - t
            while dang_chan(a.ten, a.cong_dns) != chan:
                if time.perf_counter() - t > 90:
                    raise SystemExit(f"mẫu {i + 1}: quá 90 giây chưa áp")
                time.sleep(.005)
            ket_qua.append([i + 1, "chặn" if chan else "bỏ chặn", round((time.perf_counter() - t) * 1000), round(web_xong * 1000)])
            time.sleep(1)
    with open(a.ra, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mau", "viec", "ap_dung_ms", "web_tra_loi_ms"])
        w.writerows(ket_qua)
    ms = [d[2] for d in ket_qua]
    pv = statistics.quantiles(ms, n=100, method="inclusive")
    print(f"{len(ms)} mẫu: p50 {pv[49]:.0f} ms, p95 {pv[94]:.0f} ms, nhỏ nhất {min(ms)} ms, lớn nhất {max(ms)} ms")


if __name__ == "__main__":
    main()
