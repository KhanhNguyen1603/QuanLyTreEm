"""Đăng nhập, đăng ký, đăng xuất, mã khôi phục."""

from fastapi import Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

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
        return c.mo_phien(request, nguoi)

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
