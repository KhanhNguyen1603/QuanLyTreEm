"""Chữ và số cho các cửa sổ trên máy bé. Không đụng tới cửa sổ hay Windows nên test riêng được.

`t` là tình trạng do dịch vụ đưa sang (bản xem thử: nguon_gia.py):
    ten, hinh, ten_ph   tên bé, con vật, tên phụ huynh
    da_dung, tong, con_lai, cong_them   phút, tính cho hôm nay
    trang_thai          mo | khoa | ngoai_lich | het_gio
    bay_gio, moc_lich   datetime; moc_lich là lúc lịch đổi giữa mở và khóa, có thể None
    khung               giờ mở máy hôm nay, [(phút đầu, phút cuối)] tính từ 0h
    nghi_den            lúc hết tạm nghỉ (chữ ISO) hoặc None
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
    if t.get("nghi_den"):
        return f"Đang tạm nghỉ tới {t['nghi_den'][11:16]}.", f"{t['ten_ph']} cho em dùng tự do tới lúc đó, không tính giờ."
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
    dau = f"tạm nghỉ tới {t['nghi_den'][11:16]}" if t.get("nghi_den") else {"khoa": "đang khóa", "ngoai_lich": "giờ nghỉ máy", "het_gio": "hết giờ hôm nay"}.get(t["trang_thai"], f"còn {chu_phut(t['con_lai'])}")  # cùng số với web
    return f"OGK: {t['ten']} {dau}" + ("" if t["co_mang"] or not t.get("da_ghep", True) else " (mất mạng)")


# ---------- xin thêm giờ, báo chặn nhầm ----------
SO_PHUT = (15, 30, 45, 60)
LY_DO = ["Em chưa xong bài", "Em đang làm dở", "Em muốn xem nốt"]  # giống trang web của bé
KHAC = "Lý do khác"


def da_gui(ket_qua, ten_ph):
    """(câu chính, câu phụ) sau khi bấm gửi. Mất mạng thì không được nói là đã gửi (G4)."""
    if ket_qua == "luu":
        return "Đã lưu, sẽ gửi khi có mạng", f"{ten_ph} chưa nhận được. Có mạng là OGK gửi ngay."
    return f"Đã gửi cho {ten_ph}", "Có câu trả lời thì OGK báo em."


def tra_loi(y, ten_ph):
    """(câu chính, câu phụ) khi ba mẹ trả lời. Lời nhắn của ba mẹ được đưa nguyên văn."""
    if y["loai"] == "more_time":
        chinh = f"Em được thêm {y['phut']} phút!" if y["dong_y"] else f"{ten_ph} chưa thêm giờ được"
    else:
        chinh = f"{ten_ph} đã mở {y['ten']}" if y["dong_y"] else f"{ten_ph} vẫn chặn {y['ten']}"
    return chinh, f"{ten_ph}: {y['loi_nhan']}" if y["loi_nhan"] else f"{ten_ph} đã đọc lý do của em."


# ---------- cảnh báo ----------
def canh_bao(phut, vi_lich):
    chinh = "Còn 1 phút thôi!" if phut == 1 else f"Còn {phut} phút nữa"
    vi = "Sắp tới giờ nghỉ máy." if vi_lich else "Sắp hết giờ hôm nay."
    return chinh, f"{vi} " + ("Em lưu bài ngay nhé." if phut <= 5 else "Em làm nốt nhé.")


def canh_bao_nhom(nhom, phut):
    return f"{nhom} còn {phut} phút", "Hết giờ thì nhóm này nghỉ tới hết ngày. Em làm nốt nhé."


def nhac_chan(ten, ly_do, ten_ph):
    """Bé mở lại trang vừa bị chặn: vẫn phải nói lý do và ai đặt luật (NT4)."""
    return "Trang này vẫn bị chặn", f"{ten}. {ly_do[0].upper() + ly_do[1:]}. Người đặt luật: {ten_ph}."


# ---------- ghi nhận gì về em (NT1, NT2): viết cho học sinh cấp 1 ----------
CO_GHI = ["Tên ứng dụng và em dùng bao lâu", "Tên trang web, không ghi em xem gì", "Thứ bị chặn và lần em xin thêm giờ",
          "Lúc nào em dùng, lúc nào máy khóa", "Tin nhắn, ảnh, giọng nói em tự gửi ba mẹ"]
KHONG_GHI = ["Đọc tin nhắn ở chỗ khác hay bài của em", "Chụp màn hình, ghi phím em gõ", "Gửi cho công ty nào khác"]

# ---------- ghép đôi ----------
CHU_MA = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # giống bảng chữ của server


def sach_ma(chu):
    """Chỉ giữ chữ và số có trong mã, để dán cả dấu gạch hay khoảng trắng cũng được."""
    return "".join(k for k in chu.upper() if k in CHU_MA)[:8]
