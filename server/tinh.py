"""Phần tính toán thuần: nhận dữ liệu, trả con số. Không đọc database, không biết gì về web.

Web phụ huynh và web của bé gọi chung các hàm này nên số liệu hai bên luôn giống nhau.
"""

from datetime import datetime, timedelta


def _cua_ngay(events, child_id, ngay, loai):
    return (e for e in events if e["child_id"] == child_id and e["type"] == loai
            and datetime.fromisoformat(e["ts"]).date() == ngay)


def phut_da_dung(events, child_id, ngay):
    return sum(e["duration_sec"] for e in _cua_ngay(events, child_id, ngay, "app_stop")) // 60


def phut_cong_them(events, child_id, ngay):
    return sum(e["duration_sec"] for e in _cua_ngay(events, child_id, ngay, "override_granted")) // 60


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
        return f"{gio} ngày mai"
    thu = ["thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy", "Chủ nhật"][luc.weekday()]
    return f"{thu} {luc.strftime('%d/%m')}, {gio}"
