"""Dựng docs/BaoCao.docx và docs/BaoCaoKyThuatMang.pdf từ các tệp Markdown trong docs/nguon/.

    python -m tools.tao_bao_cao            dựng cả hai và vẽ lại sơ đồ
    python -m tools.tao_bao_cao --pdf      chỉ phụ lục kỹ thuật mạng
    python -m tools.tao_bao_cao --docx     chỉ báo cáo chính

Dựng lại BaoCao.docx sẽ GHI ĐÈ tệp cũ. Đã sửa tay trong Word thì đừng chạy --docx nữa.
Cần Chromium, Chrome hoặc Edge để in PDF và vẽ sơ đồ. Thư viện nằm trong requirements-dev.txt.
"""

import argparse
import html
import os
import re
import shutil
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
    return {"so-do-kien-truc": kien_truc, "so-do-goi-tin": goi_tin, "so-do-ghep-may": ghep, "so-do-doi-luat": doi_luat, "goi-dns": bang_goi()}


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
@page { size: A4; margin: 2cm 2cm 2.2cm; @bottom-center { content: counter(page) " / " counter(pages); font: 9pt "Liberation Serif", serif } }
body { font: 11.5pt/1.45 "Times New Roman", "Liberation Serif", serif; color: #1c1c1c }
h1 { font-size: 21pt; margin: 0 0 6pt; text-align: center } h2 { font-size: 15pt; margin: 20pt 0 6pt; border-bottom: 1px solid #bbb; padding-bottom: 3pt }
h3 { font-size: 12.5pt; margin: 13pt 0 4pt } h2, h3 { break-after: avoid } p, li { margin: 4pt 0; orphans: 3; widows: 3 }
table { border-collapse: collapse; width: 100%; margin: 8pt 0; font-size: 10pt; line-height: 1.32 } tr { break-inside: avoid } thead { display: table-header-group }
th, td { border: 1px solid #b9b1a8; padding: 4pt 6pt; vertical-align: top; text-align: left } th { background: #f1ebe4 }
figure { margin: 10pt 0; text-align: center; break-inside: avoid } figure img { max-width: 100%; max-height: 8.5cm; border: 1px solid #ddd }
figcaption { font-style: italic; font-size: 10pt; margin-top: 4pt } code { font: 9.5pt "Liberation Mono", Consolas, monospace }
blockquote { margin: 8pt 0; padding: 4pt 10pt; border-left: 4px solid #e8710a; background: #fff6ea }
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
        self.ds, self.bang, self.trich = [], None, False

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
        elif the == "strong":
            self.dam += 1
        elif the == "em":
            self.nghieng += 1
        elif the == "code":
            self.ma += 1
        elif the == "br" and self.doan is not None:
            self.doan.add_run().add_break()
        elif the == "img":
            self._hinh(tt["src"], tt["alt"])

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
        elif the == "code":
            self.ma -= 1

    def handle_data(self, chu):
        if self.bang is not None and chu.strip(" ") == "\n":  # xuống dòng giữa các ô của HTML, không phải nội dung
            return
        if self.bang and self.bang[-1] and isinstance(self.bang[-1][-1], list) and (chu.strip() or self.bang[-1][-1]):
            self.bang[-1][-1].append((chu, self.dam, self.ma, self.nghieng))
        elif self.doan is not None and self.bang is None:
            if self.pre:
                viet(self.doan, chu.rstrip("\n"), 0, 0, 0)
            elif chu.strip() or self.doan.runs:
                viet(self.doan, chu.replace("\n", " "), self.dam, self.ma, self.nghieng)

    def _hinh(self, src, chu):
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.shared import Cm
        from PIL import Image
        tep = (self.goc / src).resolve()
        rong, cao = Image.open(tep).size
        w = min(16.0, 10.5 * rong / cao)
        self.doan.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self.doan.paragraph_format.keep_with_next = True
        self.doan.add_run().add_picture(str(tep), width=Cm(w))
        self.doan._p.xpath(".//wp:docPr")[0].set("descr", chu)
        self.tl.add_paragraph(chu, style="Caption").alignment = WD_ALIGN_PARAGRAPH.CENTER


def viet(doan, chu, dam, ma, nghieng):
    r = doan.add_run(chu)
    r.bold, r.italic = True if dam else None, True if nghieng else None
    if ma:
        r.style = "MaTrongDong"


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
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt
    cot = max(map(len, dong))
    # Cột nhiều chữ thì rộng hơn, nhưng cột ngắn nhất vẫn phải chứa vừa từ dài nhất của nó.
    chu = [["".join(t[0] for t in d[i]) if i < len(d) else "" for d in dong] for i in range(cot)]
    nho = [max(max((len(tu) for tu in re.split(r"\s+", o)), default=1) for o in c) * .2 + .5 for c in chu]
    muon = [max(sum(map(len, c)) / len(c), max(map(len, c)) * .45) ** .8 for c in chu]
    nho = [min(n, 5.5) for n in nho]
    con = max(0, 16 - sum(nho))
    rong = [n + con * m / sum(muon) for n, m in zip(nho, muon)]
    rong = [r * 16 / sum(rong) for r in rong]
    t = tl.add_table(len(dong), cot, style="Table Grid")
    t.autofit = False
    for i, d in enumerate(dong):
        hang = t.rows[i]._tr.get_or_add_trPr()
        hang.append(OxmlElement("w:cantSplit"))
        if i == 0:
            hang.append(OxmlElement("w:tblHeader"))
        for j in range(cot):
            o = t.cell(i, j)
            o.width = Cm(rong[j])
            p = o.paragraphs[0]
            p.paragraph_format.space_after = p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.line_spacing = 1.0
            for ch, dam, ma, ng in d[j] if j < len(d) else []:
                viet(p, ch, dam or i == 0, ma, ng)
            for r in p.runs:
                r.font.size = Pt(9 if r.style.name == "MaTrongDong" else 10.5)
            if i == 0:
                p.paragraph_format.keep_with_next = True  # hàng tiêu đề không nằm trơ ở cuối trang
                nen = OxmlElement("w:shd")
                for k, v in (("val", "clear"), ("color", "auto"), ("fill", "F1EBE4")):
                    nen.set(qn(f"w:{k}"), v)
                o._tc.get_or_add_tcPr().append(nen)
    for j, r in enumerate(rong):
        t.columns[j].width = Cm(r)
    tl.add_paragraph().paragraph_format.space_after = Pt(4)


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


def tao_docx(nguon, dich):
    from docx import Document
    from docx.enum.style import WD_STYLE_TYPE
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
    tl = Document()
    for ma, r in list(tl.part.rels.items()):  # bản kiểu chữ cũ trong tệp mẫu, Word đời mới không dùng nhưng vài trình xem đọc nhầm
        if r.reltype.endswith("stylesWithEffects"):
            tl.part.rels.pop(ma, None)
    s = tl.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(3), Cm(2), Cm(2.5), Cm(2.5)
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
    for ten_kieu, co in (("Normal", 13), ("Heading 1", 17), ("Heading 2", 14.5), ("Heading 3", 13), ("Title", 26), ("Caption", 11)):
        k = tl.styles[ten_kieu]
        k.font.name, k.font.size = "Times New Roman", Pt(co)
        k.font.color.rgb = RGBColor(0x1C, 0x1C, 0x1C)
        f = k.element.get_or_add_rPr().get_or_add_rFonts()
        for t in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            f.attrib.pop(qn(f"w:{t}"), None)
        for t in ("ascii", "hAnsi", "eastAsia", "cs"):
            f.set(qn(f"w:{t}"), "Times New Roman")
        k.paragraph_format.space_after = Pt(6)
        if ten_kieu.startswith("Heading"):
            k.font.bold, k.paragraph_format.keep_with_next, k.paragraph_format.space_before = True, True, Pt(14)
    tl.styles["Heading 1"].paragraph_format.page_break_before = False
    tl.styles["Normal"].paragraph_format.line_spacing = 1.25
    tl.styles["Caption"].font.bold, tl.styles["Caption"].font.italic = False, True
    for ten_kieu in ("List Bullet", "List Number"):
        tl.styles[ten_kieu].paragraph_format.space_after = Pt(3)
    ma = tl.styles.add_style("Ma", WD_STYLE_TYPE.PARAGRAPH)
    ma.font.name, ma.font.size, ma.paragraph_format.line_spacing = "Consolas", Pt(9.5), 1.0
    ma.paragraph_format.left_indent = Cm(.6)
    m2 = tl.styles.add_style("MaTrongDong", WD_STYLE_TYPE.CHARACTER)
    m2.font.name, m2.font.size = "Consolas", Pt(11)
    tr = tl.styles.add_style("Trich", WD_STYLE_TYPE.PARAGRAPH)
    tr.base_style = tl.styles["Normal"]
    tr.paragraph_format.left_indent, tr.font.color.rgb = Cm(.6), RGBColor(0xA8, 0x4A, 0x00)

    chu = nguon.read_text(encoding="utf-8")
    bia, _, than = chu.partition("\n---\n")
    for i, dong in enumerate(d for d in bia.splitlines() if d.strip()):
        p = tl.add_paragraph(dong.lstrip("# "), style="Title" if dong.startswith("# ") else None)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if i == 0:
            p.paragraph_format.space_before = Pt(60)
        if dong.startswith("# "):
            p.paragraph_format.space_before = Pt(110)
            for v in tl.styles["Title"].element.xpath("./w:pPr/w:pBdr"):  # bỏ vạch kẻ có sẵn trong kiểu Title
                v.getparent().remove(v)
    tl.add_page_break()
    p = tl.add_paragraph()
    p.add_run("MỤC LỤC").bold = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    truong(tl.add_paragraph(), r'TOC \o "1-2" \h \z \u', "Bấm chuột phải vào đây, chọn Update Field để hiện mục lục.")
    tl.add_page_break()
    cap_nhat = OxmlElement("w:updateFields")  # Word hỏi cập nhật mục lục ngay lúc mở
    cap_nhat.set(qn("w:val"), "true")
    cai_dat = tl.settings.element  # Word đòi các mục trong settings.xml đúng thứ tự
    cai_dat.find(qn("w:zoom")).set(qn("w:percent"), "100")
    cai_dat.find(qn("w:compat")).addprevious(cap_nhat)
    ViecDocx(tl, nguon.parent).feed(markdown.markdown(than, extensions=["tables", "fenced_code", "sane_lists"]))
    chan = s.footer.paragraphs[0]
    chan.alignment = WD_ALIGN_PARAGRAPH.CENTER
    truong(chan, "PAGE", "1")
    tl.core_properties.title, tl.core_properties.author, tl.core_properties.language = "Báo cáo đồ án OGK", "Nhóm OGK", "vi-VN"
    tl.save(dich)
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
