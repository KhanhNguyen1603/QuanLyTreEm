"""Web chung của phụ huynh, bé và admin. Phiên 1: chạy bằng dữ liệu giả, CHƯA có bảo mật thật.

Chạy:  python -m server      rồi mở http://127.0.0.1:8000

File này giữ phần dùng chung: phiên đăng nhập, kiểm vai, vẽ trang. Các trang nằm ở trang_*.py.
"""

import secrets
from pathlib import Path
from types import SimpleNamespace

from fastapi import Depends, FastAPI, Request
from fastapi.responses import RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from server import tinh, trang_admin, trang_be, trang_phu_huynh, trang_tai_khoan
from server.kho_gia import KhongCo, KhoGia

GIAO_DIEN = Path(__file__).resolve().parent.parent / "dashboard"
COOKIE = "ogk_phien"
MENU = {  # vai: [(địa chỉ, tên, biểu tượng)]. Trên điện thoại, quá bốn mục thì chỉ ba mục đầu nằm ở thanh dưới.
    "parent": [
        ("/tong-quan", "Tổng quan", "nha"), ("/yeu-cau", "Yêu cầu", "thu"), ("/bao-cao", "Báo cáo", "bieu-do"),
        ("/gio-dung", "Giờ dùng", "dong-ho"), ("/ung-dung", "Ứng dụng và web", "khien"),
        ("/con-va-may", "Con và máy", "may"), ("/lich-su", "Lịch sử thay đổi", "lich-su"),
    ],
    "admin": [("/quan-tri", "Tài khoản phụ huynh", "nguoi"), ("/quan-tri/nhat-ky", "Nhật ký quản trị", "lich-su")],
    "child-view": [("/be", "Hôm nay", "nha"), ("/be/tuan", "Tuần này", "bieu-do"), ("/be/yeu-cau", "Yêu cầu", "thu"),
                   ("/be/luat", "Luật", "khien")],
}
NHA = {"parent": "/tong-quan", "child-view": "/be", "admin": "/quan-tri"}

mau = Jinja2Templates(directory=GIAO_DIEN / "templates")
mau.env.filters.update(phut=tinh.chu_phut, gon=tinh.chu_gon, lich=tinh.chu_lich, moc=tinh.chu_moc)
mau.env.globals.update(MENU=MENU, THU=tinh.THU, TEN_NHOM=tinh.TEN_NHOM)


class ChuaDangNhap(Exception):
    pass


class SaiVai(Exception):
    pass


def tao_app(kho=None):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.state.kho = kho = kho or KhoGia()
    app.state.phien = phien = {}  # mã phiên ngẫu nhiên -> {"id": tài khoản, "tin": lời báo hiện một lần, ...}
    app.mount("/static", StaticFiles(directory=GIAO_DIEN / "static"), name="static")

    def phien_cua(request):
        return phien.get(request.cookies.get(COOKIE), {})

    def nguoi_dung(request):
        nguoi = kho.tai_khoan(phien_cua(request).get("id"))
        return nguoi if nguoi and nguoi["status"] == "active" else None

    def can_vai(vai):
        def kiem(request: Request):
            nguoi = nguoi_dung(request)
            if not nguoi:
                raise ChuaDangNhap
            if nguoi["role"] != vai:
                raise SaiVai
            return nguoi
        return Depends(kiem)

    def ve(request, tep, nguoi=None, ma=200, **kem):
        so_cho = len(kho.yeu_cau(nguoi["id"], True)) if nguoi and nguoi["role"] == "parent" else 0
        return mau.TemplateResponse(request, tep, {
            "nguoi": nguoi, "so_cho": so_cho, "du_lieu_gia": kho.la_gia, "duong_dan": request.url.path,
            "luc": lambda t: tinh.chu_ngay(t, kho.nay), "hom_nay": kho.nay.date(),
            "bao": phien_cua(request).pop("bao", None) if not la_htmx(request) else None, **kem}, status_code=ma)

    def la_htmx(request):
        return request.headers.get("HX-Request") == "true"

    def ip(request):
        return request.client.host if request.client else ""

    def ve_trang(request, duong, chu, loi=False):
        """Chuyển trang kèm một lời báo, hiện đúng một lần ở trang tới."""
        phien_cua(request)["bao"] = {"chu": chu, "loi": loi}
        return RedirectResponse(duong, 303)

    def mo_phien(request, nguoi, duong=None, **kem):
        phien.pop(request.cookies.get(COOKIE), None)
        ma = secrets.token_urlsafe(32)
        phien[ma] = {"id": nguoi["id"], **kem}
        tra = RedirectResponse(duong or NHA[nguoi["role"]], 303)
        tra.set_cookie(COOKIE, ma, httponly=True, samesite="lax", max_age=12 * 3600)  # phiên 3: thêm secure
        return tra

    def huy_phien(id_, tru=None):
        """Đăng xuất một tài khoản ở mọi nơi, có thể chừa lại phiên đang dùng."""
        for ma in [m for m, p in phien.items() if p["id"] == id_ and m != tru]:
            del phien[ma]

    @app.middleware("http")
    async def them_header(request, call_next):
        tra = await call_next(request)
        # Trình duyệt chỉ được tải thứ của chính server này: không CDN, không font ngoài, không script chèn vào.
        tra.headers["Content-Security-Policy"] = (
            "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        tra.headers["Referrer-Policy"] = "no-referrer"
        tra.headers["X-Content-Type-Options"] = "nosniff"
        if not request.url.path.startswith("/static"):
            tra.headers["Cache-Control"] = "no-store"
        return tra

    @app.exception_handler(ChuaDangNhap)
    async def _(request, exc):
        if la_htmx(request):
            return Response(status_code=401, headers={"HX-Redirect": "/dang-nhap"})
        return RedirectResponse("/dang-nhap", 303)

    @app.exception_handler(SaiVai)
    async def _(request, exc):
        nguoi = nguoi_dung(request)
        loi = "Trang này dành cho ba mẹ." if nguoi["role"] == "child-view" else "Trang này không dành cho tài khoản của bạn."
        return ve(request, "loi.html", nguoi, 403, loi=loi)

    @app.exception_handler(KhongCo)
    async def _(request, exc):
        return ve(request, "loi.html", nguoi_dung(request), 404, loi="Không tìm thấy mục này.")

    chung = SimpleNamespace(kho=kho, ve=ve, can_vai=can_vai, nguoi_dung=nguoi_dung, phien_cua=phien_cua, la_htmx=la_htmx,
                            ip=ip, ve_trang=ve_trang, mo_phien=mo_phien, huy_phien=huy_phien, phien=phien, NHA=NHA, COOKIE=COOKIE)
    for trang in (trang_tai_khoan, trang_phu_huynh, trang_be, trang_admin):
        trang.gan(app, chung)
    return app
