"""Vẽ nhân vật (hổ, gấu) và cảnh nền bằng SVG vào dashboard/static/hinh/.

Hình do nhóm tự vẽ bằng code, không lấy từ ảnh có sẵn. Muốn đổi màu hay nét thì sửa ở đây rồi chạy lại:
    python tools/ve_nhan_vat.py
"""

from pathlib import Path

RA = Path(__file__).resolve().parent.parent / "dashboard" / "static" / "hinh"
VIEN = "#5b2c17"
NET = f'stroke="{VIEN}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"'
HO = {"long": "#ffa630", "sang": "#ffc05c", "bung": "#fff8ec", "tai": "#f58b93"}
GAU = {"long": "#b8733d", "sang": "#cf8b52", "bung": "#f9d3a2", "tai": "#f0a08f"}


BIEU_TUONG = {
    "nha": "M4 11l8-7 8 7v8a2 2 0 0 1-2 2h-3v-6H9v6H6a2 2 0 0 1-2-2z",
    "thu": "M6 5h12a3 3 0 0 1 3 3v6a3 3 0 0 1-3 3h-6l-5 4v-4H6a3 3 0 0 1-3-3V8a3 3 0 0 1 3-3z",
    "bieu-do": "M5 20v-8M12 20V4M19 20v-5",
    "dong-ho": "M12 3a9 9 0 1 0 0 18a9 9 0 0 0 0-18zM12 7.500V12l3 2",
    "khien": "M12 3l8 3v6c0 5-3.500 8-8 9c-4.500-1-8-4-8-9V6zM9 12l2.200 2.200L15 10",
    "may": "M6 5h12a2 2 0 0 1 2 2v9H4V7a2 2 0 0 1 2-2zM2 20h20",
    "lich-su": "M4 12a8 8 0 1 0 2.500-5.800M4 4v4h4M12 8v4l3 2",
    "them": "M5 12h.01M12 12h.01M19 12h.01",
    "khoa": "M7.500 11h9a2.500 2.500 0 0 1 2.500 2.500v4a2.500 2.500 0 0 1-2.500 2.500h-9A2.500 2.500 0 0 1 5 17.500v-4A2.500 2.500 0 0 1 7.500 11zM8 11V8a4 4 0 0 1 8 0v3",
    "mo-khoa": "M7.500 11h9a2.500 2.500 0 0 1 2.500 2.500v4a2.500 2.500 0 0 1-2.500 2.500h-9A2.500 2.500 0 0 1 5 17.500v-4A2.500 2.500 0 0 1 7.500 11zM8 11V8a4 4 0 0 1 7.600-1.700",
    "ra": "M14 4h4a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-4M9 8l-4 4 4 4M5 12h10",
    "cong": "M12 5v14M5 12h14",
    "tru": "M5 12h14",
    "nguoi": "M12 4a4 4 0 1 0 0 8a4 4 0 0 0 0-8zM4 20c.500-4 3.500-6 8-6s7.500 2 8 6",
    "chep": "M10 8h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-8a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2zM5 16a1.500 1.500 0 0 1-1-1.500V6a2 2 0 0 1 2-2h8.500A1.500 1.500 0 0 1 16 5",
    "xoa": "M4 7h16M9 7V4.500h6V7M6 7l1 12a1.500 1.500 0 0 0 1.500 1.500h7A1.500 1.500 0 0 0 17 19l1-12",
    "chia-khoa": "M8 11a4 4 0 1 0 0 8a4 4 0 0 0 0-8zM11 12l8-8M16 7l3 3",
    "di": "M9 5l7 7-7 7",
    "gui": "M4 12L20 4l-5 16-3.500-6.500zM11.500 13.500L20 4",
}


def tai(mau):
    ds = ""
    for x in (46, 154):
        ds += f'<circle cx="{x}" cy="48" r="27" fill="{mau["long"]}" {NET}/><circle cx="{x}" cy="50" r="13" fill="{mau["tai"]}"/>'
    return ds


def mat(kieu):
    if kieu == "cuoi":  # mắt cười híp lại
        return f'<path d="M50 112q12-15 24 0M126 112q12-15 24 0" fill="none" {NET}/>'
    ds = ""
    for x in (64, 136):
        ds += (f'<ellipse cx="{x}" cy="108" rx="9" ry="11" fill="#3b1c0f"/>'
               f'<circle cx="{x + 3}" cy="103.500" r="3.600" fill="#fff"/><circle cx="{x - 3}" cy="112" r="1.800" fill="#fff"/>')
    return ds


