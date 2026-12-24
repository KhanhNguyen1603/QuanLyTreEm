"""DỮ LIỆU GIẢ dùng chung cho web và cho các cửa sổ trên máy bé.

Một mẹ, hai bé, ba máy, bảy ngày sử dụng. Tên trường giống dữ liệu server sẽ trả về sau này.
Không lưu sẵn số phút hay top 10: các số đó được tính từ `events`, giống bản thật.

Xem nhanh:  python -m demo.du_lieu_gia
"""

import hashlib
import random
from datetime import date, datetime, time, timedelta, timezone

# Việt Nam không đổi giờ theo mùa, nên dùng độ lệch cố định, khỏi cần cài dữ liệu múi giờ trên Windows.
GIO_VN = timezone(timedelta(hours=7))
GIO_GIA = time(19, 30)  # bản giả luôn coi bây giờ là 19:30, để hôm nào mở lên cũng có số liệu

LOAI_SU_KIEN = {
    "app_start", "app_stop", "domain_query", "blocked_app", "blocked_domain",
    "quota_warning", "locked", "unlock_request", "override_granted",
}

UNG_DUNG = {  # tên: (nhóm, mức hay dùng)
    "Google Chrome": ("giao_duc", 6), "Minecraft": ("tro_choi", 5), "Scratch": ("giao_duc", 4),
    "Microsoft Word": ("giao_duc", 3), "Paint": ("giai_tri", 3), "VLC": ("giai_tri", 2),
    "Microsoft PowerPoint": ("giao_duc", 2), "GCompris": ("giao_duc", 2), "Tux Paint": ("giai_tri", 2),
    "Solitaire": ("tro_choi", 1), "Máy tính": ("giao_duc", 1), "Notepad": ("giao_duc", 1),
}
TEN_MIEN = {
    "wikipedia.org": 5, "youtube.com": 6, "google.com": 7, "mit.edu": 4, "khanacademy.org": 3,
    "duolingo.com": 3, "vnexpress.net": 1, "tuoitre.vn": 1, "violympic.vn": 3, "hocmai.vn": 2,
    "nxbgd.vn": 1, "openstreetmap.org": 1,
}
TEN_MIEN_CHAN = ["tiktok.com", "facebook.com", "tro-choi-la.example"]
APP_CHAN = ["Roblox", "Discord"]


def bay_gio(ngay=None):
    return datetime.combine(ngay or datetime.now(GIO_VN).date(), GIO_GIA, GIO_VN)


def _gio_dau(ngay):
    return 14 if ngay.weekday() >= 5 else 17


def _lich(*khoang):
    """Đổi các khoảng giờ cho phép thành chuỗi 48 ký tự, mỗi ký tự là 30 phút: 1 là cho dùng."""
    o = ["0"] * 48
    for dau, cuoi in khoang:
        for i in range(int(dau * 2), int(cuoi * 2)):
            o[i] = "1"
    return "".join(o)


def _luat(id_, child_id, version, thuong, cuoi_tuan):
    ngay_thuong = _lich((17, 20.5))
    nghi = _lich((8, 11), (14, 20.5))
    bam = lambda ten: hashlib.sha256(("du-lieu-gia:" + ten).encode()).hexdigest()
    return {
        "id": id_, "child_id": child_id, "version": version, "timezone": "Asia/Ho_Chi_Minh",
        "quota_weekday": thuong, "quota_weekend": cuoi_tuan,
        "schedule": [ngay_thuong] * 5 + [nghi] * 2,  # thứ Hai đứng đầu
        "apps": [{"name": t, "sha256": bam(t), "category": n, "action": "allow"} for t, (n, _) in UNG_DUNG.items()]
        + [{"name": t, "sha256": bam(t), "category": "tro_choi" if t == "Roblox" else "mang_xa_hoi",
            "action": "block"} for t in APP_CHAN],
        "domains": [{"domain": t, "action": "block"} for t in TEN_MIEN_CHAN],
        "categories": {"giao_duc": "allow", "giai_tri": "allow", "tro_choi": "allow", "mang_xa_hoi": "block",
                       "khong_phu_hop": "block", "chua_phan_loai": None},  # None: chờ chốt Q11
    }


