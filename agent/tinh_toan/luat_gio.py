"""Lúc này máy được dùng không, còn bao lâu, và khi nào phải cảnh báo hay khóa."""

import math
from datetime import timedelta

from server import tinh

MOC_CANH_BAO = (10, 5, 1)  # phút
AN_HAN = 60  # giây cuối TRƯỚC mốc khóa (Q10, AI tạm chọn), nên vẫn khóa đúng mốc


def phan_cong(luat, cong):
    """"+15 phút" thắng luật nào (Q13, AI tạm chọn). `cong` là [(lúc mẹ bấm, số phút)] của hôm nay.

    Trả (máy chắc chắn mở tới lúc nào, giờ nghỉ theo lịch lùi tới lúc nào), có thể là None:
    - Từ lúc mẹ bấm, bé chắc chắn được dùng đủ số phút đó, dù hết hạn mức hay ngoài lịch.
    - Bấm khi sắp tới giờ nghỉ thì giờ nghỉ cũng lùi lại đủ số phút đó. Bấm từ sớm thì giờ nghỉ giữ nguyên.
    Số phút cộng cũng nằm trong hạn mức ngày, giống con số trên web. Bấm nhiều lần thì cộng nối tiếp.
    """
    chac_chan = lich_den = None
    for luc, phut in sorted(cong):
        dai = timedelta(minutes=phut)
        chac_chan = max(chac_chan or luc, luc) + dai
        nghi = tinh.moc_doi_lich(luat, luc) if tinh.duoc_dung_theo_lich(luat, luc) else luc
        if nghi and nghi - luc <= dai:
            lich_den = max(lich_den or nghi, nghi) + dai
    return chac_chan, lich_den


def tinh_trang(luat, nay, da_dung_giay, cong=(), khoa=False, nghi_den=None):
    """`nay` là giờ tin cậy, `cong` là các lần được cộng giờ trong hôm nay, `khoa` là mẹ đang bấm Khóa ngay, `nghi_den` là lúc hết tạm nghỉ (Q38).

    Trả {trang_thai: mo | khoa | ngoai_lich | het_gio, con_lai: giây tới lúc khóa, vi: han_muc | lich | None}.
    """
    if nghi_den and nay < nghi_den:  # hết tạm nghỉ mà lúc đó không được dùng thì máy khóa, nên vẫn phải đếm lùi để báo trước
        qua_ngay = nghi_den.date() != nay.date()
        sau = tinh_trang(luat, nghi_den, 0 if qua_ngay else da_dung_giay, () if qua_ngay else cong, khoa)
        return {"trang_thai": "mo", "con_lai": math.ceil((nghi_den - nay).total_seconds()) + sau["con_lai"], "vi": sau["vi"] or "han_muc"}
    if khoa:  # Khóa ngay thắng tất cả; Mở khóa chỉ gỡ đúng cái này (Q13)
        return {"trang_thai": "khoa", "con_lai": 0, "vi": None}
    giay_toi = lambda moc: (moc - nay).total_seconds()
    con_phut = max(0, (tinh.han_muc(luat, nay.date()) + sum(p for _, p in cong)) * 60 - da_dung_giay)
    chac_chan, lich_den = phan_cong(luat, cong)

    trong_lich = tinh.duoc_dung_theo_lich(luat, nay)
    nghi = tinh.moc_doi_lich(luat, nay) if trong_lich else nay  # None: lịch cho dùng suốt tuần
    if nghi and lich_den and lich_den > nghi:
        nghi = lich_den
    toi_nghi = giay_toi(nghi) if nghi else float("inf")

    con_lai, vi = (con_phut, "han_muc") if con_phut < toi_nghi else (toi_nghi, "lich")
    if chac_chan and giay_toi(chac_chan) > con_lai:
        con_lai, vi = giay_toi(chac_chan), "han_muc" if tinh.duoc_dung_theo_lich(luat, chac_chan) else "lich"
    # Phút cộng chỉ tính trong ngày: qua 0 giờ mà lịch không cho dùng thì máy khóa, nên phải báo đúng giờ đó.
    nua_dem = nay.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    if giay_toi(nua_dem) < con_lai and not tinh.duoc_dung_theo_lich(luat, nua_dem):
        con_lai, vi = giay_toi(nua_dem), "lich"
    if con_lai > 0:
        return {"trang_thai": "mo", "con_lai": math.ceil(con_lai), "vi": vi}  # cắt phần lẻ thì giờ khóa 20:30 hiện thành 20:29
    return {"trang_thai": "het_gio" if toi_nghi > 0 else "ngoai_lich", "con_lai": 0, "vi": "han_muc" if toi_nghi > 0 else "lich"}


