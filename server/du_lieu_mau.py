"""Dữ liệu mẫu để xem thử và làm demo: một mẹ, hai bé, ba máy, bảy ngày sử dụng. Số liệu dùng máy là GIẢ.

    python -m server du-lieu-mau
    python -m server du-lieu-mau --lich-su   chỉ làm mới lịch sử, giữ máy đã ghép và luật
"""

import json
import os
import secrets
from datetime import timedelta

from sqlalchemy import delete, insert, select, update

from demo import du_lieu_gia
from server import bang as b
from server import cau_hinh, mat_ma

TU = "ho gau tho meo voi sao may cam dua ong kien rua cua nai soc cong".split()


def mat_khau_mau():
    """Mật khẩu chung của các tài khoản mẫu: mỗi máy tự sinh một cái, để trong .env chứ không nằm trong code."""
    if not os.environ.get("OGK_MAT_KHAU_MAU"):
        cau_hinh.luu_env("OGK_MAT_KHAU_MAU", "-".join(secrets.choice(TU) for _ in range(3)) + f"-{secrets.randbelow(9000) + 1000}")
    return os.environ["OGK_MAT_KHAU_MAU"]


def _bo_mau(nay):
    """Bộ mẫu coi "bây giờ" là 19:30. Chưa tới giờ đó thì lấy bộ của hôm qua, để không có sự kiện nào ở tương lai."""
    return du_lieu_gia.tao(nay.date() if nay >= du_lieu_gia.bay_gio(nay.date()) else nay.date() - timedelta(days=1))


def nap(kho, mat_khau):
    """Ghi dữ liệu mẫu vào database trống. Trả danh sách (email, vai)."""
    d = _bo_mau(kho.nay)
    tk_cua = {a["child_id"]: a["id"] for a in d["accounts"] if a["child_id"]}
    with kho.ghi() as c:
        c.execute(insert(b.accounts), [{
            **{k: a[k] for k in ("id", "role", "email", "name", "status", "created_at")},
            "email_hash": mat_ma.dau_van(a["email"], "email"), "password_hash": mat_ma.bam_mat_khau(mat_khau)} for a in d["accounts"]])
        c.execute(insert(b.children), [{**x, "account_id": tk_cua[x["id"]]} for x in d["children"]])
        c.execute(insert(b.devices), [{**m, "secret_hash": mat_ma.dau_van(secrets.token_hex(32), "thiet-bi")} for m in d["devices"]])
        for luat in d["policies"]:
            c.execute(insert(b.policies).values({k: v for k, v in luat.items() if k not in ("apps", "domains")}))
            for khoa, bang in (("apps", b.policy_apps), ("domains", b.policy_domains)):
                c.execute(insert(bang), [{**x, "policy_id": luat["id"]} for x in luat[khoa]])
        for ten in ("events", "requests", "audit", "admin_log"):
            c.execute(insert(b.meta.tables[ten]), d[ten])
        c.execute(insert(b.settings).values(name="tai_khoan_mau", value=json.dumps([a["id"] for a in d["accounts"]])))
    return [(a["email"], a["role"]) for a in d["accounts"]]


def lam_moi_lich_su(kho):
    """Thay lịch sử dùng máy và yêu cầu của hai bé mẫu bằng bộ mẫu mới nhất. Không đụng tài khoản, máy đã ghép, nhật ký thay đổi,
    ứng dụng thật máy đã báo. Danh sách ứng dụng và trang mẫu được đổi theo, cái nào còn thì giữ nút cho phép/chặn như ba mẹ đã bấm."""
    d = _bo_mau(kho.nay)
    be, may = {x["id"] for x in d["children"]}, {m["id"]: m for m in d["devices"]}
    with kho.ghi() as c:
        mau = json.loads(c.scalar(select(b.settings.c.value).where(b.settings.c.name == "tai_khoan_mau")) or "[]")
        cua = {r.id: r.child_id for r in c.execute(select(b.devices.c.id, b.devices.c.child_id).where(b.devices.c.id.in_(may)))}
        con = {r.id for r in c.execute(select(b.children.c.id).where(b.children.c.id.in_(be), b.children.c.parent_id.in_(mau)))}
        luat = {r.child_id: r.id for r in c.execute(select(b.policies.c.child_id, b.policies.c.id).where(b.policies.c.child_id.in_(be)))}
        if con != be or cua != {i: m["child_id"] for i, m in may.items()}:
            raise cau_hinh.LoiCauHinh("Database này không còn đủ hai bé và ba máy mẫu. Dùng: python -m server du-lieu-mau --lam-lai")
        for bang in (b.events, b.requests):
            c.execute(delete(bang).where(bang.c.child_id.in_(be)))
        c.execute(insert(b.events), [{**e, "policy_id": luat[e["child_id"]]} for e in d["events"]])
        c.execute(insert(b.requests), [{k: v for k, v in y.items() if k != "id"} for y in d["requests"]])
        for p in d["policies"]:
            id_, doi = luat[p["child_id"]], 0
            moi = {x["sha256"]: x for x in p["apps"]}
            dang_co = c.execute(select(b.policy_apps.c.sha256, b.policy_apps.c.name).where(b.policy_apps.c.policy_id == id_)).all()
            that = {r.name for r in dang_co if r.sha256 != du_lieu_gia.ma_bam_gia(r.name)}
            moi = {bam: x for bam, x in moi.items() if x["name"] not in that}  # máy đã báo bản thật thì thôi dòng mẫu
            for r in dang_co:
                if r.sha256 in moi:
                    del moi[r.sha256]
                elif r.sha256 == du_lieu_gia.ma_bam_gia(r.name):  # ứng dụng mẫu của bộ cũ
                    doi += c.execute(delete(b.policy_apps).where(b.policy_apps.c.policy_id == id_, b.policy_apps.c.sha256 == r.sha256)).rowcount
            # Trang mẫu bộ cũ đều có đuôi .example, là đuôi dành riêng để thử nên không trang thật nào dùng
            co = {r.domain for r in c.execute(select(b.policy_domains.c.domain).where(b.policy_domains.c.policy_id == id_))}
            doi += c.execute(delete(b.policy_domains).where(b.policy_domains.c.policy_id == id_, b.policy_domains.c.domain.like("%.example"))).rowcount
            trang = [x for x in p["domains"] if x["domain"] not in co] if doi else []
            for bang, ds in ((b.policy_apps, list(moi.values())), (b.policy_domains, trang)):
                if ds:
                    c.execute(insert(bang), [{**x, "policy_id": id_} for x in ds])
            if doi or moi:
                c.execute(update(b.policies).where(b.policies.c.id == id_).values(version=b.policies.c.version + 1))
        for i, m in may.items():
            c.execute(update(b.devices).where(b.devices.c.id == i).values(last_seen=m["last_seen"]))
    return len(d["events"])
