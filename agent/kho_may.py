"""Kho nhỏ trên máy của bé: luật đang áp, số giây đã dùng, và những thứ chờ gửi lên server khi có mạng.

Tệp nằm ở %ProgramData%\\OGKAgent, chỉ SYSTEM và Administrators mở được.
"""

import json
import secrets
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timedelta

BANG = """
CREATE TABLE IF NOT EXISTS o (ten TEXT PRIMARY KEY, gia_tri TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS hang (id INTEGER PRIMARY KEY AUTOINCREMENT, loai TEXT NOT NULL, luc TEXT NOT NULL, nd TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS chan (ten TEXT PRIMARY KEY, luc TEXT NOT NULL, nd TEXT NOT NULL);
"""


class KhoMay:
    def __init__(self, tep):
        self._c = sqlite3.connect(tep, check_same_thread=False, isolation_level=None)
        self._khoa = threading.RLock()
        self._c.execute("PRAGMA journal_mode=WAL")
        self._c.execute("PRAGMA synchronous=NORMAL")
        self._c.execute("PRAGMA secure_delete=ON")  # xóa dữ liệu của con là xóa thật, không để lại trong tệp
        self._c.executescript(BANG)

    @contextmanager
    def ghi(self):
        """Nhiều lệnh trong một giao dịch: hoặc lưu hết, hoặc không lưu gì."""
        with self._khoa:
            if self._c.in_transaction:  # gọi lồng nhau thì dùng chung
                yield self._c
                return
            self._c.execute("BEGIN IMMEDIATE")
            try:
                yield self._c
            except BaseException:
                self._c.execute("ROLLBACK")
                raise
            self._c.execute("COMMIT")

    def _hoi(self, lenh, *a):
        with self._khoa:
            return self._c.execute(lenh, a).fetchall()

    def dong(self):
        with self._khoa:
            self._c.close()

    # ---------- từng giá trị ----------
    def doc(self, ten, mac_dinh=None):
        r = self._hoi("SELECT gia_tri FROM o WHERE ten = ?", ten)
        return json.loads(r[0][0]) if r else mac_dinh

    def dat(self, ten, gia_tri):
        with self.ghi() as c:
            c.execute("INSERT INTO o VALUES (?, ?) ON CONFLICT(ten) DO UPDATE SET gia_tri = excluded.gia_tri",
                      (ten, json.dumps(gia_tri, ensure_ascii=False)))

    # ---------- hàng chờ gửi lên server ----------
    def xep_hang(self, loai, luc, nd):
        """`loai`: su_kien | nhat_ky | yeu_cau | ung_dung."""
        with self.ghi() as c:
            c.execute("INSERT INTO hang (loai, luc, nd) VALUES (?, ?, ?)", (loai, luc, json.dumps(nd, ensure_ascii=False)))

    def hang(self, loai=None, toi_da=500):
        return [(i, l, json.loads(nd)) for i, l, nd in self._hoi(
            "SELECT id, loai, nd FROM hang WHERE ? IS NULL OR loai = ? ORDER BY id LIMIT ?", loai, loai, toi_da)]

    # ---------- gửi theo lô, mỗi lô một khóa chống trùng ----------
    def lay_lo(self, toi_da=500):
        """(khóa, id cuối, [(loại, nội dung)]) của lô phải gửi, hoặc None khi không còn gì.

        Khóa và ranh giới được ghi xuống đĩa trước khi gửi. Đứt mạng hay mất điện giữa chừng thì lần sau gửi lại đúng lô đó
        bằng đúng khóa đó, nên server nhận ra và không ghi hai lần.
        """
        with self.ghi() as c:
            lo = self.doc("lo")
            if not lo:
                den = c.execute("SELECT max(id) FROM (SELECT id FROM hang ORDER BY id LIMIT ?)", (toi_da,)).fetchone()[0]
                if den is None:
                    return None
                lo = [secrets.token_hex(16), den]
                self.dat("lo", lo)
            return *lo, [(l, json.loads(nd)) for l, nd in c.execute("SELECT loai, nd FROM hang WHERE id <= ? ORDER BY id", (lo[1],))]

    def xong_lo(self, den, yeu_cau):
        """Server đã nhận. Yêu cầu của bé chuyển sang danh sách đang chờ ba mẹ trả lời."""
        with self.ghi() as c:
            c.execute("DELETE FROM hang WHERE id <= ?", (den,))
            c.execute("DELETE FROM o WHERE ten = 'lo'")
            if yeu_cau:
                self.dat("yeu_cau_cho", self.doc("yeu_cau_cho", []) + yeu_cau)

    def sua_gio(self, tu, lech, nay):
        """Giờ tin cậy đã sai `lech` giây kể từ `tu`: sửa lại giờ của những mục chưa gửi. Không để mục nào ở tương lai."""
        with self.ghi() as c:
            for id_, luc, nd in c.execute("SELECT id, luc, nd FROM hang").fetchall():
                cu = datetime.fromisoformat(luc)
                moi = min(cu - timedelta(seconds=lech) if cu >= tu else cu, nay)
                if moi != cu:
                    chu, nd = moi.isoformat(timespec="seconds"), json.loads(nd)
                    nd.update({ten: chu for ten in ("luc", "ts") if ten in nd})
                    c.execute("UPDATE hang SET luc = ?, nd = ? WHERE id = ?", (chu, json.dumps(nd, ensure_ascii=False), id_))

    def xoa_het(self):
        """Xóa mọi thứ về bé, kể cả phần còn nằm ở tệp -wal."""
        with self.ghi() as c:
            for bang in ("o", "hang", "chan"):
                c.execute(f"DELETE FROM {bang}")

    def don_wal(self):
        with self._khoa:
            self._c.execute("PRAGMA wal_checkpoint(TRUNCATE)")

    # ---------- thứ vừa bị chặn, để hiện lý do và để bé báo chặn nhầm ----------
    def ghi_chan(self, ten, luc, nd):
        with self.ghi() as c:
            c.execute("INSERT INTO chan VALUES (?, ?, ?) ON CONFLICT(ten) DO UPDATE SET luc = excluded.luc, nd = excluded.nd",
                      (ten, luc, json.dumps(nd, ensure_ascii=False)))

    def ds_chan(self, tu):
        return [(ten, json.loads(nd)) for ten, nd in self._hoi("SELECT ten, nd FROM chan WHERE luc >= ? ORDER BY luc DESC", tu)]

    def don_cu(self, moc):
        """Quá 90 ngày thì xóa, kể cả khi chưa gửi được."""
        with self.ghi() as c:
            for bang in ("hang", "chan"):
                c.execute(f"DELETE FROM {bang} WHERE luc < ?", (moc,))
