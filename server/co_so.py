"""Mở database SQLite: bật WAL, nâng cấp bảng, kiểm tra đúng khóa mã hóa."""

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, event, insert, select

from server import bang
from server.cau_hinh import LoiCauHinh
from server.mat_ma import SaiKhoa


def _cau_hinh_alembic():
    c = Config()
    c.set_main_option("script_location", str(Path(__file__).parent / "migrations").replace("%", "%%"))
    return c


def nang_cap(engine):
    """Chạy các migration còn thiếu."""
    c = _cau_hinh_alembic()
    with engine.begin() as conn:
        c.attributes["connection"] = conn
        command.upgrade(c, "head")


def mo(tep):
    engine = create_engine(f"sqlite:///{Path(tep).as_posix()}")

    @event.listens_for(engine, "connect")
    def _(dbapi, _ho_so):
        dbapi.isolation_level = None  # tự mình ra lệnh BEGIN ở dưới
        for lenh in ("journal_mode=WAL", "foreign_keys=ON", "busy_timeout=5000", "synchronous=NORMAL"):
            dbapi.execute("PRAGMA " + lenh)

    @event.listens_for(engine, "begin")
    def _(conn):
        # Giao dịch ghi giành khóa ngay từ đầu, để hai người bấm cùng lúc thì xếp hàng, không đọc số cũ của nhau.
        conn.exec_driver_sql("BEGIN IMMEDIATE" if conn.get_execution_options().get("ghi", True) else "BEGIN")

    nang_cap(engine)
    _kiem_khoa(engine)
    return engine


def _kiem_khoa(engine):
    """Lần đầu ghi một dòng đã mã hóa; các lần sau đọc lại. Không đọc được nghĩa là dùng nhầm khóa."""
    with engine.begin() as c:
        try:
            if c.scalar(select(bang.settings.c.value).where(bang.settings.c.name == "kiem_khoa")) is None:
                c.execute(insert(bang.settings).values(name="kiem_khoa", value="ogk"))
        except SaiKhoa:
            raise LoiCauHinh("OGK_KHOA không khớp với database này. Hãy dùng lại đúng tệp .env đã tạo ra nó.") from None
