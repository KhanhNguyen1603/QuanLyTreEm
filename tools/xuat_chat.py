"""Xuất một phiên Claude Code của dự án này ra Markdown.

Dùng (đứng ở thư mục dự án):
    python tools/xuat_chat.py --ds                 xem danh sách phiên
    python tools/xuat_chat.py 01-giao-dien       xuất phiên mới nhất
    python tools/xuat_chat.py 01-giao-dien 3     xuất phiên số 3 trong danh sách

Tạo hai file trong docs/ai-chat/:
    01-giao-dien.md          bản gọn: nguyên văn lời hai bên, thao tác rút còn một dòng
    01-giao-dien-day-du.md   bản đầy đủ: có cả lệnh và kết quả

Script chỉ rút gọn và che bí mật, không sửa lời ai.
"""
import collections
import datetime
import json
import re
import sys
from pathlib import Path

DU_AN = Path(__file__).resolve().parent.parent
RA = DU_AN / "docs" / "ai-chat"
TOI_DA = 8  # số thao tác hiện trong một cụm ở bản gọn

BI_MAT = [
    re.compile(r"sk-[A-Za-z0-9_-]{12,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"eyJ[\w-]{10,}\.[\w-]+\.[\w-]+"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
    re.compile(r"\b(?:[A-Z0-9]{4} ){3}[A-Z0-9]{4}\b"),  # mã khôi phục của phụ huynh
]
GAN = re.compile(
    r"""(?i)((?:password|passwd|mat_khau|secret|token|api_key)\w*\\?["']?\s*[:=]\s*\\?["'])([^"'\\\n]{6,})""")
NHAC = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
THE_DAN = re.compile(r"[ \t]*</?pasted_content[^>]*>[ \t]*\n?")  # thẻ Claude Code tự thêm quanh chữ được dán
HE_THONG = re.compile(r"<(local-command|command-|task-notification|bash-)")


def bi_mat_env():
    """Mọi giá trị trong .env của dự án, để che cả khi chúng nằm giữa câu."""
    tep = DU_AN / ".env"
    dong = tep.read_text(encoding="utf-8-sig").splitlines() if tep.exists() else []
    gia_tri = [d.partition("=")[2].strip().strip('"') for d in dong if not d.lstrip().startswith("#")]
    return [v for v in gia_tri if len(v) >= 8]


ENV = bi_mat_env()


def che(s):
    for v in ENV:
        s = s.replace(v, "[ĐÃ CHE]")
    for m in BI_MAT:
        s = m.sub("[ĐÃ CHE]", s)
    return GAN.sub(r"\1[ĐÃ CHE]", s)


def doc(f):
    with open(f, encoding="utf-8", errors="replace") as h:
        for dong in h:
            try:
                yield json.loads(dong)
            except ValueError:
                continue


def khoi(o):
    c = (o.get("message") or {}).get("content")
    if isinstance(c, str):
        c = [{"type": "text", "text": c}]
    return [b for b in c or [] if isinstance(b, dict)]


def chu(x):
    if isinstance(x, list):
        x = "\n".join(y.get("text", "[ảnh]") for y in x if isinstance(y, dict))
    return x or ""


def bo_qua(o):
    return (o.get("type") not in ("user", "assistant") or o.get("isSidechain")
            or o.get("isMeta") or o.get("isCompactSummary"))


def loi_nguoi(s):
    s = NHAC.sub("", s).strip()
    return "" if HE_THONG.match(s) else s


def danh_sach():
    goc = Path.home() / ".claude" / "projects"
    ten = re.sub(r"[^A-Za-z0-9]", "-", str(DU_AN))
    ds = []
    for f in (goc / ten).glob("*.jsonl"):
        dau = ngay = None
        for o in doc(f):
            ngay = ngay or o.get("timestamp")
            if o.get("type") == "user" and not bo_qua(o):
                t = " ".join(loi_nguoi(b.get("text", "")) for b in khoi(o) if b.get("type") == "text")
                if t.strip():
                    dau = " ".join(t.split())[:70]
                    break
        if dau:
            ds.append((f.stat().st_mtime, f, ngay, dau))
    return sorted(ds, key=lambda x: x[0], reverse=True)


def xuat(f):
    gon, full, cho, hoi = [], [], [], {}
    dem, thay = collections.Counter(), set()

    def xa():
        if not cho:
            return
        if len(cho) > TOI_DA:
            c = collections.Counter(n for n, _ in cho)
            gon.append("> *AI chạy %d thao tác (%s):*" % (
                len(cho), ", ".join("%s %d" % x for x in c.most_common())))
        gon.extend("> - *%s*: %s" % x for x in cho[:TOI_DA])
        if len(cho) > TOI_DA:
            gon.append("> - ... %d thao tác nữa, xem bản đầy đủ" % (len(cho) - TOI_DA))
        cho.clear()

    def noi(ai, s):
        xa()
        dem[ai] += 1
        s = che(s)
        full.append("\n**%s:** %s\n" % (ai, s))
        gon.append("\n**%s:** %s\n" % (ai, re.sub(r"\n{3,}", "\n\n", THE_DAN.sub("", s)).strip()))

    for o in doc(f):
        u = o.get("uuid")
        if u:
            if u in thay:
                continue
            thay.add(u)
        if o.get("subtype") == "compact_boundary":
            xa()
            dem["compact"] += 1
            v = "\n--- [Claude Code tóm tắt ngữ cảnh lần %d] ---\n" % dem["compact"]
            gon.append(v)
            full.append(v)
            continue
        a = o.get("attachment")
        # tin nhắn sinh viên gửi khi AI đang làm dở
        if isinstance(a, dict) and a.get("type") == "queued_command" and (
                a.get("humanTurn") or (a.get("origin") or {}).get("kind") == "human"):
            s = loi_nguoi(chu(a.get("prompt")))
            if s:
                noi("SINH VIÊN", s)
            continue
        if bo_qua(o):
            continue
        for b in khoi(o):
            t = b.get("type")
            if t == "text":
                s = b.get("text", "").strip()
                if o["type"] == "user":
                    s = loi_nguoi(s)
                if s:
                    noi("SINH VIÊN" if o["type"] == "user" else "AI", s)
            elif t == "image" and o["type"] == "user":
                noi("SINH VIÊN", "[gửi ảnh]")
            elif t == "tool_use":
                dem["thao tác"] += 1
                i = b.get("input") or {}
                if b.get("name") == "AskUserQuestion":
                    hoi[b.get("id")] = True
                mo_ta = (i.get("description") or i.get("file_path") or i.get("pattern")
                         or i.get("command") or i.get("query") or "")
                mo_ta = str(mo_ta).replace(str(DU_AN), "").lstrip("\\/")
                cho.append((b.get("name"), che(" ".join(mo_ta.split()))[:140]))
                full.append("\n[%s]\n~~~\n%s\n~~~" % (
                    b.get("name"), che("\n".join("%s: %s" % kv for kv in i.items()))))
            elif t == "tool_result":
                kq = che(chu(b.get("content")))
                if b.get("tool_use_id") in hoi:
                    noi("SINH VIÊN", "[trả lời hộp chọn] " + kq)
                else:
                    full.append("[Kết quả]\n~~~\n%s\n~~~" % kq)
    xa()
    return "\n".join(gon), "\n".join(full), dem


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ds = danh_sach()
    if not ds:
        sys.exit("Không thấy phiên nào của thư mục %s" % DU_AN)
    if len(sys.argv) < 2 or sys.argv[1] == "--ds":
        for i, (_, f, ngay, dau) in enumerate(ds, 1):
            print("%2d. %s  %s" % (i, (ngay or "")[:16].replace("T", " "), dau))
        return
    ten = re.sub(r"[^\w-]", "-", sys.argv[1])
    so = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    if not 1 <= so <= len(ds):
        sys.exit("Chỉ có %d phiên, xem bằng --ds" % len(ds))
    _, f, ngay, dau = ds[so - 1]
    gon, full, dem = xuat(f)
    RA.mkdir(parents=True, exist_ok=True)
    chung = "Phiên %s, bắt đầu %s (giờ UTC), xuất lúc %s bằng tools/xuat_chat.py." % (
        f.stem, (ngay or "?")[:16].replace("T", " "), datetime.datetime.now().strftime("%d/%m/%Y %H:%M"))
    (RA / (ten + ".md")).write_text(
        "# %s\n\n> %s\n> Bản rút gọn: lời hai bên giữ nguyên văn; lệnh và kết quả được lược, xem %s-day-du.md.\n"
        "> Mật khẩu, token được thay bằng [ĐÃ CHE].\n%s\n" % (ten, chung, ten, gon), encoding="utf-8")
    (RA / (ten + "-day-du.md")).write_text(
        "# %s (đầy đủ)\n\n> %s\n%s\n" % (ten, chung, full), encoding="utf-8")
    print("Phiên: %s" % dau)
    print("Đã xuất vào %s: %s" % (RA, dict(dem)))
    print("Hãy đọc lướt lại xem còn lộ mật khẩu hay thông tin riêng không.")


if __name__ == "__main__":
    main()
