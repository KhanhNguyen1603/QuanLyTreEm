"""Xuất hình và font cho khay từ hình và font của web, để hai bên cùng một phong cách.

Kết quả nằm trong agent/khay/hinh và agent/khay/font, đã commit sẵn: người cài đặt KHÔNG cần chạy file này.
Chỉ chạy lại khi đổi hình, cần rsvg-convert (gói librsvg) và fonttools:
    uv run --no-project --with "fonttools[woff]" --with pillow python tools/xuat_hinh_khay.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

from fontTools import merge, ttLib
from fontTools.varLib import instancer
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ve_nhan_vat as ve  # noqa: E402

GOC = Path(__file__).resolve().parent.parent
WEB = GOC / "dashboard" / "static"
RA = GOC / "agent" / "khay"
GAP = 3  # xuất lớn gấp 3 để màn hình Windows phóng to 125-200% vẫn nét


def nen_khay():
    """Nền trời 400x680: mây và sao nằm hai bên, chừa giữa cho vòng giờ."""
    return ('<defs><linearGradient id="t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfeaff"/><stop offset=".6" stop-color="#f4fdff"/>'
            '</linearGradient></defs><rect width="400" height="680" fill="url(#t)"/>'
            + ve.may(-22, 48, .8) + ve.may(326, 78, .95) + ve.may(10, 232, .55, mo=.9) + ve.may(338, 246, .5, mo=.9)
            + ve.sao(50, 146, .95, xoay=-12) + ve.sao(352, 48, .75, "#ffb27a", 12) + ve.sao(364, 190, .8, xoay=10) + ve.sao(74, 262, .65, "#ffb27a", -8))


def dong_ho_cat():
    n = f'stroke="{ve.VIEN}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"'
    return (f'<path d="M27 16H73C73 38 60 42 56 50C60 58 73 62 73 84H27C27 62 40 58 44 50C40 42 27 38 27 16Z" fill="#e9f8ff" {n}/>'
            '<path d="M35 30H65C62 38 54 41 50 47C46 41 38 38 35 30ZM33 80C34 70 44 68 50 61C56 68 66 70 67 80Z" fill="#ffb21f"/>'
            f'<path d="M20 15H80M20 85H80" stroke="{ve.VIEN}" stroke-width="13" stroke-linecap="round"/><path d="M21 15H79M21 85H79" stroke="#ffa630" stroke-width="5" stroke-linecap="round"/>')


def may_tinh():
    n = f'stroke="{ve.VIEN}" stroke-width="6" stroke-linejoin="round"'
    return f'<rect x="20" y="20" width="60" height="44" rx="7" fill="#59c4e8" {n}/><path d="M28 28h20l-12 20h-8z" fill="#fff" opacity=".45"/><path d="M8 70H92L86 81H14Z" fill="#dfe8ef" {n}/>'


def lich():
    n = f'stroke="{ve.VIEN}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"'
    return f'<rect x="16" y="22" width="68" height="62" rx="11" fill="#fff" {n}/><path d="M16 42V33A11 11 0 0 1 27 22H73A11 11 0 0 1 84 33V42Z" fill="#ff8d78" {n}/><path d="M34 14V28M66 14V28" {n}/><path d="M35 62l10 10 20-19" fill="none" stroke="#22b573" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'


def dau(dung):
    net = "M30 52l14 14 27-30" if dung else "M34 34L66 66M66 34L34 66"
    return (f'<circle cx="50" cy="50" r="44" fill="{"#37d08a" if dung else "#ff8d78"}"/>'
            f'<path d="{net}" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>')


def o_danh_dau(chon):
    nen, vien = ("#37d08a", "#14a866") if chon else ("#ffffff", "#7f9db3")
    net = '<path d="M28 52l15 15 29-32" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>' if chon else ""
    return f'<rect x="6" y="6" width="88" height="88" rx="24" fill="{nen}" stroke="{vien}" stroke-width="7"/>{net}'


def ra_png(svg, ten, rong):
    subprocess.run(["rsvg-convert", "-w", str(rong * GAP), "-o", RA / "hinh" / f"{ten}.png", svg], check=True)


def ra_font(ten, ho, thuong, dam):
    """Windows chỉ hiểu 'thường' và 'đậm', nên cắt font biến thiên của web thành đúng hai kiểu, gộp phần tiếng Việt vào."""
    for kieu, do_dam in (("Regular", thuong), ("Bold", dam)):
        phan = []
        with tempfile.TemporaryDirectory() as tam:
            for bo in ("latin", "vietnamese"):
                f = instancer.instantiateVariableFont(ttLib.TTFont(WEB / "font" / f"{ten}-{bo}-wght-normal.woff2"), {"wght": do_dam})
                f.flavor = None
                phan.append(f"{tam}/{bo}.ttf")
                f.save(phan[-1])
            f = merge.Merger().merge(phan)
        for ma, chu in ((1, ho), (2, kieu), (3, f"{ho} {kieu}"), (4, f"{ho} {kieu}"), (6, f"{ho}-{kieu}".replace(" ", "")), (16, None), (17, None)):
            f["name"].removeNames(nameID=ma)
            if chu:
                f["name"].setName(chu, ma, 3, 1, 0x409)
        dam_ = kieu == "Bold"
        f["OS/2"].usWeightClass = 700 if dam_ else 400
        f["OS/2"].fsSelection = f["OS/2"].fsSelection & ~0b1100001 | (0b100000 if dam_ else 0b1000000)
        f["head"].macStyle = int(dam_)
        f.save(RA / "font" / f"{ho.replace(' ', '')}-{kieu}.ttf")


if __name__ == "__main__":
    for thu_muc in ("hinh", "font"):
        (RA / thu_muc).mkdir(parents=True, exist_ok=True)
    for ten in ("ho", "gau", "gau-truc", "tho", "gau-tim", *ve.BAN_MOI):
        ra_png(WEB / "hinh" / f"{ten}.svg", ten, 100)
    with tempfile.TemporaryDirectory() as tam:
        ve.RA = Path(tam)
        for ten, khung, noi_dung, rong in (("nen", "0 0 400 680", nen_khay(), 400), ("dong-ho-cat", "0 0 100 100", dong_ho_cat(), 32),
                                           ("may-tinh", "0 0 100 100", may_tinh(), 32), ("lich", "0 0 100 100", lich(), 32),
                                           ("co", "0 0 100 100", dau(True), 26), ("khong", "0 0 100 100", dau(False), 26),
                                           *((f"{t}-chon", "0 0 100 100", o_danh_dau(d), 32) for t, d in (("da", True), ("chua", False))),
                                           ("ho-cuoi", "8 12 184 178", ve.dau_ho("cuoi", True), 100),
                                           ("gau-cuoi", "8 12 184 178", ve.dau_gau("cuoi", True), 100),
                                           *((f"nhom-{t}", "0 0 100 100", h, 76) for t, h in ve.hinh_nhom().items())):
            ve.ghi(ten, khung, noi_dung)
            ra_png(Path(tam) / f"{ten}.svg", ten, rong)
    subprocess.run(["rsvg-convert", "-w", "256", "-o", RA / "hinh" / "ogk.png", WEB / "ogk.svg"], check=True)
    Image.open(RA / "hinh" / "ogk.png").save(RA / "hinh" / "ogk.ico", sizes=[(s, s) for s in (16, 20, 24, 32, 48, 64, 256)])
    ra_font("baloo-2", "OGK Baloo", 600, 800)
    ra_font("nunito", "OGK Nunito", 600, 800)
    for ten in ("baloo-2", "nunito"):
        (RA / "font" / f"{ten}-LICENSE").write_bytes((WEB / "font" / f"{ten}-LICENSE").read_bytes())
    print("Đã xuất vào", RA)
