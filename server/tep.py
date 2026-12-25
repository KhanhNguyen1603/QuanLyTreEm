"""Tệp ba mẹ và con gửi cho nhau: ảnh và giọng nói (Q35, Q40). Kiểm và làm sạch ở đây, trước khi mã hóa vào database.

Không tin tên tệp hay kiểu tệp trình duyệt khai: nhìn mấy byte đầu của nội dung. Ảnh chỉ nhận JPEG, vì trang web đã đổi
mọi ảnh sang JPEG cỡ nhỏ trước khi gửi, và JPEG thì bỏ được phần ghi kèm (nơi chụp, máy chụp, giờ chụp).
"""

from server.chung import DuLieuSai

ANH_TOI_DA, TIENG_TOI_DA = 3 * 1024 * 1024, 2 * 1024 * 1024  # byte. Một phút giọng nói khoảng 0,5 MB
THAN_TOI_DA = ANH_TOI_DA + TIENG_TOI_DA + 64 * 1024  # cả yêu cầu, tính luôn chữ kèm theo
ANH, TIENG = "anh", "tieng"


def sach_anh(du_lieu):
    """Trả ảnh JPEG đã bỏ mọi phần ghi kèm. Không đúng JPEG thì báo lỗi."""
    loi = DuLieuSai("Ảnh này không gửi được. Bạn chọn ảnh khác nhé.")
    if len(du_lieu) > ANH_TOI_DA:
        raise DuLieuSai("Ảnh nặng quá 3 MB. Bạn chọn ảnh nhỏ hơn nhé.")
    if not du_lieu.startswith(b"\xff\xd8\xff"):
        raise loi
    ra, i, co_hinh = bytearray(b"\xff\xd8"), 2, False
    while i + 1 < len(du_lieu):
        if du_lieu[i] != 0xFF:
            raise loi
        ma = du_lieu[i + 1]
        if ma == 0xFF:  # byte đệm
            i += 1
            continue
        if ma == 0xD9:  # hết ảnh: thứ nối thêm phía sau bị bỏ
            if not co_hinh:
                raise loi
            return bytes(ra + b"\xff\xd9")
        dai = int.from_bytes(du_lieu[i + 2:i + 4], "big")
        het = i + 2 + dai
        if dai < 2 or het > len(du_lieu):
            raise loi
        # APP1 tới APP15 và COM là phần ghi kèm. Giữ APP0 (JFIF) và APP14 (Adobe, cần để đúng màu).
        if not (0xE1 <= ma <= 0xEF and ma != 0xEE or ma == 0xFE):
            ra += du_lieu[i:het]
        i = het
        if ma == 0xDA:  # sau đoạn này là điểm ảnh, chạy tới dấu tiếp theo (FF00 và FFD0 tới FFD7 vẫn thuộc điểm ảnh)
            co_hinh, dau = True, i
            while True:
                i = du_lieu.find(b"\xff", i)
                if i < 0 or i + 1 >= len(du_lieu):
                    raise loi
                if du_lieu[i + 1] != 0 and not 0xD0 <= du_lieu[i + 1] <= 0xD7:
                    break
                i += 2
            ra += du_lieu[dau:i]
    raise loi


def kieu_tieng(du_lieu):
    if len(du_lieu) > TIENG_TOI_DA:
        raise DuLieuSai("Đoạn ghi âm dài quá. Mỗi lần tối đa một phút nhé.")
    if du_lieu.startswith(b"\x1aE\xdf\xa3"):
        return "audio/webm"
    if du_lieu.startswith(b"OggS"):
        return "audio/ogg"
    if du_lieu[4:8] == b"ftyp":  # iPhone
        return "audio/mp4"
    raise DuLieuSai("Đoạn ghi âm này không gửi được. Bạn ghi lại nhé.")


def nhan(anh=None, tieng=None):
    """Đổi tệp của form thành [(loại, kiểu, nội dung)]. Ô để trống thì trình duyệt vẫn gửi một tệp rỗng, bỏ qua."""
    ra = []
    if anh is not None and (d := anh.file.read(ANH_TOI_DA + 1)):
        ra.append((ANH, "image/jpeg", sach_anh(d)))
    if tieng is not None and (d := tieng.file.read(TIENG_TOI_DA + 1)):
        ra.append((TIENG, kieu_tieng(d), d))
    return ra


def chu_tin(n):
    """Lời hiện ở khung nhỏ trên máy của con. Khung chỉ hiện chữ, nên ảnh và tiếng thì mời con mở trang để xem."""
    if not n["tep"]:
        return n["text"]
    return f"{n['text']} (kèm {ta(n['tep'])}, bấm Trả lời để mở)" if n["text"] else f"Gửi em {ta(n['tep'])}. Bấm Trả lời để mở nhé."


def ta(tep):
    """"một ảnh", "một ảnh và giọng nói": để viết vào câu báo."""
    return " và ".join({ANH: "một ảnh", TIENG: "giọng nói"}[t["kind"]] for t in tep)