def _mot_ngay(ngay, den, luat, may, ti_le, cong_them):
    """Sinh sự kiện một ngày của một bé. Các lượt dùng không chồng nhau nên cộng lại ra đúng số phút."""
    rd = random.Random(f"{luat['child_id']}-{(den.date() - ngay).days}")
    cuoi_tuan = ngay.weekday() >= 5
    han = (luat["quota_weekend"] if cuoi_tuan else luat["quota_weekday"]) + cong_them
    con = round(han * ti_le) * 60
    luc = datetime.combine(ngay, time(_gio_dau(ngay), 5), GIO_VN)
    ds, da_dung, da_canh_bao = [], 0, set()

    def them(ts, may_id, loai, subject="", giay=0):
        ds.append({"ts": ts.isoformat(), "device_id": may_id, "child_id": luat["child_id"], "type": loai,
                   "subject": subject, "duration_sec": giay, "policy_id": luat["id"]})

    if cong_them:
        them(luc + timedelta(minutes=20), may[0], "unlock_request")
        them(luc + timedelta(minutes=22), may[0], "override_granted", giay=cong_them * 60)
    may_id = may[0]
    while con > 0:
        may_id = rd.choice(may)
        app = rd.choices(list(UNG_DUNG), [m for _, m in UNG_DUNG.values()])[0]
        dai = min(con, rd.randint(6, 22) * 60)
        them(luc, may_id, "app_start", app)
        if app == "Google Chrome":
            for _ in range(rd.randint(4, 9)):
                them(luc + timedelta(seconds=rd.randrange(dai)), may_id, "domain_query",
                     rd.choices(list(TEN_MIEN), list(TEN_MIEN.values()))[0])
            if rd.random() < 0.6:
                them(luc + timedelta(seconds=rd.randrange(dai)), may_id, "blocked_domain", rd.choice(TEN_MIEN_CHAN))
        elif rd.random() < 0.15:
            them(luc + timedelta(seconds=rd.randrange(dai)), may_id, "blocked_app", rd.choice(APP_CHAN))
        for moc in (10, 5, 1):
            thieu = (han - moc) * 60 - da_dung
            if moc not in da_canh_bao and 0 <= thieu <= dai:
                da_canh_bao.add(moc)
                them(luc + timedelta(seconds=thieu), may_id, "quota_warning")
        luc += timedelta(seconds=dai)
        da_dung += dai
        con -= dai
        them(luc, may_id, "app_stop", app, dai)
        if con:
            luc += timedelta(minutes=rd.randint(1, 4))
    if ti_le == 1:
        them(luc, may_id, "locked")
    return ds


