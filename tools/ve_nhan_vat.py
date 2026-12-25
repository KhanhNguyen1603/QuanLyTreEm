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
    "anh": "M5 5h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zM3 16l5-5l5 5l3-3l5 4M15.500 9.500h.01",
    "may-anh": "M4 8h3l2-3h6l2 3h3a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1zM12 10a3.500 3.500 0 1 0 0 7a3.500 3.500 0 0 0 0-7z",
    "mic": "M12 3a3 3 0 0 1 3 3v5a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3zM5.500 11a6.500 6.500 0 0 0 13 0M12 17.500V21",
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


def _hai_ben(ve_trai):
    """Vẽ một bên rồi lật sang bên kia, cho cân."""
    return ve_trai + f'<g transform="translate(200 0) scale(-1 1)">{ve_trai}</g>'


def _tai_nhon(long, trong):
    return _hai_ben(f'<path d="M22 92L26 26Q28 14 39 20L88 46Z" fill="{long}" {NET}/><path d="M37 66L39 38L63 51Z" fill="{trong}" stroke="{trong}" stroke-width="5" stroke-linejoin="round"/>')


def _dau(long, sang, giua="", tren="", tai_="", mat_="mo", mieng_=None):
    """Khung đầu chung của các con vật: tai ở sau, `giua` nằm dưới nét viền, `tren` nằm trên cùng."""
    return (tai_ + f'<path d="{DAU}" fill="{long}"/><path d="M100 36C140 36 170 58 178 88C150 60 120 54 100 54S50 60 22 88C30 58 60 36 100 36Z" fill="{sang}"/>'
            + giua + f'<path d="{DAU}" fill="none" {NET}/>' + MA + mat(mat_) + (mieng(False) if mieng_ is None else mieng_) + tren)


def _net(day):
    return NET.replace('"6"', f'"{day}"')


def dau_meo():
    rau = _hai_ben(f'<path d="M10 118L36 122M8 138L36 134" fill="none" {_net(4)}/>')
    soc = "".join(f'<path d="{d}" fill="none" stroke="#7d8798" stroke-width="8" stroke-linecap="round"/>' for d in ("M100 38V58", "M82 41L85 56", "M118 41L115 56"))
    return _dau("#aeb8c6", "#c3ccd8", soc + '<ellipse cx="100" cy="140" rx="38" ry="28" fill="#f4f7fa"/>', rau, _tai_nhon("#aeb8c6", "#f7a8b8"))


def dau_cho():
    cup = _hai_ben(f'<path d="M50 34C22 26 0 62 6 108C9 132 32 132 40 108C46 90 62 60 50 34Z" fill="#9a5f36" {NET}/>')
    dom = '<ellipse cx="136" cy="104" rx="27" ry="31" fill="#d99a5b"/><ellipse cx="100" cy="142" rx="38" ry="29" fill="#fff"/>'
    luoi = f'<path d="M91 142h18v12a9 9 0 0 1-18 0z" fill="#ff7f8a" {_net(4)}/>'
    return _dau("#fbe6c8", "#fff1dc", dom, cup, mieng_=luoi + mieng(False))


def dau_cao():
    ma = '<path d="M17 126C42 124 66 122 84 108Q100 150 116 108C134 122 158 124 183 126C174 163 141 178 100 178S26 163 17 126Z" fill="#fff6ea"/>'
    return _dau("#f5813b", "#ff9d58", ma, "", _tai_nhon("#f5813b", "#5b2c17"))


def dau_heo():
    tai_ = _hai_ben(f'<path d="M26 82C14 52 20 26 32 24C52 22 74 34 84 48Z" fill="#ff9fb4" {NET}/>')
    mom = (f'<ellipse cx="100" cy="132" rx="29" ry="20" fill="#ff8fa8" {_net(5)}/><ellipse cx="90" cy="132" rx="4.500" ry="7" fill="{VIEN}"/><ellipse cx="110" cy="132" rx="4.500" ry="7" fill="{VIEN}"/>'
           f'<path d="M88 160q12 8 24 0" fill="none" {_net(5)}/>')
    return _dau("#ffb9c8", "#ffcdd8", "", "", tai_, mieng_=mom)


