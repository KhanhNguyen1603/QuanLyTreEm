"""Các lời gọi /api dành cho agent, và đường WebSocket báo ngay khi có thay đổi. Đặc tả: docs/GIAO_THUC.md.

Xác thực bằng token trong header, không dùng cookie, nên tách hẳn khỏi phần web và không dính CSRF.
"""

import asyncio
import threading
from pathlib import Path
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Request, WebSocket
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field, StrictBool
from starlette.concurrency import run_in_threadpool

from server.chung import DuLieuSai
from server.gioi_han import QuaNhieu
from server.kho import DUNG, TAM_KHOA
from server.kho_thiet_bi import DaGo, SaiToken

Chu = lambda dai: Annotated[str, Field(max_length=dai)]


class MaGhep(BaseModel):
    ma: Chu(20)


class Ghep(MaGhep):
    ten_may: Chu(60)
    tai_khoan: Chu(60)
    van_tay: Annotated[str, Field(pattern="^[0-9a-f]{64}$")]
    dong_y: StrictBool


class LamMoi(BaseModel):
    device_id: Annotated[int, Field(ge=1, lt=2**53)]
    refresh: Chu(100)


class GoCai(BaseModel):
    mat_khau: Chu(200)
    viec: Literal["kiem", "go", "giu"]  # chỉ kiểm mật khẩu | gỡ hẳn | gỡ nhưng giữ dữ liệu để cài lại


class Nhip(BaseModel):
    """Mục 4.3 của đề: máy đang thế nào, hôm nay đã dùng bao nhiêu giây, đang áp luật phiên bản nào."""
    trang_thai: Literal["mo", "khoa", "ngoai_lich", "het_gio"]
    da_dung: Annotated[int, Field(ge=0, le=86400)]
    policy_version: Annotated[int, Field(ge=-1, lt=2**31)]  # -1: vừa ghép, chưa có luật
    nhan_den: Annotated[int, Field(ge=0, lt=2**53)] = 0  # lời nhắn mới nhất đã hiện cho con


class SuKien(BaseModel):
    ts: Chu(40)
    type: Chu(20)
    subject: Chu(253)
    duration_sec: int


class NhatKy(BaseModel):
    ts: Chu(40)
    field: Literal["clock", "tray", "uninstall"]
    old: Chu(200)
    new: Chu(200)


class YeuCau(BaseModel):
    luc: Chu(40)
    loai: Literal["more_time", "wrong_block"]
    phut: int | None = None
    ten: Chu(253) = ""
    ly_do: Chu(200)


class UngDung(BaseModel):
    """Ứng dụng máy vừa gặp lần đầu. Đi đường riêng này, không nhét vào 7 trường của sự kiện."""
    name: Chu(80)
    exe: Annotated[str, Field(pattern=r"^[^\\/:*?\"<>|\x00-\x1f]{1,120}$")]
    sha256: Annotated[str, Field(pattern="^[0-9a-f]{64}$")]


class Lo(BaseModel):
    khoa: Annotated[str, Field(pattern="^[0-9a-f]{32}$")]
    su_kien: Annotated[list[SuKien], Field(max_length=500)] = []
    nhat_ky: Annotated[list[NhatKy], Field(max_length=500)] = []
    yeu_cau: Annotated[list[YeuCau], Field(max_length=500)] = []
    ung_dung: Annotated[list[UngDung], Field(max_length=500)] = []


class Tram:
    """Nhớ máy nào đang nối WebSocket. Kho gọi `bao` từ luồng bất kỳ sau khi đã lưu xong."""

    def __init__(self):
        self._noi, self._khoa = {}, threading.Lock()

    def them(self, child_id):
        co = (asyncio.get_running_loop(), asyncio.Event())
        with self._khoa:
            self._noi.setdefault(child_id, set()).add(co)
        return co

    def bo(self, child_id, co):
        with self._khoa:
            self._noi.get(child_id, set()).discard(co)

    def bao(self, child_id):
        with self._khoa:
            ds = list(self._noi.get(child_id, ()))
        for vong, su_kien in ds:
            try:
                vong.call_soon_threadsafe(su_kien.set)
            except RuntimeError:  # server đang tắt
                pass


