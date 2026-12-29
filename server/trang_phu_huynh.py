"""Các trang của phụ huynh. Mọi việc với dữ liệu của con đều đi qua kho kèm id phụ huynh đang đăng nhập."""

from datetime import date, timedelta

from fastapi import File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from server import tep, tinh
from server.chung import DuLieuSai, KhongCo
from server.kho import PHUT_THUONG
from server.trang_tai_khoan import loi_mat_khau

HINH = {"ho": "Hổ", "gau": "Gấu", "gau-truc": "Gấu trúc", "tho": "Thỏ", "meo": "Mèo", "cho": "Chó", "cao": "Cáo", "heo": "Heo", "ech": "Ếch", "khi": "Khỉ",
        "koala": "Koala", "su-tu": "Sư tử", "canh-cut": "Cánh cụt", "bo": "Bò sữa", "ga": "Gà con", "voi": "Voi", "ky-lan": "Kỳ lân"}


def gan(app, c):
    kho, ve, ip = c.kho, c.ve, c.ip
    phu_huynh = c.can_vai("parent")

    def chon_con(nguoi, child_id):
        """(danh sách con, con đang xem). Không nói rõ con nào thì lấy con đầu tiên."""
        ds = kho.con_cua(nguoi["id"])
        if child_id is not None:
            return ds, kho.mot_con(nguoi["id"], child_id)
        return ds, ds[0] if ds else None

    # ---------- Tổng quan ----------
    @app.get("/tong-quan", response_class=HTMLResponse)
    def tong_quan(request: Request, nguoi=phu_huynh):
        return ve(request, "tong_quan.html", nguoi, ds=[kho.tinh_hinh(nguoi["id"], x["id"]) for x in kho.con_cua(nguoi["id"])])

    @app.post("/commands/{child_id}/{lenh}")
    def ra_lenh(request: Request, child_id: int, lenh: str, nguoi=phu_huynh):
        if lenh == "cong-gio":
            kho.cong_gio(nguoi["id"], child_id, 15, ip(request))
            tin = "Đã cộng 15 phút."
        elif lenh == "bot-gio":
            try:
                tin = f"Đã bớt {kho.bot_gio(nguoi['id'], child_id, 15, ip(request))} phút."
            except DuLieuSai as loi:
                tin = str(loi)
        elif lenh in ("tam-nghi", "het-nghi"):
            kho.tam_nghi(nguoi["id"], child_id, lenh == "tam-nghi", ip(request))
            tin = "Đã tạm nghỉ kiểm soát trong 2 giờ." if lenh == "tam-nghi" else "Đã kiểm soát lại."
        elif lenh in ("khoa", "mo-khoa"):
            kho.dat_khoa(nguoi["id"], child_id, lenh == "khoa", ip(request))
            tin = "Đã gửi lệnh khóa." if lenh == "khoa" else "Đã mở khóa."
        else:
            raise KhongCo
        t = kho.tinh_hinh(nguoi["id"], child_id)
        if lenh == "cong-gio" and t["trang_thai"] == "khoa":
            tin += " Máy vẫn đang khóa, bấm Mở khóa để con dùng."
        elif lenh == "mo-khoa" and t["trang_thai"] != "mo":
            tin += " Con vẫn chưa dùng được vì hết giờ hoặc ngoài lịch."
        if not c.la_htmx(request):
            return RedirectResponse("/tong-quan", 303)
        return ve(request, "_mot_con.html", nguoi, t=t, tin=tin)

    # ---------- Yêu cầu ----------
    @app.get("/yeu-cau", response_class=HTMLResponse)
    def trang_yeu_cau(request: Request, trang: int = 1, con: int | None = None, nguoi=phu_huynh):
        ds, x = chon_con(nguoi, con)
        if x and con is None:  # vào từ menu: mở cuộc trò chuyện nào có tin chưa đọc
            x = next((k for k in ds if kho.chua_doc(k["id"])), x)
        nhan = kho.loi_nhan(x["id"], 30) if x else []
        if x:
            kho.da_doc(nguoi["id"], x["id"])
        nhiem_vu = [{**n, "con": k} for k in ds for n in kho.nhiem_vu(k["id"])]
        da_thuong = sorted((n for n in nhiem_vu if n["status"] == "approved"), key=lambda n: n["answered_at"], reverse=True)[:10]
        return ve(request, "yeu_cau.html", nguoi, dang_cho=kho.yeu_cau(nguoi["id"], True), da_xong=kho.yeu_cau(nguoi["id"], False, trang), ds_con=ds, x=x,
                  chua_doc={k["id"]: len(kho.chua_doc(k["id"])) for k in ds}, nhan=nhan, PHUT_THUONG=PHUT_THUONG,
                  nhiem_vu=nhiem_vu, da_thuong=da_thuong)

    @app.post("/nhiem-vu")
    def giao_nhiem_vu(request: Request, con: int = Form(...), chu: str = Form(""), phut: int = Form(15), nguoi=phu_huynh):
        ten = kho.mot_con(nguoi["id"], con)["name"]
        try:
            kho.giao_nhiem_vu(nguoi["id"], con, chu, phut, ip(request))
        except DuLieuSai as loi:
            return c.ve_trang(request, f"/yeu-cau?con={con}#nhiem-vu", str(loi), True)
        return c.ve_trang(request, f"/yeu-cau?con={con}#nhiem-vu", f"Đã giao cho {ten}.")

    @app.post("/nhiem-vu/{id_}")
    def cham_nhiem_vu(request: Request, id_: int, viec: str = Form(...), nguoi=phu_huynh):
        try:
            lam = kho.cham_nhiem_vu(nguoi["id"], id_, viec, ip(request))
        except DuLieuSai as loi:
            return c.ve_trang(request, "/yeu-cau#nhiem-vu", str(loi), True)
        return c.ve_trang(request, "/yeu-cau#nhiem-vu", {"thuong": "Đã thưởng giờ cho con.", "lam_lai": "Đã nhắn con làm lại.", "huy": "Đã bỏ nhiệm vụ."}[viec] if lam else "Nhiệm vụ này đã xử lý rồi.")

    @app.post("/con/{child_id}/nghi-mat/{viec}")
    def nghi_mat(request: Request, child_id: int, viec: str, nguoi=phu_huynh):
        if viec not in ("bat", "tat"):
            raise KhongCo
        kho.dat_nghi_mat(nguoi["id"], child_id, viec == "bat", ip(request))
        return c.ve_trang(request, f"/gio-dung?con={child_id}", "Đã bật nhắc nghỉ mắt." if viec == "bat" else "Đã tắt nhắc nghỉ mắt.")

    @app.post("/nhan-con")
    def nhan_con(request: Request, con: int = Form(...), chu: str = Form(""), anh: UploadFile | None = File(None),
                 tieng: UploadFile | None = File(None), nguoi=phu_huynh):
        ten = kho.mot_con(nguoi["id"], con)["name"]
        try:
            kho.nhan_con(nguoi["id"], con, chu, tep.nhan(anh, tieng))
        except DuLieuSai as loi:
            return c.ve_trang(request, f"/yeu-cau?con={con}#nhan", str(loi), True)
        return c.ve_trang(request, f"/yeu-cau?con={con}#nhan", f"Đã gửi cho {ten}.")

    @app.post("/yeu-cau/{id_}")
    def tra_loi(request: Request, id_: int, quyet_dinh: str = Form(...), phut: int = Form(15),
                loi_nhan: str = Form(""), tu: str = Form("yeu-cau"), nguoi=phu_huynh):
        if quyet_dinh not in ("dong_y", "tu_choi") or phut not in (15, 30, 45, 60):
            raise KhongCo
        kho.tra_loi(nguoi["id"], id_, quyet_dinh == "dong_y", phut, loi_nhan, ip(request))
        if not c.la_htmx(request):
            return RedirectResponse("/tong-quan" if tu == "tong-quan" else "/yeu-cau", 303)
        y = next(y for y in kho.yeu_cau(nguoi["id"]) if y["id"] == id_)
        if tu == "tong-quan":
            return ve(request, "_mot_con.html", nguoi, t=kho.tinh_hinh(nguoi["id"], y["child_id"]), tin="Đã trả lời con.")
        return ve(request, "_mot_yeu_cau.html", nguoi, y=y, vua_xong=True)

    # ---------- Báo cáo ----------
    @app.get("/reports", response_class=HTMLResponse)
    def bao_cao(request: Request, con: int | None = None, ngay: date | None = None, nguoi=phu_huynh):
        ds, x = chon_con(nguoi, con)
        if ngay and not kho.nay.date() - timedelta(days=6) <= ngay <= kho.nay.date():
            raise KhongCo
        return ve(request, "bao_cao.html", nguoi, ds=ds, x=x, ngay=ngay,
                  b=kho.bao_cao(nguoi["id"], x["id"], ngay) if x else None)

    @app.get("/reports/csv")
    def bao_cao_csv(con: int, nguoi=phu_huynh):
        """Báo cáo 7 ngày, cùng số liệu với trang Báo cáo. Bộ nhớ đệm của trình duyệt không được giữ lại tệp này."""
        chu = tinh.bao_cao_csv(kho.bao_cao(nguoi["id"], con), kho.nay)
        return Response(chu.encode("utf-8-sig"), media_type="text/csv; charset=utf-8", headers={
            "Content-Disposition": f'attachment; filename="ogk-bao-cao-tuan-{kho.nay:%Y-%m-%d}.csv"', "Cache-Control": "no-store"})

    # ---------- Giờ dùng ----------
    @app.get("/gio-dung", response_class=HTMLResponse)
    def gio_dung(request: Request, con: int | None = None, nguoi=phu_huynh):
        ds, x = chon_con(nguoi, con)
        return ve(request, "gio_dung.html", nguoi, ds=ds, x=x, luat=kho.luat(x["id"]) if x else None)

    @app.post("/con/{child_id}/gio-dung")
    def luu_gio(request: Request, child_id: int, thuong: int = Form(...), cuoi_tuan: int = Form(...),
                lich: list[str] = Form(...), nguoi=phu_huynh):
        duong = f"/gio-dung?con={child_id}"
        try:
            doi = kho.dat_gio(nguoi["id"], child_id, thuong, cuoi_tuan, lich, ip(request))
        except DuLieuSai as loi:
            return c.ve_trang(request, duong, str(loi), True)
        return c.ve_trang(request, duong, "Đã lưu. Con xem được thay đổi này." if doi else "Không có gì thay đổi.")

    # ---------- Ứng dụng và web ----------
    @app.get("/ung-dung", response_class=HTMLResponse)
    def ung_dung(request: Request, con: int | None = None, nguoi=phu_huynh):
        ds, x = chon_con(nguoi, con)
        return ve(request, "ung_dung.html", nguoi, ds=ds, x=x, luat=kho.luat(x["id"]) if x else None,
                  apps=kho.ds_ung_dung(x["id"]) if x else [], luon_mo=kho.luon_mo(), web_dung=kho.web_da_dung(x["id"]) if x else [])

    @app.post("/con/{child_id}/gioi-han")
    def gioi_han(request: Request, child_id: int, muc: str = Form(...), phut: int = Form(...), nguoi=phu_huynh):
        duong = f"/ung-dung?con={child_id}"
        try:
            kho.dat_gioi_han(nguoi["id"], child_id, muc, phut, ip(request))
        except DuLieuSai as loi:
            return c.ve_trang(request, duong, str(loi), True)
        if c.la_htmx(request):
            return ve(request, "_gio_nhom.html", nguoi, x={"id": child_id}, muc=muc, ten=tinh.TEN_NHOM[muc], luat=kho.luat(child_id), doi_xong=True)
        return RedirectResponse(duong, 303)

    @app.post("/con/{child_id}/nhom-web/{viec}")
    def nhom_web(request: Request, child_id: int, viec: str, nhom: str = Form(...), muc: str = Form(...), nguoi=phu_huynh):
        if viec not in ("them", "bo"):
            raise KhongCo
        loi = False
        try:
            ten = kho.dat_nhom_web(nguoi["id"], child_id, muc, nhom, viec == "them", ip(request))
            tin = f"Đã thêm {ten} vào nhóm {tinh.TEN_NHOM[nhom]}." if viec == "them" else f"Đã trả {ten} về nhóm cũ." if nhom == "chua_phan_loai" else f"Đã bỏ {ten} khỏi nhóm {tinh.TEN_NHOM[nhom]}."
        except DuLieuSai as sai:
            tin, loi = str(sai), True
        if c.la_htmx(request):  # vẽ cả trang, trình duyệt tự lấy đúng ô của nhóm và danh sách trang riêng
            return ve(request, "ung_dung.html", nguoi, ds=kho.con_cua(nguoi["id"]), x=kho.mot_con(nguoi["id"], child_id), luat=kho.luat(child_id),
                      apps=kho.ds_ung_dung(child_id), luon_mo=kho.luon_mo(), web_dung=kho.web_da_dung(child_id), mo_nhom=nhom, tin_nhom=tin)
        return c.ve_trang(request, f"/ung-dung?con={child_id}#theo-nhom", tin, loi)

    @app.post("/con/{child_id}/{loai}")
    def bat_tat(request: Request, child_id: int, loai: str, muc: str = Form(...), cho: bool = Form(...), nguoi=phu_huynh):
        ham = {"nhom": kho.dat_nhom, "app": kho.dat_ung_dung, "web": kho.dat_ten_mien}.get(loai)
        if not ham:
            raise KhongCo
        duong = f"/ung-dung?con={child_id}"
        try:
            ten = ham(nguoi["id"], child_id, muc, cho, ip(request))
        except DuLieuSai as loi:
            return c.ve_trang(request, duong + "#web", str(loi), True)
        if c.la_htmx(request):
            tra = ve(request, "_cong_tac.html", nguoi, x={"id": child_id}, loai=loai, muc=muc, cho=cho, doi_xong=True)
            if loai == "nhom":
                tra.headers["HX-Refresh"] = "true"  # ứng dụng trong nhóm và ô chọn số phút đổi theo, nên vẽ lại cả trang
            return tra
        if loai == "web":
            return c.ve_trang(request, duong + "#web", f"{'Đã cho phép' if cho else 'Đã chặn'} {ten} và mọi trang con của nó.")
        return RedirectResponse(duong, 303)

    @app.post("/con/{child_id}/web/bo")
    def bo_web(request: Request, child_id: int, muc: str = Form(...), nguoi=phu_huynh):
        kho.bo_ten_mien(nguoi["id"], child_id, muc, ip(request))
        return c.ve_trang(request, f"/ung-dung?con={child_id}#web", f"Đã bỏ {muc} khỏi danh sách riêng. Trang này theo luật của nhóm.")

    # ---------- Con và máy ----------
    @app.get("/con-va-may", response_class=HTMLResponse)
    def con_va_may(request: Request, nguoi=phu_huynh):
        ds = [{**x, "email": kho.email_cua_con(x["id"]), "may": kho.may_cua_con(x["id"])} for x in kho.con_cua(nguoi["id"])]
        return ve(request, "con_va_may.html", nguoi, ds=ds, HINH=HINH, co_totp=kho.co_totp(nguoi["id"]))

    @app.post("/con-va-may")
    def them_con(request: Request, ten: str = Form(""), tuoi: int = Form(0), hinh: str = Form("ho"), email: str = Form(""),
                 mat_khau: str = Form(""), nhap_lai: str = Form(""), nguoi=phu_huynh):
        try:
            loi = loi_mat_khau(mat_khau, nhap_lai)
            if loi or hinh not in HINH:
                raise DuLieuSai(loi or "Bạn chọn một hình cho con.")
            kho.them_con(nguoi["id"], ten, tuoi, hinh, email, mat_khau, ip(request))
        except DuLieuSai as loi:
            ds = [{**x, "email": kho.email_cua_con(x["id"]), "may": kho.may_cua_con(x["id"])} for x in kho.con_cua(nguoi["id"])]
            return ve(request, "con_va_may.html", nguoi, 400, ds=ds, HINH=HINH, loi=str(loi),
                      cu={"ten": ten, "tuoi": tuoi, "hinh": hinh, "email": email})
        return c.ve_trang(request, "/con-va-may", f"Đã thêm {ten.strip()}. Tiếp theo, ghép máy của con.")

    @app.post("/con-va-may/{child_id}/ghep-may", response_class=HTMLResponse)
    def ghep_may(request: Request, child_id: int, nguoi=phu_huynh):
        ma = kho.tao_ma_ghep(nguoi["id"], child_id, ip(request))
        return ve(request, "ma_ghep.html", nguoi, x=kho.mot_con(nguoi["id"], child_id), ma_ghep=ma)

    @app.post("/con-va-may/{child_id}/hinh")
    def doi_hinh(request: Request, child_id: int, hinh: str = Form(""), nguoi=phu_huynh):
        ten = kho.mot_con(nguoi["id"], child_id)["name"]
        if hinh not in HINH:
            return c.ve_trang(request, "/con-va-may", "Bạn chọn một hình cho con.", True)
        kho.doi_hinh(nguoi["id"], child_id, hinh, HINH, ip(request))
        return c.ve_trang(request, "/con-va-may", f"Bạn đồng hành của {ten} giờ là {HINH[hinh]}.")

    @app.post("/con-va-may/{child_id}/mat-khau", dependencies=[c.han_che])
    def mat_khau_con(request: Request, child_id: int, mat_khau: str = Form(""), moi: str = Form(""), nhap_lai: str = Form(""),
                     nguoi=phu_huynh):
        ten = kho.mot_con(nguoi["id"], child_id)["name"]
        loi = loi_mat_khau(moi, nhap_lai)
        if loi:
            return c.ve_trang(request, "/con-va-may", loi, True)
        if sai := c.sai_mat_khau(request, nguoi, mat_khau):
            return sai
        kho.dat_lai_mat_khau_con(nguoi["id"], child_id, moi, ip(request))
        return c.ve_trang(request, "/con-va-may", f"Đã đặt mật khẩu mới cho {ten}. {ten} cần đăng nhập lại ở các máy khác.")

    @app.post("/con-va-may/{child_id}/xoa-du-lieu", dependencies=[c.han_che])
    def xoa_du_lieu(request: Request, child_id: int, mat_khau: str = Form(""), nguoi=phu_huynh):
        ten = kho.mot_con(nguoi["id"], child_id)["name"]
        if sai := c.sai_mat_khau(request, nguoi, mat_khau):
            return sai
        kho.xoa_du_lieu(nguoi["id"], child_id, ip(request))
        return c.ve_trang(request, "/con-va-may", f"Đã xóa toàn bộ dữ liệu sử dụng của {ten}. Muốn dùng tiếp thì ghép lại máy.")

    @app.post("/may/{device_id}/go", dependencies=[c.han_che])
    def go_may(request: Request, device_id: int, mat_khau: str = Form(""), nguoi=phu_huynh):
        kho.mot_may(nguoi["id"], device_id)
        if sai := c.sai_mat_khau(request, nguoi, mat_khau):
            return sai
        return c.ve_trang(request, "/con-va-may", f"Đã gỡ {kho.go_may(nguoi['id'], device_id, ip(request))}.")

    # ---------- Lịch sử, mục khác ----------
    @app.get("/audit", response_class=HTMLResponse)
    def lich_su(request: Request, con: int | None = None, trang: int = 1, nguoi=phu_huynh):
        return ve(request, "lich_su.html", nguoi, ds=kho.con_cua(nguoi["id"]), con=con, nhat_ky=kho.nhat_ky(nguoi["id"], con, trang))

    @app.get("/muc-khac", response_class=HTMLResponse)
    def muc_khac(request: Request, nguoi=phu_huynh):
        return ve(request, "muc_khac.html", nguoi)