def dau_ech():
    mat_to = _hai_ben(f'<circle cx="54" cy="50" r="31" fill="#6cc65a" {NET}/><circle cx="54" cy="50" r="18" fill="#fff"/><circle cx="57" cy="52" r="11" fill="#3b1c0f"/><circle cx="61" cy="47" r="4" fill="#fff"/>')
    cuoi = f'<path d="M48 126Q100 172 152 126" fill="none" {NET}/><circle cx="92" cy="108" r="3.500" fill="{VIEN}"/><circle cx="108" cy="108" r="3.500" fill="{VIEN}"/>'
    return (f'<path d="{DAU}" fill="#6cc65a"/><path d="M22 138C46 176 154 176 178 138C170 166 141 178 100 178S30 166 22 138Z" fill="#d9f2b4"/><path d="{DAU}" fill="none" {NET}/>' + mat_to + MA + cuoi)


def dau_khi():
    tai_ = _hai_ben(f'<circle cx="18" cy="104" r="25" fill="#9b6238" {NET}/><circle cx="19" cy="104" r="12" fill="#f6c99b"/>')
    mat_sang = '<path d="M100 84C86 66 44 68 40 104C38 124 48 132 46 144C52 168 78 172 100 172S148 168 154 144C152 132 162 124 160 104C156 68 114 66 100 84Z" fill="#f9d7ae"/>'
    return _dau("#9b6238", "#b1764a", mat_sang, "", tai_)


def dau_koala():
    tai_ = _hai_ben(f'<circle cx="34" cy="62" r="36" fill="#a9b3bf" {NET}/><circle cx="36" cy="66" r="20" fill="#f4e3ea"/>')
    mui = f'<ellipse cx="100" cy="124" rx="15" ry="21" fill="#41454f" {_net(4)}/><ellipse cx="95" cy="114" rx="4" ry="6" fill="#fff" opacity=".5"/><path d="M84 156q16 10 32 0" fill="none" {_net(5)}/>'
    return _dau("#a9b3bf", "#bcc5cf", '<path d="M30 146C56 172 144 172 170 146C158 168 134 178 100 178S42 168 30 146Z" fill="#e6ebf0"/>', "", tai_, mieng_=mui)


def dau_su_tu():
    from math import cos, pi, sin
    bom = "".join(f'<circle cx="{100 + 78 * cos(i * pi / 7):.1f}" cy="{102 + 76 * sin(i * pi / 7):.1f}" r="25" fill="#c9672a" {NET}/>' for i in range(14))
    dau = _dau("#ffc861", "#ffd88a", '<ellipse cx="100" cy="142" rx="40" ry="30" fill="#fff4dc"/>', "", tai({"long": "#ffc861", "tai": "#f0a08f"}))
    return bom + f'<circle cx="100" cy="102" r="80" fill="#c9672a"/><g transform="translate(19 24) scale(.81)">{dau}</g>'


def dau_canh_cut():
    mat_trang = '<path d="M100 78C84 56 38 64 36 106C34 144 62 174 100 174S166 144 164 106C162 64 116 56 100 78Z" fill="#fff"/>'
    mo = f'<path d="M82 126Q100 112 118 126Q110 144 100 144T82 126Z" fill="#ffa630" {_net(5)}/><path d="M84 127Q100 134 116 127" fill="none" {_net(4)}/>'
    return _dau("#3f5673", "#52698a", mat_trang, "", "", mieng_=mo)


