"""Phần tính toán thuần: nhận dữ liệu, trả con số. Không đọc database, không biết gì về web.

Web phụ huynh và web của bé gọi chung các hàm này nên số liệu hai bên luôn giống nhau.
"""

import csv
import io
from datetime import datetime, timedelta, timezone

# Việt Nam không đổi giờ theo mùa, nên dùng độ lệch cố định, khỏi cần cài dữ liệu múi giờ trên Windows.
GIO_VN = timezone(timedelta(hours=7))


def _cua_ngay(events, child_id, ngay, loai):
    return (e for e in events if e["child_id"] == child_id and e["type"] == loai
            and datetime.fromisoformat(e["ts"]).date() == ngay)


def giay_cua_ngay(events, child_id, ngay, loai):
    return sum(e["duration_sec"] for e in _cua_ngay(events, child_id, ngay, loai))


def phut_da_dung(events, child_id, ngay):
    return giay_cua_ngay(events, child_id, ngay, "app_stop") // 60


def phut_cong_them(events, child_id, ngay):
    return giay_cua_ngay(events, child_id, ngay, "override_granted") // 60


def tru_lan_bot(ds):
    """[(lúc, số phút)] các lần cộng và bớt giờ trong ngày. Lần bớt (số âm) trừ vào lần cộng gần nhất trước đó, để giờ nghỉ đã lùi cũng quay lại.

    Bớt nhiều hơn số đã cộng thì phần dư giữ số âm, trừ vào hạn mức ngày. Tổng số phút không đổi."""
    ra = []
    for luc, phut in ds:
        while phut < 0 and ra and ra[-1][1] > 0:
            truoc, cong = ra.pop()
            phut += cong
            if phut > 0:
                ra.append((truoc, phut))
                phut = 0
        if phut:
            ra.append((luc, phut))
    return ra


def han_muc(luat, ngay):
    return luat["quota_weekend"] if ngay.weekday() >= 5 else luat["quota_weekday"]


