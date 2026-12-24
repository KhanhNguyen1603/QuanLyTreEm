"""Trang của admin: chỉ tài khoản phụ huynh và nhật ký quản trị. Không gọi hàm nào đọc dữ liệu của trẻ."""

from fastapi import Request
from fastapi.responses import HTMLResponse

from server.kho_gia import KhongCo


def gan(app, c):
    kho, ve = c.kho, c.ve
    admin = c.can_vai("admin")

    @app.get("/quan-tri", response_class=HTMLResponse)
    def tai_khoan(request: Request, nguoi=admin):
        return ve(request, "admin_tai_khoan.html", nguoi, ds=kho.ds_phu_huynh())

    @app.post("/quan-tri/{account_id}/{lenh}")
    def khoa(request: Request, account_id: int, lenh: str, nguoi=admin):
        if lenh not in ("khoa", "mo"):
            raise KhongCo
        kho.khoa_tai_khoan(nguoi["id"], account_id, lenh == "khoa", c.ip(request))
        if lenh == "khoa":
            c.huy_phien(account_id)
        return c.ve_trang(request, "/quan-tri", "Đã khóa tài khoản." if lenh == "khoa" else "Đã mở lại tài khoản.")

    @app.get("/quan-tri/nhat-ky", response_class=HTMLResponse)
    def nhat_ky(request: Request, nguoi=admin):
        return ve(request, "admin_nhat_ky.html", nguoi, nhat_ky=kho.nhat_ky_quan_tri())
