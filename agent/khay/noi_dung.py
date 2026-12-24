"""Chữ và số cho các cửa sổ trên máy bé. Không đụng tới cửa sổ hay Windows nên test riêng được.

`t` là tình trạng do dịch vụ đưa sang (phiên 1: nguon_gia.py):
    ten, hinh, ten_ph   tên bé, con vật, tên phụ huynh
    da_dung, tong, con_lai, cong_them   phút, tính cho hôm nay
    trang_thai          mo | khoa | ngoai_lich | het_gio
    bay_gio, moc_lich   datetime; moc_lich là lúc lịch đổi giữa mở và khóa, có thể None
    khung               giờ mở máy hôm nay, [(phút đầu, phút cuối)] tính từ 0h
    co_mang             False thì cửa sổ báo đang mất mạng
"""

from datetime import timedelta

SAP_HET = 10  # phút


def chu_phut(phut):
    gio, le = divmod(int(phut), 60)
    if not gio:
        return f"{le} phút"
    return f"{gio} giờ {le} phút" if le else f"{gio} giờ"


def luc_khoa(t):
    """Lúc máy sẽ khóa nếu bé dùng liên tục: hết phút hay hết khung giờ, cái nào tới trước. Trả (lúc, vì lịch)."""
    het_phut = t["bay_gio"] + timedelta(minutes=t["con_lai"])
    if t["moc_lich"] and t["moc_lich"] < het_phut:
        return t["moc_lich"], True
    return het_phut, False


def con_dung_duoc(t):
    """Số phút thật sự còn dùng được lúc này, tính cả giờ nghỉ máy theo lịch."""
    return max(0, int((luc_khoa(t)[0] - t["bay_gio"]).total_seconds() // 60)) if t["trang_thai"] == "mo" else 0


def _luc(moc, nay):
    chu = moc.strftime("%H:%M")
    lech = (moc.date() - nay.date()).days
    return chu if not lech else f"{chu} ngày mai" if lech == 1 else f"{chu} ngày {moc.strftime('%d/%m')}"


def loi_noi(t):
    """(câu chính, câu phụ) mà con vật nói."""
    if t["trang_thai"] == "khoa":
        return f"{t['ten_ph']} đang khóa máy.", f"Em hỏi {t['ten_ph']} khi nào mở lại nhé."
    if t["trang_thai"] == "ngoai_lich":
        return "Bây giờ là giờ nghỉ máy.", f"Máy mở lại lúc {_luc(t['moc_lich'], t['bay_gio'])}." if t["moc_lich"] else "Em hỏi ba mẹ nhé."
    if t["trang_thai"] == "het_gio":
        return "Em đã dùng hết giờ hôm nay.", "Mai mình dùng tiếp nhé!"
    luc, vi_lich = luc_khoa(t)
    if con_dung_duoc(t) <= SAP_HET:
        return "Sắp tới giờ nghỉ rồi!", f"Em lưu bài nhé, máy khóa lúc {_luc(luc, t['bay_gio'])}."
    if vi_lich:
        return f"Máy nghỉ lúc {_luc(luc, t['bay_gio'])}.", "Lúc đó máy khóa dù em còn phút."
    return "Em dùng máy vui nhé!", f"Dùng liền một mạch thì hết giờ lúc {_luc(luc, t['bay_gio'])}."


def chu_khay(t):
    """Dòng chữ hiện khi rê chuột lên biểu tượng khay."""
    dau = {"khoa": "đang khóa", "ngoai_lich": "giờ nghỉ máy", "het_gio": "hết giờ hôm nay"}.get(t["trang_thai"], f"còn {chu_phut(t['con_lai'])}")  # cùng số với web
    return f"OGK: {t['ten']} {dau}" + ("" if t["co_mang"] else " (mất mạng)")
