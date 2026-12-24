"""Named pipe giữa dịch vụ và khay (Q2, tạm chọn). Mỗi câu hỏi là một gói JSON, mỗi câu trả lời là một gói JSON.

- Tên pipe có phần ngẫu nhiên, mỗi lần dịch vụ chạy một khác, nên không ai mở sẵn pipe giả để đón khay.
- Chỉ SYSTEM, Administrators và tài khoản của bé mở được, và không mở được từ máy khác.
- Dịch vụ kiểm PID: chỉ nghe đúng tiến trình khay do nó mở. Chương trình khác của bé có gọi vào cũng bị bỏ qua.
"""

import json
import logging
import secrets
import threading
import time

import pywintypes
import win32file
import win32pipe
import win32security

DAI = 262144
DAU_TIEN = 0x00080000  # FILE_FLAG_FIRST_PIPE_INSTANCE, pywin32 không khai sẵn
log = logging.getLogger("ogk.ong")


def ten_moi():
    return r"\\.\pipe\OGKAgent-" + secrets.token_hex(8)


def goi(ten, y, cho=3000):
    """Phía khay: hỏi một câu, đợi câu trả lời. Dịch vụ không còn thì báo OSError."""
    try:
        return json.loads(win32pipe.CallNamedPipe(ten, json.dumps(y).encode("utf-8"), DAI, cho))
    except pywintypes.error as loi:
        raise OSError(loi.winerror, loi.strerror) from None


class MayChuOng:
    def __init__(self, ten, sid_be, pid_khay, tra_loi):
        """`pid_khay()` trả PID khay đang được tin, `tra_loi(câu hỏi)` trả câu trả lời."""
        self.ten, self.pid_khay, self.tra_loi = ten, pid_khay, tra_loi
        sd = win32security.ConvertStringSecurityDescriptorToSecurityDescriptor(
            f"D:P(A;;GA;;;SY)(A;;GA;;;BA)(A;;GRGW;;;{sid_be})", win32security.SDDL_REVISION_1)
        self._quyen = win32security.SECURITY_ATTRIBUTES()
        self._quyen.SECURITY_DESCRIPTOR = sd

    def bat(self):
        dau = self._mo(DAU_TIEN)  # đã có ai mở tên này thì báo lỗi ngay
        for ong in (dau, self._mo(0)):
            threading.Thread(target=self._phuc_vu, args=(ong,), daemon=True, name="ong").start()

    def _mo(self, co):
        return win32pipe.CreateNamedPipe(
            self.ten, win32pipe.PIPE_ACCESS_DUPLEX | co,
            win32pipe.PIPE_TYPE_MESSAGE | win32pipe.PIPE_READMODE_MESSAGE | win32pipe.PIPE_WAIT | win32pipe.PIPE_REJECT_REMOTE_CLIENTS,
            4, DAI, DAI, 0, self._quyen)

    def _phuc_vu(self, ong):
        while True:
            try:
                win32pipe.ConnectNamedPipe(ong, None)
                if win32pipe.GetNamedPipeClientProcessId(ong) == self.pid_khay():  # kiểm TRƯỚC khi đọc
                    _, du = win32file.ReadFile(ong, DAI)
                    tra = self.tra_loi(json.loads(du))
                    win32file.WriteFile(ong, json.dumps(tra, ensure_ascii=False, default=str).encode("utf-8"))
                    win32file.FlushFileBuffers(ong)
            except pywintypes.error as loi:
                log.debug("Pipe đứt: %s", loi)
                time.sleep(.05)
            except Exception:
                log.exception("Lỗi khi trả lời khay")
            finally:
                try:
                    win32pipe.DisconnectNamedPipe(ong)
                except pywintypes.error:
                    pass
