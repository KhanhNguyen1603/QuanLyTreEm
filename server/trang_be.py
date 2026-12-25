"""Các trang của bé. Bé chỉ xem được của mình: id con lấy từ phiên đăng nhập, không nhận từ địa chỉ trang."""

from datetime import date, timedelta

from fastapi import File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse

from server import tep, tinh
from server.chung import DuLieuSai, KhongCo

LY_DO = ["Em chưa xong bài", "Em đang làm dở", "Em muốn xem nốt"]


def gan(app, c):
    kho, ve = c.kho, c.ve
    be = c.can_vai("child-view")

    def ho_so(nguoi):
        """(id phụ huynh, id con, tên phụ huynh) của bé đang đăng nhập."""
        con = kho.con_cua_be(nguoi)
        return con["parent_id"], con["id"], kho.tai_khoan(con["parent_id"])["name"]

    @app.get("/be", response_class=HTMLResponse)
    def hom_nay(request: Request, nguoi=be):
        ph, id_, ten_ph = ho_so(nguoi)
        yeu_cau = sorted(kho.yeu_cau_cua_be(id_), key=lambda y: (y["created_at"], y["id"]))  # cái chờ từ hôm trước không che cái hôm nay
        return ve(request, "be_hom_nay.html", nguoi, t=kho.tinh_hinh(ph, id_), b=kho.bao_cao(ph, id_, kho.nay.date()),
                  ten_ph=ten_ph, chan=kho.bi_chan_cua_be(id_, 1), yeu_cau=yeu_cau[-1:], nhan=kho.loi_nhan(id_, 3, True),
                  nhiem_vu=[n for n in kho.nhiem_vu(id_) if n["status"] in ("open", "done")])

    @app.post("/be/nhan")
    def nhan_ba_me(request: Request, chu: str = Form(""), anh: UploadFile | None = File(None), tieng: UploadFile | None = File(None), nguoi=be):
        try:
            kho.con_nhan(ho_so(nguoi)[1], chu, tep.nhan(anh, tieng))
        except DuLieuSai as loi:
            return c.ve_trang(request, "/be/yeu-cau#nhan", str(loi), True)
        return RedirectResponse("/be/yeu-cau#nhan", 303)

    @app.post("/be/nhiem-vu/{id_}")
    def bao_xong(request: Request, id_: int, anh: UploadFile | None = File(None), nguoi=be):
        _, con, ten_ph = ho_so(nguoi)
        try:
            kho.bao_xong(con, id_, tep.nhan(anh))
        except DuLieuSai as loi:
            return c.ve_trang(request, "/be", str(loi), True)
        return c.ve_trang(request, "/be", f"Đã báo cho {ten_ph}. {ten_ph} xem rồi thưởng giờ cho em.")

    @app.get("/be/tuan", response_class=HTMLResponse)
    def tuan(request: Request, ngay: date | None = None, nguoi=be):
        ph, id_, _ = ho_so(nguoi)
        if ngay and not kho.nay.date() - timedelta(days=6) <= ngay <= kho.nay.date():
            raise KhongCo
        return ve(request, "be_tuan.html", nguoi, ngay=ngay, b=kho.bao_cao(ph, id_, ngay))

    @app.get("/be/luat", response_class=HTMLResponse)
    def luat(request: Request, trang: int = 1, nguoi=be):
        ph, id_, ten_ph = ho_so(nguoi)
        return ve(request, "be_luat.html", nguoi, luat=kho.luat(id_), ten_ph=ten_ph, thu_nay=kho.nay.weekday(),
                  luon_mo=kho.luon_mo(), nhat_ky=kho.nhat_ky(ph, id_, trang))

    # ---------- yêu cầu (NT3) ----------
    def ve_yeu_cau(request, nguoi, ma=200, trang=1, **kem):
        ph, id_, ten_ph = ho_so(nguoi)
        return ve(request, "be_yeu_cau.html", nguoi, ma=ma, ds=kho.yeu_cau_cua_be(id_, trang), ten_ph=ten_ph, LY_DO=LY_DO, nhan=kho.loi_nhan(id_, 30),
                  co_may=bool(kho.may_cua_con(id_)),
                  dang_xin=tinh.dang_xin(kho.yeu_cau_cua_be(id_), kho.nay.isoformat()),
                  chan=kho.bi_chan_cua_be(id_, 7), **kem)

    @app.get("/be/yeu-cau", response_class=HTMLResponse)
    def trang_yeu_cau(request: Request, bao: str = "", trang: int = 1, nguoi=be):
        return ve_yeu_cau(request, nguoi, trang=trang, chon=bao)

    @app.post("/be/yeu-cau")
    def gui(request: Request, loai: str = Form(...), phut: int = Form(15), ve_cai_gi: str = Form(""), san: str = Form(""),
            ly_do: str = Form(""), nguoi=be):
        _, id_, ten_ph = ho_so(nguoi)
        try:
            kho.gui_yeu_cau(id_, loai, phut, ve_cai_gi, ly_do.strip() or (san if san in LY_DO else ""))
        except DuLieuSai as loi:  # vẽ lại trang, giữ chữ bé đã gõ
            return ve_yeu_cau(request, nguoi, 400, loi=str(loi), loai=loai, phut=phut, chon=ve_cai_gi, san=san, ly_do=ly_do)
        return c.ve_trang(request, "/be/yeu-cau", f"Đã gửi cho {ten_ph}. {ten_ph} trả lời thì em thấy ngay ở đây.")

    # ---------- mở web từ khay (G5) ----------
    # Khay xin vé qua dịch vụ, dịch vụ gọi POST /api/ticket bằng token của máy (Q5, tạm chọn).
    @app.get("/tu-khay", response_class=HTMLResponse)
    def tu_khay(request: Request, vao: str = "", toi: str = ""):
        be_moi = kho.dung_ve_khay(vao)
        dang = c.nguoi_dung(request)
        if not be_moi:
            return ve(request, "loi.html", dang, 400, loi="Lối vào này đã hết hạn. Em bấm lại biểu tượng OGK nhé.")
        if not dang or dang["id"] == be_moi["id"]:
            return c.mo_phien(request, be_moi, "/be/yeu-cau#nhan" if toi == "nhan" else None)
        c.phien_cua(request)["cho_doi"] = be_moi["id"]  # vé đã dùng xong; việc còn chờ nằm trong phiên, không nằm ở địa chỉ
        return RedirectResponse("/doi-tai-khoan", 303)

    @app.get("/doi-tai-khoan", response_class=HTMLResponse)
    def hoi_doi(request: Request):
        moi = kho.tai_khoan(c.phien_cua(request).get("cho_doi"))
        dang = c.nguoi_dung(request)
        if not moi or not dang:
            return RedirectResponse("/", 303)
        return ve(request, "doi_tai_khoan.html", moi=moi, dang=dang)

    @app.post("/doi-tai-khoan")
    def doi(request: Request):
        moi = kho.tai_khoan(c.phien_cua(request).get("cho_doi"))
        if not moi:
            return RedirectResponse("/", 303)
        return c.mo_phien(request, moi)