def mieng(ha):
    mui = f'<path d="M89 119q11-6 22 0q1 9-11 13q-12-4-11-13z" fill="{VIEN}"/><ellipse cx="96" cy="121" rx="3.500" ry="1.800" fill="#fff" opacity=".55"/>'
    if ha:
        return (f'<path d="M83 138q17 7 34 0q-1 22-17 22t-17-22z" fill="#8d2b22" {NET.replace(chr(34)+"6"+chr(34), chr(34)+"5"+chr(34))}/>'
                f'<path d="M89 153q11-9 22 0q-4 7-11 7t-11-7z" fill="#ff7f7a"/>' + mui)
    return f'<path d="M100 131v6M100 137q-9 11-20 4M100 137q9 11 20 4" fill="none" {NET.replace(chr(34)+"6"+chr(34), chr(34)+"5"+chr(34))}/>' + mui


MA = '<ellipse cx="42" cy="134" rx="11" ry="7" fill="#ff8f7d" opacity=".55"/><ellipse cx="158" cy="134" rx="11" ry="7" fill="#ff8f7d" opacity=".55"/>'
DAU = "M100 30C152 30 186 64 186 110C186 156 148 180 100 180C52 180 14 156 14 110C14 64 48 30 100 30Z"


def dau_ho(kieu="mo", ha=False):
    soc = "".join(f'<path d="{d}" fill="{VIEN}"/>' for d in (
        "M95 32q5-3 10 0l-2 30q-3 4-6 0z",
        "M73 37q5-4 9-3l5 18q-1 5-6 2z", "M127 37q-5-4-9-3l-5 18q1 5 6 2z",
        "M17 92q14 0 24 8q2 5-4 5q-12-3-22-2z", "M183 92q-14 0-24 8q-2 5 4 5q12-3 22-2z",
        "M15 113q10-1 18 4q2 5-4 5q-7-1-13 1z", "M185 113q-10-1-18 4q-2 5 4 5q7-1 13 1z"))
    return (tai(HO) + f'<path d="{DAU}" fill="{HO["long"]}"/>'
            f'<path d="M100 36C140 36 170 58 178 88C150 60 120 54 100 54S50 60 22 88C30 58 60 36 100 36Z" fill="{HO["sang"]}"/>'
            f'<path d="M17 130C40 134 60 130 76 114C86 104 92 98 100 98S114 104 124 114C140 130 160 134 183 130C174 163 141 178 100 178S26 163 17 130Z" fill="{HO["bung"]}"/>'
            + soc + f'<path d="{DAU}" fill="none" {NET}/>' + MA + mat(kieu) + mieng(ha))


def dau_gau(kieu="mo", ha=False):
    return (tai(GAU) + f'<path d="{DAU}" fill="{GAU["long"]}"/>'
            f'<path d="M100 36C140 36 170 58 178 88C150 60 120 54 100 54S50 60 22 88C30 58 60 36 100 36Z" fill="{GAU["sang"]}"/>'
            f'<ellipse cx="100" cy="140" rx="40" ry="31" fill="{GAU["bung"]}"/>'
            f'<path d="{DAU}" fill="none" {NET}/>' + MA + mat(kieu) + mieng(ha))


def dau_gau_truc():
    den = "#41454f"
    dom = "".join(f'<ellipse cx="{x}" cy="108" rx="21" ry="25" fill="{den}" transform="rotate({g} {x} 108)"/>' for x, g in ((63, 24), (137, -24)))
    return (tai({"long": den, "tai": "#6a6f7c"}) + f'<path d="{DAU}" fill="#fff"/><path d="M17 130C40 172 160 172 183 130C174 163 141 178 100 178S26 163 17 130Z" fill="#e9f0f6"/>'
            f'<path d="{DAU}" fill="none" {NET}/>' + dom + MA + mat("mo")
            + "".join(f'<circle cx="{x}" cy="108" r="12" fill="none" stroke="#fff" stroke-width="2.500"/>' for x in (64, 136)) + mieng(False))


