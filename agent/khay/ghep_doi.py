"""Cửa sổ ghép đôi, dành cho PHỤ HUYNH, chạy một lần lúc cài đặt bằng tài khoản quản trị Windows.

Không hỏi mật khẩu web: chỉ cần mã 8 ký tự lấy từ web, dùng một lần.
"""

from agent.khay import noi_dung as nd
from agent.khay import ve
from agent.khay.cua_so import CuaSo
from agent.khay.nguon_gia import MA_HET_HAN, MA_THU, Loi
from agent.khay.ve import LE, NHOM

BUOC = ("Mã", "Tài khoản", "Đồng ý", "Xong")


class GhepDoi(CuaSo):
    TIEU_DE, RONG = "Ghép máy với OGK", 480
    GHI_CHU_GIA = f"mã đúng {MA_THU}, hết hạn {MA_HET_HAN}"

    def bat_dau(self):
        self.buoc, self.ma, self.loi, self.con, self.tai_khoan, self.dong_y, self.o = 0, "", "", None, None, False, None
        self.bind("<Return>", lambda _: self.buoc == 0 and self.kiem_ma())

    def theo(self, t):
        return None

    def giu_lai(self):
        if self.o and self.o.winfo_exists():
            self.ma = nd.sach_ma(self.o.get())

    def toi(self, buoc):
        self.giu_lai()
        self.buoc, self.loi, self.o = buoc, "", None
        self.ve_lai()

    def dat(self, ten, gia_tri):
        setattr(self, ten, gia_tri)
        self.ve_lai()

    def kiem_ma(self):
        self.giu_lai()
        try:
            if len(self.ma) < 8:
                raise Loi("Mã có 8 chữ và số.")
            self.con = self.nguon.kiem_ma(self.ma)
        except Loi as loi:
            self.dat("loi", str(loi))
        else:
            self.toi(1)

    def xong(self):
        try:
            self.nguon.ghep(self.ma, self.tai_khoan)
        except Loi as loi:
            self.dat("loi", str(loi))
        else:
            self.toi(3)

    def ve(self, c, t):
        y = self.dau + 17
        for i, ten in enumerate(BUOC):  # thanh bốn bước
            x = self.RONG / 2 + (i - 1.5) * 112
            if i:
                c.the(x - 86, y - 2, 60, 4, 2, "#37d08a" if i <= self.buoc else "#c3d9e8")
            if i < self.buoc or self.buoc == 3:
                c.hinh(x, y, "co", 34, "center")
            else:
                c.the(x - 17, y - 17, 34, 34, 17, ve.VANG if i == self.buoc else "#ffffff", ve.NAU if i == self.buoc else "#c3d9e8", 2)
                c.chu(x, y + 1, str(i + 1), 18, True, ho=ve.TIEU_DE, neo="center")
            nhan = c.chu(x, y + 24, ten, 15, i == self.buoc, neo="n")
        with c.khung(LE, c.bbox(nhan)[3] / c.s + LE, self.RONG - 2 * LE, 24) as k:
            nut = (self.ve_ma, self.ve_tai_khoan, self.ve_dong_y, self.ve_xong)[self.buoc](c, k)
            if self.loi:
                k.cach(16)
                k.chu(self.loi, 16, 0, dam=True, mau=ve.DO_CHU, giua=True)
        k = ve.Cot(c, LE, c.day + NHOM, self.RONG - 2 * LE)
        k.nut(*nut)
        return k.day + LE

    def quay_lai(self):
        return "Quay lại", lambda: self.toi(self.buoc - 1), False

    def ve_ma(self, c, k):
        k.hinh("may-tinh", 88, 12)
        k.tieu_de("Nhập mã ghép máy", 24, giua=True)
        k.chu("Lấy mã trên web: vào Con và máy, bấm Ghép thêm máy.", 16, NHOM, giua=True)
        self.o = k.o_viet(self.ma, 66, 16, co=30, ho=ve.TIEU_DE, mot_dong=True)
        self.after(120, lambda o=self.o: o.winfo_exists() and o.focus_set())
        k.chu("Không cần mật khẩu web của bạn.", 15, 0, mau=ve.MO, giua=True)
        return [("Tiếp tục", self.kiem_ma, True)]

    def ve_tai_khoan(self, c, k):
        ten, hinh = self.con
        k.hinh(hinh, 72, 10)
        k.tieu_de(f"Máy này dành cho {ten}", 23, giua=True)
        k.chu(f"{ten} dùng tài khoản Windows nào?", 16, NHOM, giua=True)
        ds = self.nguon.tai_khoan_windows()
        k.chon([(n, n, "") for n, qt in ds if not qt], self.tai_khoan, lambda n: self.dat("tai_khoan", n), 2, 48, 16)
        quan_tri = ", ".join(n for n, qt in ds if qt)
        k.chu(f"Không chọn được {quan_tri}: tài khoản quản trị tắt được OGK.", 15, 0, mau=ve.MO, giua=True)
        return [self.quay_lai(), ("Tiếp tục", lambda: self.toi(2), True, not self.tai_khoan)]

    def ve_dong_y(self, c, k):
        ten = self.con[0]
        k.tieu_de(f"OGK ghi gì về {ten}?", 23, 14)
        for hinh, chu in (("co", "Tên ứng dụng, trang web và giờ dùng"), ("co", "Thứ bị chặn, giờ khóa, lần xin giờ"),
                          ("co", f"Bạn và {ten} cùng xem, giữ 90 ngày"), ("khong", "Không đọc tin nhắn hay phím gõ"),
                          ("khong", "Không chụp màn hình, không chạy ẩn"), ("khong", "Không gửi cho bên thứ ba")):
            k.dong(hinh, chu)
        k.cach(12)
        y = k.y
        k.dong("da-chon" if self.dong_y else "chua-chon", f"Tôi là cha mẹ hoặc người giám hộ của {ten} và tôi đồng ý.", 16, 32, 16, dam=True)
        c.vung_bam(k.x, y, k.rong, k.day - y, lambda: self.dat("dong_y", not self.dong_y))
        k.chu(f"Bạn nên cho {ten} ngồi đọc cùng.", 15, 0, mau=ve.MO)
        return [self.quay_lai(), ("Đồng ý và ghép", self.xong, True, not self.dong_y)]

    def ve_xong(self, c, k):
        ten, hinh = self.con
        k.hinh(hinh + ("-cuoi" if hinh in ("ho", "gau") else ""), 120, 16)
        k.tieu_de("Đã ghép xong!", 26, giua=True)
        k.chu(f"Máy này dành cho {ten}, tài khoản Windows {self.tai_khoan}.", 16, 12, giua=True)
        k.chu(f"Khi {ten} đăng nhập, đồng hồ tai gấu luôn hiện ở góc màn hình.", 16, 0, giua=True)
        return [("Đóng", self.destroy, True)]
