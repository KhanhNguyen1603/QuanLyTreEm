"""Luật mặc định cho trẻ 6-11 tuổi và danh sách luôn mở (NT6)."""

# Sinh viên duyệt danh sách này (Q17). Tính cả tên miền con, ví dụ trang của trường nằm dưới hcm.edu.vn.
LUON_MO = [
    {"name": "Tổng đài bảo vệ trẻ em 111", "domain": "tongdai111.vn"},
    {"name": "Bộ Công an (113)", "domain": "bocongan.gov.vn"},
    {"name": "Cảnh sát chữa cháy và cứu nạn (114)", "domain": "canhsatpccc.gov.vn"},
    {"name": "Cấp cứu 115 TP.HCM", "domain": "115.org.vn"},
    {"name": "Cấp cứu 115 TP.HCM, trang của Sở Y tế", "domain": "ttcapcuu115.medinet.gov.vn"},
    {"name": "Bộ Giáo dục và Đào tạo", "domain": "moet.gov.vn"},
    {"name": "Sở Giáo dục và Đào tạo Hà Nội", "domain": "hanoi.edu.vn"},
    {"name": "Ngành Giáo dục TP.HCM", "domain": "hcm.edu.vn"},
    {"name": "Mạng giáo dục vnEdu", "domain": "vnedu.vn"},
]

NHOM = {"giao_duc": "allow", "giai_tri": "allow", "tro_choi": "allow", "mang_xa_hoi": "block",
        "khong_phu_hop": "block", "chua_phan_loai": None}  # None: chờ sinh viên chốt Q11

HAN_THUONG, HAN_CUOI_TUAN = 60, 90  # phút một ngày
MUI_GIO = "Asia/Ho_Chi_Minh"


def lich(*khoang):
    """Đổi các khoảng giờ cho phép thành chuỗi 48 ký tự, mỗi ký tự là 30 phút: 1 là cho dùng."""
    o = ["0"] * 48
    for dau, cuoi in khoang:
        for i in range(int(dau * 2), int(cuoi * 2)):
            o[i] = "1"
    return "".join(o)


LICH = [lich((17, 20.5))] * 5 + [lich((8, 11), (14, 20.5))] * 2  # thứ Hai đứng đầu

# Nhóm của vài ứng dụng hay gặp, theo tên tệp. Tên lạ thì "chưa phân loại". Danh sách này do AI xếp, chưa có người rà.
NHOM_APP = {tep + ".exe": nhom for nhom, ds in {
    "giao_duc": "winword excel powerpnt onenote soffice scratch gcompris calculatorapp calc code geogebra notepad wordpad acrobat acrord32",
    "giai_tri": "vlc wmplayer mspaint tuxpaint spotify photos itunes netflix",
    "tro_choi": "minecraft minecraftlauncher robloxplayerbeta robloxplayerlauncher robloxstudiobeta steam steamwebhelper epicgameslauncher "
                "leagueclient riotclientservices valorant fifa solitaire osu genshinimpact freefire playtogether",
    "mang_xa_hoi": "discord zalo telegram whatsapp messenger skype viber tiktok instagram facebook",
}.items() for tep in ds.split()}


def nhom_app(exe):
    return NHOM_APP.get(exe.lower(), "chua_phan_loai")
