"""Xem thử phần tính toán: chạy nhanh một buổi tối và hỏi vài tên miền. KHÔNG khóa máy, không chặn gì.

    python -m agent.tinh_toan
"""

import sys
from datetime import datetime, timedelta

from agent.tinh_toan.luat_gio import BaoGio, tinh_trang
from agent.tinh_toan.ten_mien import BoLoc, bang_phan_loai
from agent.tinh_toan.thoi_gian import DemGio, DongHoTin
from server import mac_dinh

NOI = {"khoa": "KHÓA MÁY", "mo": "mở lại", "canh_bao": "cảnh báo"}
VI = {"het_gio": "hết hạn mức", "ngoai_lich": "tới giờ nghỉ", "khoa": "mẹ bấm Khóa ngay"}


def buoi_toi(luat, cong_luc_khoa):
    """Bé ngồi máy từ 17:00, chỉnh lùi đồng hồ lúc 17:01, mẹ cộng 15 phút khi máy khóa được 1 phút."""
    dau = datetime.fromisoformat("2026-12-24T17:00:00+07:00")
    dong_ho, dem, bao, cong, khoa_luc = DongHoTin(dau, 0), DemGio(), BaoGio(), [], None
    for giay in range(25 * 60):
        nay = dong_ho.bay_gio(giay)
        gio_windows = nay - timedelta(hours=3) if giay >= 60 else nay
        if chinh := dong_ho.kiem_gio_may(gio_windows, giay):
            print(f"  {nay:%H:%M:%S}  đồng hồ Windows bị chỉnh từ {chinh[0]:%H:%M} về {chinh[1]:%H:%M}: ghi nhật ký, giờ dùng không đổi")
        if cong_luc_khoa and khoa_luc is not None and giay == khoa_luc + 60 and not cong:
            cong.append((nay, 15))
            print(f"  {nay:%H:%M:%S}  mẹ cộng 15 phút")
        t = tinh_trang(luat, nay, dem.da_dung(nay.date()), cong)
        dem.nhip(giay, nay.date(), dang_mo=t["trang_thai"] == "mo")
        viec = bao.buoc(t)
        if viec and viec[0] == "canh_bao":
            print(f"  {nay:%H:%M:%S}  cảnh báo còn {viec[2]} phút" + (", bắt đầu ân hạn 60 giây" if viec[1] == 1 else ""))
        elif viec:
            khoa_luc = giay if viec[0] == "khoa" and khoa_luc is None else khoa_luc
            print(f"  {nay:%H:%M:%S}  {NOI[viec[0]]}" + (f" vì {VI[viec[1]]}" if len(viec) > 1 else "")
                  + f", đã dùng {dem.da_dung(nay.date())} giây")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    luat = {"quota_weekday": 3, "quota_weekend": 3, "schedule": mac_dinh.LICH, "apps": [], "categories": mac_dinh.NHOM,
            "domains": [{"domain": "tro-choi-la.example", "action": "block"}]}
    print("Hạn mức 3 phút:")
    buoi_toi(luat, True)
    print(f"\nLọc tên miền ({len(bang_phan_loai())} mục phân loại):")
    loc = BoLoc(luat, mac_dinh.LUON_MO)
    for ten in ("vi.wikipedia.org", "www.tiktok.com", "a.b.tro-choi-la.example", "www.google.com.vn", "tongdai111.vn",
                "dns.google", "trang-chua-ai-biet.example"):
        k = loc.hoi(ten)
        print(f"  {ten:<28} {'mở ' if k['cho'] else 'CHẶN'}  {k['ly_do'] or ''}" + (f"đổi sang {k['doi_sang']}" if k["doi_sang"] else ""))


if __name__ == "__main__":
    main()
