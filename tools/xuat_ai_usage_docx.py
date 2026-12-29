"""Chuyển docs/AI_USAGE.md thành docs/AI_USAGE.docx đồng bộ phong cách với docs/BaoCao.docx.

Chạy:
    .venv-linux/bin/python tools/xuat_ai_usage_docx.py
"""
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import markdown
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

GOC = Path(__file__).resolve().parent.parent
DOCS = GOC / "docs"
NGUON = DOCS / "AI_USAGE.md"
DICH = DOCS / "AI_USAGE.docx"
LOGO = DOCS / "anh" / "logo-ogk.png"

DAM = "#1f3a5f"
CAM = "#e8710a"
CAM_DAM = "#b85000"
CHU = "#1c1c1c"
XAM = "#5b6a84"


def rgb(hex_mau):
    return RGBColor.from_string(hex_mau.lstrip("#").upper())


def to_nen(o, mau):
    nen = OxmlElement("w:shd")
    for k, v in (("val", "clear"), ("color", "auto"), ("fill", mau.lstrip("#").upper())):
        nen.set(qn(f"w:{k}"), v)
    o._tc.get_or_add_tcPr().append(nen)


def ke_vien(t, le=(70, 100), **mau):
    canh = "".join(
        f'<w:{c} w:val="single" w:sz="{mau[c][1]}" w:space="0" w:color="{mau[c][0].lstrip("#")}"/>'
        if c in mau else f'<w:{c} w:val="nil"/>'
        for c in ("top", "left", "bottom", "right", "insideH", "insideV")
    )
    pr = t._tbl.tblPr
    bo = next(iter(pr.xpath("./w:tblLayout")), None)
    vien = parse_xml(f'<w:tblBorders {nsdecls("w")}>{canh}</w:tblBorders>')
    lep = parse_xml(
        f'<w:tblCellMar {nsdecls("w")}>'
        f'<w:top w:w="{le[0]}" w:type="dxa"/><w:left w:w="{le[1]}" w:type="dxa"/>'
        f'<w:bottom w:w="{le[0]}" w:type="dxa"/><w:right w:w="{le[1]}" w:type="dxa"/>'
        f"</w:tblCellMar>"
    )
    if bo is not None:
        bo.addprevious(vien)
        bo.addnext(lep)
    else:
        pr.append(vien)
        pr.append(lep)


def truong(doan, lenh, cho=""):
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


def so_moi(tl):
    bang = tl.part.numbering_part.element
    goc = tl.styles["List Number"].element.pPr.numPr.numId.val
    kieu = next(n for n in bang.num_lst if n.numId == goc).abstractNumId.val
    num = bang.add_num(kieu)
    num.add_lvlOverride(0).add_startOverride(1)
    return num.numId


def gan_so(doan, so):
    p = doan._p.get_or_add_pPr().get_or_add_numPr()
    p.get_or_add_ilvl().val, p.get_or_add_numId().val = 0, so


def ve_the(tl, ds):
    t = tl.add_table(1, len(ds))
    t.autofit = False
    ke_vien(t, (110, 70), top=(CAM, 24), insideV=("#ffffff", 48))
    for o, (so, chu) in zip(t.rows[0].cells, ds):
        o.width = Cm(16 / len(ds))
        to_nen(o, "#eef4fa")
        for i, p in enumerate((o.paragraphs[0], o.add_paragraph())):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(2 if i == 0 else 0)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run((so, chu)[i].strip())
            r.bold = i == 0
            r.font.size = Pt(18 if i == 0 else 9.5)
            r.font.color.rgb = rgb(DAM if i == 0 else "#3c4a60")
    p = tl.add_paragraph()
    p.paragraph_format.space_after = Pt(4)


