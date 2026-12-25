"""Biểu tượng khay. Chạy ở luồng riêng và KHÔNG đụng tới cửa sổ: bấm mục nào thì chỉ gửi tên việc qua `gui`."""

import ctypes
import sys
import threading

import pystray
from PIL import Image

from agent.khay import ve

MUC = [  # (việc, chữ). Mục đầu cũng là việc của bấm trái.
    ("mo_web", "Mở trang của em"), None,
    ("con_gio", "Còn bao nhiêu giờ"), ("xin_gio", "Xin thêm giờ"), ("bao_chan", "Báo chặn nhầm"),
    ("nhan_ba_me", "Nhắn cho ba mẹ"),
    ("ghi_nhan", "Ứng dụng này ghi nhận gì về em"),
]

XEM_THU = [("khoi_dong", "Thông báo khởi động"), ("bi_chan", "Bị chặn"), ("nhac_chan", "Mở lại trang bị chặn"), ("loi_nhan", "Ba mẹ nhắn"), ("nghi_mat", "Nghỉ mắt"), ("canh_bao_10", "Còn 10 phút"), ("canh_bao_5", "Còn 5 phút"),
           ("canh_bao_1", "Còn 1 phút"), ("dem_nguoc", "Đếm ngược 60 giây"), ("ghep_doi", "Ghép đôi (cho ba mẹ)")]


class BieuTuong:
    def __init__(self, gui, chu, ban_thu=False):
        def khi_bam(viec):  # pystray chỉ nhận hàm có đúng hai tham số
            return lambda icon, muc_bam: gui(viec)

        muc = []
        for m in MUC + ([None] if ban_thu else []):
            muc.append(pystray.Menu.SEPARATOR if m is None else
                       pystray.MenuItem(m[1], khi_bam(m[0]), default=m[0] == "mo_web"))
        if ban_thu:  # những cửa sổ tự hiện thì ở bản giả phải bấm mới thấy
            muc.append(pystray.MenuItem("Bản thử: xem cửa sổ tự hiện", pystray.Menu(*(pystray.MenuItem(chu, khi_bam(v)) for v, chu in XEM_THU))))
            muc.append(pystray.MenuItem("Bản thử: thoát", khi_bam("thoat")))
        self.gui = gui
        self.icon = pystray.Icon("OGK", Image.open(ve.GOC / "hinh" / "ogk.png").resize((64, 64), Image.LANCZOS), chu, pystray.Menu(*muc))

    def _chay(self):
        def hien(icon):
            icon.visible = True
            self.gui("khay_da_hien")
        try:
            self.icon.run(hien)
        except Exception as loi:  # đề cấm chạy mà không có biểu tượng, nên báo cho chương trình chính dừng
            print("Không hiện được biểu tượng khay:", loi)
            self.gui("khay_hong")

    def bat(self):
        threading.Thread(target=self._chay, daemon=True).start()

    def that_su_hien(self):
        """Hỏi lại Windows xem biểu tượng còn đó không: pystray không báo gì khi Windows từ chối biểu tượng."""
        if not self.icon.visible:
            return False
        if sys.platform != "win32":
            return True
        w = sys.modules["pystray._util.win32"]
        return bool(w.Shell_NotifyIcon(w.NIM_MODIFY, w.NOTIFYICONDATAW(
            cbSize=ctypes.sizeof(w.NOTIFYICONDATAW), hWnd=self.icon._hwnd, uFlags=w.NIF_TIP, szTip=self.icon.title)))

    def doi_chu(self, chu):
        if self.icon.title != chu:
            self.icon.title = chu

    def tat(self):
        self.icon.stop()
