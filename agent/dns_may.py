"""Đổi DNS của máy sang 127.0.0.1 rồi trả lại như cũ. Phần tính toán ở đây, phần đọc registry và chạy netsh ở may_windows.py.

DNS cũ được ghi ra tệp TRƯỚC khi đổi, nên dù dịch vụ bị tắt ngang thì lần chạy sau vẫn trả lại đúng.

`card` mô tả một họ địa chỉ của một card mạng:
    {"id": mã card, "so": số thứ tự, "ho": "ipv4" | "ipv6", "tinh": [DNS đặt tay], "tu_dong": [DNS mạng cấp]}
"""

import ipaddress
import json
import logging
import os

MINH = {"ipv4": "127.0.0.1", "ipv6": "::1"}
log = logging.getLogger("ogk.dns")


def _la_minh(ip):
    """127.x và ::1 không bao giờ được dùng làm máy chủ hỏi tiếp, nếu không proxy sẽ tự hỏi chính nó mãi."""
    try:
        return ipaddress.ip_address(ip.split("%")[0]).is_loopback
    except ValueError:
        return True  # không phải địa chỉ thì cũng bỏ


def lenh_dat(so, ho, may_chu):
    """Các lệnh netsh để đặt DNS. `may_chu` rỗng nghĩa là trả về tự động (DHCP)."""
    dau = ["netsh", "interface", ho]
    if not may_chu:
        return [[*dau, "set", "dnsservers", f"name={so}", "source=dhcp"]]
    return [[*dau, "set", "dnsservers", f"name={so}", "source=static", f"address={may_chu[0]}", "validate=no"]] + [
        [*dau, "add", "dnsservers", f"name={so}", f"address={ip}", f"index={i}", "validate=no"]
        for i, ip in enumerate(may_chu[1:], 2)]


class DnsMay:
    """`doc_card()` trả danh sách card, `chay(lệnh)` trả True nếu lệnh chạy được, `tep` là nơi ghi DNS cũ."""

    def __init__(self, doc_card, chay, tep):
        self.doc_card, self.chay, self.tep = doc_card, chay, tep
        self.cu, self._hong, self._tren = self._nap(), set(), []

    def _nap(self):
        try:
            return json.loads(self.tep.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def _luu(self):
        """Ghi ra tệp tạm rồi đổi tên: mất điện giữa chừng cũng không còn tệp dở dang."""
        tam = self.tep.with_suffix(".tam")
        with open(tam, "w", encoding="utf-8") as f:
            json.dump(self.cu, f, ensure_ascii=False, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tam, self.tep)

    def ap(self, ho_nghe=("ipv4", "ipv6")):
        """Trỏ mọi card về mình. Gọi lại vài giây một lần: card mới cắm, hay ai đó đổi DNS, đều được sửa.

        Trả các card vừa phải sửa vì DNS đã bị người khác đổi. DNS họ đặt được nhớ làm DNS cũ mới.
        """
        bi_doi, tren, can_dat = [], [], []
        for c in self.doc_card():
            khoa = f"{c['id']}/{c['ho']}"
            if c["tinh"] != [MINH[c["ho"]]]:
                if khoa in self.cu and self.cu[khoa] != c["tinh"]:
                    bi_doi.append(khoa)
                moi = [ip for ip in c["tinh"] if not _la_minh(ip)]
                if self.cu.get(khoa) != moi:
                    self.cu[khoa] = moi
                    self._luu()
                can_dat.append((khoa, c["so"], c["ho"]))
            tren += [ip for ip in self.cu.get(khoa) or c["tu_dong"] if not _la_minh(ip) and ip not in tren]
        self._tren = sorted(tren, key=lambda ip: ":" in ip)  # hỏi IPv4 trước
        for khoa, so, ho in can_dat:  # biết phải hỏi ai rồi mới nhận câu hỏi của cả máy
            if ho in ho_nghe and (khoa, so) not in self._hong and not self.chay(lenh_dat(so, ho, [MINH[ho]])[0]):
                self._hong.add((khoa, so))  # ví dụ card đã tắt IPv6: không thử mãi mỗi vài giây
                log.warning("Không đổi được DNS %s của card số %s", ho, so)
        return bi_doi

    def tren(self):
        return self._tren

    def tra(self):
        """Trả DNS của mọi card đang trỏ về mình. Trả được hết thì xóa tệp ghi nhớ."""
        xong = True
        for c in self.doc_card():
            if c["tinh"] == [MINH[c["ho"]]]:
                xong &= all([self.chay(l) for l in lenh_dat(c["so"], c["ho"], self.cu.get(f"{c['id']}/{c['ho']}"))])
        if xong:
            self.tep.unlink(missing_ok=True)
            self.cu = {}
        else:
            log.error("Chưa trả lại được DNS của mọi card. Chạy tools\\khoi_phuc_dns.bat bằng quyền quản trị.")
        self._hong.clear()
        return xong