def tao(ngay=None):
    """Trả về toàn bộ dữ liệu giả, tính lùi từ ngày được đưa vào (mặc định là hôm nay)."""
    nay = bay_gio(ngay)
    luc = lambda lui, gio, phut=0: datetime.combine(nay.date() - timedelta(days=lui), time(gio, phut), GIO_VN).isoformat()
    luat_an, luat_binh = _luat(1, 1, 4, 90, 120), _luat(2, 2, 7, 90, 150)

    cong = lambda lui, phut: luc(lui, _gio_dau(nay.date() - timedelta(days=lui)), phut)  # khớp với sự kiện cộng giờ

    events = []
    #            6 ngày trước ................ hôm qua   (tỉ lệ dùng, phút được cộng thêm)
    an = [(.6, 0), (1, 0), (.8, 0), (0, 0), (.9, 15), (.7, 0)]
    binh = [(1, 0), (.7, 0), (.5, 0), (1, 15), (.9, 0), (1, 0)]
    for luat, may, tuan, con_lai in ((luat_an, [1], an, 25), (luat_binh, [2, 3], binh, 40)):
        han = luat["quota_weekend"] if nay.weekday() >= 5 else luat["quota_weekday"]
        for i, (ti_le, them_phut) in enumerate(tuan + [((han - con_lai) / han, 0)]):
            events += _mot_ngay(nay.date() - timedelta(days=6 - i), nay, luat, may, ti_le, them_phut)
    luat_binh["domains"].append({"domain": "thu-vien-sach.example", "action": "block"})
    events.append({"ts": luc(0, 18, 50), "device_id": 2, "child_id": 2, "type": "blocked_domain",
                   "subject": "thu-vien-sach.example", "duration_sec": 0, "policy_id": 2})
    events.sort(key=lambda e: e["ts"])

    def yeu_cau(id_, child, may, loai, phut, subject, ly_do, gui, status="pending", cho=None, nhan="", tra_loi=None):
        return {"id": id_, "child_id": child, "device_id": may, "kind": loai, "minutes": phut, "subject": subject,
                "reason": ly_do, "created_at": gui, "status": status, "granted_minutes": cho, "reply": nhan,
                "answered_at": tra_loi, "answered_by": 1 if tra_loi else None}

    def nhat_ky(id_, child, field, cu, moi, ts, ip="192.168.1.20"):
        return {"id": id_, "ts": ts, "actor_id": 1, "ip": ip, "child_id": child, "field": field, "old": cu, "new": moi}

    def tai_khoan(id_, role, email, name, tuoi_ngay, child_id=None, status="active"):
        return {"id": id_, "role": role, "email": email, "name": name, "child_id": child_id, "status": status,
                "created_at": luc(tuoi_ngay, 20, 10), "recovery_hash": None}

    return {
        "now": nay.isoformat(),
        "accounts": [
            tai_khoan(1, "parent", "me.lan@example.com", "Mẹ Lan", 40),
            tai_khoan(2, "child-view", "be.an@example.com", "An", 40, 1),
            tai_khoan(3, "child-view", "be.binh@example.com", "Bình", 39, 2),
            tai_khoan(4, "admin", "quan.tri@example.com", "Quản trị", 60),
            # Hai phụ huynh dưới đây chưa có con, chỉ để trang admin có hơn một dòng.
            tai_khoan(5, "parent", "ba.minh@example.com", "Ba Minh", 12),
            tai_khoan(6, "parent", "me.hanh@example.com", "Mẹ Hạnh", 33, status="locked"),
        ],
        "children": [
            {"id": 1, "parent_id": 1, "name": "An", "age": 8, "avatar": "ho"},
            {"id": 2, "parent_id": 1, "name": "Bình", "age": 10, "avatar": "gau"},
        ],
        "devices": [
            {"id": 1, "child_id": 1, "name": "Máy tính của An", "windows_user": "Be",
             "last_seen": luc(0, 19, 29), "locked_by_parent": False},
            {"id": 2, "child_id": 2, "name": "Laptop của Bình", "windows_user": "Be",
             "last_seen": luc(0, 19, 29), "locked_by_parent": False},
            {"id": 3, "child_id": 2, "name": "Máy bàn phòng khách", "windows_user": "Binh",
             "last_seen": luc(0, 18, 41), "locked_by_parent": False},
        ],
        "policies": [luat_an, luat_binh],
        "events": events,
        "requests": [
            yeu_cau(1, 1, 1, "more_time", 30, "", "Con chưa xong bài Scratch.", cong(2, 25),
                    "approved", 15, "Mẹ cho 15 phút, xong thì nghỉ mắt nhé.", cong(2, 27)),
            yeu_cau(2, 2, 3, "more_time", 15, "", "Con xem nốt phim với em.", cong(3, 25),
                    "approved", 15, "", cong(3, 27)),
            yeu_cau(3, 2, 2, "more_time", 30, "", "Con chơi thêm một ván.", luc(1, 19, 40),
                    "denied", None, "Muộn rồi, mai con chơi tiếp nhé.", luc(1, 19, 48)),
            yeu_cau(4, 2, 2, "wrong_block", None, "tro-choi-la.example", "Bạn con bảo trang này vui.", luc(4, 18, 10),
                    "denied", None, "Trang này mẹ chưa biết. Tối mẹ con mình cùng xem.", luc(4, 20, 5)),
            yeu_cau(5, 1, 1, "more_time", 15, "", "Con vẽ gần xong bức tranh tặng bà.", luc(0, 19, 21)),
            yeu_cau(6, 2, 2, "wrong_block", None, "thu-vien-sach.example", "Con cần tìm truyện cho bài tập đọc.",
                    luc(0, 18, 52)),
        ],
        # Miễn chặn vĩnh viễn (NT6): không ai tắt được, kể cả phụ huynh.
        "always_allowed": [
            {"name": "Cổng thông tin của trường", "domain": "truong-cua-con.example"},
            {"name": "Tổng đài bảo vệ trẻ em 111", "domain": "tongdai111.vn"},
            {"name": "Dịch vụ khẩn cấp 113, 114, 115", "domain": "khan-cap.example"},
        ],
        "enrollments": [],  # mã ghép đôi: {code, child_id, expires_at}
        "admin_log": [
            {"id": 1, "ts": luc(6, 9, 30), "actor_id": 4, "ip": "192.168.1.5", "account_id": 6, "action": "lock"},
        ],
        "audit": [
            nhat_ky(1, 1, "quota_weekday", "60", "90", luc(5, 20, 15)),
            nhat_ky(2, 2, "domains", "", "chặn tro-choi-la.example", luc(5, 20, 18)),
            nhat_ky(3, 2, "schedule", "ngày thường 17:00-21:00", "ngày thường 17:00-20:30", luc(4, 21, 2), "192.168.1.35"),
            nhat_ky(4, 2, "command", "", "cộng 15 phút", cong(3, 27)),
            nhat_ky(5, 1, "command", "", "cộng 15 phút", cong(2, 27)),
            nhat_ky(6, 2, "quota_weekend", "120", "150", luc(1, 21, 10)),
        ],
    }


if __name__ == "__main__":
    d = tao()
    print("DỮ LIỆU GIẢ, bây giờ là", d["now"])
    for ten, ds in d.items():
        if isinstance(ds, list):
            print(f"  {ten}: {len(ds)} dòng, ví dụ {str(ds[-1])[:150]}")
