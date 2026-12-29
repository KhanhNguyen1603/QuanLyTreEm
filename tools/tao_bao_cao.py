"""Dựng docs/BaoCao.docx và docs/BaoCaoKyThuatMang.pdf từ các tệp Markdown trong docs/nguon/.

    python -m tools.tao_bao_cao            dựng cả hai và vẽ lại sơ đồ
    python -m tools.tao_bao_cao --pdf      chỉ phụ lục kỹ thuật mạng
    python -m tools.tao_bao_cao --docx     chỉ báo cáo chính

Dựng lại BaoCao.docx sẽ GHI ĐÈ tệp cũ. Đã sửa tay trong Word thì đừng chạy --docx nữa.
Cần Chromium, Chrome hoặc Edge để in PDF và vẽ sơ đồ. Thư viện nằm trong requirements-dev.txt.
"""

import argparse
import copy
import csv
import html
import os
import re
import shutil
import statistics
import struct
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

import markdown

DOCS = Path(__file__).resolve().parent.parent / "docs"
ANH = DOCS / "anh"
CAM, XANH, DO, LAM, CHU = "#e8710a", "#1e9e5a", "#d4483b", "#2f6fb5", "#2b2320"
DAM = "#1f3a5f"  # xanh đậm cho tiêu đề và đầu bảng


