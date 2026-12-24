"""DỮ LIỆU GIẢ dùng chung cho web và cho các cửa sổ trên máy bé.

Một mẹ, hai bé, ba máy, bảy ngày sử dụng. Tên trường giống dữ liệu server sẽ trả về sau này.
Không lưu sẵn số phút hay top 10: các số đó được tính từ `events`, giống bản thật.

Xem nhanh:  python -m demo.du_lieu_gia
"""

import hashlib
import random
from datetime import date, datetime, time, timedelta

from server import mac_dinh
from server.tinh import GIO_VN

GIO_GIA = time(19, 30)  # bản giả luôn coi bây giờ là 19:30, để hôm nào mở lên cũng có số liệu

LOAI_SU_KIEN = {
    "app_start", "app_stop", "domain_query", "blocked_app", "blocked_domain",
    "quota_warning", "locked", "unlock_request", "override_granted",
}

UNG_DUNG = {  # tên: nhóm. Toàn thứ hay có trên máy Windows của một nhà có con học tiểu học.
    "Google Chrome": "giao_duc", "Microsoft Edge": "giao_duc", "Microsoft Word": "giao_duc", "Microsoft PowerPoint": "giao_duc",
    "Microsoft Excel": "giao_duc", "Zoom": "giao_duc", "Máy tính": "giao_duc", "Notepad": "giao_duc",
    "Paint": "giai_tri", "Minecraft": "tro_choi", "Cờ vua": "tro_choi",
}
TEP = {"Google Chrome": "chrome.exe", "Microsoft Edge": "msedge.exe", "Microsoft Excel": "EXCEL.EXE", "Zoom": "Zoom.exe", "Microsoft Word": "WINWORD.EXE", "Microsoft PowerPoint": "POWERPNT.EXE", "Máy tính": "CalculatorApp.exe",
       "Notepad": "notepad.exe", "Paint": "mspaint.exe", "Minecraft": "Minecraft.exe", "Cờ vua": "Chess.exe",
       "Roblox": "RobloxPlayerBeta.exe", "TikTok": "TikTok.exe"}
TEN_MIEN = {"google.com", "youtube.com", "vioedu.vn", "violympic.vn", "olm.vn", "wikipedia.org", "gamevui.vn", "poki.com"}
TEN_MIEN_CHAN = ["tiktok.com", "facebook.com", "friv.com"]
APP_CHAN = ["Roblox", "TikTok"]

