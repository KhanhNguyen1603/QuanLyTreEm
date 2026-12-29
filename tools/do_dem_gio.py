"""Đo sai số của bộ đếm giờ khi chạy theo đồng hồ thật (F1: tối đa 30 giây mỗi giờ).

    python -m tools.do_dem_gio --phut 60 --ra docs/so-lieu/dem_gio.csv

Chạy đúng bộ điều phối của agent, mỗi giây một nhịp như dịch vụ Windows. Phần gọi Windows là máy giả, nên không khóa máy và không đổi DNS.
Giữa buổi có một đoạn khóa màn hình và một đoạn bỏ máy quá 5 phút, để xem hai đoạn đó có bị tính nhầm không.
Số đối chiếu lấy từ đồng hồ hệ thống. Phép đo bằng đồng hồ bấm tay trên máy trẻ thật thì vẫn phải làm riêng.
"""

import argparse
import csv
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

from agent.dieu_phoi import LUAT_THU, DieuPhoi
from agent.kho_may import KhoMay
from agent.may_gia import SID_BE, MayGia
from server.tinh import GIO_VN

NGHI = 300  # giây không chạm chuột phím thì agent thôi đếm (đề F1)


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # cửa sổ lệnh Windows mặc định không in được tiếng Việt
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--phut", type=float, default=60)
    ap.add_argument("--ra", required=True)
    a = ap.parse_args()
    dai = a.phut * 60
    khoa = (dai * .3, dai * .3 + 120)  # khóa màn hình 2 phút
    roi = (dai * .6, dai * .6 + NGHI + 60)  # bỏ máy 6 phút: 5 phút đầu vẫn tính, phút cuối thì không
    with tempfile.TemporaryDirectory() as d:
        may, kho = MayGia(gio=lambda: datetime.now(GIO_VN), mono=time.monotonic), KhoMay(Path(d) / "agent.db")
        kho.dat("cau_hinh", {"sid": SID_BE, "ten": "Be"})
        kho.dat("luat", {**LUAT_THU, "quota_weekday": 1440, "quota_weekend": 1440})
        dp, xong, i = DieuPhoi(may, kho), 0, 0
        goc, that, cu, dong = time.time(), 0.0, time.time(), []
        sau = time.monotonic()
        while (da := time.time() - goc) < dai:
            time.sleep(max(0, sau - time.monotonic()))
            sau, i = max(sau + 1, time.monotonic()), i + 1
            nay = time.time()
            da = nay - goc
            may.khoa = khoa[0] <= da < khoa[1]
            ranh = da - roi[0] if roi[0] <= da < roi[1] else 0
            if not may.khoa and ranh <= NGHI:
                that += nay - cu
            cu = nay
            if may.khay:
                xong = dp.khay_goi({"viec": "nhip", "hien": True, "ranh": ranh, "pid": 7, "cua_so": i, "xong": xong})["so"]
            dp.nhip()
            if i % 60 == 0:
                dem = dp.dem.da_dung(dp.nay().date())
                dong.append((round(da), round(that, 1), round(dem, 1), round(dem - that, 1)))
        dem = dp.dem.da_dung(dp.nay().date())
        dong.append((round(time.time() - goc), round(that, 1), round(dem, 1), round(dem - that, 1)))
        kho.dong()
    with open(a.ra, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(("giay_troi", "giay_dung_that", "giay_ogk_dem", "sai_so"))
        w.writerows(dong)
    print(f"Chạy {dong[-1][0]} giây. Dùng thật {dong[-1][1]}, OGK đếm {dong[-1][2]}, sai số cuối {dong[-1][3]} giây, lệch lớn nhất {max(abs(x[3]) for x in dong)} giây.")


if __name__ == "__main__":
    main()
