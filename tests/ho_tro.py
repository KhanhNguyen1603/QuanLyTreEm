"""Đồ dùng chung của các test: đồng hồ vặn được, trình duyệt giả, chụp lại database."""

import base64
import os
from datetime import datetime, timedelta

from argon2 import PasswordHasher
from fastapi.testclient import TestClient
from sqlalchemy import select

os.environ["OGK_KHOA"] = base64.b64encode(b"khoa-chi-dung-khi-chay-test-0001"[:32]).decode()  # đặt trước khi nạp server

from server import bang, mat_ma  # noqa: E402
from server.app import COOKIE, COOKIE_KHACH  # noqa: E402

MAT_KHAU = "mat khau de test"
# Argon2 cố ý chậm. Test dùng tham số nhẹ cho nhanh; tham số thật có test_nen_server.py giữ, và lệnh chạy thật vẫn dùng.
ARGON2_THAT, mat_ma._argon2 = mat_ma._argon2, PasswordHasher(time_cost=1, memory_cost=1024, parallelism=1)


class DongHo:
    """Đồng hồ vặn được, để thử hết hạn mà không phải chờ."""

    def __init__(self):
        self.luc = datetime.fromisoformat("2026-12-24T19:30:00+07:00")

    def __call__(self):
        return self.luc

    def them(self, **kem):
        self.luc += timedelta(**kem)


class Khach(TestClient):
    """Trình duyệt giả: đi bằng HTTPS và tự kèm ô ẩn chống CSRF như form thật. Form thật có ô đó hay không: test_bao_mat.py."""

    def __init__(self, app, **kem):
        super().__init__(app, base_url="https://testserver", **kem)

    def post(self, url, data=None, csrf=True, **kem):
        if csrf:
            if not self.app.state.kho.nguoi_cua_phien(self.cookies.get(COOKIE)) and COOKIE_KHACH not in self.cookies:
                self.get("/auth/register")
            goc = self.cookies.get(COOKIE) if self.app.state.kho.nguoi_cua_phien(self.cookies.get(COOKIE)) else self.cookies.get(COOKIE_KHACH)
            data = {**(data or {}), "csrf": mat_ma.dau_van(goc, "csrf")}
        return super().post(url, data=data, **kem)


def vao(app, email, mat_khau=MAT_KHAU):
    c = Khach(app)
    assert c.post("/auth/login", data={"email": email, "mat_khau": mat_khau}).status_code == 200
    return c


def chup(kho):
    """Toàn bộ dữ liệu, để so trước và sau. Bỏ phiên và bộ đếm sai mật khẩu vì chúng đổi khi đăng nhập."""
    with kho.doc() as c:
        return {t.name: [tuple(r) for r in c.execute(select(t))] for t in bang.meta.tables.values()
                if t.name not in ("sessions", "login_attempts")}


def cac_dong(kho, ten, **loc):
    with kho.doc() as c:
        return [dict(r._mapping) for r in c.execute(select(bang.meta.tables[ten]).filter_by(**loc))]
