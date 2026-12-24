"""Đo tỉ lệ chặn trên bộ tên miền thử (tests/bo_ten_mien.csv), chạy trong máy đã cài agent.

    python -m tools.do_ten_mien --goc 192.168.122.1 --ra ket_qua.csv

Mỗi tên được hỏi hai lần: qua OGK (127.0.0.1) và hỏi thẳng DNS gốc của mạng (--goc). Chỉ hỏi DNS, không mở trang nào.
Chỉ tính là OGK chặn khi OGK trả "không có tên này" còn DNS gốc trả lời khác hẳn. Hai bên giống nhau (tên mô phỏng vốn
không có thật) thì tra nhật ký chặn của agent: có dòng ghi đúng lúc đo thì mới tính là chặn, không có thì ghi "không rõ".
Agent ghi mỗi tên nhiều nhất một lần mỗi phút, nên hai lần đo phải cách nhau hơn một phút. Cần quyền quản trị.
"""

import argparse
import csv
import json
import sqlite3
import struct
from datetime import datetime, timedelta
from pathlib import Path

from agent import goi_dns as g
from agent.dns_proxy import hoi_may_chu

BO = Path(__file__).resolve().parent.parent / "tests" / "bo_ten_mien.csv"


def hoi(ten, may_chu):
    """(mã trả lời, số địa chỉ, gói trừ phần mã ngẫu nhiên). Rớt gói thì hỏi lại, tối đa 3 lần."""
    for _ in range(3):
        try:
            tra = hoi_may_chu(g.tao_hoi(1, ten, g.A), may_chu)
        except OSError:
            continue
        return struct.unpack_from("!H", tra, 2)[0] & 15, len(g.dia_chi(tra, g.A)), tra[2:]
    return None, 0, b""


def ket_luan(qua, goc):
    if qua[0] is None or goc[0] is None:
        return "không trả lời"
    if qua[0] == g.KHONG_CO_TEN:
        return "chan" if qua[2] != goc[2] else "không rõ"
    return "mo" if qua[0] == g.OK and qua[1] else "lỗi"


def da_ghi_chan(tep, tu):
    """Tên đầy đủ mà agent đã ghi là chặn từ lúc `tu`. Chỉ đọc."""
    c = sqlite3.connect(f"file:{Path(tep).as_posix()}?mode=ro", uri=True)
    try:
        return {json.loads(nd).get("day_du") for luc, nd in c.execute("SELECT luc, nd FROM chan") if datetime.fromisoformat(luc) >= tu}
    finally:
        c.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--goc", required=True, help="DNS gốc của mạng")
    ap.add_argument("--ogk", default="127.0.0.1")
    ap.add_argument("--nhat-ky", default=r"C:\ProgramData\OGKAgent\agent.db")
    ap.add_argument("--ra", required=True)
    a = ap.parse_args()
    with open(BO, encoding="utf-8-sig", newline="") as f:
        ds = list(csv.DictReader(f))
    tu = datetime.now().astimezone() - timedelta(seconds=1)
    for d in ds:
        qua, goc = hoi(d["ten_mien"], a.ogk), hoi(d["ten_mien"], a.goc)
        d.update(thuc_te=ket_luan(qua, goc), ma_ogk=qua[0], so_dia_chi_ogk=qua[1], ma_goc=goc[0], so_dia_chi_goc=goc[1], bang_chung="so với DNS gốc")
    ghi = da_ghi_chan(a.nhat_ky, tu)
    for d in ds:
        if d["thuc_te"] == "không rõ" and d["ten_mien"] in ghi:
            d.update(thuc_te="chan", bang_chung="nhật ký chặn của agent")
        d["dat"] = "đạt" if d["thuc_te"] == d["mong_doi"] else "KHÔNG ĐẠT"
    with open(a.ra, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, ds[0].keys())
        w.writeheader()
        w.writerows(ds)
    for nhom in dict.fromkeys(d["nhom"] for d in ds):
        cua = [d for d in ds if d["nhom"] == nhom]
        print(f"{nhom}: {sum(d['dat'] == 'đạt' for d in cua)}/{len(cua)} đúng như mong đợi")
    for d in ds:
        if d["dat"] != "đạt":
            print("  chưa đạt:", d["ten_mien"], d["thuc_te"], "| mã OGK", d["ma_ogk"], "| mã gốc", d["ma_goc"], d["so_dia_chi_goc"])


if __name__ == "__main__":
    main()
