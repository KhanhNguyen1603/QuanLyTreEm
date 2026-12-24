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
    "giao_duc": "zoom ms-teams chrome msedge firefox opera brave coccoc winword excel powerpnt onenote soffice scratch gcompris calculatorapp calc code geogebra notepad wordpad acrobat acrord32",
    "giai_tri": "vlc wmplayer mspaint tuxpaint spotify photos itunes netflix",
    "tro_choi": "minecraft minecraftlauncher robloxplayerbeta robloxplayerlauncher robloxstudiobeta steam steamwebhelper epicgameslauncher "
                "leagueclient riotclientservices valorant fifa solitaire chess osu genshinimpact freefire playtogether",
    "mang_xa_hoi": "discord zalo telegram whatsapp messenger skype viber tiktok instagram facebook",
}.items() for tep in ds.split()}


# Phần của Windows và của OGK, theo tên hiện ra. Giờ vẫn tính vào tổng, chỉ gộp thành một dòng để báo cáo dễ đọc.
TEN_HE_THONG = {t.lower() for t in (
    "Windows", "Windows Explorer", "Application Frame Host", "Desktop Window Manager", "Task Manager", "File Picker UI Host", "PickerHost",
    "Windows Shell Experience Host", "Windows Start Experience Host", "Start", "Search", "SearchHost", "LockApp", "LockApp.exe", "Windows Logon User Interface Host",
    "Credential Manager UI Host", "Host Process for Windows Tasks", "Host Process for Windows Services", "Runtime Broker", "Shell Infrastructure Host",
    "COM Surrogate", "Console Window Host", "CTF Loader", "Consent UI for administrative applications", "Pick an app", "Open With", "OGK")}


def la_he_thong(ten):
    return ten.strip().lower() in TEN_HE_THONG


# Logo thật, để trong dashboard/static/hinh/logo (nguồn ghi ở NGUON.md trong đó). Không có logo thì dùng hình của nhóm.
LOGO_APP = {t: logo for logo, ds in {
    "chrome.svg": "google chrome", "edge.png": "microsoft edge", "firefox.svg": "firefox", "opera.svg": "opera internet browser", "brave.svg": "brave browser",
    "word.svg": "microsoft word|word", "powerpoint.svg": "microsoft powerpoint|powerpoint", "excel.svg": "microsoft excel|excel", "onenote.svg": "microsoft onenote|onenote",
    "paint.png": "paint", "notepad.png": "notepad", "calc.png": "máy tính|calculator|windows calculator", "cmd.png": "cửa sổ lệnh",
    "minecraft.svg": "minecraft|minecraft launcher", "roblox.svg": "roblox|roblox game client", "chess.svg": "cờ vua|chess|gnome chess", "teams.svg": "microsoft teams", "solitaire.svg": "solitaire", "steam.svg": "steam|steam client webhelper",
    "tiktok.svg": "tiktok", "discord.svg": "discord", "messenger.svg": "messenger", "telegram.svg": "telegram|telegram desktop", "instagram.svg": "instagram",
    "vlc.svg": "vlc|vlc media player", "spotify.svg": "spotify", "netflix.svg": "netflix", "zoom.svg": "zoom|zoom meetings|zoom workplace", "scratch.svg": "scratch",
}.items() for t in ds.split("|")}
LOGO_WEB = {t: logo for logo, ds in {
    "google.svg": "google.com google.com.vn", "youtube.svg": "youtube.com youtubekids.com", "tiktok.svg": "tiktok.com", "facebook.svg": "facebook.com", "messenger.svg": "messenger.com",
    "wikipedia.svg": "wikipedia.org", "discord.svg": "discord.com", "instagram.svg": "instagram.com", "telegram.svg": "telegram.org", "roblox.svg": "roblox.com", "minecraft.svg": "minecraft.net",
    "netflix.svg": "netflix.com", "spotify.svg": "spotify.com", "zoom.svg": "zoom.us", "duolingo.svg": "duolingo.com", "steam.svg": "steampowered.com",
}.items() for t in ds.split()}
# Windows và trình duyệt tự gọi các tên này, bé không hề mở. Vẫn ghi và vẫn đếm, chỉ gộp thành một dòng.
MIEN_NEN = set("""microsoft.com windowsupdate.com windows.com windows.net msftconnecttest.com msftncsi.com msedge.net azureedge.net azurefd.net azure.com
    azure.net trafficmanager.net live.com office.com office.net office365.com microsoftonline.com msn.com msauth.net s-microsoft.com skype.com
    akamai.net akamaized.net akamaiedge.net cloudfront.net fastly.net gstatic.com googleapis.com googleusercontent.com gvt1.com gvt2.com ggpht.com
    googlevideo.com ytimg.com doubleclick.net google-analytics.com googletagmanager.com googlesyndication.com clarity.ms digicert.com verisign.com
    lencr.org globalsign.com sectigo.com""".split())


def hinh_app(ten, nhom):
    """Hình của một ứng dụng: logo thật, không có thì hình của nhóm, chưa có nhóm thì None (dùng chữ cái đầu)."""
    logo = LOGO_APP.get(ten.lower())
    return f"logo/{logo}" if logo else None if nhom == "chua_phan_loai" else f"nhom-{nhom}.svg"


def hinh_web(ten, nhom):
    logo = LOGO_WEB.get(ten.lower())
    return f"logo/{logo}" if logo else "web-khac.svg" if nhom == "chua_phan_loai" else f"nhom-{nhom}.svg"


def nhom_app(exe):
    return NHOM_APP.get(exe.lower(), "chua_phan_loai")
