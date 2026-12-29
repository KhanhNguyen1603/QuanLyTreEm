"""Web chung của phụ huynh, bé và admin.

Chạy:  python -m server      rồi mở https://127.0.0.1:8443

File này giữ phần dùng chung: phiên đăng nhập, kiểm vai, chống CSRF, giới hạn tần suất, vẽ trang.
Các trang nằm ở trang_*.py, dữ liệu ở kho.py.
"""

import asyncio
import logging
import mimetypes
import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace

from fastapi import Depends, FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import PlainTextResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException

from agent.tinh_toan.ten_mien import nhom_cua
from server import api_may, mac_dinh, mat_ma, tep, tinh, trang_admin, trang_be, trang_phu_huynh, trang_tai_khoan, trang_tep
from server.chung import DuLieuSai, KhongCo
from server.gioi_han import GioiHan, QuaNhieu
from server.kho import HAN_PHIEN

GIAO_DIEN = Path(__file__).resolve().parent.parent / "dashboard"
# Tiền tố __Host-: trình duyệt chỉ nhận cookie này qua HTTPS và từ đúng máy chủ này, tên miền con khác không ghi đè được.
COOKIE = "__Host-ogk_phien"
COOKIE_KHACH = "__Host-ogk_khach"  # chỉ để chống CSRF cho form đăng nhập, đăng ký khi chưa có phiên
DON_MOI = 6 * 3600  # giây giữa hai lần dọn dữ liệu cũ
MENU = {  # vai: [(địa chỉ, tên, biểu tượng)]. Trên điện thoại, quá bốn mục thì chỉ ba mục đầu nằm ở thanh dưới.
    "parent": [
        ("/tong-quan", "Tổng quan", "nha"), ("/yeu-cau", "Yêu cầu", "thu"), ("/reports", "Báo cáo", "bieu-do"),
        ("/gio-dung", "Giờ dùng", "dong-ho"), ("/ung-dung", "Ứng dụng và web", "khien"),
        ("/con-va-may", "Con và máy", "may"), ("/audit", "Lịch sử thay đổi", "lich-su"),
    ],
    "admin": [("/quan-tri", "Tài khoản phụ huynh", "nguoi"), ("/quan-tri/nhat-ky", "Nhật ký quản trị", "lich-su")],
    "child-view": [("/be", "Hôm nay", "nha"), ("/be/tuan", "Tuần này", "bieu-do"), ("/be/yeu-cau", "Yêu cầu", "thu"),
                   ("/be/luat", "Luật", "khien")],
}
NHA = {"parent": "/tong-quan", "child-view": "/be", "admin": "/quan-tri"}
nhat_ky = logging.getLogger("uvicorn.error")

# Windows lấy kiểu tệp từ registry, có máy ghi .js là văn bản thường: trình duyệt sẽ không chạy. Khai cứng ở đây.
for duoi, kieu in ((".js", "text/javascript"), (".css", "text/css"), (".svg", "image/svg+xml"), (".woff2", "font/woff2")):
    mimetypes.add_type(kieu, duoi)

mau = Jinja2Templates(directory=GIAO_DIEN / "templates")
mau.env.filters.update(phut=tinh.chu_phut, gon=tinh.chu_gon, lich=tinh.chu_lich, moc=tinh.chu_moc)
mau.env.globals.update(MENU=MENU, THU=tinh.THU, TEN_NHOM=tinh.TEN_NHOM, GIOI_HAN_NHOM=tinh.GIOI_HAN_NHOM,
                       hinh_app=mac_dinh.hinh_app, hinh_web=mac_dinh.hinh_web, nhom_web=nhom_cua, trong_nhom=mac_dinh.trong_nhom, ta_tep=tep.ta)


class ChuaDangNhap(Exception):
    pass


class SaiVai(Exception):
    pass


class SaiMaTrang(Exception):
    """Mã chống CSRF thiếu hoặc sai."""


