import os
import shutil

import pytest

from tests.ho_tro import MAT_KHAU, DongHo, vao  # đặt OGK_KHOA cho test, nên phải nạp trước server

from server import du_lieu_mau, mat_ma  # isort: skip
from server.app import tao_app  # isort: skip
from server.kho import Kho  # isort: skip


@pytest.fixture(scope="session")
def db_mau(tmp_path_factory):
    """Dữ liệu mẫu chỉ tạo một lần rồi chép ra cho từng test, vì băm mật khẩu cố ý chậm."""
    tep = tmp_path_factory.mktemp("mau") / "mau.db"
    kho = Kho(tep, DongHo())
    du_lieu_mau.nap(kho, MAT_KHAU)
    kho.engine.dispose()  # đóng kết nối cuối cùng thì SQLite tự dồn tệp -wal vào tệp chính
    assert not tep.with_name("mau.db-wal").exists()
    return tep


@pytest.fixture
def dong_ho():
    return DongHo()


@pytest.fixture
def kho(db_mau, tmp_path, dong_ho):
    tep = tmp_path / "ogk.db"
    shutil.copy(db_mau, tep)
    k = Kho(tep, dong_ho)
    k.tep = tep
    yield k
    k.engine.dispose()


@pytest.fixture(autouse=True)
def _khoa_moi_test(monkeypatch):
    monkeypatch.setenv("OGK_KHOA", os.environ["OGK_KHOA"])
    yield
    mat_ma._khoa_con.cache_clear()


@pytest.fixture
def app(kho):
    return tao_app(kho)


@pytest.fixture
def me(app):
    return vao(app, "me.lan@example.com")


@pytest.fixture
def an(app):
    return vao(app, "be.an@example.com")


@pytest.fixture
def binh(app):
    return vao(app, "be.binh@example.com")