def dau_tho():
    tai_dai = "".join(f'<g transform="rotate({g} {x} 60)"><ellipse cx="{x}" cy="34" rx="20" ry="46" fill="#f6eef6" {NET}/><ellipse cx="{x}" cy="38" rx="9" ry="30" fill="#f7a8b8"/></g>'
                      for x, g in ((68, -9), (132, 9)))
    return (tai_dai + f'<g transform="translate(14 32) scale(.86)"><path d="{DAU}" fill="#f6eef6"/>'
            '<path d="M17 130C40 172 160 172 183 130C174 163 141 178 100 178S26 163 17 130Z" fill="#e6d9ea"/>'
            f'<path d="{DAU}" fill="none" {NET}/>' + MA + mat("mo") + mieng(False)
            + f'<path d="M93 146h14v9q-7 5-14 0z" fill="#fff" stroke="{VIEN}" stroke-width="4" stroke-linejoin="round"/></g>')


def tay(x, mau):
    """Bàn tay bám lên mép thẻ, đặt tại hoành độ x."""
    return (f'<g transform="translate({x} 176)"><rect x="-19" y="-14" width="38" height="34" rx="17" fill="{mau["long"]}" {NET}/>'
            f'<path d="M-6 6v9M6 6v9" {NET.replace(chr(34)+"6"+chr(34), chr(34)+"4"+chr(34))}/></g>')


def may(x, y, s, mau="#fff", mo=1):
    return (f'<path transform="translate({x} {y}) scale({s})" opacity="{mo}" fill="{mau}" '
            'd="M20 52a18 18 0 0 1 0-36a26 26 0 0 1 49-5a21 21 0 0 1 21 19a11 11 0 0 1 0 22z"/>')


def sao(x, y, s, mau="#ffce3a", xoay=0):
    return (f'<path transform="translate({x} {y}) rotate({xoay}) scale({s})" fill="{mau}" stroke="{mau}" stroke-width="5" stroke-linejoin="round" '
            'd="M0-14L4.100-5.700 13.300-4.300 6.700 2.200 8.200 11.300 0 7-8.200 11.300-6.700 2.200-13.300-4.300-4.100-5.700Z"/>')


def kinh_lup():
    return ('<g><path d="M62 134L36 186" stroke="#5b2c17" stroke-width="17" stroke-linecap="round"/><path d="M60 138L37 184" stroke="#2f9fb8" stroke-width="8" stroke-linecap="round"/>'
            '<circle cx="72" cy="108" r="33" fill="#e9f8ff" stroke="#5b2c17" stroke-width="15"/><circle cx="72" cy="108" r="33" fill="none" stroke="#4cc3d9" stroke-width="7"/>'
            '<circle cx="72" cy="109" r="16" fill="#3b1c0f"/><circle cx="78" cy="102" r="6" fill="#fff"/><path d="M50 98q5-12 16-15" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/></g>')


def hinh_nhom():
    """Hình minh họa cho sáu nhóm nội dung, khung 100x100."""
    n = f'stroke="{VIEN}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"'
    nen = lambda mau: f'<rect width="100" height="100" rx="26" fill="{mau}"/>'
    return {
        "giao_duc": nen("#d8efff") + f'<path d="M50 32C40 23 27 22 17 25V72C28 69 40 70 50 78C60 70 72 69 83 72V25C73 22 60 23 50 32Z" fill="#fff" {n}/>'
        f'<path d="M50 32V78" {n}/><path d="M27 39q8-1 14 3M27 51q8-1 14 3M73 39q-8-1-14 3M73 51q-8-1-14 3" fill="none" stroke="#2f9fd0" stroke-width="5" stroke-linecap="round"/>',
        "giai_tri": nen("#ffe6ef") + f'<path d="M50 20C29 20 15 34 15 52C15 70 30 81 46 81C55 81 55 74 52 69C49 63 53 58 60 58H71C80 58 85 53 85 46C85 30 69 20 50 20Z" fill="#fff1d6" {n}/>'
        '<circle cx="33" cy="45" r="7" fill="#ff6b5e"/><circle cx="50" cy="34" r="7" fill="#ffc21f"/><circle cx="68" cy="41" r="7" fill="#37c98a"/><circle cx="33" cy="63" r="7" fill="#4aa8ea"/>',
        "tro_choi": nen("#e4f8dd") + f'<path d="M33 33H67C81 33 87 47 88 62C89 76 76 79 69 68L65 63H35L31 68C24 79 11 76 12 62C13 47 19 33 33 33Z" fill="#8f7bf0" {n}/>'
        '<path d="M34 41V55M27 48H41" stroke="#fff" stroke-width="6" stroke-linecap="round"/><circle cx="63" cy="52" r="5" fill="#ffcd35"/><circle cx="73" cy="44" r="5" fill="#ff7d6b"/>',
        "mang_xa_hoi": nen("#fff0cf") + f'<path d="M26 20H62A12 12 0 0 1 74 32V44A12 12 0 0 1 62 56H42L28 67V56H26A12 12 0 0 1 14 44V32A12 12 0 0 1 26 20Z" fill="#59c4e8" {n}/>'
        f'<path d="M80 43A9 9 0 0 1 87 52V63A10 10 0 0 1 78 73V82L66 73H52A10 10 0 0 1 43 65" fill="#fff" {n}/>'
        '<path d="M31 38h.1M44 38h.1M57 38h.1" stroke="#fff" stroke-width="8" stroke-linecap="round"/>',
        "khong_phu_hop": nen("#ffe4dc") + f'<path d="M50 16L80 27V49C80 67 67 79 50 85C33 79 20 67 20 49V27Z" fill="#ff8d78" {n}/><path d="M36 50H64" stroke="#fff" stroke-width="10" stroke-linecap="round"/>',
        "chua_phan_loai": nen("#e9eef4") + f'<circle cx="50" cy="50" r="32" fill="#fff" {n}/><path d="M40 42Q41 32 51 32Q61 33 60 42Q59 49 50 53V57" fill="none" {n}/><circle cx="50" cy="68" r="4" fill="{VIEN}"/>',
    }


