"""Đếm giờ dùng máy và giữ giờ tin cậy khi đồng hồ Windows bị chỉnh (M6).

`mono` là đồng hồ đơn điệu: số giây chỉ tăng, chỉnh giờ Windows không làm nó đổi. Khởi động lại máy thì nó về đầu,
nên số đã đếm và giờ tin cậy lần cuối phải được lưu lại.
"""

from datetime import date, datetime, timedelta

NHAY_TOI_DA = 5      # hai nhịp cách nhau quá 5 giây là máy vừa ngủ hoặc bị treo: khoảng đó không tính
RANH_TOI_DA = 300    # quá 5 phút không chạm chuột, phím thì ngừng đếm
NGUONG_CHINH = 60    # đồng hồ Windows lệch thêm quá 60 giây thì coi là bị chỉnh


class DemGio:
    """Số giây đã dùng của từng ngày. Gọi `nhip` mỗi giây."""

    def __init__(self, luu=None):
        self.ngay = {date.fromisoformat(n): g for n, g in (luu or {}).items()}
        self._mono = None

    def luu(self):
        """Giữ vài ngày gần nhất, để sửa lại được khi server báo giờ đúng."""
        return {n.isoformat(): round(self.ngay[n], 3) for n in sorted(self.ngay)[-3:]}

    def da_dung(self, ngay):
        return int(self.ngay.get(ngay, 0))

    def nhip(self, mono, ngay, dang_mo=True, ranh=0):
        """`dang_mo`: bé đang ngồi ở phiên của mình và màn hình không khóa. `ranh`: số giây không chạm chuột, phím.

        Năm phút rảnh đầu tiên vẫn tính, vì bé có thể đang xem phim (Q21, AI tạm chọn).
        """
        truoc, self._mono = self._mono, mono
        if truoc is None or not dang_mo or ranh > RANH_TOI_DA:
            return 0
        troi = mono - truoc
        if not 0 < troi <= NHAY_TOI_DA:
            return 0
        self.ngay[ngay] = self.ngay.get(ngay, 0) + troi
        return troi

    def sua_ngay(self, ngay_that):
        """Bé chỉnh đồng hồ sang mai lúc mất mạng: khi biết ngày đúng, dồn phần đã dùng ở "ngày mai" về hôm nay."""
        for n in [n for n in self.ngay if n > ngay_that]:
            self.ngay[ngay_that] = self.ngay.get(ngay_that, 0) + self.ngay.pop(n)


    def it_nhat(self, ngay, giay):
        """Server đã nhận chừng này giây từ máy này. Database trên máy bị mất thì số đã dùng cũng không về 0."""
        self.ngay[ngay] = max(self.ngay.get(ngay, 0), giay)


class DemNhom:
    """Số giây đã dùng của từng nhóm ứng dụng trong từng ngày (Q29). Cùng nhịp với DemGio nên cũng không bị đồng hồ Windows lừa."""

    def __init__(self, luu=None):
        self.ngay = {date.fromisoformat(n): dict(ds) for n, ds in (luu or {}).items()}

    def luu(self):
        return {n.isoformat(): {ma: round(g, 3) for ma, g in self.ngay[n].items()} for n in sorted(self.ngay)[-3:]}

    def da_dung(self, ngay):
        return self.ngay.get(ngay, {})

    def them(self, ngay, ma, giay):
        ds = self.ngay.setdefault(ngay, {})
        ds[ma] = ds.get(ma, 0) + giay

    def sua_ngay(self, ngay_that):
        for n in [n for n in self.ngay if n > ngay_that]:
            for ma, g in self.ngay.pop(n).items():
                self.them(ngay_that, ma, g)

    def it_nhat(self, ngay, ds):
        cu = self.ngay.setdefault(ngay, {})
        for ma, g in ds.items():
            cu[ma] = max(cu.get(ma, 0), g)


class DongHoTin:
    """Giờ tin cậy = giờ server lần cuối + đồng hồ đơn điệu. Đồng hồ Windows chỉ dùng lúc chưa có gì hơn."""

    def __init__(self, gio_may, mono, luu=None):
        """`luu` là [giờ tin cậy, giờ Windows] đã ghi lần cuối. Khởi động lúc mất mạng thì lấy mốc muộn hơn, không bao giờ lùi.

        Đồng hồ Windows có thể sai sẵn mà không ai chỉnh, nên trừ đi phần lệch đã biết, và chỉ báo khi chính nó bị lùi.
        """
        if isinstance(luu, str):  # bản cũ chỉ ghi giờ tin cậy
            luu = [luu, luu]
        cu, may_cu = map(datetime.fromisoformat, luu) if luu else (gio_may, gio_may)
        self._goc, self._mono = max(gio_may - (may_cu - cu), cu), mono
        self._lech = gio_may - self._goc
        self.lui_khi_tat = (may_cu, gio_may) if may_cu - gio_may > timedelta(seconds=NGUONG_CHINH) else None

    def bay_gio(self, mono):
        return self._goc + timedelta(seconds=mono - self._mono)

    def luu(self, mono):
        tin = self.bay_gio(mono)
        return [tin.isoformat(timespec="seconds"), (tin + self._lech).isoformat(timespec="seconds")]

    def theo_server(self, gio_server, mono):
        """Mỗi nhịp tim đối chiếu một lần. Trả số giây giờ tin cậy đã sai."""
        sai = (self.bay_gio(mono) - gio_server).total_seconds()
        self._lech += timedelta(seconds=sai)  # đồng hồ Windows không đổi, chỉ gốc của mình đổi
        self._goc, self._mono = gio_server, mono
        return sai

    def kiem_gio_may(self, gio_may, mono):
        """Đồng hồ Windows vừa bị chỉnh thì trả (giờ đáng lẽ, giờ sau khi chỉnh), để ghi nhật ký (Q9). Mỗi lần chỉnh báo một lần."""
        dang_le = self.bay_gio(mono) + self._lech
        if abs((gio_may - dang_le).total_seconds()) <= NGUONG_CHINH:
            return None
        self._lech = gio_may - self.bay_gio(mono)
        return dang_le, gio_may
