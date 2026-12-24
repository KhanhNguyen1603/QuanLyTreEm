"""Đăng nhập, đăng ký, đăng xuất, mã khôi phục. Bản giả KHÔNG kiểm và KHÔNG lưu mật khẩu."""

from fastapi import Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse


def loi_mat_khau(mat_khau, nhap_lai):
    if len(mat_khau) < 10:
        return "Mật khẩu cần ít nhất 10 ký tự."
    if mat_khau != nhap_lai:
        return "Hai lần gõ mật khẩu chưa giống nhau."


def gan(app, c):
    kho, ve = c.kho, c.ve

    @app.get("/")
    def goc(request: Request):
        nguoi = c.nguoi_dung(request)
        return RedirectResponse(c.NHA[nguoi["role"]] if nguoi else "/dang-nhap", 303)

    @app.get("/dang-nhap", response_class=HTMLResponse)
    def trang_dang_nhap(request: Request):
        if c.nguoi_dung(request):
            return RedirectResponse("/", 303)
        return ve(request, "dang_nhap.html")

    @app.post("/dang-nhap")
    def dang_nhap(request: Request, email: str = Form(""), mat_khau: str = Form("")):
        nguoi = kho.tai_khoan_theo_email(email)
        # Bản giả không kiểm mật khẩu: chỉ cần gõ gì đó. Phiên 3 thay bằng Argon2id.
        if not nguoi or not mat_khau:
            return ve(request, "dang_nhap.html", ma=400, email=email, loi="Email hoặc mật khẩu chưa đúng.")
        if nguoi["status"] != "active":
            return ve(request, "dang_nhap.html", ma=403, email=email,
                      loi="Tài khoản này đang bị khóa. Bạn liên hệ người quản trị.")
        return c.mo_phien(request, nguoi)

    @app.post("/dang-xuat")
    def dang_xuat(request: Request):
        c.phien.pop(request.cookies.get(c.COOKIE), None)
        tra = RedirectResponse("/dang-nhap", 303)
        tra.delete_cookie(c.COOKIE)
        return tra

    @app.get("/dang-ky", response_class=HTMLResponse)
    def trang_dang_ky(request: Request):
        return ve(request, "dang_ky.html")

    @app.post("/dang-ky")
    def dang_ky(request: Request, ten: str = Form(""), email: str = Form(""), mat_khau: str = Form(""),
                nhap_lai: str = Form("")):
        if not ten.strip() or len(ten) > 60:
            loi = "Cho biết tên để con nhận ra bạn, ví dụ “Mẹ Lan”."
        elif "@" not in email.strip("@ ") or len(email) > 254:
            loi = "Email chưa đúng, ví dụ ten@example.com."
        else:
            loi = loi_mat_khau(mat_khau, nhap_lai)
        if not loi:
            nguoi = kho.them_phu_huynh(ten, email)
            if nguoi:
                return c.mo_phien(request, nguoi, "/ma-khoi-phuc", ma_moi=kho.cap_ma_khoi_phuc(nguoi["id"], c.ip(request)))
            loi = "Email này đã có tài khoản. Bạn thử đăng nhập."
        return ve(request, "dang_ky.html", ma=400, ten=ten, email=email, loi=loi)

    # ---------- mã khôi phục (Q16) ----------
    @app.get("/ma-khoi-phuc", response_class=HTMLResponse)
    def hien_ma(request: Request, nguoi=c.can_vai("parent")):
        ma = c.phien_cua(request).pop("ma_moi", None)  # lấy ra là mất: tải lại trang không thấy nữa
        if not ma:
            return c.ve_trang(request, "/con-va-may", "Mã khôi phục chỉ hiện một lần. Nếu chưa kịp chép, bạn tạo mã mới ở cuối trang này.")
        return ve(request, "ma_khoi_phuc.html", nguoi, ma_moi=ma)

    @app.post("/ma-khoi-phuc")
    def tao_ma_moi(request: Request, mat_khau: str = Form(""), nguoi=c.can_vai("parent")):
        if not mat_khau:
            return c.ve_trang(request, "/con-va-may", "Bạn cần gõ mật khẩu của mình.", True)
        c.phien_cua(request)["ma_moi"] = kho.cap_ma_khoi_phuc(nguoi["id"], c.ip(request))
        return RedirectResponse("/ma-khoi-phuc", 303)

    @app.get("/quen-mat-khau", response_class=HTMLResponse)
    def trang_quen(request: Request):
        return ve(request, "quen_mat_khau.html")

    @app.post("/quen-mat-khau")
    def quen(request: Request, email: str = Form(""), ma: str = Form(""), mat_khau: str = Form(""), nhap_lai: str = Form("")):
        loi = loi_mat_khau(mat_khau, nhap_lai)  # kiểm trước, để gõ sai mật khẩu mới không làm mất mã
        if not loi:
            nguoi = kho.dung_ma_khoi_phuc(email, ma, c.ip(request))
            if nguoi and nguoi["status"] == "active":
                c.huy_phien(nguoi["id"])
                return c.mo_phien(request, nguoi, "/ma-khoi-phuc", ma_moi=kho.cap_ma_khoi_phuc(nguoi["id"], c.ip(request)))
            loi = "Email hoặc mã khôi phục chưa đúng."
        return ve(request, "quen_mat_khau.html", ma=400, email=email, loi=loi)

    # ---------- bé ----------
    @app.get("/be", response_class=HTMLResponse)
    def trang_be(request: Request, nguoi=c.can_vai("child-view")):
        return ve(request, "chua_ve.html", nguoi, phan=3)