def tao_app(kho, tep_ca=None):
    async def don_dinh_ky():
        while True:
            try:
                xoa = {t: n for t, n in (await run_in_threadpool(kho.don_cu)).items() if n}
                if xoa:
                    nhat_ky.info("Đã dọn dữ liệu cũ: %s", xoa)
                for ma in list(tam):
                    if not await run_in_threadpool(kho.nguoi_cua_phien, ma):
                        tam.pop(ma, None)
            except Exception:  # lần này hỏng thì lần sau thử lại, không làm sập web
                nhat_ky.exception("Dọn dữ liệu cũ bị lỗi")
            await asyncio.sleep(DON_MOI)

    @asynccontextmanager
    async def vong_doi(_):
        viec = asyncio.create_task(don_dinh_ky())
        yield
        viec.cancel()

    async def chong_csrf(request: Request):
        """Mọi thao tác ghi phải kèm mã chỉ trang của chính mình mới biết. Trang lạ gửi thay thì không có mã này."""
        if request.method in ("GET", "HEAD"):
            return
        gui = (await request.form()).get("csrf", "")
        dung = await run_in_threadpool(ma_csrf, request)
        if not (isinstance(gui, str) and gui.isascii() and dung and mat_ma.khop(dung, gui)):
            # Trang mở từ trước khi hết phiên: mời đăng nhập lại, đừng báo lỗi khó hiểu.
            raise SaiMaTrang if await run_in_threadpool(nguoi_dung, request) or request.url.path in FORM_KHACH else ChuaDangNhap

    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=vong_doi, dependencies=[Depends(chong_csrf)])
    app.state.kho = kho
    # Thứ chỉ cần nhớ vài giây của mỗi phiên: lời báo hiện một lần, mã khôi phục vừa tạo, việc đổi tài khoản đang chờ.
    app.state.tam = tam = {}
    app.state.cham_moi_thu = cham = GioiHan(600, 60)
    app.state.cham_mat_khau = cham_mk = GioiHan(30, 300)
    app.mount("/static", StaticFiles(directory=GIAO_DIEN / "static"), name="static")

    app.mount("/api", api_may.tao_api(kho, GioiHan(30, 300), tep_ca))  # dành cho agent, không dùng cookie

    def nguoi_dung(request):
        if not hasattr(request.state, "nguoi"):
            request.state.nguoi = kho.nguoi_cua_phien(request.cookies.get(COOKIE))
        return request.state.nguoi

    def phien_cua(request):
        return tam.setdefault(request.cookies[COOKIE], {}) if nguoi_dung(request) else {}

    def ma_csrf(request):
        goc = request.cookies.get(COOKIE) if nguoi_dung(request) else request.cookies.get(COOKIE_KHACH)
        return goc and mat_ma.dau_van(goc, "csrf")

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
        khach = None
        if not nguoi_dung(request) and not request.cookies.get(COOKIE_KHACH):
            khach = secrets.token_urlsafe(32)
        nay = kho.nay
        tra = mau.TemplateResponse(request, tep, {
            "nguoi": nguoi, "so_cho": kho.so_cho(nguoi["id"]) if nguoi and nguoi["role"] == "parent" else 0,
            "du_lieu_mau": kho.la_mau(nguoi), "duong_dan": request.url.path,
            "csrf": mat_ma.dau_van(khach, "csrf") if khach else ma_csrf(request),
            "luc": lambda t: tinh.chu_ngay(t, nay), "hom_nay": nay.date(),
            "bao": phien_cua(request).pop("bao", None) if not la_htmx(request) else None, **kem}, status_code=ma)
        if khach:
            dat_cookie(tra, COOKIE_KHACH, khach)
        return tra

    def dat_cookie(tra, ten, gia_tri):
        tra.set_cookie(ten, gia_tri, httponly=True, secure=True, samesite="lax", max_age=int(HAN_PHIEN.total_seconds()))

    def la_htmx(request):
        return request.headers.get("HX-Request") == "true"

    def ip(request):
        return request.client.host if request.client else ""

    def han_che(request: Request):
        """Gắn vào các chỗ có gõ mật khẩu hay mã."""
        cham_mk.them(ip(request))

    def ve_trang(request, duong, chu, loi=False):
        """Chuyển trang kèm một lời báo, hiện đúng một lần ở trang tới."""
        phien_cua(request)["bao"] = {"chu": chu, "loi": loi}
        return RedirectResponse(duong, 303)

    def dong_phien(request):
        ma = request.cookies.get(COOKIE)
        tam.pop(ma, None)
        kho.dong_phien(ma)

    def mo_phien(request, nguoi, duong=None, **kem):
        """Luôn cấp mã phiên mới, hủy mã đang dùng ở trình duyệt này."""
        dong_phien(request)
        ma = kho.mo_phien(nguoi["id"])
        if kem:
            tam[ma] = kem
        tra = RedirectResponse(duong or NHA[nguoi["role"]], 303)
        dat_cookie(tra, COOKIE, ma)
        return tra

    @app.middleware("http")
    async def them_header(request, call_next):
        try:
            cham.them(ip(request))
            # Chặn yêu cầu quá nặng trước khi đọc. Trình duyệt luôn báo trước độ dài; không báo thì từ chối.
            dai = request.headers.get("content-length", "")
            if request.method in ("GET", "HEAD") or request.url.path.startswith("/api/") or dai.isdecimal() and int(dai) <= tep.THAN_TOI_DA:
                tra = await call_next(request)
            else:
                tra = PlainTextResponse("Tệp nặng quá. Bạn quay lại rồi chọn tệp nhỏ hơn.", 413)
        except QuaNhieu as loi:
            tra = PlainTextResponse("Bạn mở trang quá nhanh. Đợi một chút rồi thử lại.", 429, {"Retry-After": str(loi.cho)})
        # Trình duyệt chỉ được tải thứ của chính server này: không CDN, không font ngoài, không script chèn vào.
        # blob: là ảnh và tiếng vừa chọn trên máy, để xem lại trước khi gửi.
        tra.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' blob:; media-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        tra.headers["Referrer-Policy"] = "no-referrer"
        tra.headers["X-Content-Type-Options"] = "nosniff"
        if request.url.hostname != "localhost":  # localhost dùng chung cho mọi chương trình trên máy, không ép HTTPS giùm chúng
            tra.headers["Strict-Transport-Security"] = "max-age=15724800"  # nửa năm, chỉ có tác dụng khi mở bằng tên miền
        if not request.url.path.startswith("/static"):
            tra.headers["Cache-Control"] = "no-store"
        return tra

    @app.exception_handler(ChuaDangNhap)
    def _(request, exc):
        if la_htmx(request):
            return Response(status_code=401, headers={"HX-Redirect": "/auth/login"})
        return RedirectResponse("/auth/login", 303)

    @app.exception_handler(SaiVai)
    def _(request, exc):
        nguoi = nguoi_dung(request)
        loi = "Trang này dành cho ba mẹ." if nguoi["role"] == "child-view" else "Trang này không dành cho tài khoản của bạn."
        return ve(request, "loi.html", nguoi, 403, loi=loi)

    @app.exception_handler(SaiMaTrang)
    def _(request, exc):
        return ve(request, "loi.html", nguoi_dung(request), 403, loi="Trang vừa rồi mở đã lâu. Bạn mở lại rồi thử lần nữa.")

    @app.exception_handler(KhongCo)
    @app.exception_handler(OverflowError)  # số id dài quá sức chứa của database
    @app.exception_handler(RequestValidationError)  # gõ tay địa chỉ sai, ví dụ ?con=abc
    def _(request, exc):
        return ve(request, "loi.html", nguoi_dung(request), 404, loi="Không tìm thấy mục này.")

    @app.exception_handler(HTTPException)
    async def _(request, exc):
        """Gõ sai địa chỉ thì hiện trang tiếng Việt. Đường của máy bé, tệp tĩnh và lỗi khác thì trả như thường."""
        if exc.status_code not in (404, 405) or request.url.path.startswith(("/api/", "/static/")):
            return await http_exception_handler(request, exc)
        return await run_in_threadpool(ve, request, "loi.html", nguoi_dung(request), 404, loi="Không có trang này.")

    @app.exception_handler(DuLieuSai)
    def _(request, exc):
        return ve(request, "loi.html", nguoi_dung(request), 400, loi=str(exc))

    @app.exception_handler(QuaNhieu)
    def _(request, exc):
        tra = ve(request, "loi.html", nguoi_dung(request), 429,
                 loi=f"Máy này thử quá nhiều lần. Bạn đợi {-(-exc.cho // 60)} phút rồi thử lại.")
        tra.headers["Retry-After"] = str(exc.cho)
        return tra

    chung = SimpleNamespace(kho=kho, ve=ve, can_vai=can_vai, nguoi_dung=nguoi_dung, phien_cua=phien_cua, la_htmx=la_htmx,
                            ip=ip, ve_trang=ve_trang, mo_phien=mo_phien, dong_phien=dong_phien, han_che=Depends(han_che),
                            NHA=NHA, COOKIE=COOKIE)
    for trang in (trang_tai_khoan, trang_phu_huynh, trang_be, trang_admin, trang_tep):
        trang.gan(app, chung)
    return app


FORM_KHACH = {"/auth/login", "/auth/register", "/auth/forgot"}
