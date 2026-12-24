"""Kho nhỏ trên máy của bé: luật đang áp, số giây đã dùng, và những thứ chờ gửi lên server khi có mạng.

Tệp nằm ở %ProgramData%\\OGKAgent, chỉ SYSTEM và Administrators mở được.
"""

import json
import sqlite3
import threading
from contextlib import contextmanager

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
        """`loai`: su_kien | nhat_ky | yeu_cau."""
        with self.ghi() as c:
            c.execute("INSERT INTO hang (loai, luc, nd) VALUES (?, ?, ?)", (loai, luc, json.dumps(nd, ensure_ascii=False)))

    def hang(self, loai=None, toi_da=500):
        return [(i, l, json.loads(nd)) for i, l, nd in self._hoi(
            "SELECT id, loai, nd FROM hang WHERE ? IS NULL OR loai = ? ORDER BY id LIMIT ?", loai, loai, toi_da)]

    def bo_hang(self, ids):
        with self.ghi() as c:
            c.executemany("DELETE FROM hang WHERE id = ?", [(i,) for i in ids])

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
