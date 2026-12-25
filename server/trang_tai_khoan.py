"""Đăng nhập, đăng ký, đăng xuất, mã khôi phục."""

import segno
from fastapi import Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from server import mat_ma, totp
from server.kho import DUNG, TAM_KHOA

LOI_TAM_KHOA = "Sai mật khẩu 5 lần nên tạm khóa 15 phút. Bạn đợi rồi thử lại."


def loi_mat_khau(mat_khau, nhap_lai):
    if len(mat_khau) < 10:
        return "Mật khẩu cần ít nhất 10 ký tự."
    if len(mat_khau) > 200:
        return "Mật khẩu dài quá, nhiều nhất 200 ký tự."
    if mat_khau != nhap_lai:
        return "Hai lần gõ mật khẩu chưa giống nhau."


def gan(app, c):
    kho, ve = c.kho, c.ve

    @app.get("/")
    def goc(request: Request):
        nguoi = c.nguoi_dung(request)
        return RedirectResponse(c.NHA[nguoi["role"]] if nguoi else "/auth/login", 303)

    @app.get("/auth/login", response_class=HTMLResponse)
    def trang_dang_nhap(request: Request):
        if c.nguoi_dung(request):
            return RedirectResponse("/", 303)
        return ve(request, "dang_nhap.html")

    @app.post("/auth/login", dependencies=[c.han_che])
    def dang_nhap(request: Request, email: str = Form(""), mat_khau: str = Form("")):
        ket_qua, nguoi = kho.dang_nhap(email, mat_khau)
        if ket_qua == TAM_KHOA:
            return ve(request, "dang_nhap.html", ma=429, email=email, loi=LOI_TAM_KHOA)
        if ket_qua != DUNG:
            return ve(request, "dang_nhap.html", ma=400, email=email, loi="Email hoặc mật khẩu chưa đúng.")
        if nguoi["status"] != "active":
            return ve(request, "dang_nhap.html", ma=403, email=email,
                      loi="Tài khoản này đang bị khóa. Bạn liên hệ người quản trị.")
        if kho.co_totp(nguoi["id"]):
            return ve(request, "hai_buoc.html", ve=ky_ve(nguoi["id"]))
        return c.mo_phien(request, nguoi)

    # ---------- xác thực hai bước (Q39) ----------
    def ky_ve(id_, han=None):
        """Vé chứng nhận đã qua bước mật khẩu, sống 5 phút. Ký bằng khóa của server nên không tự chế được."""
        han = han or int(kho.nay.timestamp()) + 300
        return f"{id_}.{han}.{mat_ma.dau_van(f'{id_}.{han}', 'hai-buoc')}"

    @app.post("/auth/2fa", dependencies=[c.han_che])
    def buoc_hai(request: Request, ve_: str = Form("", alias="ve"), ma: str = Form("")):
        id_, _, con = ve_.partition(".")
        han = con.partition(".")[0]
        if not (id_.isdecimal() and han.isdecimal() and mat_ma.khop(ky_ve(int(id_), int(han)), ve_) and int(han) > kho.nay.timestamp()):
            return ve(request, "dang_nhap.html", ma=400, loi="Đợi lâu quá rồi. Bạn đăng nhập lại nhé.")
        ket_qua, nguoi = kho.thu_totp(int(id_), ma), kho.tai_khoan(int(id_))
        if ket_qua != DUNG or nguoi["status"] != "active":
            return ve(request, "hai_buoc.html", ma=429 if ket_qua == TAM_KHOA else 400, ve=ve_,
                      loi="Sai mã 5 lần nên tạm khóa 15 phút." if ket_qua == TAM_KHOA else "Mã chưa đúng hoặc đã dùng rồi. Bạn đợi mã mới rồi gõ lại.")
        return c.mo_phien(request, nguoi)

    def trang_bat(request, nguoi, khoa, loi=None):
        return ve(request, "bat_totp.html", nguoi, ma=400 if loi else 200, khoa=khoa, loi=loi,
                  qr=segno.make(totp.duong(khoa, nguoi["email"])).svg_inline(scale=5, border=2))

    @app.post("/auth/totp/new", dependencies=[c.han_che])
    def tao_totp(request: Request, mat_khau: str = Form(""), nguoi=c.can_vai("parent")):
        if sai := sai_mat_khau(request, nguoi, mat_khau):
            return sai
        c.phien_cua(request)["totp"] = khoa = totp.tao()  # chỉ lưu vào tài khoản khi gõ đúng mã đầu tiên
        return trang_bat(request, nguoi, khoa)

    @app.post("/auth/totp/on", dependencies=[c.han_che])
    def bat_totp(request: Request, ma: str = Form(""), nguoi=c.can_vai("parent")):
        khoa = c.phien_cua(request).get("totp")
        if not khoa:
            return c.ve_trang(request, "/con-va-may", "Bạn làm lại từ đầu nhé.", True)
        buoc = totp.kiem(khoa, ma, kho.nay)
        if not buoc:
            return trang_bat(request, nguoi, khoa, "Mã chưa đúng. Bạn xem điện thoại có đúng giờ không rồi gõ mã mới.")
        c.phien_cua(request).pop("totp")
        kho.dat_totp(nguoi["id"], khoa, buoc, c.ip(request))
        return c.ve_trang(request, "/con-va-may", "Đã bật xác thực hai bước.")

    @app.post("/auth/totp/off", dependencies=[c.han_che])
    def tat_totp(request: Request, mat_khau: str = Form(""), nguoi=c.can_vai("parent")):
        if sai := sai_mat_khau(request, nguoi, mat_khau):
            return sai
        kho.dat_totp(nguoi["id"], None, None, c.ip(request))
        return c.ve_trang(request, "/con-va-may", "Đã tắt xác thực hai bước.")

    @app.post("/auth/logout")
    def dang_xuat(request: Request):
        c.dong_phien(request)
        tra = RedirectResponse("/auth/login", 303)
        tra.delete_cookie(c.COOKIE, httponly=True, secure=True, samesite="lax")
        return tra

    @app.get("/auth/register", response_class=HTMLResponse)
    def trang_dang_ky(request: Request):
        return ve(request, "dang_ky.html")

    @app.post("/auth/register", dependencies=[c.han_che])
    def dang_ky(request: Request, ten: str = Form(""), email: str = Form(""), mat_khau: str = Form(""),
                nhap_lai: str = Form("")):
        if not ten.strip() or len(ten) > 60:
            loi = "Cho biết tên để con nhận ra bạn, ví dụ “Mẹ Lan”."
        elif "@" not in email.strip("@ ") or len(email) > 254:
            loi = "Email chưa đúng, ví dụ ten@example.com."
        else:
            loi = loi_mat_khau(mat_khau, nhap_lai)
        if not loi:
            nguoi = kho.them_phu_huynh(ten, email, mat_khau)
            if nguoi:
                return c.mo_phien(request, nguoi, "/auth/recovery-code", ma_moi=kho.cap_ma_khoi_phuc(nguoi["id"], c.ip(request)))
            loi = "Email này đã có tài khoản. Bạn thử đăng nhập."
        return ve(request, "dang_ky.html", ma=400, ten=ten, email=email, loi=loi)

    # ---------- mã khôi phục (Q16) ----------
    @app.get("/auth/recovery-code", response_class=HTMLResponse)
    def hien_ma(request: Request, nguoi=c.can_vai("parent")):
        ma = c.phien_cua(request).pop("ma_moi", None)  # lấy ra là mất: tải lại trang không thấy nữa
        if not ma:
            return c.ve_trang(request, "/con-va-may", "Mã khôi phục chỉ hiện một lần. Nếu chưa kịp chép, bạn tạo mã mới ở cuối trang này.")
        return ve(request, "ma_khoi_phuc.html", nguoi, ma_moi=ma)

    def sai_mat_khau(request, nguoi, mat_khau):
        """Việc khó lấy lại thì hỏi mật khẩu lần nữa (G5). Trả trang báo lỗi, hoặc None nếu mật khẩu đúng."""
        ket_qua = kho.kiem_mat_khau(nguoi["id"], mat_khau) if mat_khau else None
        if ket_qua == DUNG:
            return None
        return c.ve_trang(request, "/con-va-may", LOI_TAM_KHOA if ket_qua == TAM_KHOA else "Mật khẩu của bạn chưa đúng." if ket_qua
                          else "Bạn cần gõ mật khẩu của mình.", True)
    c.sai_mat_khau = sai_mat_khau

    @app.post("/auth/recovery-code", dependencies=[c.han_che])
    def tao_ma_moi(request: Request, mat_khau: str = Form(""), nguoi=c.can_vai("parent")):
        if sai := sai_mat_khau(request, nguoi, mat_khau):
            return sai
        c.phien_cua(request)["ma_moi"] = kho.cap_ma_khoi_phuc(nguoi["id"], c.ip(request))
        return RedirectResponse("/auth/recovery-code", 303)

    @app.get("/auth/forgot", response_class=HTMLResponse)
    def trang_quen(request: Request):
        return ve(request, "quen_mat_khau.html")

    @app.post("/auth/forgot", dependencies=[c.han_che])
    def quen(request: Request, email: str = Form(""), ma: str = Form(""), mat_khau: str = Form(""), nhap_lai: str = Form("")):
        loi = loi_mat_khau(mat_khau, nhap_lai)  # kiểm trước, để gõ sai mật khẩu mới không làm mất mã
        if not loi:
            nguoi = kho.dung_ma_khoi_phuc(email, ma, mat_khau, c.ip(request))
            if nguoi:
                return c.mo_phien(request, nguoi, "/auth/recovery-code", ma_moi=kho.cap_ma_khoi_phuc(nguoi["id"], c.ip(request)))
            loi = "Email hoặc mã khôi phục chưa đúng."
        return ve(request, "quen_mat_khau.html", ma=400, email=email, loi=loi)