# Mỗi buổi là vài việc nối nhau như một đứa trẻ thật: học trước, chơi sau. Mỗi việc: (ứng dụng, số phút, các trang đã mở, thứ bị chặn).
# Số phút chỉ là tỉ lệ, lúc sinh sẽ co giãn cho vừa hạn mức. Trò chơi luôn dưới 45 phút một ngày, đúng luật mẫu.
W = "Google Chrome"
BUOI = {
    1: {  # An, lớp 3: làm VioEdu, xem YouTube, vẽ Paint, mê Minecraft
        "nay": [(W, 23, "google.com vioedu.vn vioedu.vn", ""), ("Minecraft", 20, "", "Roblox"), (W, 11, "youtube.com", "tiktok.com"), ("Paint", 11, "", "")],
        "thuong": [
            [(W, 22, "google.com vioedu.vn vioedu.vn", ""), (W, 19, "youtube.com youtube.com", ""), ("Minecraft", 15, "", ""), ("Cờ vua", 9, "", "")],
            [("Microsoft Word", 16, "", ""), (W, 17, "google.com violympic.vn", ""), ("Minecraft", 29, "", "Roblox"), (W, 28, "youtube.com youtube.com", "")],
            [(W, 24, "vioedu.vn vioedu.vn google.com", ""), ("Máy tính", 3, "", ""), ("Paint", 14, "", ""), (W, 31, "youtube.com youtube.com gamevui.vn", "tiktok.com")],
            [("Zoom", 27, "", ""), (W, 11, "olm.vn", ""), ("Minecraft", 21, "", ""), (W, 18, "youtube.com youtube.com", "")]],
        "cuoi_tuan": [
            [(W, 41, "youtube.com youtube.com youtube.com", "tiktok.com"), ("Minecraft", 21, "", ""), ("Paint", 13, "", ""), ("Cờ vua", 14, "", ""), (W, 25, "gamevui.vn poki.com", "")],
            [(W, 18, "vioedu.vn google.com", ""), ("Minecraft", 36, "", "Roblox"), (W, 44, "youtube.com youtube.com youtube.com", "")]]},
    2: {  # Bình, lớp 5: nhiều bài hơn, có làm Word và PowerPoint nộp cô
        "nay": [(W, 21, "google.com olm.vn olm.vn", ""), ("Microsoft Word", 18, "", ""), (W, 11, "youtube.com", "")],
        "thuong": [
            [(W, 20, "google.com vioedu.vn vioedu.vn", ""), ("Microsoft Word", 15, "", ""), ("Minecraft", 31, "", ""), (W, 23, "youtube.com youtube.com", "facebook.com")],
            [("Microsoft PowerPoint", 27, "", ""), (W, 14, "google.com wikipedia.org", ""), ("Cờ vua", 16, "", ""), (W, 32, "youtube.com youtube.com", "")],
            [(W, 25, "olm.vn olm.vn google.com", ""), ("Máy tính", 4, "", ""), ("Minecraft", 24, "", "Roblox"), (W, 21, "youtube.com", "")],
            [("Zoom", 31, "", ""), (W, 17, "violympic.vn violympic.vn google.com", ""), ("Minecraft", 25, "", ""), (W, 26, "youtube.com gamevui.vn", "")]],
        "cuoi_tuan": [
            [(W, 52, "youtube.com youtube.com poki.com", "friv.com"), ("Minecraft", 22, "", ""), ("Cờ vua", 12, "", ""), (W, 44, "youtube.com youtube.com", "")],
            [("Microsoft PowerPoint", 22, "", ""), (W, 16, "google.com wikipedia.org", ""), ("Minecraft", 20, "", ""), ("Cờ vua", 10, "", ""), (W, 55, "youtube.com youtube.com gamevui.vn", "")]]},
}


def ma_bam_gia(ten):
    """Mã băm của ứng dụng mẫu: tính từ tên nên không trùng tệp thật nào."""
    return hashlib.sha256(("du-lieu-gia:" + ten).encode()).hexdigest()


def bay_gio(ngay=None):
    return datetime.combine(ngay or datetime.now(GIO_VN).date(), GIO_GIA, GIO_VN)


def _gio_dau(ngay):
    return 14 if ngay.weekday() >= 5 else 17


def _luat(id_, child_id, version, thuong, cuoi_tuan):
    app = lambda t, nhom, viec: {"name": t, "sha256": ma_bam_gia(t), "category": nhom, "action": viec, "exe": TEP[t], "added_at": None}
    return {
        "id": id_, "child_id": child_id, "version": version, "timezone": mac_dinh.MUI_GIO,
        "quota_weekday": thuong, "quota_weekend": cuoi_tuan,
        "schedule": list(mac_dinh.LICH),
        "apps": [app(t, n, "allow") for t, n in UNG_DUNG.items()]
        + [app(t, "tro_choi" if t == "Roblox" else "mang_xa_hoi", "block") for t in APP_CHAN],
        "domains": [{"domain": t, "action": "block"} for t in TEN_MIEN_CHAN],
        "categories": dict(mac_dinh.NHOM),
        "limits": {"tro_choi": 45},
    }