def tao_api(kho, cham_ma, tep_ca=None):
    api = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    tram = kho.khi_doi = Tram()

    def ip(request):
        return request.client.host if request.client else ""

    def token_cua(ket_noi):
        kieu, _, token = ket_noi.headers.get("Authorization", "").partition(" ")
        return token if kieu.lower() == "bearer" else ""

    def may_goi(request: Request):
        return kho.may_cua_token(token_cua(request))
    May = Annotated[dict, Depends(may_goi)]

    def loi(ma, chu):
        return lambda request, exc: JSONResponse({"loi": chu or str(exc)}, ma)
    api.add_exception_handler(SaiToken, loi(401, "Token sai hoặc đã hết hạn."))
    api.add_exception_handler(DaGo, loi(410, "Máy này đã bị gỡ khỏi OGK."))
    api.add_exception_handler(DuLieuSai, loi(400, None))
    api.add_exception_handler(RequestValidationError, loi(400, "Dữ liệu gửi lên không đúng dạng."))
    api.add_exception_handler(QuaNhieu, loi(429, "Thử quá nhiều lần. Bạn đợi vài phút rồi thử lại."))

    @api.get("/ca")
    def ca():
        if not tep_ca:
            return JSONResponse({"loi": "Server chưa có CA."}, 404)
        return PlainTextResponse(Path(tep_ca).read_text(encoding="ascii"))

    @api.post("/enroll/check")
    def kiem_ma(y: MaGhep, request: Request):
        cham_ma.them(ip(request))
        return kho.con_theo_ma(y.ma)

    @api.post("/enroll")
    def ghep(y: Ghep, request: Request):
        cham_ma.them(ip(request))
        if not y.dong_y:
            raise DuLieuSai("Cần cha mẹ hoặc người giám hộ đồng ý trước khi ghép.")
        con = kho.con_theo_ma(y.ma)
        id_, refresh = kho.ghep_may(y.ma, y.ten_may, y.tai_khoan, y.van_tay, ip(request))
        return {"device_id": id_, "refresh": refresh, "access": kho.cap_access(id_, refresh), "khoa_luat": kho.khoa_luat(id_), "con": con}

    @api.post("/token")
    def lam_moi(y: LamMoi):
        return {"access": kho.cap_access(y.device_id, y.refresh)}

    @api.post("/heartbeat")
    def nhip(may: May, y: Nhip | None = None):  # agent bản cũ không gửi gì
        return kho.nhip(may, y and y.model_dump())

    @api.get("/policy")
    def luat(may: May):
        goi, chu_ky = kho.luat_cho_may(may)
        return {"goi": goi, "chu_ky": chu_ky}

    @api.post("/events")
    def su_kien(y: Lo, may: May, request: Request):
        moi = kho.nhan_lo(may, y.khoa, [e.model_dump() for e in y.su_kien], [n.model_dump() for n in y.nhat_ky],
                          [x.model_dump() for x in y.yeu_cau], ip(request), [a.model_dump() for a in y.ung_dung])
        return {"ket_qua": "nhan" if moi else "trung"}

    @api.post("/uninstall")
    def go_cai(y: GoCai, may: May, request: Request):
        """Q31: gỡ OGK trên máy bé phải có mật khẩu phụ huynh. Dùng chung bộ đếm sai với đăng nhập."""
        ket_qua = kho.go_tu_may(may, y.mat_khau, y.viec, ip(request))
        if ket_qua != DUNG:
            return JSONResponse({"loi": "Sai quá nhiều lần. Bạn đợi 15 phút rồi thử lại." if ket_qua == TAM_KHOA
                                 else "Mật khẩu phụ huynh chưa đúng."}, 429 if ket_qua == TAM_KHOA else 403)
        return {"ket_qua": "dung"}

    @api.post("/ticket")
    def xin_ve(may: May):
        return {"duong": f"/tu-khay?vao={kho.tao_ve_khay(may['child_id'])}"}

    @api.websocket("/ws")
    async def ws(w: WebSocket):
        try:
            may = await run_in_threadpool(kho.may_cua_token, token_cua(w))
        except (SaiToken, DaGo):
            return await w.close(1008)
        co = tram.them(may["child_id"])  # ghi tên TRƯỚC khi nhận kết nối, để không lọt thay đổi nào ở giữa
        await w.accept()
        nghe = asyncio.create_task(w.receive())
        doi = asyncio.create_task(co[1].wait())
        try:
            while (con := may["het_han"] - kho.nay.timestamp()) > 0:  # token hết hạn thì đóng, agent nối lại bằng token mới
                xong, _ = await asyncio.wait({nghe, doi}, timeout=min(con, 60), return_when=asyncio.FIRST_COMPLETED)
                if nghe in xong:
                    if nghe.result()["type"] == "websocket.disconnect":
                        return
                    nghe = asyncio.create_task(w.receive())  # agent không cần nói gì ở đây, có nói cũng bỏ qua
                if doi in xong:
                    co[1].clear()
                    await w.send_text("doi")
                    doi = asyncio.create_task(co[1].wait())
            await w.close(1000)
        finally:
            tram.bo(may["child_id"], co)
            nghe.cancel()
            doi.cancel()
    return api