def duoc_dung_theo_lich(luat, luc):
    return luat["schedule"][luc.weekday()][luc.hour * 2 + luc.minute // 30] == "1"


def moc_doi_lich(luat, luc):
    """Lúc gần nhất mà lịch đổi từ cho phép sang khóa hoặc ngược lại. Lịch không đổi suốt tuần thì trả None."""
    dang = duoc_dung_theo_lich(luat, luc)
    moc = luc.replace(minute=luc.minute // 30 * 30, second=0, microsecond=0)
    for _ in range(7 * 48):
        moc += timedelta(minutes=30)
        if duoc_dung_theo_lich(luat, moc) != dang:
            return moc
    return None


def chu_phut(phut):
    gio, le = divmod(int(phut), 60)
    if not gio:
        return f"{le} phút"
    return f"{gio} giờ {le} phút" if le else f"{gio} giờ"


THU = ["thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy", "Chủ nhật"]


def dang_xin(ds, luc):
    """Yêu cầu xin giờ gửi cùng ngày với `luc` mà ba mẹ chưa trả lời. Cái từ hôm trước thì không cản bé xin tiếp."""
    return next((y for y in ds if y["kind"] == "more_time" and y["status"] == "pending" and y["created_at"][:10] == luc[:10]), None)


def chu_ngay(luc, nay):
    """19:21 | hôm qua, 19:40 | thứ Hai 21/12, 17:25"""
    luc = datetime.fromisoformat(luc) if isinstance(luc, str) else luc
    gio = luc.strftime("%H:%M")
    lech = (nay.date() - luc.date()).days
    if lech == 0:
        return gio
    if lech == 1:
        return f"hôm qua, {gio}"
    if lech == -1:
        return "nửa đêm nay" if gio == "00:00" else f"{gio} ngày mai"
    return f"{THU[luc.weekday()]} {luc.strftime('%d/%m')}, {gio}"


def chu_gon(phut):
    """Dạng ngắn để ghi trên cột biểu đồ: 45p, 1h05."""
    return f"{phut // 60}h{phut % 60:02d}" if phut >= 60 else f"{phut}p"


# ---------- báo cáo ----------
def theo_ngay(events, luat, child_id, nay, so_ngay=7):
    """Số phút của từng ngày, ngày cũ đứng trước. `han` là hạn mức đang đặt, chưa tính phút cộng thêm."""
    ds = []
    for lui in range(so_ngay - 1, -1, -1):
        ngay = nay.date() - timedelta(days=lui)
        ds.append({"ngay": ngay, "phut": phut_da_dung(events, child_id, ngay), "han": han_muc(luat, ngay)})
    return ds


def theo_gio(events, child_id, ngay):
    """Số phút dùng trong từng giờ của một ngày. Lượt dùng vắt qua hai giờ thì chia cho đúng giờ."""
    giay = [0] * 24
    for e in _cua_ngay(events, child_id, ngay, "app_stop"):
        cuoi = datetime.fromisoformat(e["ts"])
        dau = cuoi - timedelta(seconds=e["duration_sec"])
        while dau < cuoi:
            het_gio = dau.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
            toi = min(cuoi, het_gio)
            if dau.date() == ngay:
                giay[dau.hour] += (toi - dau).total_seconds()
            dau = toi
    return [round(g / 60) for g in giay]


def khung_gio(gio, it_nhat=6):
    """Đoạn giờ cần vẽ: từ giờ đầu tới giờ cuối có dùng, nới ra cho đủ `it_nhat` cột."""
    co = [i for i, p in enumerate(gio) if p] or [17]
    dau, cuoi = co[0], co[-1] + 1
    while cuoi - dau < it_nhat:
        dau, cuoi = max(0, dau - 1), min(24, cuoi + 1)
    return range(dau, cuoi)


def dem(events, child_id, tu, den, loai, theo="luot", toi_da=10):
    """Bảng xếp hạng `subject` của các sự kiện thuộc `loai`, theo số lượt hoặc theo thời lượng (phút)."""
    tong = {}
    for e in events:
        if e["child_id"] == child_id and e["type"] in loai and tu <= datetime.fromisoformat(e["ts"]).date() <= den:
            tong[e["subject"]] = tong.get(e["subject"], 0) + (e["duration_sec"] if theo == "phut" else 1)
    xep = sorted(tong.items(), key=lambda x: (-x[1], x[0]))[:toi_da]
    return [(ten, so // 60 if theo == "phut" else so) for ten, so in xep]


KIEU_DONG = {"app_stop": "app", "domain_query": "web", "blocked_app": "chan", "blocked_domain": "chan", "locked": "khoa", "override_granted": "cong"}


def dong_thoi_gian(events, child_id, ngay, bo=lambda loai, ten: False):
    """Việc trong một ngày, mới nhất đứng trước. Gộp các lượt sát nhau của cùng một thứ: ứng dụng cách dưới 2 phút, trang web dưới 10 phút.

    `events` xếp theo giờ. `bo(loại, tên)` là True thì bỏ qua, dùng cho màn hình Windows và những trang máy tự gọi."""
    ds, cuoi = [], {}
    for e in events:
        kieu, den = KIEU_DONG.get(e["type"]), datetime.fromisoformat(e["ts"])
        if not kieu or e["child_id"] != child_id or den.date() != ngay or bo(e["type"], e["subject"]):
            continue
        tu, khoa = den - timedelta(seconds=e["duration_sec"]) if kieu == "app" else den, (kieu, e["subject"])
        x = cuoi.get(khoa)
        if x and kieu != "cong" and tu - x["den"] <= timedelta(minutes=2 if kieu == "app" else 10):
            x["den"], x["giay"] = den, x["giay"] + e["duration_sec"]
        else:
            cuoi[khoa] = x = {"kieu": kieu, "ten": e["subject"], "tu": tu, "den": den, "giay": e["duration_sec"], "la_web": e["type"] in ("domain_query", "blocked_domain")}
            ds.append(x)
    return sorted((x for x in ds if x["kieu"] != "app" or x["giay"] >= 10), key=lambda x: x["tu"], reverse=True)  # lướt qua dưới 10 giây thì thôi


def dang_dung(events, may, bo):
    """(ứng dụng đang mở, trang gần nhất, lúc mở trang) của một máy, theo lần liên lạc cuối. Máy gửi phần đang đếm dở ở mỗi nhịp tim nên trễ tối đa một phút."""
    moc = datetime.fromisoformat(may["last_seen"])
    app = trang = luc = None
    for e in events:
        if e["device_id"] != may["id"] or bo(e["type"], e["subject"]):
            continue
        cach = moc - datetime.fromisoformat(e["ts"])
        if e["type"] == "app_stop":
            app = e["subject"] if cach <= timedelta(minutes=2) else None
        elif e["type"] == "domain_query" and cach <= timedelta(minutes=5):
            trang, luc = e["subject"], e["ts"]
    return app, trang, luc


def _o_csv(v):
    """Excel coi ô bắt đầu bằng = + - @ là công thức. Tên ứng dụng do máy của bé gửi lên, nên thêm dấu nháy để nó chỉ là chữ."""
    return "'" + v if isinstance(v, str) and v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def bao_cao_csv(b, nay):
    """Báo cáo tuần thành một bảng, mỗi dòng một số liệu, để Excel lọc và cộng được. `b` là kết quả của kho.bao_cao."""
    tuan = b["tuan"]
    dong = [("Mục", "Tên", "Nhóm", "Ngày", "Số", "Đơn vị"),
            ("Báo cáo", b["con"]["name"], "", f"{tuan[0]['ngay']:%d/%m/%Y} đến {tuan[-1]['ngay']:%d/%m/%Y}", "", f"xuất lúc {nay:%H:%M %d/%m/%Y}")]
    for t in tuan:
        dong += [("Đã dùng", THU[t["ngay"].weekday()], "", f"{t['ngay']:%d/%m/%Y}", t["phut"], "phút"),
                 ("Hạn mức", THU[t["ngay"].weekday()], "", f"{t['ngay']:%d/%m/%Y}", t["han"], "phút")]
    dong += [("Tổng 7 ngày", "", "", "", b["tong"], "phút"), ("Trung bình một ngày", "", "", "", b["trung_binh"], "phút")]
    dong += [("Ứng dụng dùng nhiều", ten, TEN_NHOM[ma], "", phut, "phút") for ten, phut, ma in b["ung_dung"]]
    dong += [("Windows và OGK", "", "", "", b["he_thong"], "phút")]
    dong += [("Trang web vào nhiều", ten, "", "", so, "lượt") for ten, so in b["ten_mien"]]
    dong += [("Windows và trình duyệt tự gọi", "", "", "", b["mien_nen"], "lượt")]
    dong += [("Bị chặn nhiều", ten, "", "", so, "lượt") for ten, so in b["bi_chan"]]
    dong += [("Tổng số lần bị chặn", "", "", "", b["so_lan_chan"], "lượt"),
             ("Trình duyệt tự thử đi vòng, bị chặn", "", "", "", b["chan_nen"], "lượt"), ("Yêu cầu của con", "", "", "", b["so_yeu_cau"], "yêu cầu")]
    tep = io.StringIO()
    csv.writer(tep).writerows([_o_csv(o) for o in d] for d in dong)
    return tep.getvalue()


# ---------- lịch 7x48 ----------
def chu_moc(o):
    return f"{o // 2:02d}:{'30' if o % 2 else '00'}"


def chu_lich(chuoi):
    """Đổi chuỗi 48 ký tự 0/1 thành chữ: '17:00–20:30'."""
    khoang, dau = [], None
    for i, c in enumerate(chuoi + "0"):
        if c == "1" and dau is None:
            dau = i
        elif c == "0" and dau is not None:
            khoang.append(f"{chu_moc(dau)}–{chu_moc(i)}")
            dau = None
    if khoang == ["00:00–24:00"]:
        return "cả ngày"
    return ", ".join(khoang) or "khóa cả ngày"


# ---------- nhật ký, viết cho người đọc ----------
TEN_NHOM = {
    "giao_duc": "Giáo dục", "giai_tri": "Giải trí", "mang_xa_hoi": "Mạng xã hội", "tro_choi": "Trò chơi",
    "khong_phu_hop": "Không phù hợp lứa tuổi", "chua_phan_loai": "Chưa phân loại",
}
TEN_MUC = {
    "quota_weekday": "Hạn mức ngày thường", "quota_weekend": "Hạn mức cuối tuần", "schedule": "Lịch tuần",
    "domains": "Trang web", "apps": "Ứng dụng", "categories": "Nhóm nội dung", "limits": "Giới hạn theo nhóm", "command": "Lệnh ngay", "task": "Nhiệm vụ",
    "child": "Tài khoản của con", "device": "Máy của con", "data": "Dữ liệu", "recovery": "Mã khôi phục", "totp": "Xác thực hai bước", "eye_break": "Nhắc nghỉ mắt",
    "clock": "Đồng hồ máy của con", "tray": "Biểu tượng khay", "uninstall": "Gỡ cài đặt OGK",  # do máy của con báo lên (Q9)
}


GIOI_HAN_NHOM = (15, 30, 45, 60, 90, 120)  # phút một ngày, phụ huynh chọn một trong các mức này


def gio_nhom(luat, giay):
    """Giờ riêng của từng nhóm hôm nay: [{ma, ten, da_dung, gioi_han, con}], tính bằng phút. `giay` là {nhóm: số giây đã dùng}.

    `luat["limits"]` là {nhóm: số phút}. Nhóm không có trong đó thì không giới hạn; nhóm đang bị chặn thì không cần đếm.
    """
    ds = []
    for ma, ten in TEN_NHOM.items():
        han = luat.get("limits", {}).get(ma)
        if han is not None and luat["categories"].get(ma) == "allow":
            dung = int(giay.get(ma, 0) // 60)
            ds.append({"ma": ma, "ten": ten, "da_dung": dung, "gioi_han": han, "con": max(0, han - dung)})
    return ds


def giay_nhom(events, luat, child_id, ngay):
    """{nhóm: số giây} đã dùng trong ngày, cộng từ các đoạn dùng ứng dụng."""
    nhom, tong = {a["name"]: a["category"] for a in luat["apps"]}, {}
    for e in _cua_ngay(events, child_id, ngay, "app_stop"):
        ma = nhom.get(e["subject"], "chua_phan_loai")
        tong[ma] = tong.get(ma, 0) + e["duration_sec"]
    return tong


def ap_gioi_han(luat, giay):
    """Luật kèm `het_gio`: {nhóm: giới hạn} của các nhóm đã hết giờ hôm nay. Ứng dụng và trang của các nhóm này bị chặn tới hết ngày."""
    return {**luat, "het_gio": {n["ma"]: n["gioi_han"] for n in gio_nhom(luat, giay) if not n["con"]}}


def ly_do_het_gio(luat, ma):
    phut = luat.get("het_gio", {}).get(ma)
    return phut and f"đã hết {chu_phut(phut)} {TEN_NHOM[ma]} hôm nay"


def ly_do_chan(luat, ten):
    """Vì sao một ứng dụng hay tên miền đang bị chặn (NT4). Không còn bị chặn thì trả None."""
    app = next((a for a in luat["apps"] if a["name"] == ten and a["action"] == "block"), None)
    if app:
        nhom = app["category"]
        return f"thuộc nhóm {TEN_NHOM[nhom]}" if luat["categories"][nhom] == "block" else "ba mẹ chặn riêng ứng dụng này"
    if any(ten == d["domain"] or ten.endswith("." + d["domain"]) for d in luat["domains"] if d["action"] == "block"):
        return "ba mẹ chặn riêng trang này"
    return next((ly_do_het_gio(luat, a["category"]) for a in luat["apps"] if a["name"] == ten), None)


def chu_nhat_ky(dong):
    """Trả (tên mục, giá trị cũ, giá trị mới) bằng chữ dễ đọc."""
    if dong["field"] == "command":  # "Cộng 15 phút", "Khóa ngay": bản thân lệnh đã đủ nghĩa
        return dong["new"][:1].upper() + dong["new"][1:], "", ""
    doi = (lambda v: chu_phut(v) if v else "") if dong["field"].startswith("quota_") else (lambda v: v)
    return TEN_MUC.get(dong["field"], dong["field"]), doi(dong["old"]), doi(dong["new"])