def _mot_ngay(ngay, den, luat, may, ti_le, cong_them):
    """Sinh sự kiện một ngày của một bé. Các lượt dùng không chồng nhau nên cộng lại ra đúng số phút."""
    lui, con_id = (den.date() - ngay).days, luat["child_id"]
    rd = random.Random(f"{con_id}-{lui}")
    cuoi_tuan = ngay.weekday() >= 5
    han_goc = luat["quota_weekend"] if cuoi_tuan else luat["quota_weekday"]
    han = han_goc + cong_them
    tong = round(han * ti_le) * 60
    if not tong:
        return []
    ds, da_dung, da_canh_bao = [], 0, set()

    def them(ts, may_id, loai, subject="", giay=0):
        ds.append({"ts": ts.isoformat(), "device_id": may_id, "child_id": con_id, "type": loai,
                   "subject": subject, "duration_sec": giay, "policy_id": luat["id"]})

    if lui:
        buoi = BUOI[con_id]["cuoi_tuan" if cuoi_tuan else "thuong"]
        buoi = buoi[(lui - 1) % len(buoi)]
    else:
        buoi = BUOI[con_id]["nay"]
    # Chia số giây theo tỉ lệ, lệch vài chục giây cho tự nhiên; việc cuối nhận phần còn lại nên tổng luôn đúng.
    don_vi = tong / sum(phut for _, phut, _, _ in buoi)
    dai = [round(phut * don_vi) + rd.randint(-40, 40) for _, phut, _, _ in buoi[:-1]]
    dai.append(tong - sum(dai))
    nghi = [rd.randint(40, 230) for _ in dai[1:]]
    if lui and not cuoi_tuan and len(nghi) > 2:
        nghi[2] = rd.randint(21, 28) * 60  # ăn cơm
    if lui:
        luc = datetime.combine(ngay, time(_gio_dau(ngay), rd.randint(4, 13), rd.randrange(60)), GIO_VN)
    else:  # hôm nay: bé vừa rời máy lúc 19:27
        luc = den - timedelta(seconds=180 + sum(dai) + sum(nghi))
    da_xin = False
    for i, ((app, _, trang, chan), giay) in enumerate(zip(buoi, dai)):
        may_id = may[0] if len(may) == 1 or not lui else may[(lui + (i > 1)) % len(may)]
        them(luc, may_id, "app_start", app)
        trang = trang.split()
        for j, t in enumerate(trang):  # mở trang nào thì cứ vài phút máy lại hỏi địa chỉ trang đó
            dau, cuoi = giay * j // len(trang), giay * (j + 1) // len(trang)
            luot = dau + rd.randint(3, 25)
            while luot < cuoi:
                them(luc + timedelta(seconds=luot), may_id, "domain_query", t)
                luot += rd.randint(50, 190)
        if chan:
            them(luc + timedelta(seconds=rd.randint(giay // 3, giay - 30)), may_id, "blocked_domain" if "." in chan else "blocked_app", chan)
        if cong_them and not da_xin and da_dung + giay > (han_goc - 8) * 60:
            da_xin = True
            xin = luc + timedelta(seconds=max(20, (han_goc - 8) * 60 - da_dung))
            them(xin, may_id, "unlock_request")
            them(xin + timedelta(seconds=rd.randint(70, 170)), may_id, "override_granted", giay=cong_them * 60)
        for moc in (10, 5, 1):
            thieu = (han - moc) * 60 - da_dung
            if moc not in da_canh_bao and 0 <= thieu <= giay:
                da_canh_bao.add(moc)
                them(luc + timedelta(seconds=thieu), may_id, "quota_warning")
        luc += timedelta(seconds=giay)
        da_dung += giay
        them(luc, may_id, "app_stop", app, giay)
        if i < len(nghi):
            luc += timedelta(seconds=nghi[i])
    if ti_le == 1:
        them(luc, may_id, "locked")
    return ds


def tao(ngay=None):
    """Trả về toàn bộ dữ liệu giả, tính lùi từ ngày được đưa vào (mặc định là hôm nay)."""
    nay = bay_gio(ngay)
    luc = lambda lui, gio, phut=0: datetime.combine(nay.date() - timedelta(days=lui), time(gio, phut), GIO_VN).isoformat()
    luat_an, luat_binh = _luat(1, 1, 4, 90, 120), _luat(2, 2, 7, 90, 150)

    events = []
    #            6 ngày trước ................ hôm qua   (tỉ lệ dùng, phút được cộng thêm)
    an = [(.6, 0), (1, 0), (.8, 0), (0, 0), (.9, 15), (.7, 0)]
    binh = [(1, 0), (.7, 0), (.5, 0), (1, 15), (.9, 0), (1, 0)]
    for luat, may, tuan, con_lai in ((luat_an, [1], an, 25), (luat_binh, [2, 3], binh, 40)):
        han = luat["quota_weekend"] if nay.weekday() >= 5 else luat["quota_weekday"]
        for i, (ti_le, them_phut) in enumerate(tuan + [((han - con_lai) / han, 0)]):
            events += _mot_ngay(nay.date() - timedelta(days=6 - i), nay, luat, may, ti_le, them_phut)
    luat_binh["domains"].append({"domain": "kimdong.com.vn", "action": "block"})
    events.append({"ts": luc(0, 18, 50), "device_id": 2, "child_id": 2, "type": "blocked_domain",
                   "subject": "kimdong.com.vn", "duration_sec": 0, "policy_id": 2})
    events.sort(key=lambda e: e["ts"])
    xin, cho = ({e["child_id"]: e["ts"] for e in events if e["type"] == loai} for loai in ("unlock_request", "override_granted"))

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
            yeu_cau(1, 1, 1, "more_time", 30, "", "Con chưa làm xong bài VioEdu.", xin[1],
                    "approved", 15, "Mẹ cho 15 phút, xong thì nghỉ mắt nhé.", cho[1]),
            yeu_cau(2, 2, 3, "more_time", 15, "", "Con xem nốt đoạn cuối.", xin[2],
                    "approved", 15, "", cho[2]),
            yeu_cau(3, 2, 2, "more_time", 30, "", "Con chơi thêm một ván.", luc(1, 19, 40),
                    "denied", None, "Muộn rồi, mai con chơi tiếp nhé.", luc(1, 19, 48)),
            yeu_cau(4, 2, 2, "wrong_block", None, "friv.com", "Bạn con bảo trang này vui.", luc(4, 18, 10),
                    "denied", None, "Trang này mẹ chưa biết. Tối mẹ con mình cùng xem.", luc(4, 20, 5)),
            yeu_cau(5, 1, 1, "more_time", 15, "", "Con vẽ gần xong bức tranh tặng bà.", luc(0, 19, 21)),
            yeu_cau(6, 2, 2, "wrong_block", None, "kimdong.com.vn", "Con cần tìm truyện cho bài tập đọc.",
                    luc(0, 18, 52)),
        ],
        "always_allowed": mac_dinh.LUON_MO,
        "enrollments": [],  # mã ghép đôi: {code, child_id, expires_at}
        "admin_log": [
            {"id": 1, "ts": luc(6, 9, 30), "actor_id": 4, "ip": "192.168.1.5", "account_id": 6, "action": "lock"},
        ],
        "audit": [
            nhat_ky(1, 1, "quota_weekday", "60", "90", luc(5, 20, 15)),
            nhat_ky(2, 2, "domains", "", "chặn friv.com", luc(5, 20, 18)),
            nhat_ky(3, 2, "schedule", "ngày thường 17:00-21:00", "ngày thường 17:00-20:30", luc(4, 21, 2), "192.168.1.35"),
            nhat_ky(4, 2, "command", "", "cộng 15 phút", cho[2]),
            nhat_ky(5, 1, "command", "", "cộng 15 phút", cho[1]),
            nhat_ky(6, 2, "quota_weekend", "120", "150", luc(1, 21, 10)),
        ],
    }


if __name__ == "__main__":
    d = tao()
    print("DỮ LIỆU GIẢ, bây giờ là", d["now"])
    for ten, ds in d.items():
        if isinstance(ds, list):
            print(f"  {ten}: {len(ds)} dòng, ví dụ {str(ds[-1])[:150]}")
