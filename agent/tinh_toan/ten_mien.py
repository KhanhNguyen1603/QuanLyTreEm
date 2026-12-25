"""Một tên miền được mở hay chặn, vì sao, và có phải đổi sang SafeSearch không. DNS proxy (phiên 2) hỏi ở đây."""

import csv
from functools import lru_cache
from pathlib import Path

from server.tinh import TEN_NHOM, ly_do_het_gio

# Đuôi hai tầng hay gặp: với truong.edu.vn thì "tên miền cấp hai" là truong.edu.vn, không phải edu.vn.
DUOI_KEP = {f"{a}.vn" for a in "com net org edu gov ac int info pro name health biz io ai id".split()} | {
    f"{a}.{b}" for a in ("com", "net", "org", "edu", "gov") for b in ("au", "br", "cn", "hk", "my", "ph", "sg", "tw", "tr", "mx")} | {
    f"{a}.{b}" for a in ("co", "ac", "or", "go", "ne") for b in ("jp", "kr", "th", "id")} | {
    "co.uk", "org.uk", "ac.uk", "gov.uk", "sch.uk", "co.nz", "co.in", "ac.in", "co.za"}

SAFESEARCH = {"www.bing.com": "strict.bing.com", "bing.com": "strict.bing.com",
              "duckduckgo.com": "safe.duckduckgo.com", "www.duckduckgo.com": "safe.duckduckgo.com",
              **{t: "restrictmoderate.youtube.com" for t in ("www.youtube.com", "m.youtube.com", "youtubei.googleapis.com",
                                                           "youtube.googleapis.com", "www.youtube-nocookie.com")}}
GOOGLE = "forcesafesearch.google.com"

CANARY = {"use-application-dns.net"}  # Firefox hỏi tên này: trả "không tồn tại" thì nó tự tắt DNS-over-HTTPS
DOH = {"dns.google", "dns.google.com", "cloudflare-dns.com", "one.one.one.one", "dns.quad9.net", "dns.adguard-dns.com",
       "dns.adguard.com", "doh.opendns.com", "dns.nextdns.io", "doh.cleanbrowsing.org", "dns.mullvad.net", "dns.controld.com",
       "freedns.controld.com", "doh.dns.sb"}


def la_doh(ghi):
    """`ghi` là tên trong sự kiện. Trình duyệt tự gọi mấy trang này để tránh bộ lọc, không phải bé mở."""
    return ghi in DOH_GHI


def sach(ten):
    return ten.strip().lower().rstrip(".")


def cap_hai(ten):
    """Tên miền cấp hai, thứ duy nhất được ghi vào sự kiện (NT2)."""
    phan = sach(ten).split(".")
    return ".".join(phan[-3:] if ".".join(phan[-2:]) in DUOI_KEP else phan[-2:])


def cac_cha(ten):
    """a.b.vn -> a.b.vn, b.vn, vn. Tên cụ thể nhất đứng trước."""
    phan = sach(ten).split(".")
    return [".".join(phan[i:]) for i in range(len(phan))]


DOH_GHI = {cap_hai(t) for t in DOH | CANARY} - {"google.com"}


@lru_cache
def bang_phan_loai():
    with open(Path(__file__).with_name("phan_loai.csv"), encoding="utf-8-sig", newline="") as f:
        return {d["ten_mien"]: d["nhom"] for d in csv.DictReader(f)}


def nhom_cua(ten, rieng=None):
    """Nhóm của một tên miền. `rieng` là {tên miền: nhóm} ba mẹ tự xếp; tên cụ thể hơn thì thắng, cùng tên thì theo ba mẹ."""
    bang, rieng = bang_phan_loai(), rieng or {}
    return next((rieng.get(t) or bang[t] for t in cac_cha(ten) if t in rieng or t in bang), "chua_phan_loai")


def _safesearch(ten):
    if ten in SAFESEARCH:
        return SAFESEARCH[ten]
    # www.google.com, www.google.com.vn, google.co.jp... nhưng không đụng mail.google.com hay docs.google.com
    goc = ten.removeprefix("www.")
    return GOOGLE if goc.startswith("google.") and cap_hai(goc) == goc else None


class BoLoc:
    def __init__(self, luat, luon_mo, cho_phat_trien=()):
        """`cho_phat_trien`: tên miền Claude Code cần khi nhóm đang làm, để trống ở bản nộp."""
        # Mục có `theo_nhom` chỉ để bản agent cũ, chưa biết web_groups, vẫn chặn đúng
        self.rieng = {d["domain"]: d["action"] for d in luat["domains"] if not d.get("theo_nhom")}
        self.nhom_rieng = luat.get("web_groups") or {}
        self.nhom, self.luat = luat["categories"], luat
        self.luon_mo = {m["domain"] for m in luon_mo}
        self.phat_trien = set(cho_phat_trien)

    def hoi(self, ten):
        """{cho, ly_do, nhom, ghi, doi_sang}. `ghi` là tên đưa vào sự kiện, `doi_sang` là bản tìm kiếm an toàn."""
        ten = sach(ten)
        cha, nhom = cac_cha(ten), nhom_cua(ten, self.nhom_rieng)

        def tra(cho, ly_do=None, doi_sang=None, het_gio=False):
            return {"cho": cho, "ly_do": ly_do, "nhom": nhom, "ghi": cap_hai(ten), "doi_sang": doi_sang, "het_gio": het_gio}

        if any(t in self.luon_mo or t in self.phat_trien for t in cha):  # NT6: thắng mọi luật khác
            return tra(True)
        if any(t in CANARY or t in DOH for t in cha):
            return tra(False, "trang này giúp đi vòng qua bộ lọc của OGK")
        rieng = next((self.rieng[t] for t in cha if t in self.rieng), None)  # luật cho tên cụ thể hơn thì thắng
        if rieng == "block":
            return tra(False, "ba mẹ chặn riêng trang này")
        if rieng != "allow" and self.nhom.get(nhom) == "block":
            return tra(False, f"thuộc nhóm {TEN_NHOM[nhom]}")
        if rieng != "allow" and (het := ly_do_het_gio(self.luat, nhom)):
            return tra(False, het, het_gio=True)
        return tra(True, doi_sang=_safesearch(ten))  # chưa phân loại: cho qua, vẫn ghi lại để ba mẹ thấy (Q11, AI tạm chọn)