# ---------- trình duyệt ----------
def trinh_duyet():
    for ten in ("chromium", "chromium-browser", "google-chrome", "chrome", "msedge"):
        if duong := shutil.which(ten):
            return duong
    for goc in ("ProgramFiles", "ProgramFiles(x86)"):
        for duoi in (r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe"):
            if (tep := Path(os.environ.get(goc, "")) / duoi).exists():
                return str(tep)
    sys.exit("Không tìm thấy Chromium, Chrome hay Edge.")


def chay_trinh_duyet(trang, *lenh):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        tep = Path(d) / "trang.html"
        tep.write_text(trang, encoding="utf-8")
        subprocess.run([trinh_duyet(), "--headless=new", "--disable-gpu", "--no-first-run", "--allow-file-access-from-files",
                        "--disable-background-networking", f"--user-data-dir={Path(d) / 'ho-so'}", *lenh, tep.as_uri()],
                       check=True, capture_output=True, timeout=120)


# ---------- sơ đồ ----------
def hop(x, y, r, c, chu, mau=LAM, nen="#fff"):
    dong = chu.split("|")
    dau = y + c / 2 - (len(dong) - 1) * 10 + 5
    ra = f'<rect x="{x}" y="{y}" width="{r}" height="{c}" rx="9" fill="{nen}" stroke="{mau}" stroke-width="2"/>'
    for i, d in enumerate(dong):
        ra += (f'<text x="{x + r / 2}" y="{dau + i * 20}" text-anchor="middle" font-size="{15 if i == 0 else 13}" '
               f'font-weight="{700 if i == 0 else 400}">{html.escape(d)}</text>')
    return ra


def ten(x1, y1, x2, y2, chu="", mau=CHU, dx=0, dy=-8, neo="middle", dut=False):
    """Mũi tên có chữ ở giữa."""
    ra = (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{mau}" stroke-width="2" marker-end="url(#m{mau[1:]})"'
          + (' stroke-dasharray="6 5"' if dut else "") + "/>")
    for i, d in enumerate(chu.split("|") if chu else []):
        ra += (f'<text x="{(x1 + x2) / 2 + dx}" y="{(y1 + y2) / 2 + dy + i * 17}" text-anchor="{neo}" font-size="13" '
               f'fill="{mau}">{html.escape(d)}</text>')
    return ra


def khung(x, y, r, c, chu, nen):
    return (f'<rect x="{x}" y="{y}" width="{r}" height="{c}" rx="14" fill="{nen}" stroke="#c9bfb5"/>'
            f'<text x="{x + 16}" y="{y + 26}" font-size="15" font-weight="700" fill="#6b5d52">{html.escape(chu)}</text>')


def tuan_tu(rong, cot, buoc):
    """Sơ đồ tuần tự. `cot` là [(x, tên)], `buoc` là [(từ, đến, chữ)]; từ == đến là việc tự làm."""
    cao = 90 + 46 * len(buoc)
    ra = ""
    for x, chu in cot:
        ra += f'<line x1="{x}" y1="60" x2="{x}" y2="{cao - 12}" stroke="#c9bfb5" stroke-width="2"/>' + hop(x - 105, 12, 210, 46, chu)
    for i, (tu, den, chu) in enumerate(buoc):
        y = 104 + 46 * i
        if tu == den:
            x = cot[tu][0]
            cuoi = x > rong / 2
            ra += (f'<circle cx="{x}" cy="{y - 5}" r="5" fill="{CAM}"/><text x="{x + (-13 if cuoi else 13)}" y="{y}" font-size="13" '
                   f'text-anchor="{"end" if cuoi else "start"}" fill="{CAM}">{html.escape(chu)}</text>')
        else:
            ra += ten(cot[tu][0], y, cot[den][0], y, chu, LAM if den > tu else XANH)
    return rong, cao, ra


def so_do():
    kien_truc = 1040, 560, (
        khung(20, 20, 560, 520, "MÁY CỦA TRẺ (Windows 10/11)", "#fff8ee") + khung(660, 20, 360, 405, "MÁY CHẠY SERVER", "#eef6fd")
        + hop(50, 70, 300, 210, "Dịch vụ OGKAgent (SYSTEM)|Áp luật, đếm giờ|Chặn ứng dụng, tường lửa|DNS proxy 127.0.0.1:53|Tự khởi động lại", CAM)
        + hop(50, 400, 300, 100, "Kho trên máy (SQLite)|Luật đã ký, hàng chờ sự kiện|Chỉ SYSTEM, quản trị mở được", "#8a7a6d")
        + hop(420, 110, 140, 120, "Khay|quyền của trẻ|Lý do, xin giờ|Còn bao lâu", CAM)
        + hop(420, 400, 140, 100, "Trình duyệt|của trẻ", "#8a7a6d")
        + hop(700, 70, 290, 210, "OGK Server (FastAPI)|/api cho agent|Web cho phụ huynh, trẻ, quản trị|Nhật ký kiểm toán|TLS 1.2 trở lên", LAM)
        + hop(700, 340, 290, 70, "SQLite + SQLAlchemy|Trường nhạy cảm mã hóa AES-GCM", "#8a7a6d")
        + hop(700, 462, 290, 74, "Trình duyệt của phụ huynh|máy tính hoặc điện thoại", "#8a7a6d")
        + ten(200, 280, 200, 398) + ten(352, 170, 418, 170, "pipe") + ten(845, 280, 845, 338)
        + ten(352, 95, 698, 95, "HTTPS: nhịp tim 60 giây, sự kiện", LAM, dx=40)
        + ten(698, 262, 352, 262, "WebSocket: báo có thay đổi", XANH, dx=-38, dy=18)
        + ten(490, 398, 300, 282, "hỏi DNS", CHU, dx=48, dy=2)
        + '<path d="M 992 499 H 1006 V 175 H 994" fill="none" stroke="#2f6fb5" stroke-width="2" marker-end="url(#m2f6fb5)"/>'
        + '<path d="M 562 450 H 625 V 230 H 696" fill="none" stroke="#2f6fb5" stroke-width="2" marker-end="url(#m2f6fb5)"/>')
    goi_tin = 1040, 470, (
        hop(20, 60, 170, 80, "1. Trình duyệt|mở tiktok.com") + hop(290, 60, 190, 80, "2. Stub resolver|DNS Client của Windows")
        + hop(590, 60, 190, 80, "3. DNS proxy OGK|127.0.0.1:53", CAM) + hop(850, 60, 170, 80, "4. Tra danh sách|chặn hay cho?", CAM)
        + ten(190, 88, 288, 88, "hỏi tên") + ten(480, 88, 588, 88, "UDP 53") + ten(780, 100, 848, 100)
        + hop(590, 230, 190, 80, "5a. NXDOMAIN|không có tên này", DO, "#fdeeec") + hop(850, 230, 170, 80, "5b. DNS mạng nhà|192.168.122.1:53", XANH, "#ecf8f1")
        + ten(870, 142, 740, 228, "bị chặn", DO, dx=-34, dy=0) + ten(945, 142, 945, 228, "được phép", XANH, dx=-8, dy=8, neo="end")
        + hop(20, 230, 460, 80, "Trình duyệt nhận câu trả lời|Bị chặn: không có IP nên không mở kết nối nào|Được phép: có IP, mở HTTPS như thường")
        + ten(590, 256, 482, 256, "mã 3", DO)
        + f'<path d="M 935 312 V 350 H 250 V 314" fill="none" stroke="{XANH}" stroke-width="2" marker-end="url(#m{XANH[1:]})"/>'
        + f'<text x="560" y="343" text-anchor="middle" font-size="13" fill="{XANH}">địa chỉ IP, TTL tối đa 30 giây</text>'
        + hop(590, 380, 430, 70, "6. Khay hiện cửa sổ lý do|dịch vụ báo khay qua named pipe", DO)
        + ten(685, 312, 685, 378, "", DO))
    ghep = tuan_tu(1040, [(130, "Phụ huynh (web)"), (520, "Server"), (910, "Agent|quyền quản trị")], [
        (0, 1, "bấm Ghép thêm máy"), (1, 0, "mã 8 ký tự, sống 10 phút"), (2, 1, "GET /api/ca"), (2, 2, "ghim CA, hiện dấu vân để so"),
        (2, 1, "enroll/check: mã"), (1, 2, "tên con, tên phụ huynh"), (2, 2, "chọn tài khoản Windows, đọc và đồng ý"),
        (2, 1, "enroll: mã, dấu vân máy, lời đồng ý"), (1, 1, "ghi nhật ký: ai đồng ý, lúc nào, từ IP nào"),
        (1, 2, "device_id, access, refresh, khóa luật"), (2, 2, "cất bằng DPAPI, bắt đầu áp luật")])
    doi_luat = tuan_tu(1040, [(130, "Phụ huynh (web)"), (520, "Server"), (910, "Agent")], [
        (0, 1, "đổi luật, Khóa ngay hoặc +15 phút"), (1, 1, "lưu, tăng version, ghi nhật ký"), (1, 2, "WebSocket: \"doi\""),
        (2, 1, "POST /api/heartbeat"), (1, 2, "giờ server, phiên bản mới nhất, lệnh đang có"),
        (2, 1, "GET /api/policy (nếu khác phiên bản)"), (1, 2, "gói luật và chữ ký HMAC"), (2, 2, "kiểm chữ ký, đúng máy, không lùi phiên bản, rồi áp")])
    x_n = lambda x1, y1, x2, y2, chu, **k: ten(x1, y1, x2, y2, chu, DAM, **k)
    du_lieu = 1040, 300, (
        hop(20, 30, 190, 76, "Phụ huynh|accounts", CAM) + hop(290, 30, 190, 76, "Trẻ|children", CAM)
        + hop(560, 30, 190, 76, "Máy|devices", CAM) + hop(830, 30, 190, 76, "Sự kiện|events, đúng 7 trường")
        + hop(20, 200, 190, 76, "Nhật ký|audit: ai, lúc nào, IP") + hop(290, 200, 190, 76, "Bộ luật|policies, có version")
        + hop(560, 200, 190, 76, "Ứng dụng, trang web|policy_apps, policy_domains") + hop(830, 200, 190, 76, "Yêu cầu của trẻ|requests")
        + x_n(210, 68, 288, 68, "1 – n") + x_n(480, 68, 558, 68, "1 – n") + x_n(750, 68, 828, 68, "1 – n")
        + x_n(115, 106, 115, 198, "1 – n", dx=26, dy=5) + x_n(385, 106, 385, 198, "1 – 1", dx=26, dy=5)
        + x_n(480, 238, 558, 238, "1 – n") + x_n(700, 106, 880, 198, "1 – n", dx=34, dy=-2))
    return {"so-do-du-lieu": du_lieu, "bieu-do-dns": bieu_do_dns(), "so-do-kien-truc": kien_truc, "so-do-goi-tin": goi_tin, "so-do-ghep-may": ghep, "so-do-doi-luat": doi_luat, "goi-dns": bang_goi()}


def bieu_do_dns():
    """Mỗi chấm mờ là một mẫu trong dns.csv, chấm đậm là p50, vạch đứng là p95."""
    mau = {}
    with open(DOCS / "so-lieu" / "dns.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            mau.setdefault(r["cach_do"], []).append(float(r["ms"]))
    trai, phai, het = 250, 1000, 1.6
    ngang = lambda ms: trai + (phai - trai) * ms / het
    so = lambda v: f"{v:.2f}".replace(".", ",")
    ra, ngoai = "", 0
    for i in range(0, 17, 4):
        x = ngang(i / 10)
        ra += (f'<line x1="{x}" y1="20" x2="{x}" y2="262" stroke="#e3e8ee"/>'
               f'<text x="{x}" y="284" text-anchor="middle" font-size="13" fill="#5b6a84">{so(i / 10)}</text>')
    for i, (khoa, nhan) in enumerate((("không OGK", "Không qua OGK"), ("có OGK", "Qua OGK, được phép"), ("trang bị chặn", "Qua OGK, bị chặn"))):
        ds, y = sorted(mau[khoa]), 62 + 80 * i
        p50, p95 = statistics.median(ds), statistics.quantiles(ds, n=100, method="inclusive")[94]  # cùng cách tính với do_hieu_nang.py
        ra += (f'<text x="{trai - 20}" y="{y}" text-anchor="end" font-size="15" font-weight="700">{nhan}</text>'
               f'<text x="{trai - 20}" y="{y + 19}" text-anchor="end" font-size="13" fill="#5b6a84">{len(ds)} mẫu</text>')
        for n, ms in enumerate(ds):
            if ms > het:
                ngoai += 1
            else:
                ra += f'<circle cx="{ngang(ms):.1f}" cy="{y + (n * 7 % 23) - 11}" r="4" fill="{LAM}" opacity=".22"/>'
        ra += (f'<circle cx="{ngang(p50)}" cy="{y}" r="8" fill="{DAM}" stroke="#fff" stroke-width="2"/>'
               f'<line x1="{ngang(p95)}" y1="{y - 18}" x2="{ngang(p95)}" y2="{y + 18}" stroke="{DAM}" stroke-width="3"/>'
               f'<text x="{ngang(p50)}" y="{y - 22}" text-anchor="end" font-size="13" font-weight="700">p50 {so(p50)}</text>'
               f'<text x="{ngang(p95) + 6}" y="{y - 22}" font-size="13" font-weight="700">p95 {so(p95)}</text>')
    ra += (f'<text x="{(trai + phai) / 2}" y="308" text-anchor="middle" font-size="13" fill="#5b6a84">Thời gian trả lời một câu hỏi DNS (ms)'
           f'{f". Có {ngoai} mẫu trên {so(het)} ms nằm ngoài hình" if ngoai else ""}</text>')
    return 1040, 320, ra


def bang_goi():
    """Đọc tệp pcap thật rồi in thành bảng."""
    from agent import goi_dns as g
    d, i, dong, goc = (DOCS / "so-lieu" / "goi_dns.pcap").read_bytes(), 24, [], None
    while i < len(d):
        s, us, dai, _ = struct.unpack_from("<IIII", d, i)
        p, i = d[i + 16:i + 16 + dai], i + 16 + dai
        luc, dau = s + us / 1e6, (p[0] & 15) * 4
        goc = goc or luc
        cong = struct.unpack_from("!HH", p, dau)
        h, so = g.doc_hoi(p[dau + 8:]), struct.unpack_from("!H", p, dau + 14)[0]
        tra = h.co & g.CO_TRA_LOI
        nd = f"trả lời: {'NXDOMAIN' if h.co & 15 == g.KHONG_CO_TEN else f'{so} bản ghi'}" if tra else "hỏi bản ghi A"
        dong.append((str(len(dong) + 1), f"{(luc - goc) * 1000:.1f}", ".".join(map(str, p[12:16])) + f":{cong[0]}",
                     ".".join(map(str, p[16:20])) + f":{cong[1]}", f"0x{h.ma:04x}", h.ten, nd, str(dai)))
    x = [20, 60, 130, 330, 530, 610, 800, 975]
    ra = '<rect x="0" y="0" width="1040" height="36" fill="#f1ebe4"/>'
    for cot, chu in zip(x, ("Gói", "ms", "Từ", "Đến", "Mã", "Tên miền", "Nội dung", "Byte")):
        ra += f'<text x="{cot}" y="24" font-size="14" font-weight="700">{chu}</text>'
    for n, d_ in enumerate(dong):
        y = 36 + 30 * n
        mau = "#fdeeec" if d_[5].startswith("tiktok") else "#ecf8f1" if "wikipedia" in d_[5] else "#fff"
        ra += f'<rect x="0" y="{y}" width="1040" height="30" fill="{mau}"/>'
        for cot, chu in zip(x, d_):
            ra += f'<text x="{cot}" y="{y + 20}" font-size="13" font-family="Liberation Mono, Consolas, monospace">{html.escape(chu)}</text>'
    return 1040, 40 + 30 * len(dong), ra


def ve_so_do():
    for ten_tep, (rong, cao, ruot) in so_do().items():
        dau = "".join(f'<marker id="m{m[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
                      f'<path d="M0 0L10 5L0 10z" fill="{m}"/></marker>' for m in (XANH, DO, LAM, CHU))
        chay_trinh_duyet(
            f'<!DOCTYPE html><meta charset="utf-8"><style>body{{margin:0;background:#fff}}</style><svg width="{rong}" height="{cao}" '
            f'font-family="Noto Sans, Segoe UI, sans-serif" fill="{CHU}"><defs>{dau}</defs>{ruot}</svg>',
            f"--window-size={rong},{cao}", "--force-device-scale-factor=2", "--hide-scrollbars", f"--screenshot={ANH / (ten_tep + '.png')}")
        print("  vẽ", ten_tep)


# ---------- Markdown ----------
def doc_md(tep):
    return markdown.markdown(tep.read_text(encoding="utf-8"), extensions=["tables", "fenced_code", "sane_lists"])


CSS = """
@page { size: A4; margin: 2cm 2cm 2.2cm; @bottom-center { content: counter(page) " / " counter(pages); font: 9pt "Times New Roman", serif; color: #5b6a84 }
  @top-right { content: "OGK · Báo cáo kỹ thuật mạng"; font: italic 9pt "Times New Roman", serif; color: #5b6a84 } }
@page :first { @top-right { content: "" } }
body { font: 12pt/1.45 "Times New Roman", "Liberation Serif", serif; color: #1c1c1c }
h1 { font-size: 24pt; margin: 0 0 10pt; padding: 18pt 16pt; text-align: center; color: #fff; background: #1f3a5f; border-bottom: 5pt solid #e8710a; border-radius: 6pt }
h2 { font-size: 16pt; margin: 22pt 0 8pt; color: #1f3a5f; border-bottom: 2pt solid #e8710a; padding-bottom: 3pt }
h3 { font-size: 13pt; margin: 14pt 0 4pt; color: #1f3a5f } h2, h3 { break-after: avoid } p, li { margin: 4pt 0; orphans: 3; widows: 3 }
table { border-collapse: collapse; width: 100%; margin: 9pt 0; font-size: 10.5pt; line-height: 1.32 } tr { break-inside: avoid } thead { display: table-header-group }
th, td { border: 1px solid #d5dee8; padding: 5pt 7pt; vertical-align: top; text-align: left } th { background: #1f3a5f; color: #fff } tbody tr:nth-child(even) { background: #f3f7fb }
figure { margin: 10pt 0; text-align: center; break-inside: avoid } figure img { max-width: 100%; max-height: 9cm; border: 1px solid #d5dee8; border-radius: 4pt }
figcaption { font-style: italic; font-size: 10.5pt; margin-top: 4pt; color: #3c4a60 } code { font: 9.5pt "Liberation Mono", Consolas, monospace; color: #1f3a5f }
blockquote { margin: 8pt 0; padding: 5pt 12pt; border-left: 4pt solid #e8710a; background: #fff6ea }
"""


def tao_pdf(nguon, dich):
    than = re.sub(r'<p><img alt="([^"]*)" src="([^"]*)" ?/?></p>', lambda m:
                  f'<figure><img src="{(nguon.parent / m[2]).resolve().as_uri()}"><figcaption>{m[1]}</figcaption></figure>', doc_md(nguon))
    chay_trinh_duyet(f'<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Báo cáo kỹ thuật mạng OGK</title><style>{CSS}</style></head>'
                     f"<body>{than}</body></html>", "--no-pdf-header-footer", f"--print-to-pdf={dich}")
    print("  xong", dich)


class ViecDocx(HTMLParser):
    """Đọc HTML do Markdown sinh ra và viết lại thành tài liệu Word."""

    def __init__(self, tl, goc):
        super().__init__(convert_charrefs=True)
        self.tl, self.goc = tl, goc
        self.doan, self.dam, self.ma, self.nghieng, self.pre = None, 0, 0, 0, False
        self.ds, self.bang, self.trich, self.the = [], None, False, None

    def handle_starttag(self, the, tt):
        tt = dict(tt)
        if the in ("h1", "h2", "h3"):
            self.doan = self.tl.add_heading("", int(the[1]))
        elif the == "p":
            if self.bang is None and not (self.ds and self.doan is not None):
                self.doan = self.tl.add_paragraph(style="Trich" if self.trich else None)
        elif the in ("ul", "ol"):
            self.ds.append(the)
            if the == "ol":
                self.so = so_moi(self.tl)
        elif the == "li":
            self.doan = self.tl.add_paragraph(style="List Bullet" if self.ds[-1] == "ul" else "List Number")
            if self.ds[-1] == "ol":
                gan_so(self.doan, self.so)
        elif the == "blockquote":
            self.trich = True
        elif the == "pre":
            self.pre, self.doan = True, self.tl.add_paragraph(style="Ma")
        elif the == "table":
            self.bang = []
        elif the == "tr":
            self.bang.append([])
        elif the in ("td", "th"):
            self.bang[-1].append([])
        elif the == "code" and tt.get("class") == "language-the":  # khối ```the: mỗi dòng "số | chú thích" thành một ô nổi bật
            self.doan._p.getparent().remove(self.doan._p)
            self.the, self.doan = "", None
        elif the == "strong":
            self.dam += 1
        elif the == "em":
            self.nghieng += 1
        elif the == "code":
            self.ma += 1
        elif the == "br" and self.doan is not None:
            self.doan.add_run().add_break()
        elif the == "img":
            self._hinh(tt["src"], tt["alt"], float(tt.get("title") or 10.5))

    def handle_endtag(self, the):
        if the in ("h1", "h2", "h3", "p", "li", "pre"):
            self.doan = None
            self.pre = self.pre and the != "pre"
        elif the in ("ul", "ol"):
            self.ds.pop()
        elif the == "blockquote":
            self.trich = False
        elif the == "table":
            ve_bang(self.tl, self.bang)
            self.bang = None
        elif the == "strong":
            self.dam -= 1
        elif the == "em":
            self.nghieng -= 1
        elif the == "code" and self.the is not None:
            ve_the(self.tl, [d.split("|") for d in self.the.strip().splitlines()])
            self.the = None
        elif the == "code":
            self.ma -= 1

    def handle_data(self, chu):
        if self.the is not None:
            self.the += chu
            return
        if self.bang is not None and chu.strip(" ") == "\n":  # xuống dòng giữa các ô của HTML, không phải nội dung
            return
        if self.bang and self.bang[-1] and isinstance(self.bang[-1][-1], list) and (chu.strip() or self.bang[-1][-1]):
            self.bang[-1][-1].append((chu, self.dam, self.ma, self.nghieng))
        elif self.doan is not None and self.bang is None:
            if self.pre:
                viet(self.doan, chu.rstrip("\n"), 0, 0, 0)
            elif chu.strip() or self.doan.runs:
                viet(self.doan, chu.replace("\n", " "), self.dam, self.ma, self.nghieng)

    def _hinh(self, src, chu, cao_nhat):
        """Hình có viền mảnh. Chiều cao tối đa (cm) ghi ở phần tiêu đề của ảnh trong Markdown."""
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.oxml import parse_xml
        from docx.oxml.ns import nsdecls
        from docx.shared import Cm, Pt
        from PIL import Image
        tep = (self.goc / src).resolve()
        rong, cao = Image.open(tep).size
        w = min(16.0, cao_nhat * rong / cao)
        self.doan.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self.doan.paragraph_format.keep_with_next = True
        self.doan.add_run().add_picture(str(tep), width=Cm(w))
        self.doan.paragraph_format.space_before = Pt(6)
        self.doan._p.xpath(".//wp:docPr")[0].set("descr", chu)
        vien = parse_xml(f'<a:ln {nsdecls("a")} w="9525"><a:solidFill><a:srgbClr val="D5DEE8"/></a:solidFill></a:ln>')
        self.doan._p.xpath(".//pic:spPr")[0].append(vien)
        p = self.tl.add_paragraph(style="Caption")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        so, cham, con = chu.partition(". ")
        p.add_run(so + cham).bold = True
        p.add_run(con)


def viet(doan, chu, dam, ma, nghieng):
    from docx.enum.text import WD_COLOR_INDEX
    for phan in re.split(r"(\[ĐIỀN[^\]]*\])", chu):  # chỗ sinh viên phải điền thì tô vàng để không bỏ sót
        if not phan:
            continue
        r = doan.add_run(phan)
        r.bold, r.italic = True if dam else None, True if nghieng else None
        if ma:
            r.style = "MaTrongDong"
        if phan.startswith("[ĐIỀN"):
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW


def to_nen(o, mau):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    nen = OxmlElement("w:shd")
    for k, v in (("val", "clear"), ("color", "auto"), ("fill", mau.lstrip("#").upper())):
        nen.set(qn(f"w:{k}"), v)
    o._tc.get_or_add_tcPr().append(nen)


def ke_vien(t, le=(60, 100), **mau):
    """Viền của bảng: tên cạnh = (màu, độ dày). Cạnh không nêu thì không kẻ. `le` là lề trên dưới và trái phải của ô."""
    from docx.oxml import parse_xml
    from docx.oxml.ns import nsdecls
    canh = "".join(f'<w:{c} w:val="single" w:sz="{mau[c][1]}" w:space="0" w:color="{mau[c][0].lstrip("#")}"/>' if c in mau else f'<w:{c} w:val="nil"/>'
                   for c in ("top", "left", "bottom", "right", "insideH", "insideV"))
    pr = t._tbl.tblPr
    bo = next(iter(pr.xpath("./w:tblLayout")), None)
    vien = parse_xml(f'<w:tblBorders {nsdecls("w")}>{canh}</w:tblBorders>')
    lep = parse_xml(f'<w:tblCellMar {nsdecls("w")}><w:top w:w="{le[0]}" w:type="dxa"/><w:left w:w="{le[1]}" w:type="dxa"/>'
                    f'<w:bottom w:w="{le[0]}" w:type="dxa"/><w:right w:w="{le[1]}" w:type="dxa"/></w:tblCellMar>')
    bo.addprevious(vien)
    bo.addnext(lep)


def ve_the(tl, ds):
    """Một hàng ô số liệu nổi bật."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt, RGBColor
    t = tl.add_table(1, len(ds))
    t.autofit = False
    ke_vien(t, (120, 80), top=(CAM, 24), insideV=("#ffffff", 48))
    for o, (so, chu) in zip(t.rows[0].cells, ds):
        o.width = Cm(16 / len(ds))
        to_nen(o, "#eef4fa")
        for i, p in enumerate((o.paragraphs[0], o.add_paragraph())):
            p.alignment, p.paragraph_format.space_after, p.paragraph_format.line_spacing = WD_ALIGN_PARAGRAPH.CENTER, Pt(0), 1.0
            r = p.add_run((so, chu)[i].strip())
            r.bold, r.font.size = i == 0, Pt((21, 10.5)[i])
            r.font.color.rgb = RGBColor.from_string(((DAM, "#3c4a60")[i]).lstrip("#").upper())
    tl.add_paragraph().paragraph_format.space_after = Pt(0)


def so_moi(tl):
    """Mỗi danh sách đánh số bắt đầu lại từ 1."""
    bang = tl.part.numbering_part.element
    goc = tl.styles["List Number"].element.pPr.numPr.numId.val
    kieu = next(n for n in bang.num_lst if n.numId == goc).abstractNumId.val
    num = bang.add_num(kieu)
    num.add_lvlOverride(0).add_startOverride(1)
    return num.numId


def gan_so(doan, so):
    p = doan._p.get_or_add_pPr().get_or_add_numPr()
    p.get_or_add_ilvl().val, p.get_or_add_numId().val = 0, so


def ve_bang(tl, dong):
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.shared import Cm, Pt, RGBColor
    cot = max(map(len, dong))
    # Cột nhiều chữ thì rộng hơn, nhưng cột ngắn nhất vẫn phải chứa vừa từ dài nhất của nó.
    chu = [["".join(t[0] for t in d[i]) if i < len(d) else "" for d in dong] for i in range(cot)]
    nho = [max(max((len(tu) for tu in re.split(r"\s+", o)), default=1) for o in c) * .2 + .5 for c in chu]
    muon = [max(sum(map(len, c)) / len(c), max(map(len, c)) * .45) ** .8 for c in chu]
    nho = [min(n, 5.5) for n in nho]
    con = max(0, 16 - sum(nho))
    rong = [n + con * m / sum(muon) for n, m in zip(nho, muon)]
    rong = [r * 16 / sum(rong) for r in rong]
    t = tl.add_table(len(dong), cot)
    t.autofit = False
    ke_vien(t, **{c: ("#d5dee8", 4) for c in ("top", "left", "bottom", "right", "insideH", "insideV")})
    for i, d in enumerate(dong):
        hang = t.rows[i]._tr.get_or_add_trPr()
        hang.append(OxmlElement("w:cantSplit"))
        if i == 0:
            hang.append(OxmlElement("w:tblHeader"))
        for j in range(cot):
            o = t.cell(i, j)
            o.width = Cm(rong[j])
            p = o.paragraphs[0]
            p.paragraph_format.space_after = p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.line_spacing, p.alignment = 1.05, WD_ALIGN_PARAGRAPH.LEFT
            for ch, dam, ma, ng in d[j] if j < len(d) else []:
                viet(p, ch, dam or i == 0, ma, ng)
            for n, r in enumerate(p.runs):
                r.font.size = Pt(9 if r.style.name == "MaTrongDong" else 11)
                if i == 0:
                    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                elif re.match(r"CHƯA|\*?Lách được", r.text):
                    r.font.color.rgb = RGBColor(0xB8, 0x4A, 0x00)
                elif n == 0 and (tim := re.match(r"(Đạt|Đủ)\b", r.text)) and j:  # "Đạt" đậm và xanh, phần sau giữ nguyên
                    sau = r.text[tim.end():]
                    r.text = tim[0]
                    r.bold, r.font.color.rgb = True, RGBColor(0x14, 0x7A, 0x45)
                    r2 = copy.deepcopy(r._r)
                    r._r.addnext(r2)
                    r2 = type(r)(r2, p)
                    r2.text, r2.bold, r2.font.color.rgb = sau, None, None
            if i <= 1 or i == len(dong) - 2:
                p.paragraph_format.keep_with_next = True  # đầu bảng và hàng cuối không nằm trơ một mình
            if i == 0:
                to_nen(o, DAM)
            elif i % 2 == 0:
                to_nen(o, "#f3f7fb")
    for j, r in enumerate(rong):
        t.columns[j].width = Cm(r)
    p = tl.add_paragraph()
    p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(0), .8


def truong(doan, lenh, cho=""):
    """Trường tự tính của Word, ví dụ số trang và mục lục."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    for kieu in ("begin", "instr", "separate", "chu", "end"):
        r = doan.add_run()
        if kieu == "instr":
            e = OxmlElement("w:instrText")
            e.set(qn("xml:space"), "preserve")
            e.text = lenh
            r._r.append(e)
        elif kieu == "chu":
            r.text = cho
        else:
            e = OxmlElement("w:fldChar")
            e.set(qn("w:fldCharType"), kieu)
            r._r.append(e)


def trang_cua_muc(tep, muc, *danh_muc):
    """Số trang của từng đề mục, đếm trên bản PDF do OnlyOffice đổi ra. Máy không có OnlyOffice thì trả rỗng, Word sẽ tự điền."""
    goc = Path("/opt/onlyoffice/desktopeditors/converter")
    chu = Path.home() / ".local/share/onlyoffice/desktopeditors/data/fonts"
    if not (goc / "x2t").exists() or not shutil.which("pdftotext"):
        return {}
    with tempfile.TemporaryDirectory() as d:
        pdf, lenh = Path(d) / "a.pdf", Path(d) / "a.xml"
        lenh.write_text(f'<?xml version="1.0" encoding="utf-8"?><TaskQueueDataConvert><m_sFileFrom>{tep}</m_sFileFrom><m_sFileTo>{pdf}</m_sFileTo>'
                        f"<m_nFormatTo>513</m_nFormatTo><m_sFontDir>{chu}</m_sFontDir><m_sAllFontsPath>{chu / 'AllFonts.js'}</m_sAllFontsPath>"
                        f"<m_sTempDir>{d}</m_sTempDir></TaskQueueDataConvert>", encoding="utf-8")
        subprocess.run([str(goc / "x2t"), str(lenh)], cwd=goc, env={**os.environ, "LD_LIBRARY_PATH": str(goc)}, capture_output=True, timeout=180)
        if not pdf.exists():
            return {}
        trang = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout.split("\f")
    ra = {}
    gon = lambda s: re.sub(r"\s+", " ", s).strip()
    bat_dau = next(i for i, t in enumerate(trang) if any(gon(x) == gon(muc[0][1]) for x in t.splitlines()))
    khop = lambda dong, chu: dong and (chu.startswith(dong) and len(dong) >= min(len(chu), 30) or dong.startswith(chu))
    for ds in (muc, *danh_muc):
        tu = bat_dau
        for _, chu in ds:
            for i in range(tu, len(trang)):
                if any(khop(gon(x), gon(chu)) for x in trang[i].splitlines()):
                    ra[chu], tu = i + 1, i
                    break
    return ra


def muc_luc(tl, muc, trang, truong_word=True):
    """Mục lục có sẵn chữ và số trang, vẫn là trường của Word nên bấm Update Field là tính lại."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    def dau(p, kieu, truoc=None):
        r = OxmlElement("w:r")
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), kieu)
        r.append(e)
        p._p.append(r) if truoc is None else truoc.addprevious(r)

    for n, (cap, chu) in enumerate(muc):
        p = tl.add_paragraph()
        p.paragraph_format.left_indent = Cm(.8 if cap == 2 and truong_word else 0)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after, p.paragraph_format.space_before = Pt(0), Pt(2 if cap == 1 else 0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.tab_stops.add_tab_stop(Cm(16), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        if n == 0 and truong_word:
            dau(p, "begin")
            lenh = p.add_run()._r
            e = OxmlElement("w:instrText")
            e.set(qn("xml:space"), "preserve")
            e.text = r'TOC \o "1-2" \h \z \u'
            lenh.append(e)
            dau(p, "separate")
        r = p.add_run(f"{chu}\t{trang.get(chu, '')}")
        r.bold, r.font.size = cap == 1, Pt(11 if cap == 1 else 10.5)
        if cap == 1:
            r.font.color.rgb = RGBColor.from_string(DAM[1:].upper())
    if truong_word:
        dau(p, "end")


def ve_bia(tl, bia):
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt, RGBColor
    mau = lambda m: RGBColor.from_string(m.lstrip("#").upper())

    def dong(chu, co, dam=False, m=CHU, truoc=0, sau=0, nghieng=False):
        p = tl.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before, p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(truoc), Pt(sau), 1.1
        viet(p, chu, dam, 0, nghieng)
        for r in p.runs:
            r.font.size, r.font.color.rgb = Pt(co), mau(m)
        return p

    def hinh(ten_tep, rong, truoc=0, sau=0):
        p = dong("", 11, truoc=truoc, sau=sau)
        p.paragraph_format.line_spacing = 1.0
        p.add_run().add_picture(str(ANH / ten_tep), width=Cm(rong))

    ds = [d.strip() for d in bia.splitlines() if d.strip()]
    i = next(n for n, d in enumerate(ds) if d.startswith("# "))
    for n, d in enumerate(ds[:i]):
        dong(d.upper() if n < 2 else d, 13 if n < 2 else 12.5, n < 2, DAM)
    hinh("logo-ogk.png", 2.6, 16, 4)
    thong_tin = [d for d in ds[i + 1:] if re.match(r"(Giảng viên|Sinh viên)", d)]
    con = [d for d in ds[i + 1:] if d not in thong_tin]
    dong(con[1], 15, True, CAM, 0, 4)
    dong(ds[i][2:], 24, True, DAM, 0, 4)
    dong(con[0], 13.5, m="#5b6a84", nghieng=True, sau=10)
    hinh("web-tong-quan.png", 11.6, 0, 12)
    t = tl.add_table(len(thong_tin), 2)
    t.autofit = False
    ke_vien(t, (70, 120), top=(CAM, 12), bottom=(CAM, 12), insideH=("#d5dee8", 4))
    for h, d in zip(t.rows, thong_tin):
        for o, chu, rong, dam in zip(h.cells, d.split(": ", 1), (5.2, 10.8), (1, 0)):
            o.width = Cm(rong)
            o.paragraphs[0].paragraph_format.space_after, o.paragraphs[0].paragraph_format.line_spacing = Pt(0), 1.0
            viet(o.paragraphs[0], chu, dam, 0, 0)
    dong(con[2], 12.5, truoc=16, m=DAM)


def tao_docx(nguon, dich, trang=None):
    from docx import Document
    from docx.enum.style import WD_STYLE_TYPE
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import nsdecls, qn
    from docx.shared import Cm, Pt, RGBColor
    tl = Document()
    for ma, r in list(tl.part.rels.items()):  # bản kiểu chữ cũ trong tệp mẫu, Word đời mới không dùng nhưng vài trình xem đọc nhầm
        if r.reltype.endswith("stylesWithEffects"):
            tl.part.rels.pop(ma, None)
    s = tl.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(3), Cm(2), Cm(2.3), Cm(2.2)
    s.different_first_page_header_footer = True
    kieu_chu = tl.styles.element
    mac_dinh = kieu_chu.find(".//" + qn("w:rPrDefault")).find(qn("w:rPr"))
    for the in ("w:sz", "w:szCs"):
        mac_dinh.find(qn(the)).set(qn("w:val"), "26")
    for f in [mac_dinh.find(qn("w:rFonts"))] + kieu_chu.xpath(".//w:style[contains(@w:styleId, 'Char')]//w:rFonts"):
        f.attrib.clear()
        for the in ("ascii", "hAnsi", "eastAsia", "cs"):
            f.set(qn(f"w:{the}"), "Times New Roman")
    for mau in kieu_chu.xpath(".//w:style[contains(@w:styleId, 'Char')]//w:color"):
        mau.getparent().remove(mau)
    xanh_dam = RGBColor.from_string(DAM[1:].upper())
    for ten_kieu, co in (("Normal", 13), ("Heading 1", 19), ("Heading 2", 15), ("Heading 3", 13), ("Title", 26), ("Caption", 11)):
        k = tl.styles[ten_kieu]
        k.font.name, k.font.size = "Times New Roman", Pt(co)
        k.font.color.rgb = RGBColor(0x1C, 0x1C, 0x1C) if ten_kieu == "Normal" else xanh_dam
        f = k.element.get_or_add_rPr().get_or_add_rFonts()
        for t in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            f.attrib.pop(qn(f"w:{t}"), None)
        for t in ("ascii", "hAnsi", "eastAsia", "cs"):
            f.set(qn(f"w:{t}"), "Times New Roman")
        k.paragraph_format.space_after = Pt(6)
        if ten_kieu.startswith("Heading"):
            k.font.bold, k.paragraph_format.keep_with_next = True, True
            k.paragraph_format.space_before, k.paragraph_format.space_after = Pt(22 if co == 19 else 13), Pt(8 if co == 19 else 5)
    vach = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="18" w:space="4" w:color="{CAM[1:]}"/></w:pBdr>')
    kieu1 = tl.styles["Heading 1"].element.get_or_add_pPr()
    kieu1.insert_element_before(vach, "w:shd", "w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:spacing", "w:ind", "w:jc", "w:outlineLvl")
    tl.styles["Normal"].paragraph_format.line_spacing = 1.5
    tl.styles["Normal"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for ten_kieu in ("Heading 1", "Heading 2", "Heading 3"):
        tl.styles[ten_kieu].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    tl.styles["Caption"].font.bold, tl.styles["Caption"].font.italic = False, True
    tl.styles["Caption"].paragraph_format.space_after = Pt(10)
    for ten_kieu in ("List Bullet", "List Number"):
        tl.styles[ten_kieu].paragraph_format.space_after = Pt(3)
    ma = tl.styles.add_style("Ma", WD_STYLE_TYPE.PARAGRAPH)
    ma.font.name, ma.font.size, ma.paragraph_format.line_spacing = "Consolas", Pt(9.5), 1.0
    ma.paragraph_format.left_indent = Cm(.6)
    m2 = tl.styles.add_style("MaTrongDong", WD_STYLE_TYPE.CHARACTER)
    m2.font.name, m2.font.size, m2.font.color.rgb = "Consolas", Pt(11), xanh_dam
    tr = tl.styles.add_style("Trich", WD_STYLE_TYPE.PARAGRAPH)
    tr.base_style = tl.styles["Normal"]
    tr.paragraph_format.left_indent, tr.paragraph_format.right_indent = Cm(.4), Cm(.2)
    tr.paragraph_format.space_before, tr.paragraph_format.space_after = Pt(6), Pt(10)
    ppr = tr.element.get_or_add_pPr()
    ppr.insert_element_before(parse_xml(f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="36" w:space="8" w:color="{CAM[1:]}"/></w:pBdr>'),
                              "w:shd", "w:tabs", "w:spacing", "w:ind", "w:jc")
    ppr.insert_element_before(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="FFF4E6"/>'), "w:tabs", "w:spacing", "w:ind", "w:jc")

    def tieu_de(chu, co=19, truoc=0):  # tiêu đề phần đầu sách, không vào mục lục
        p = tl.add_paragraph()
        p.paragraph_format.space_before, p.paragraph_format.space_after, p.paragraph_format.keep_with_next = Pt(truoc), Pt(8), True
        r = p.add_run(chu)
        r.bold, r.font.size, r.font.color.rgb = True, Pt(co), xanh_dam

    def do(chu):
        ViecDocx(tl, nguon.parent).feed(markdown.markdown(chu, extensions=["tables", "fenced_code", "sane_lists"]))

    # Bốn phần, cách nhau bằng ---: bìa, tóm tắt, từ viết tắt, thân bài
    bia, tom_tat, viet_tat, than = nguon.read_text(encoding="utf-8").split("\n---\n")
    muc = [(len(m[1]), m[2].strip()) for m in re.finditer(r"^(#{1,2}) (.+)$", than, re.M)]
    hinh = [(2, m[1]) for m in re.finditer(r"^!\[(Hình [^\]]+)\]", than, re.M)]
    bang = [(2, m[0]) for m in re.finditer(r"^Bảng \d+\.\d+\. .+$", than, re.M)]
    ngan = lambda ds: [(c, re.match(r"(?:Hình|Bảng) \d+\.\d+\. [^.]+", t)[0]) for c, t in ds]  # danh mục chỉ ghi câu đầu của chú thích
    ve_bia(tl, bia)
    tl.add_page_break()
    tieu_de("Tóm tắt")
    do(tom_tat)
    tl.add_page_break()
    tieu_de("Mục lục")
    muc_luc(tl, muc, trang or {})
    tl.add_page_break()
    tieu_de("Danh mục hình", 15)
    muc_luc(tl, ngan(hinh), trang or {}, truong_word=False)
    tieu_de("Danh mục bảng", 15, 12)
    muc_luc(tl, ngan(bang), trang or {}, truong_word=False)
    tl.add_page_break()
    tieu_de("Danh mục từ viết tắt", 15)
    do(viet_tat)
    tl.add_page_break()
    cap_nhat = OxmlElement("w:updateFields")  # Word hỏi cập nhật mục lục ngay lúc mở
    cap_nhat.set(qn("w:val"), "true")
    cai_dat = tl.settings.element  # Word đòi các mục trong settings.xml đúng thứ tự
    cai_dat.find(qn("w:zoom")).set(qn("w:percent"), "100")
    cai_dat.find(qn("w:compat")).addprevious(cap_nhat)
    do(than)
    nguon_dan = False
    for p in tl.paragraphs:  # chú thích bảng nằm trên bảng và dính liền với bảng
        if p.text == "Tài liệu tham khảo":
            nguon_dan = True
        elif nguon_dan:  # địa chỉ web dài mà căn đều hai bên thì chữ bị giãn
            p.alignment, p.paragraph_format.line_spacing = WD_ALIGN_PARAGRAPH.LEFT, 1.0
            for r in p.runs:
                r.font.size = Pt(11.5)
        elif p.style.name == "Normal" and "\t" not in p.text and re.match(r"Bảng \d+\.\d+\. ", p.text):
            so, _, con = p.text.partition(". ")
            p.clear()
            p.style = tl.styles["Caption"]
            p.alignment, p.paragraph_format.keep_with_next = WD_ALIGN_PARAGRAPH.CENTER, True
            p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(6), Pt(4)
            p.add_run(so + ". ").bold = True
            p.add_run(con)
    xam = RGBColor(0x5B, 0x6A, 0x84)
    dau, chan = s.header.paragraphs[0], s.footer.paragraphs[0]
    dau.alignment, chan.alignment = WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.CENTER
    dau.add_run("OGK · Báo cáo đồ án Mạng máy tính").italic = True
    truong(chan, "PAGE", "1")
    for r in dau.runs + chan.runs:
        r.font.size, r.font.color.rgb = Pt(10), xam
    tl.core_properties.title, tl.core_properties.author, tl.core_properties.language = "Báo cáo đồ án OGK", "Nhóm OGK", "vi-VN"
    tl.save(dich)
    if trang is None and (so := trang_cua_muc(dich, muc, ngan(hinh), ngan(bang))):  # dựng lần hai để mục lục có số trang
        return tao_docx(nguon, dich, so)
    print("  xong", dich)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--docx", action="store_true")
    a = ap.parse_args()
    ca_hai = not (a.pdf or a.docx)
    ve_so_do()
    if a.pdf or ca_hai:
        tao_pdf(DOCS / "nguon" / "BaoCaoKyThuatMang.md", DOCS / "BaoCaoKyThuatMang.pdf")
    if a.docx or ca_hai:
        tao_docx(DOCS / "nguon" / "BaoCao.md", DOCS / "BaoCao.docx")


if __name__ == "__main__":
    main()
