"""Web chung của phụ huynh và bé. Phiên 1: chạy bằng dữ liệu giả, CHƯA có bảo mật thật.

Chạy:  python -m server      rồi mở http://127.0.0.1:8000
"""

import secrets
from pathlib import Path

from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from server import tinh
from server.kho_gia import KhongCo, KhoGia

GIAO_DIEN = Path(__file__).resolve().parent.parent / "dashboard"
COOKIE = "ogk_phien"
MUC_KHAC = [  # (địa chỉ, tên, biểu tượng)
    ("/gio-dung", "Giờ dùng", "dong-ho"), ("/ung-dung", "Ứng dụng và web", "khien"),
    ("/con-va-may", "Con và máy", "may"), ("/lich-su", "Lịch sử thay đổi", "lich-su"),
]
NHA = {"parent": "/tong-quan", "child-view": "/be"}

mau = Jinja2Templates(directory=GIAO_DIEN / "templates")
mau.env.filters["phut"] = tinh.chu_phut
mau.env.globals["MUC_KHAC"] = MUC_KHAC


class ChuaDangNhap(Exception):
    pass


class SaiVai(Exception):
    pass


def tao_app(kho=None):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.state.kho = kho = kho or KhoGia()
    app.state.phien = phien = {}  # mã phiên ngẫu nhiên -> id tài khoản
    app.mount("/static", StaticFiles(directory=GIAO_DIEN / "static"), name="static")

    # ---------- dùng chung ----------
    def nguoi_dung(request):
        return kho.tai_khoan(phien.get(request.cookies.get(COOKIE)))

    def can_vai(vai):
        def kiem(request: Request):
            nguoi = nguoi_dung(request)
            if not nguoi:
                raise ChuaDangNhap
            if nguoi["role"] != vai:
                raise SaiVai
            return nguoi
        return Depends(kiem)

    phu_huynh = can_vai("parent")
    be = can_vai("child-view")

    def ve(request, tep, nguoi=None, ma=200, **kem):
        so_cho = len(kho.yeu_cau(nguoi["id"], True)) if nguoi and nguoi["role"] == "parent" else 0
        return mau.TemplateResponse(request, tep, {
            "nguoi": nguoi, "so_cho": so_cho, "du_lieu_gia": kho.la_gia, "duong_dan": request.url.path,
            "luc": lambda t: tinh.chu_ngay(t, kho.nay), **kem}, status_code=ma)

    def la_htmx(request):
        return request.headers.get("HX-Request") == "true"

    def dia_chi_ip(request):
        return request.client.host if request.client else ""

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

    # ---------- đăng nhập, đăng ký ----------
    def mo_phien(request, nguoi):
        phien.pop(request.cookies.get(COOKIE), None)
        ma = secrets.token_urlsafe(32)
        phien[ma] = nguoi["id"]
        tra = RedirectResponse(NHA[nguoi["role"]], 303)
        tra.set_cookie(COOKIE, ma, httponly=True, samesite="lax", max_age=12 * 3600)  # phiên 3: thêm secure
        return tra

    @app.get("/")
    def goc(request: Request):
        nguoi = nguoi_dung(request)
        return RedirectResponse(NHA[nguoi["role"]] if nguoi else "/dang-nhap", 303)

    @app.get("/dang-nhap", response_class=HTMLResponse)
    def trang_dang_nhap(request: Request):
        if nguoi_dung(request):
            return RedirectResponse("/", 303)
        return ve(request, "dang_nhap.html")

    @app.post("/dang-nhap")
    def dang_nhap(request: Request, email: str = Form(""), mat_khau: str = Form("")):
        nguoi = kho.tai_khoan_theo_email(email)
        # Bản giả không kiểm mật khẩu: chỉ cần gõ gì đó. Phiên 3 thay bằng Argon2id.
        if not nguoi or not mat_khau:
            return ve(request, "dang_nhap.html", ma=400, email=email, loi="Email hoặc mật khẩu chưa đúng.")
        return mo_phien(request, nguoi)

    @app.post("/dang-xuat")
    def dang_xuat(request: Request):
        phien.pop(request.cookies.get(COOKIE), None)
        tra = RedirectResponse("/dang-nhap", 303)
        tra.delete_cookie(COOKIE)
        return tra

    @app.get("/dang-ky", response_class=HTMLResponse)
    def trang_dang_ky(request: Request):
        return ve(request, "dang_ky.html")

    @app.post("/dang-ky")
    def dang_ky(request: Request, ten: str = Form(""), email: str = Form(""), mat_khau: str = Form(""),
                nhap_lai: str = Form("")):
        loi = None
        if not ten.strip() or len(ten) > 60:
            loi = "Cho biết tên để con nhận ra bạn, ví dụ “Mẹ Lan”."
        elif "@" not in email.strip("@ ") or len(email) > 254:
            loi = "Email chưa đúng, ví dụ ten@example.com."
        elif len(mat_khau) < 10:
            loi = "Mật khẩu cần ít nhất 10 ký tự."
        elif mat_khau != nhap_lai:
            loi = "Hai lần gõ mật khẩu chưa giống nhau."
        else:
            nguoi = kho.them_phu_huynh(ten, email)
            if nguoi:
                return mo_phien(request, nguoi)
            loi = "Email này đã có tài khoản. Bạn thử đăng nhập."
        return ve(request, "dang_ky.html", ma=400, ten=ten, email=email, loi=loi)

    # ---------- phụ huynh ----------
    @app.get("/tong-quan", response_class=HTMLResponse)
    def tong_quan(request: Request, nguoi=phu_huynh):
        thu = tinh.THU[kho.nay.weekday()]
        return ve(request, "tong_quan.html", nguoi, hom_nay=f"{thu[0].upper()}{thu[1:]}, {kho.nay:%d/%m}",
                  ds=[kho.tinh_hinh(nguoi["id"], c["id"]) for c in kho.con_cua(nguoi["id"])])

    @app.post("/con/{child_id}/{lenh}")
    def ra_lenh(request: Request, child_id: int, lenh: str, nguoi=phu_huynh):
        ip = dia_chi_ip(request)
        if lenh == "cong-gio":
            kho.cong_gio(nguoi["id"], child_id, 15, ip)
            tin = "Đã cộng 15 phút."
        elif lenh in ("khoa", "mo-khoa"):
            kho.dat_khoa(nguoi["id"], child_id, lenh == "khoa", ip)
            tin = "Đã gửi lệnh khóa." if lenh == "khoa" else "Đã mở khóa."
        else:
            raise KhongCo
        t = kho.tinh_hinh(nguoi["id"], child_id)
        if lenh == "cong-gio" and t["trang_thai"] == "khoa":
            tin += " Máy vẫn đang khóa, bấm Mở khóa để con dùng."
        elif lenh == "mo-khoa" and t["trang_thai"] != "mo":
            tin += " Con vẫn chưa dùng được vì hết giờ hoặc ngoài lịch."
        if not la_htmx(request):
            return RedirectResponse("/tong-quan", 303)
        return ve(request, "_mot_con.html", nguoi, t=t, tin=tin)

    @app.get("/yeu-cau", response_class=HTMLResponse)
    def trang_yeu_cau(request: Request, nguoi=phu_huynh):
        return ve(request, "yeu_cau.html", nguoi, dang_cho=kho.yeu_cau(nguoi["id"], True),
                  da_xong=kho.yeu_cau(nguoi["id"], False))

    @app.post("/yeu-cau/{id_}")
    def tra_loi(request: Request, id_: int, quyet_dinh: str = Form(...), phut: int = Form(15),
                loi_nhan: str = Form(""), tu: str = Form("yeu-cau"), nguoi=phu_huynh):
        if quyet_dinh not in ("dong_y", "tu_choi") or phut not in (15, 30, 45, 60):
            raise KhongCo
        kho.tra_loi(nguoi["id"], id_, quyet_dinh == "dong_y", phut, loi_nhan, dia_chi_ip(request))
        if not la_htmx(request):
            return RedirectResponse("/tong-quan" if tu == "tong-quan" else "/yeu-cau", 303)
        y = next(y for y in kho.yeu_cau(nguoi["id"]) if y["id"] == id_)
        if tu == "tong-quan":
            return ve(request, "_mot_con.html", nguoi, t=kho.tinh_hinh(nguoi["id"], y["child_id"]), tin="Đã trả lời con.")
        return ve(request, "_mot_yeu_cau.html", nguoi, y=y, vua_xong=True)

    @app.get("/muc-khac", response_class=HTMLResponse)
    def muc_khac(request: Request, nguoi=phu_huynh):
        return ve(request, "muc_khac.html", nguoi)

    def chua_ve(request: Request, nguoi=phu_huynh):
        return ve(request, "chua_ve.html", nguoi, phan=2)

    for duong in ["/bao-cao"] + [m[0] for m in MUC_KHAC]:
        app.add_api_route(duong, chua_ve, response_class=HTMLResponse)

    # ---------- bé ----------
    @app.get("/be", response_class=HTMLResponse)
    def trang_be(request: Request, nguoi=be):
        return ve(request, "chua_ve.html", nguoi, phan=3)

    return app
