"""Đo M4 trong máy đã cài agent: độ trễ DNS có và không có OGK, CPU và RAM lúc rảnh và lúc cao điểm.

    python -m tools.do_hieu_nang --goc 192.168.122.1 --ra thu_muc

Độ trễ: hỏi xen kẽ cùng một tên qua OGK rồi thẳng DNS gốc (đổi thứ tự mỗi lượt), sau một lượt làm nóng để cả hai cùng có sẵn.
Đo lúc rảnh trước tiên, vì hỏi trang bị chặn sẽ làm khay bật cửa sổ lý do. Các cửa sổ đó được tính vào lúc cao điểm.
CPU tính theo phần trăm của cả máy (đã chia cho số nhân). RAM là working set.
"""

import argparse
import csv
import statistics
import threading
import time
from pathlib import Path

import psutil

from agent import goi_dns as g
from agent.dns_proxy import hoi_may_chu
from tools.do_ten_mien import BO

MAU_CPU, NGHI = 60, 0.5  # 60 mẫu, cách nhau nửa giây
TAI = 50                 # câu hỏi mỗi giây lúc cao điểm, cỡ mở vài trang nặng cùng lúc


def do_ms(ten, may_chu):
    t = time.perf_counter()
    try:
        hoi_may_chu(g.tao_hoi(1, ten, g.A), may_chu)
    except OSError:
        return None
    return (time.perf_counter() - t) * 1000


def phan_vi(ds, p):
    return statistics.quantiles(ds, n=100, method="inclusive")[p - 1]


def tien_trinh():
    ra = {}
    for p in psutil.process_iter(["exe", "name"]):
        if "ogkagent" in (p.info["exe"] or "").lower() and p.info["name"].lower().startswith("python"):
            ra["khay" if p.info["name"].lower().startswith("pythonw") else "dịch vụ"] = p
    return ra


def do_cpu(nhan, ghi):
    ds = tien_trinh()
    for p in ds.values():
        p.cpu_percent()
    for i in range(MAU_CPU):
        time.sleep(NGHI)
        for ten, p in ds.items():
            ghi.append([nhan, ten, i + 1, round(p.cpu_percent() / psutil.cpu_count(), 3), round(p.memory_info().rss / 2**20, 1)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--goc", required=True)
    ap.add_argument("--ogk", default="127.0.0.1")
    ap.add_argument("--luot", type=int, default=10)
    ap.add_argument("--ra", required=True)
    a = ap.parse_args()
    ra = Path(a.ra)
    ra.mkdir(parents=True, exist_ok=True)
    with open(BO, encoding="utf-8-sig", newline="") as f:
        bo = list(csv.DictReader(f))
    mo = [d["ten_mien"] for d in bo if d["nhom"] == "Giáo dục"]
    chan = [d["ten_mien"] for d in bo if d["nhom"] == "Mạng xã hội"]

    cpu = []
    do_cpu("rảnh", cpu)
    dung, dem = threading.Event(), [0]

    def bom():
        i, sau = 0, time.perf_counter()
        while not dung.is_set():
            do_ms((mo + chan)[i % len(mo + chan)], a.ogk)
            dem[0] += 1
            i, sau = i + 1, sau + 4 / TAI
            time.sleep(max(0, sau - time.perf_counter()))
    luong = [threading.Thread(target=bom) for _ in range(4)]
    t = time.perf_counter()
    for x in luong:
        x.start()
    do_cpu("cao điểm", cpu)
    dung.set()
    for x in luong:
        x.join()
    toc_do = dem[0] / (time.perf_counter() - t)

    tre = []
    for luot in range(-1, a.luot):  # lượt -1 để làm nóng, không lấy số
        for ten in mo:
            thu_tu = [("có OGK", a.ogk), ("không OGK", a.goc)]
            for nhan, sv in thu_tu if luot % 2 else thu_tu[::-1]:
                ms = do_ms(ten, sv)
                if luot >= 0:
                    tre.append([nhan, ten, luot + 1, "" if ms is None else round(ms, 3)])
    for luot in range(4):
        tre += [["trang bị chặn", ten, luot + 1, round(do_ms(ten, a.ogk) or 0, 3)] for ten in chan]

    for ten, dau, dong in (("dns.csv", ["cach_do", "ten_mien", "luot", "ms"], tre), ("cpu_ram.csv", ["luc", "tien_trinh", "mau", "cpu_phan_tram", "ram_mb"], cpu)):
        with open(ra / ten, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(dau)
            w.writerows(dong)
    for nhan in ("không OGK", "có OGK", "trang bị chặn"):
        so = [d[3] for d in tre if d[0] == nhan and d[3] != ""]
        print(f"{nhan}: {len(so)} mẫu, p50 {phan_vi(so, 50):.2f} ms, p95 {phan_vi(so, 95):.2f} ms, hỏng {sum(d[0] == nhan for d in tre) - len(so)}")
    for luc in ("rảnh", "cao điểm"):
        for ten in sorted({d[1] for d in cpu}):
            c = [d for d in cpu if d[0] == luc and d[1] == ten]
            print(f"{luc}, {ten}: CPU trung bình {statistics.mean(d[3] for d in c):.2f}%, p95 {phan_vi([d[3] for d in c], 95):.2f}% | "
                  f"RAM trung bình {statistics.mean(d[4] for d in c):.1f} MB, lớn nhất {max(d[4] for d in c):.1f} MB ({len(c)} mẫu)")
    print(f"tải lúc cao điểm: {toc_do:.0f} câu hỏi mỗi giây")


if __name__ == "__main__":
    main()
