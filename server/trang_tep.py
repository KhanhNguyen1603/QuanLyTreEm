"""Trả ảnh và giọng nói trong tin nhắn, nhiệm vụ. Chỉ đúng phụ huynh và đúng con đó mở được, người khác thấy như không có."""

import re

from fastapi import Request
from fastapi.responses import RedirectResponse, Response


def gan(app, c):
    @app.get("/tep/{id_}")
    def xem_tep(request: Request, id_: int):
        nguoi = c.nguoi_dung(request)
        if not nguoi:
            return RedirectResponse("/auth/login", 303)
        kieu, noi_dung = c.kho.xem_tep(nguoi["id"], id_)
        dau = {"Accept-Ranges": "bytes", "Content-Disposition": "inline"}
        # iPhone chỉ phát tiếng khi server trả được từng khúc
        m = re.fullmatch(r"bytes=(\d{1,9})-(\d{0,9})", request.headers.get("range", ""))
        if m and int(m[1]) < len(noi_dung) and (not m[2] or int(m[2]) >= int(m[1])):
            tu, den = int(m[1]), min(int(m[2] or len(noi_dung)), len(noi_dung) - 1)
            return Response(noi_dung[tu:den + 1], 206, {**dau, "Content-Range": f"bytes {tu}-{den}/{len(noi_dung)}"}, kieu)
        return Response(noi_dung, 200, dau, kieu)
