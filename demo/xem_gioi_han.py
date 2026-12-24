"""XEM THỬ màn hình giới hạn giờ theo nhóm, bằng DỮ LIỆU GIẢ. Xóa tệp này khi phần thật xong.

    python -m demo.xem_gioi_han        rồi mở https://127.0.0.1:8444

Database mẫu tạm, tắt là mất, không đụng server chính. Đồng hồ đứng ở 19:30. Chỉnh giới hạn thì trang đổi theo, nhưng chưa máy nào bị áp luật.
"""

import tempfile
from datetime import datetime
from pathlib import Path

import uvicorn
from fastapi import Form, Request

from demo import du_lieu_gia
from server import cau_hinh, chung_chi, du_lieu_mau, tinh
from server.app import tao_app
from server.kho import Kho

CONG = 8444


class KhoXem(Kho):
    gioi_han = {1: {"tro_choi": 45}, 2: {"tro_choi": 30, "giai_tri": 60}}

    def luat(self, child_id):
        return {**super().luat(child_id), "limits": self.gioi_han.get(child_id, {})}

    def tinh_hinh(self, parent_id, child_id):
        with self.doc() as c:
            ngay = self.nay.date()
            giay = tinh.giay_nhom(self._su_kien(c, child_id, ngay), self.luat(child_id), child_id, ngay)
        return {**super().tinh_hinh(parent_id, child_id), "nhom": tinh.gio_nhom(self.luat(child_id), giay)}


def main():
    cau_hinh.nap_env()
    cau_hinh.co_khoa()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as thu_muc:
        luc = du_lieu_gia.bay_gio(datetime.now(tinh.GIO_VN).date())
        kho = KhoXem(Path(thu_muc) / "xem.db", lambda: luc)
        mk = du_lieu_mau.mat_khau_mau()
        du_lieu_mau.nap(kho, mk)
        app = tao_app(kho)

        def luu(request: Request, child_id: int, muc: str = Form(...), phut: int = Form(...)):
            ds = kho.gioi_han.setdefault(child_id, {})
            ds.pop(muc, None)
            if phut in tinh.GIOI_HAN_NHOM and muc in tinh.TEN_NHOM:
                ds[muc] = phut
            from fastapi.responses import Response
            return Response(status_code=204)
        app.add_api_route("/con/{child_id}/gioi-han", luu, methods=["POST"])
        app.router.routes.insert(0, app.router.routes.pop())  # đứng trước đường /con/{id}/{loai}
        tep, khoa, _ = chung_chi.chuan_bi(Path(thu_muc))
        print(f"XEM THỬ, DỮ LIỆU GIẢ: https://127.0.0.1:{CONG}  (Ctrl+C để dừng)\n"
              f"  Mẹ: me.lan@example.com   Bé: be.an@example.com, be.binh@example.com\n  Mật khẩu: như server chính", flush=True)
        try:
            uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=CONG, log_level="warning", ssl_certfile=tep, ssl_keyfile=khoa,
                                          timeout_graceful_shutdown=2)).run()
        finally:
            kho.engine.dispose()


if __name__ == "__main__":
    main()