def ve_bang(tl, dong, trong_log=False):
    if not dong:
        return
    cot = max(map(len, dong))
    if cot == 0:
        return
    chu = [["".join(t[0] for t in d[i]) if i < len(d) else "" for d in dong] for i in range(cot)]
    nho = [max(max((len(tu) for tu in re.split(r"\s+", o)), default=1) for o in c) * 0.18 + 0.6 for c in chu]
    muon = [max(sum(map(len, c)) / max(len(c), 1), max(map(len, c), default=1) * 0.45) ** 0.78 for c in chu]
    nho = [min(n, 4.2) for n in nho]
    con = max(0, 16 - sum(nho))
    tong_muon = sum(muon) or 1
    rong = [n + con * m / tong_muon for n, m in zip(nho, muon)]
    rong = [r * 16 / sum(rong) for r in rong]

    t = tl.add_table(len(dong), cot)
    t.autofit = False
    ke_vien(t, (60, 85), **{c: ("#d5dee8", 4) for c in ("top", "left", "bottom", "right", "insideH", "insideV")})
    co_chu = Pt(9.5 if trong_log else 10.5)
    co_ma = Pt(8.5 if trong_log else 9.0)
    for i, d in enumerate(dong):
        hang = t.rows[i]._tr.get_or_add_trPr()
        hang.append(OxmlElement("w:cantSplit"))
        if i == 0:
            hang.append(OxmlElement("w:tblHeader"))
        for j in range(cot):
            o = t.cell(i, j)
            o.width = Cm(rong[j])
            p = o.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for ch, dam, ma, ng in (d[j] if j < len(d) else []):
                r = p.add_run(ch)
                r.bold = True if (dam or i == 0) else None
                r.italic = True if ng else None
                if ma:
                    r.style = "MaTrongDong"
                    r.font.size = co_ma
                else:
                    r.font.size = co_chu
                if i == 0:
                    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            if i == 0:
                to_nen(o, DAM)
            elif i % 2 == 0:
                to_nen(o, "#f3f7fb")
    for j, r in enumerate(rong):
        t.columns[j].width = Cm(r)
    p = tl.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 0.6


