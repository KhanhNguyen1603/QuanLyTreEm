"""Giới hạn tần suất theo địa chỉ IP, đếm trong bộ nhớ. Tắt server là đếm lại; khóa 15 phút thì nằm trong database."""

import threading
import time
from collections import defaultdict, deque


class QuaNhieu(Exception):
    def __init__(self, cho):
        self.cho = max(1, int(cho) + 1)  # số giây nên đợi


class GioiHan:
    def __init__(self, toi_da, giay, dong_ho=time.monotonic):
        self.toi_da, self.giay, self.dong_ho = toi_da, giay, dong_ho
        self._lan, self._khoa = defaultdict(deque), threading.Lock()

    def them(self, ip):
        nay = self.dong_ho()
        with self._khoa:
            if len(self._lan) > 10_000:  # dọn IP đã im lặng, để bộ nhớ không phình ra
                self._lan = defaultdict(deque, {k: v for k, v in self._lan.items() if v and v[-1] > nay - self.giay})
            ds = self._lan[ip]
            while ds and ds[0] <= nay - self.giay:
                ds.popleft()
            if len(ds) >= self.toi_da:
                raise QuaNhieu(ds[0] + self.giay - nay)
            ds.append(nay)