def tom_tat(luat, nay, da_dung_giay, cong=(), khoa=False, nghi_den=None):
    """Những con số mà cửa sổ trên máy bé cần, tính bằng phút. Dùng chung một cách tính với lúc khóa máy."""
    # Đang Khóa ngay thì số phút vẫn là số bé có sau khi mẹ bấm Mở khóa
    t, trang_thai = tinh_trang(luat, nay, da_dung_giay, cong), tinh_trang(luat, nay, da_dung_giay, cong, khoa, nghi_den)["trang_thai"]
    them = sum(p for _, p in cong)
    tong, dung = tinh.han_muc(luat, nay.date()) + them, da_dung_giay // 60
    con, moc = max(0, tong - dung), tinh.moc_doi_lich(luat, nay)
    if t["trang_thai"] == "mo":
        phut = -(-t["con_lai"] // 60)
        if t["vi"] == "lich":
            con, moc = max(con, phut), nay + timedelta(seconds=t["con_lai"])
        else:
            con = phut
    khung, dau = [], None
    for i, o in enumerate(luat["schedule"][nay.weekday()] + "0"):
        if o == "1" and dau is None:
            dau = i
        elif o == "0" and dau is not None:
            khung.append((dau * 30, i * 30))
            dau = None
    return {"trang_thai": trang_thai, "da_dung": dung, "tong": tong, "cong_them": them, "con_lai": con, "moc_lich": moc, "khung": khung,
            "nghi_den": nghi_den if nghi_den and nay < nghi_den else None}


class BaoGio:
    """Nhớ đã báo gì để mỗi mốc chỉ báo một lần. Gọi mỗi giây với kết quả của `tinh_trang`."""

    def __init__(self):
        self.da_bao, self.trang_thai = set(), None

    def buoc(self, t):
        """Trả việc cần làm: ("khoa", trạng thái) | ("mo",) | ("canh_bao", mốc, số phút thật còn lại) | None.

        Cửa sổ phải ghi số phút thật: đăng nhập lúc chỉ còn 3 phút thì mốc là 5, nhưng nói "còn 5 phút" là nói sai với bé.

        Mốc 1 phút cũng là lúc bắt đầu ân hạn 60 giây: khay hiện cửa sổ đếm ngược thay cho cửa sổ cảnh báo.
        """
        cu, self.trang_thai = self.trang_thai, t["trang_thai"]
        if t["trang_thai"] != "mo":
            self.da_bao.clear()
            return ("khoa", t["trang_thai"]) if t["trang_thai"] != cu else None
        self.da_bao = {m for m in self.da_bao if t["con_lai"] <= m * 60}  # được cộng giờ thì các mốc báo lại từ đầu
        toi = [m for m in MOC_CANH_BAO if t["con_lai"] <= m * 60]
        if toi and min(toi) not in self.da_bao:
            self.da_bao.update(toi)  # nhảy qua nhiều mốc cùng lúc thì chỉ báo mốc gần nhất
            return ("canh_bao", min(toi), -(-t["con_lai"] // 60))
        return ("mo",) if cu not in (None, "mo") else None