class ChuyenHtmlSangDocx(HTMLParser):
    def __init__(self, tl, trong_log=False):
        super().__init__()
        self.tl = tl
        self.trong_log = trong_log
        self.doan = None
        self.bang = None
        self.ds = []
        self.trich = False
        self.pre = False
        self.dam = 0
        self.nghieng = 0
        self.ma = 0

    def _tao_doan_thuong(self, style_name="Normal"):
        p = self.tl.add_paragraph(style=style_name)
        if self.trong_log:
            if style_name == "Normal":
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.18
                p.paragraph_format.space_after = Pt(4)
            elif style_name in ("List Bullet", "List Number"):
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.15
                p.paragraph_format.space_after = Pt(2)
        return p

    def _them_vach_ngang(self):
        p = self.tl.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(8)
        ppr = p._p.get_or_add_pPr()
        ppr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="D5DEE8"/></w:pBdr>'))

    def handle_starttag(self, the, attrs):
        if the in ("h1", "h2", "h3", "h4", "h5", "h6"):
            cap = int(the[1])
            if cap == 1:
                self.doan = self.tl.add_heading("", level=1)
            elif cap == 2:
                self.doan = self.tl.add_heading("", level=1)
            elif cap == 3:
                self.doan = self.tl.add_heading("", level=2)
            elif cap == 4:
                self.doan = self.tl.add_heading("", level=3)
            else:
                p = self.tl.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(7)
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.keep_with_next = True
                p.paragraph_format.line_spacing = 1.15
                self.doan = p
                self.dam += 1
        elif the == "hr":
            self._them_vach_ngang()
        elif the == "p":
            if self.trich:
                self.doan = self.tl.add_paragraph(style="Trich")
            else:
                self.doan = self._tao_doan_thuong("Normal")
        elif the == "blockquote":
            self.trich = True
        elif the == "ul":
            self.ds.append(("ul", None))
        elif the == "ol":
            self.ds.append(("ol", so_moi(self.tl)))
        elif the == "li":
            if self.trich and self.trong_log:
                p = self.tl.add_paragraph(style="ThaoTacLog")
                p.paragraph_format.left_indent = Cm(0.9)
                r = p.add_run("• ")
                r.font.size = Pt(9.5)
                r.font.color.rgb = rgb(XAM)
                self.doan = p
            else:
                loai, so = self.ds[-1] if self.ds else ("ul", None)
                self.doan = self._tao_doan_thuong("List Number" if loai == "ol" else "List Bullet")
                if loai == "ol" and so is not None:
                    gan_so(self.doan, so)
        elif the == "pre":
            self.pre = True
            self.doan = self.tl.add_paragraph(style="Ma")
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
        elif the == "code" and not self.pre:
            self.ma += 1
        elif the == "br" and self.doan is not None:
            self.doan.add_run().add_break()

    def handle_endtag(self, the):
        if the in ("h5", "h6"):
            self.dam = max(0, self.dam - 1)
            self.doan = None
        elif the in ("h1", "h2", "h3", "h4", "p", "li", "pre"):
            if self.doan is not None and self.trong_log and the == "p" and not self.trich:
                self._to_nhan_hoi_thoai(self.doan)
            self.doan = None
            if the == "pre":
                self.pre = False
        elif the in ("ul", "ol"):
            if self.ds:
                self.ds.pop()
        elif the == "blockquote":
            self.trich = False
        elif the == "table":
            ve_bang(self.tl, self.bang, trong_log=self.trong_log)
            self.bang = None
        elif the == "strong":
            self.dam = max(0, self.dam - 1)
        elif the == "em":
            self.nghieng = max(0, self.nghieng - 1)
        elif the == "code" and not self.pre:
            self.ma = max(0, self.ma - 1)

    def _to_nhan_hoi_thoai(self, p):
        txt = p.text.lstrip()
        if txt.startswith("SINH VIÊN:"):
            p.paragraph_format.space_before = Pt(8)
            ppr = p._p.get_or_add_pPr()
            ppr.insert_element_before(
                parse_xml(f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="24" w:space="6" w:color="{DAM[1:]}"/></w:pBdr>'),
                "w:shd", "w:tabs", "w:spacing", "w:ind", "w:jc",
            )
            p.paragraph_format.left_indent = Cm(0.35)
            for r in p.runs:
                if "SINH VIÊN:" in r.text:
                    r.font.color.rgb = rgb(DAM)
                    break
        elif txt.startswith("AI:"):
            p.paragraph_format.space_before = Pt(5)
            for r in p.runs:
                if "AI:" in r.text:
                    r.font.color.rgb = rgb(CAM_DAM)
                    break

    def handle_data(self, chu):
        if self.bang is not None:
            if chu.strip(" ") == "\n":
                return
            if self.bang and self.bang[-1] and isinstance(self.bang[-1][-1], list):
                if chu.strip() or self.bang[-1][-1]:
                    self.bang[-1][-1].append((chu, self.dam, self.ma, self.nghieng))
            return
        if self.doan is None:
            return
        if self.pre:
            r = self.doan.add_run(chu.rstrip("\n"))
            r.font.name = "Consolas"
            r.font.size = Pt(8.5 if self.trong_log else 9.5)
            return
        if not (chu.strip() or self.doan.runs):
            return
        r = self.doan.add_run(chu.replace("\n", " "))
        r.bold = True if self.dam else None
        r.italic = True if self.nghieng else None
        if self.ma:
            r.style = "MaTrongDong"
            if self.trong_log:
                r.font.size = Pt(9.5)
        elif self.trich and self.trong_log:
            r.font.size = Pt(10.5)
            r.font.color.rgb = rgb("#2b2320")
        elif self.trong_log and self.doan.style.name in ("Normal", "List Bullet", "List Number"):
            r.font.size = Pt(11)


def trang_cua_muc(tep, muc):
    goc = Path("/opt/onlyoffice/desktopeditors/converter")
    chu = Path.home() / ".local/share/onlyoffice/desktopeditors/data/fonts"
    if not (goc / "x2t").exists() or not shutil.which("pdftotext"):
        return {}
    with tempfile.TemporaryDirectory() as d:
        pdf, lenh = Path(d) / "a.pdf", Path(d) / "a.xml"
        lenh.write_text(
            f'<?xml version="1.0" encoding="utf-8"?><TaskQueueDataConvert>'
            f"<m_sFileFrom>{tep}</m_sFileFrom><m_sFileTo>{pdf}</m_sFileTo>"
            f"<m_nFormatTo>513</m_nFormatTo><m_sFontDir>{chu}</m_sFontDir>"
            f"<m_sAllFontsPath>{chu / 'AllFonts.js'}</m_sAllFontsPath>"
            f"<m_sTempDir>{d}</m_sTempDir></TaskQueueDataConvert>",
            encoding="utf-8",
        )
        subprocess.run(
            [str(goc / "x2t"), str(lenh)],
            cwd=goc,
            env={**os.environ, "LD_LIBRARY_PATH": str(goc)},
            capture_output=True,
            timeout=180,
        )
        if not pdf.exists():
            return {}
        trang = subprocess.run(
            ["pdftotext", "-layout", str(pdf), "-"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split("\f")
    ra = {}
    gon = lambda s: re.sub(r"\s+", " ", s).strip()
    tu = 2  # bỏ qua trang bìa và trang mục lục
    for _, tieu_de in muc:
        muc_gon = gon(tieu_de)
        for i in range(tu, len(trang)):
            if any(
                gon(x) and (muc_gon.startswith(gon(x)) and len(gon(x)) >= min(len(muc_gon), 24) or gon(x).startswith(muc_gon))
                for x in trang[i].splitlines()
            ):
                ra[tieu_de] = i + 1
                tu = i
                break
    return ra


def tao_muc_luc(tl, muc, so_trang):
    def dau(p, kieu):
        r = OxmlElement("w:r")
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), kieu)
        r.append(e)
        p._p.append(r)

    p = None
    for n, (cap, chu) in enumerate(muc):
        p = tl.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.75 if cap == 2 else 0)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(3 if cap == 1 else 1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.tab_stops.add_tab_stop(Cm(16), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        if n == 0:
            dau(p, "begin")
            lenh = p.add_run()._r
            e = OxmlElement("w:instrText")
            e.set(qn("xml:space"), "preserve")
            e.text = r'TOC \o "1-2" \h \z \u'
            lenh.append(e)
            dau(p, "separate")
        r = p.add_run(f"{chu}\t{so_trang.get(chu, '')}")
        r.bold = cap == 1
        r.font.size = Pt(11.5 if cap == 1 else 10.5)
        if cap == 1:
            r.font.color.rgb = rgb(DAM)
    if p is not None:
        dau(p, "end")


def ve_bia(tl):
    def dong(chu, co, dam=False, m=CHU, truoc=0, sau=0, nghieng=False):
        p = tl.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(truoc)
        p.paragraph_format.space_after = Pt(sau)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(chu)
        r.bold = dam
        r.italic = nghieng
        r.font.size = Pt(co)
        r.font.color.rgb = rgb(m)
        return p

    dong("ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH", 13, True, DAM, 0, 2)
    dong("TRƯỜNG ĐẠI HỌC KHOA HỌC TỰ NHIÊN", 13, True, DAM, 0, 2)
    dong("Khoa Công nghệ Thông tin · Môn Mạng máy tính", 12, False, DAM, 0, 24)

    if LOGO.exists():
        p = tl.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(14)
        p.add_run().add_picture(str(LOGO), width=Cm(2.8))

    dong("ĐỒ ÁN MÔN HỌC · PHỤ LỤC BẮT BUỘC", 13.5, True, CAM, 6, 8)
    dong("NHẬT KÝ VÀ KHAI BÁO\nSỬ DỤNG CÔNG CỤ AI", 23, True, DAM, 0, 10)
    dong("Đề tài: Xây dựng ứng dụng hỗ trợ quản lý việc sử dụng máy tính của trẻ em\n(OpenGuard Kids)", 13, False, XAM, 0, 24, True)

    ve_the(tl, [
        ("508", "Test đạt trên Windows 11"),
        ("50 / 50", "Tên miền chặn · 0% nhầm"),
        ("10 trích đoạn", "Hội thoại tiêu biểu đã biên tập"),
        ("0 lộ lọt", "Bí mật đã ẩn [ĐÃ CHE]"),
    ])

    thong_tin = [
        ("Công cụ AI sử dụng", "Claude Code (Anthropic)"),
        ("Thời gian thực hiện", "24/12/2026 – 29/12/2026"),
        ("Nội dung tài liệu", "Khai báo phạm vi AI, nhật ký theo mốc thời gian, tổng hợp lỗi & kiểm chứng, phụ lục trích đoạn hội thoại tiêu biểu"),
        ("Giảng viên hướng dẫn", "[ĐIỀN TÊN GIẢNG VIÊN]"),
        ("Nhóm sinh viên", "[ĐIỀN HỌ TÊN & MSSV CÁC THÀNH VIÊN]"),
    ]
    t = tl.add_table(len(thong_tin), 2)
    t.autofit = False
    ke_vien(t, (85, 110), top=(CAM, 12), bottom=(CAM, 12), insideH=("#d5dee8", 4))
    for h, (nhan, gia_tri) in zip(t.rows, thong_tin):
        for o, chu, rong, dam in zip(h.cells, (nhan, gia_tri), (5.0, 11.0), (True, False)):
            o.width = Cm(rong)
            p = o.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(chu)
            r.bold = dam
            r.font.size = Pt(11.5)
            if chu.startswith("[ĐIỀN"):
                from docx.enum.text import WD_COLOR_INDEX
                r.font.highlight_color = WD_COLOR_INDEX.YELLOW
            elif dam:
                r.font.color.rgb = rgb(DAM)

    dong("Thành phố Hồ Chí Minh, tháng 12 năm 2026", 12, False, DAM, 36, 0)


def dung_docx(so_trang=None):
    tl = Document()
    for ma, r in list(tl.part.rels.items()):
        if r.reltype.endswith("stylesWithEffects"):
            tl.part.rels.pop(ma, None)

    s = tl.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(3.0), Cm(2.0), Cm(2.3), Cm(2.2)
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

    xanh_dam = rgb(DAM)
    for ten_kieu, co in (("Normal", 12.5), ("Heading 1", 17), ("Heading 2", 14), ("Heading 3", 12.5)):
        k = tl.styles[ten_kieu]
        k.font.name = "Times New Roman"
        k.font.size = Pt(co)
        k.font.color.rgb = rgb(CHU) if ten_kieu == "Normal" else xanh_dam
        f = k.element.get_or_add_rPr().get_or_add_rFonts()
        for t in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            f.attrib.pop(qn(f"w:{t}"), None)
        for t in ("ascii", "hAnsi", "eastAsia", "cs"):
            f.set(qn(f"w:{t}"), "Times New Roman")
        k.paragraph_format.space_after = Pt(6)
        if ten_kieu.startswith("Heading"):
            k.font.bold = True
            k.paragraph_format.keep_with_next = True
            k.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
            k.paragraph_format.space_before = Pt(18 if co == 17 else 12)
            k.paragraph_format.space_after = Pt(7 if co == 17 else 4)

    vach = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="16" w:space="4" w:color="{CAM[1:]}"/></w:pBdr>')
    kieu1 = tl.styles["Heading 1"].element.get_or_add_pPr()
    kieu1.insert_element_before(vach, "w:shd", "w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:spacing", "w:ind", "w:jc", "w:outlineLvl")

    tl.styles["Normal"].paragraph_format.line_spacing = 1.35
    tl.styles["Normal"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for ten_kieu in ("List Bullet", "List Number"):
        tl.styles[ten_kieu].paragraph_format.space_after = Pt(3)
        tl.styles[ten_kieu].paragraph_format.line_spacing = 1.3

    ma = tl.styles.add_style("Ma", WD_STYLE_TYPE.PARAGRAPH)
    ma.font.name, ma.font.size = "Consolas", Pt(9.0)
    ma.paragraph_format.line_spacing = 1.05
    ma.paragraph_format.left_indent = Cm(0.5)
    ma.paragraph_format.space_after = Pt(4)
    ppr_ma = ma.element.get_or_add_pPr()
    ppr_ma.insert_element_before(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F4F6F9"/>'), "w:tabs", "w:spacing", "w:ind", "w:jc")

    m2 = tl.styles.add_style("MaTrongDong", WD_STYLE_TYPE.CHARACTER)
    m2.font.name, m2.font.size, m2.font.color.rgb = "Consolas", Pt(10.5), xanh_dam

    tr = tl.styles.add_style("Trich", WD_STYLE_TYPE.PARAGRAPH)
    tr.base_style = tl.styles["Normal"]
    tr.paragraph_format.left_indent, tr.paragraph_format.right_indent = Cm(0.4), Cm(0.2)
    tr.paragraph_format.space_before, tr.paragraph_format.space_after = Pt(4), Pt(6)
    tr.paragraph_format.line_spacing = 1.18
    tr.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    ppr = tr.element.get_or_add_pPr()
    ppr.insert_element_before(parse_xml(f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="24" w:space="6" w:color="{CAM[1:]}"/></w:pBdr>'), "w:shd", "w:tabs", "w:spacing", "w:ind", "w:jc")
    ppr.insert_element_before(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="FFF4E6"/>'), "w:tabs", "w:spacing", "w:ind", "w:jc")

    log_st = tl.styles.add_style("ThaoTacLog", WD_STYLE_TYPE.PARAGRAPH)
    log_st.base_style = tl.styles["Normal"]
    log_st.font.size = Pt(9.5)
    log_st.font.color.rgb = rgb("#4b5563")
    log_st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    log_st.paragraph_format.left_indent = Cm(0.55)
    log_st.paragraph_format.space_before = Pt(1)
    log_st.paragraph_format.space_after = Pt(1.5)
    log_st.paragraph_format.line_spacing = 1.08
    ppr_log = log_st.element.get_or_add_pPr()
    ppr_log.insert_element_before(parse_xml(f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="12" w:space="6" w:color="CBD5E1"/></w:pBdr>'), "w:shd", "w:tabs", "w:spacing", "w:ind", "w:jc")
    ppr_log.insert_element_before(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F8FAFC"/>'), "w:tabs", "w:spacing", "w:ind", "w:jc")

    nd = NGUON.read_text(encoding="utf-8")
    # Bỏ tiêu đề H1 + 4 dòng metadata đầu vì đã đưa vào trang bìa
    vi_tri_muc0 = nd.index("## 0.")
    than = nd[vi_tri_muc0:]
    vi_tri_phu_luc = than.index("## 5. Phụ lục:")
    phan_chinh = than[:vi_tri_phu_luc].rstrip()
    phan_log = than[vi_tri_phu_luc:].strip()

    # Rút danh sách đề mục (## và ###) cho Mục lục, bỏ dấu backtick nếu có
    muc = []
    for m in re.finditer(r"^(#{2,3})\s+(.+)$", than, re.M):
        cap = 1 if len(m.group(1)) == 2 else 2
        sach = re.sub(r"`([^`]+)`", r"\1", m.group(2).strip())
        muc.append((cap, sach))

    ve_bia(tl)
    tl.add_page_break()

    p_ml = tl.add_paragraph()
    p_ml.paragraph_format.space_after = Pt(10)
    p_ml.paragraph_format.keep_with_next = True
    r_ml = p_ml.add_run("MỤC LỤC")
    r_ml.bold = True
    r_ml.font.size = Pt(17)
    r_ml.font.color.rgb = xanh_dam
    tao_muc_luc(tl, muc, so_trang or {})
    tl.add_page_break()

    # Cập nhật tự động trường Word khi mở
    cap_nhat = OxmlElement("w:updateFields")
    cap_nhat.set(qn("w:val"), "true")
    cai_dat = tl.settings.element
    if (z := cai_dat.find(qn("w:zoom"))) is not None:
        z.set(qn("w:percent"), "100")
    if (cp := cai_dat.find(qn("w:compat"))) is not None:
        cp.addprevious(cap_nhat)

    # Phần chính (Mục 0–4)
    html_chinh = markdown.markdown(phan_chinh, extensions=["tables", "fenced_code", "sane_lists"])
    ChuyenHtmlSangDocx(tl, trong_log=False).feed(html_chinh)

    # Sang trang mới cho Mục 5 — Phụ lục Log
    # Chèn dòng trống ">" giữa tiêu đề cụm thao tác và danh sách bullet trong blockquote để markdown tách dòng gọn
    phan_log_dep = re.sub(r"(^> \*AI chạy[^\n]+\n)(> - )", r"\1>\n\2", phan_log, flags=re.M)
    tl.add_page_break()
    html_log = markdown.markdown(phan_log_dep, extensions=["tables", "fenced_code", "sane_lists"])
    ChuyenHtmlSangDocx(tl, trong_log=True).feed(html_log)

    # Header & Footer
    dau, chan = s.header.paragraphs[0], s.footer.paragraphs[0]
    dau.alignment, chan.alignment = WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.CENTER
    dau.add_run("OGK · Nhật ký và khai báo sử dụng công cụ AI").italic = True
    truong(chan, "PAGE", "1")
    for r in dau.runs + chan.runs:
        r.font.size = Pt(10)
        r.font.color.rgb = rgb(XAM)

    tl.core_properties.title = "Nhật ký và khai báo sử dụng công cụ AI — OpenGuard Kids"
    tl.core_properties.author = "Nhóm OGK"
    tl.core_properties.language = "vi-VN"

    tl.save(DICH)
    if so_trang is None and (so := trang_cua_muc(DICH, muc)):
        return dung_docx(so)
    print(f"Đã xuất xong: {DICH} ({DICH.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    dung_docx()
