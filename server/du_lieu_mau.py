"""Dữ liệu mẫu để xem thử và làm demo: một mẹ, hai bé, ba máy, bảy ngày sử dụng. Số liệu dùng máy là GIẢ.

    python -m server du-lieu-mau
"""

import json
import os
import secrets
from datetime import timedelta

from sqlalchemy import insert

from demo import du_lieu_gia
from server import bang as b
from server import cau_hinh, mat_ma

TU = "ho gau tho meo voi sao may cam dua ong kien rua cua nai soc cong".split()


def mat_khau_mau():
    """Mật khẩu chung của các tài khoản mẫu: mỗi máy tự sinh một cái, để trong .env chứ không nằm trong code."""
    if not os.environ.get("OGK_MAT_KHAU_MAU"):
        cau_hinh.luu_env("OGK_MAT_KHAU_MAU", "-".join(secrets.choice(TU) for _ in range(3)) + f"-{secrets.randbelow(9000) + 1000}")
    return os.environ["OGK_MAT_KHAU_MAU"]


def nap(kho, mat_khau):
    """Ghi dữ liệu mẫu vào database trống. Trả danh sách (email, vai)."""
    nay = kho.nay
    # Bộ mẫu coi "bây giờ" là 19:30. Chưa tới giờ đó thì lấy bộ của hôm qua, để không có sự kiện nào ở tương lai.
    d = du_lieu_gia.tao(nay.date() if nay >= du_lieu_gia.bay_gio(nay.date()) else nay.date() - timedelta(days=1))
    tk_cua = {a["child_id"]: a["id"] for a in d["accounts"] if a["child_id"]}
    with kho.ghi() as c:
        c.execute(insert(b.accounts), [{
            **{k: a[k] for k in ("id", "role", "email", "name", "status", "created_at")},
            "email_hash": mat_ma.dau_van(a["email"], "email"), "password_hash": mat_ma.bam_mat_khau(mat_khau)} for a in d["accounts"]])
        c.execute(insert(b.children), [{**x, "account_id": tk_cua[x["id"]]} for x in d["children"]])
        c.execute(insert(b.devices), [{**m, "secret_hash": mat_ma.dau_van(secrets.token_hex(32), "thiet-bi")} for m in d["devices"]])
        for luat in d["policies"]:
            c.execute(insert(b.policies).values({k: v for k, v in luat.items() if k not in ("apps", "domains", "limits")}))
            for khoa, bang in (("apps", b.policy_apps), ("domains", b.policy_domains)):
                c.execute(insert(bang), [{**x, "policy_id": luat["id"]} for x in luat[khoa]])
        for ten in ("events", "requests", "audit", "admin_log"):
            c.execute(insert(b.meta.tables[ten]), d[ten])
        c.execute(insert(b.settings).values(name="tai_khoan_mau", value=json.dumps([a["id"] for a in d["accounts"]])))
    return [(a["email"], a["role"]) for a in d["accounts"]]