def ghi(ten, khung, noi_dung):
    (RA / f"{ten}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{khung}">{noi_dung}</svg>\n', encoding="utf-8")


def nguc(mau):
    return f'<path d="M34 260C30 196 58 160 100 160S170 196 166 260Z" fill="{mau["long"]}" {NET}/><path d="M66 260C64 214 78 190 100 190S136 214 134 260Z" fill="{mau["bung"]}"/>'


def ve():
    RA.mkdir(parents=True, exist_ok=True)
    ghi("ho", "8 12 184 178", dau_ho())
    ghi("gau", "8 12 184 178", dau_gau())
    ghi("gau-truc", "8 12 184 178", dau_gau_truc())
    ghi("tho", "2 -14 196 208", dau_tho())
    for ten, noi_dung in hinh_nhom().items():
        ghi(f"nhom-{ten}", "0 0 100 100", noi_dung)
    ghi("gau-tim", "8 12 184 190", dau_gau() + kinh_lup())
    # Cảnh trên đầu thẻ đăng nhập: hai bạn ló lên sau mép thẻ, mép thẻ nằm ở y = 190.
    canh = (may(8, 34, .62) + may(392, 22, .8) + may(330, 92, .42, mo=.8) + may(96, 8, .34, mo=.8)
            + sao(60, 122, .8, xoay=-12) + sao(424, 112, .95, "#ffb27a", 14) + sao(240, 26, .75, "#ffb27a", 8) + sao(352, 40, .6))
    ghi("canh-dang-nhap", "0 0 480 200",
        canh + '<g transform="translate(76 26) scale(.86)">' + nguc(HO) + dau_ho("cuoi", True) + "</g>"
        + '<g transform="translate(232 26) scale(.86)">' + nguc(GAU) + dau_gau("mo", True) + "</g>")
    # Tay vẽ riêng để đặt phía trên mép thẻ, che lên mép.
    ghi("canh-tay", "0 0 480 56", '<g transform="translate(0 -151)">' + tay(108, HO) + tay(216, HO) + tay(264, GAU) + tay(372, GAU) + "</g>")
    ghi("bieu-tuong", "0 0 24 24", "".join(
        f'<symbol id="{ten}" viewBox="0 0 24 24"><path d="{d}" fill="none" stroke="currentColor" stroke-width="{4 if ten == "them" else 2.2}" '
        'stroke-linecap="round" stroke-linejoin="round"/></symbol>' for ten, d in BIEU_TUONG.items()))
    ghi("nen-troi", "0 0 1200 420", may(60, 70, 1.1, mo=.75) + may(960, 40, 1.5, mo=.75) + may(640, 20, .7, mo=.55) + may(1110, 220, .8, mo=.55)
        + sao(230, 60, .7, xoay=-10) + sao(900, 150, .7, "#ffb27a", 12) + sao(800, 52, .55))


if __name__ == "__main__":
    ve()
    print("Đã vẽ vào", RA)
