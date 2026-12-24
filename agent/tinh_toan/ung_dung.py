"""Một chương trình được chạy hay không: nhận diện bằng SHA-256 của tệp trước, tên tệp sau."""

import hashlib
import ntpath

from server.tinh import TEN_NHOM, ly_do_het_gio

# Tắt các tiến trình này là hỏng Windows. Chỉ được tin khi tệp nằm đúng thư mục hệ thống.
HE_THONG = {"smss.exe", "csrss.exe", "wininit.exe", "winlogon.exe", "services.exe", "lsass.exe", "svchost.exe",
            "fontdrvhost.exe", "dwm.exe", "explorer.exe", "sihost.exe", "ctfmon.exe", "taskhostw.exe", "runtimebroker.exe",
            "searchhost.exe", "startmenuexperiencehost.exe", "shellexperiencehost.exe", "logonui.exe", "lockapp.exe",
            "userinit.exe", "conhost.exe", "applicationframehost.exe", "shellhost.exe", "crossdeviceresume.exe", "dllhost.exe", "taskmgr.exe", "utilman.exe", "osk.exe", "narrator.exe", "magnify.exe"}
# Không tin mọi thư mục con của c:/windows: tài khoản thường ghi được vào c:/windows/temp, bé chép game vào đó rồi đổi tên là lách được.
THU_MUC_HE_THONG = {"c:\\windows", "c:\\windows\\system32", "c:\\windows\\syswow64"}


def bam_tep(tep):
    """SHA-256 của nội dung tệp. Đổi tên tệp không làm mã này đổi; sửa một byte thì đổi hẳn."""
    with open(tep, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def la_he_thong(duong_dan):
    thu_muc, ten = ntpath.split(ntpath.normpath(duong_dan).lower())
    return ten in HE_THONG and (thu_muc in THU_MUC_HE_THONG or thu_muc.startswith("c:\\windows\\systemapps\\"))


def xet(luat, duong_dan, bam):
    """{cho, ly_do, ten, nhom, moi_gap, het_gio}. `moi_gap`: chưa có trong danh sách, cần báo ba mẹ biết.

    `het_gio`: bị chặn chỉ vì nhóm đã hết giờ hôm nay (Q29), mai lại mở.
    """
    ten_tep = ntpath.basename(duong_dan)

    def tra(cho, ly_do=None, ten=ten_tep, nhom="chua_phan_loai", moi_gap=False, het_gio=False):
        return {"cho": cho, "ly_do": ly_do, "ten": ten, "nhom": nhom, "moi_gap": moi_gap, "het_gio": het_gio}

    if la_he_thong(duong_dan):
        return tra(True)
    app = next((a for a in luat["apps"] if a["sha256"] == bam), None)
    # Ứng dụng tự cập nhật thì mã băm đổi: còn trùng tên tệp thì vẫn theo luật cũ, và báo ba mẹ có bản mới.
    cung = [] if app else [a for a in luat["apps"] if (a.get("exe") or "").lower() == ten_tep.lower()]
    cung_ten = next((a for a in cung if a["action"] == "block"), cung[0] if cung else None)
    a = app or cung_ten
    if not a:
        return tra(True, moi_gap=True)  # Q14, AI tạm chọn: cho chạy và báo ba mẹ
    nhom = a["category"]
    if a["action"] == "block":
        return tra(False, f"thuộc nhóm {TEN_NHOM[nhom]}" if luat["categories"][nhom] == "block" else "ba mẹ chặn riêng ứng dụng này",
                   a["name"], nhom, app is None)
    if het := ly_do_het_gio(luat, nhom):
        return tra(False, het, a["name"], nhom, app is None, True)
    return tra(True, None, a["name"], nhom, app is None)