def dau_bo():
    sung = _hai_ben(f'<path d="M62 40C48 34 42 20 48 6C58 8 74 20 80 34Z" fill="#fbe3b6" {NET}/><path d="M34 74C14 58-4 66 2 78C8 92 22 96 36 92Z" fill="#fff" {NET}/><path d="M28 80C18 72 10 74 12 79C16 86 24 88 32 86Z" fill="#f7a8b8"/>')
    dom = '<path d="M112 32C150 30 184 60 184 104C160 124 122 112 116 84C112 66 104 48 112 32Z" fill="#4a4f5a"/>'
    mom = (f'<ellipse cx="100" cy="146" rx="50" ry="28" fill="#ffc2cc" {_net(5)}/><ellipse cx="82" cy="138" rx="5" ry="6.500" fill="{VIEN}"/><ellipse cx="118" cy="138" rx="5" ry="6.500" fill="{VIEN}"/>'
           f'<path d="M84 156q16 9 32 0" fill="none" {_net(5)}/>')
    vong = '<circle cx="136" cy="108" r="13" fill="none" stroke="#fff" stroke-width="3"/>'
    return _dau("#fff", "#fff", dom, vong, sung, mieng_=mom)


def dau_ga():
    chom = f'<path d="M100 36C86 26 84 10 92 4C98 8 100 14 101 18C106 8 116 4 122 10C124 22 114 32 100 36Z" fill="#ffb21f" {NET}/>'
    mo = f'<path d="M80 126L100 114L120 126L100 146Z" fill="#ff8a1f" {_net(5)}/><path d="M80 126H120" {_net(4)}/>'
    return _dau("#ffd94a", "#ffe682", '<path d="M26 142C50 170 150 170 174 142C162 166 136 178 100 178S38 166 26 142Z" fill="#fff0b0"/>', "", chom, mieng_=mo)


def dau_voi():
    tai_ = _hai_ben(f'<path d="M50 44C10 26-16 60-8 104C-2 140 28 148 46 128Z" fill="#9fb4cc" {NET}/><path d="M42 62C18 52 4 74 8 102C12 124 28 128 40 116Z" fill="#f3c1cf"/>')
    voi_ = f'<path d="M84 114C84 146 84 170 100 180C118 190 136 178 132 164C128 156 118 160 117 166C113 160 116 138 116 114Q100 104 84 114Z" fill="#b9cadd" {_net(5)}/><path d="M88 134H112M87 150H108" fill="none" {_net(4)}/>'
    return _dau("#b9cadd", "#cddae8", "", "", tai_, mieng_=voi_)


def dau_ky_lan():
    bom = (f'<path d="M58 34C20 28-2 74 8 124C14 146 34 142 36 124C30 92 42 60 72 46Z" fill="#c79bf2" {NET}/>')
    sung = f'<path d="M100 40L88 34L100-14L112 34Z" fill="#ffd34d" {NET}/><path d="M93 20L108 14M91 31L111 24" {_net(4)}/>'
    toc = f'<path d="M96 36C74 32 54 48 50 74C66 74 78 66 84 56C88 70 100 74 112 70C102 60 98 48 96 36Z" fill="#ff9ec4" {_net(5)}/>'
    tai_ = _hai_ben(f'<path d="M40 60L42 12Q64 18 76 42Z" fill="#fff" {NET}/><path d="M50 44L52 26Q60 32 65 41Z" fill="#f7a8b8"/>')
    return _dau("#fff", "#f7f2ff", '<ellipse cx="100" cy="146" rx="42" ry="26" fill="#ffe3ec"/>', toc, bom + tai_ + sung)


# tên tệp: (hàm vẽ, khung). Tên hiện ra trên web nằm ở HINH trong server/trang_phu_huynh.py
BAN_MOI = {
    "meo": (dau_meo, "4 8 192 180"), "cho": (dau_cho, "-4 8 208 182"), "cao": (dau_cao, "4 8 192 180"), "heo": (dau_heo, "6 10 188 178"), "ech": (dau_ech, "4 8 192 180"),
    "khi": (dau_khi, "-12 14 224 180"), "koala": (dau_koala, "-6 14 212 176"), "su-tu": (dau_su_tu, "-8 -6 216 214"), "canh-cut": (dau_canh_cut, "6 18 188 170"),
    "bo": (dau_bo, "-6 -2 212 190"), "ga": (dau_ga, "6 -4 188 192"), "voi": (dau_voi, "-16 16 232 180"), "ky-lan": (dau_ky_lan, "-2 -22 204 212"),
}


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
    for ten, (ham, khung) in BAN_MOI.items():
        ghi(ten, khung, ham())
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
