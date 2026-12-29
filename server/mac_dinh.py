"""Luật mặc định cho trẻ 6-11 tuổi và danh sách luôn mở (NT6)."""

import re

from agent.tinh_toan.ten_mien import bang_phan_loai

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
        "khong_phu_hop": "block", "chua_phan_loai": None}  # None: cho qua, có ghi lại (Q11)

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
    "whatsapp.svg": "whatsapp|whatsapp desktop", "skype.svg": "skype", "viber.svg": "viber|rakuten viber", "wechat.svg": "wechat|weixin", "outlook.svg": "microsoft outlook|outlook",
    "epic-games.svg": "epic games launcher|epicgameslauncher", "league-of-legends.svg": "league of legends|league of legends (tm) client", "tlauncher.svg": "tlauncher", "lunar-client.svg": "lunar client",
    "terraria.svg": "terraria", "stardew-valley.svg": "stardew valley", "obs.svg": "obs studio|obs", "photoshop.svg": "adobe photoshop", "krita.svg": "krita", "blender.svg": "blender",
    "gimp.svg": "gimp|gnu image manipulation program", "audacity.svg": "audacity", "vscode.svg": "visual studio code", "github.svg": "github desktop", "godot.svg": "godot engine", "7zip.svg": "7-zip|7-zip file manager",
    "geogebra.svg": "geogebra|geogebra classic", "onedrive.svg": "microsoft onedrive|onedrive", "dropbox.svg": "dropbox", "notion.svg": "notion", "figma.svg": "figma", "trello.svg": "trello",
    "itunes.svg": "itunes", "apple-music.svg": "apple music", "soundcloud.svg": "soundcloud", "teamviewer.svg": "teamviewer", "anydesk.svg": "anydesk",
}.items() for t in ds.split("|")}
LOGO_WEB = {t: logo for logo, ds in {
    "google.svg": "google.com google.com.vn", "youtube.svg": "youtube.com youtubekids.com", "tiktok.svg": "tiktok.com", "facebook.svg": "facebook.com", "messenger.svg": "messenger.com",
    "wikipedia.svg": "wikipedia.org", "discord.svg": "discord.com", "instagram.svg": "instagram.com", "telegram.svg": "telegram.org", "roblox.svg": "roblox.com", "minecraft.svg": "minecraft.net",
    "netflix.svg": "netflix.com", "spotify.svg": "spotify.com", "zoom.svg": "zoom.us", "duolingo.svg": "duolingo.com", "steam.svg": "steampowered.com steamcommunity.com",
    "whatsapp.svg": "whatsapp.com", "viber.svg": "viber.com", "wechat.svg": "wechat.com", "x.svg": "x.com twitter.com", "reddit.svg": "reddit.com", "github.svg": "github.com",
    "epic-games.svg": "epicgames.com", "league-of-legends.svg": "leagueoflegends.com", "geogebra.svg": "geogebra.org", "soundcloud.svg": "soundcloud.com", "vimeo.svg": "vimeo.com",
    "amazon.svg": "amazon.com", "duckduckgo.svg": "duckduckgo.com", "figma.svg": "figma.com", "notion.svg": "notion.so notion.com", "trello.svg": "trello.com", "dropbox.svg": "dropbox.com",
}.items() for t in ds.split()}
# Windows và trình duyệt tự gọi các tên này, bé không hề mở. Vẫn ghi và vẫn đếm, chỉ gộp thành một dòng.
MIEN_NEN = set("""microsoft.com windowsupdate.com windows.com windows.net msftconnecttest.com msftncsi.com msedge.net azureedge.net azurefd.net azure.com
    azure.net trafficmanager.net live.com office.com office.net office365.com microsoftonline.com msn.com msauth.net s-microsoft.com skype.com
    akamai.net akamaized.net akamaiedge.net cloudfront.net fastly.net gstatic.com googleapis.com googleusercontent.com gvt1.com gvt2.com ggpht.com
    googlevideo.com ytimg.com doubleclick.net google-analytics.com googletagmanager.com googlesyndication.com clarity.ms digicert.com verisign.com
    lencr.org globalsign.com sectigo.com""".split())


def hinh_app(ten, nhom):
    """Hình của một ứng dụng: logo thật, không có thì hình của nhóm, chưa có nhóm thì None (dùng chữ cái đầu)."""
    ten = ten.lower().strip()
    logo = LOGO_APP.get(ten) or LOGO_APP.get(re.sub(r"[\s(]+(v?\d[\d.]*|64-bit|32-bit|x64)\)?$", "", ten))  # "Krita 5.2" cũng là Krita
    return f"logo/{logo}" if logo else None if nhom == "chua_phan_loai" else f"nhom-{nhom}.svg"


def hinh_web(ten, nhom):
    logo = LOGO_WEB.get(ten.lower())
    return f"logo/{logo}" if logo else "web-khac.svg" if nhom == "chua_phan_loai" else f"nhom-{nhom}.svg"


# Tên để đọc của các ứng dụng trong NHOM_APP, hiện ở ô "Xem có gì"
TEN_TRONG_NHOM = {
    "giao_duc": "Google Chrome|Microsoft Edge|Firefox|Cốc Cốc|Opera|Brave|Microsoft Word|Microsoft Excel|Microsoft PowerPoint|Microsoft OneNote|Microsoft Teams|Zoom|Scratch|GeoGebra|GCompris|LibreOffice|Máy tính|Notepad|WordPad|Adobe Acrobat",
    "giai_tri": "Paint|Tux Paint|VLC|Windows Media Player|Photos|Spotify|iTunes|Netflix",
    "tro_choi": "Minecraft|Roblox|Steam|Epic Games Launcher|League of Legends|Valorant|FIFA|Cờ vua|Solitaire|osu!|Genshin Impact|Free Fire|Play Together",
    "mang_xa_hoi": "Facebook|Messenger|Zalo|TikTok|Instagram|Discord|Telegram|WhatsApp|Viber|Skype",
}
# Tên miền phụ chỉ để tải ảnh, video của trang chính. Vẫn chặn theo nhóm, nhưng liệt kê ra thì chỉ thêm rối.
MIEN_PHU = set("""fbcdn.net fb.com cdninstagram.com tiktokcdn.com tiktokv.com twimg.com t.co redd.it redditmedia.com discordapp.com discord.gg t.me zaloapp.com
    rbxcdn.com steamstatic.com ytimg.com googlevideo.com threads.net kahoot.it""".split())


def trong_nhom(nhom, luat):
    """(tên ứng dụng, tên trang web) thuộc một nhóm, gồm cả ứng dụng đã thấy trên máy của trẻ. Trang ba mẹ tự xếp đứng đầu."""
    app = TEN_TRONG_NHOM.get(nhom, "").split("|") if nhom in TEN_TRONG_NHOM else []
    co = {a.lower() for a in app}
    app += sorted({a["name"] for a in luat["apps"] if a["category"] == nhom and a["name"].lower() not in co and not la_he_thong(a["name"])})
    rieng = luat.get("web_groups") or {}
    return app, sorted(t for t, n in rieng.items() if n == nhom) + [
        t for t, n in bang_phan_loai().items() if n == nhom and t not in rieng and t not in MIEN_PHU and not t.endswith(".example")]


def nhom_app(exe):
    return NHOM_APP.get(exe.lower(), "chua_phan_loai")
