"""Biểu tượng khay. Chạy ở luồng riêng và KHÔNG đụng tới cửa sổ: bấm mục nào thì chỉ gửi tên việc qua `gui`."""

import threading

import pystray
from PIL import Image

from agent.khay import ve

MUC = [  # (việc, chữ). Mục đầu cũng là việc của bấm trái.
    ("mo_web", "Mở trang của em"), None,
    ("con_gio", "Còn bao nhiêu giờ"), ("xin_gio", "Xin thêm giờ"), ("bao_chan", "Báo chặn nhầm"),
    ("ghi_nhan", "Ứng dụng này ghi nhận gì về em"),
]


class BieuTuong:
    def __init__(self, gui, chu, ban_thu=False):
        def khi_bam(viec):  # pystray chỉ nhận hàm có đúng hai tham số
            return lambda icon, muc_bam: gui(viec)

        muc = []
        for m in MUC + ([None, ("thoat", "Thoát (chỉ có ở bản thử)")] if ban_thu else []):
            muc.append(pystray.Menu.SEPARATOR if m is None else
                       pystray.MenuItem(m[1], khi_bam(m[0]), default=m[0] == "mo_web"))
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

    def doi_chu(self, chu):
        if self.icon.title != chu:
            self.icon.title = chu

    def tat(self):
        self.icon.stop()
