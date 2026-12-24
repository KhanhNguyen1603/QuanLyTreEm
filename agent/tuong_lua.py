"""Luật tường lửa chống lách DNS (mục DoH và đổi DNS thủ công của F2). Ở đây chỉ mô tả luật, phần ghi vào Windows ở may_windows.py.

Chỉ áp cho tài khoản của bé. Bé vẫn hỏi DNS của máy (127.0.0.1) như thường; chương trình của bé không hỏi thẳng DNS bên ngoài được.
Tên luật luôn bắt đầu bằng OGK- để khoi_phuc_dns.bat và script gỡ tìm ra và xóa.
"""

UDP, TCP = 17, 6
NGOAI_MAY = "1.0.0.0-126.255.255.255,128.0.0.0-255.255.255.254,2000::/3,fc00::/7,fe80::/10"  # mọi nơi, trừ chính máy này

# Địa chỉ của các dịch vụ DNS công cộng có DNS-over-HTTPS. Tên miền của chúng thì BoLoc đã chặn; đây là cho chương trình gọi thẳng bằng IP.
DOH_IP = (
    "8.8.8.8", "8.8.4.4", "2001:4860:4860::8888", "2001:4860:4860::8844",                                       # Google
    "1.1.1.1", "1.0.0.1", "1.1.1.2", "1.0.0.2", "1.1.1.3", "1.0.0.3", "2606:4700:4700::1111", "2606:4700:4700::1001",  # Cloudflare
    "9.9.9.9", "149.112.112.112", "9.9.9.10", "9.9.9.11", "2620:fe::fe", "2620:fe::9",                            # Quad9
    "94.140.14.14", "94.140.15.15", "2a10:50c0::ad1:ff", "2a10:50c0::ad2:ff",                                    # AdGuard
    "208.67.222.222", "208.67.220.220", "2620:119:35::35", "2620:119:53::53")                                    # OpenDNS


def luat():
    """[{ten, mo_ta, giao_thuc, cong, dia_chi}]. Cổng 53 là DNS thường, 853 là DNS-over-TLS và DNS-over-QUIC, 443 là HTTPS."""
    ds = []
    for ten, so in (("UDP", UDP), ("TCP", TCP)):
        ds.append({"ten": f"OGK-chan-DNS-ngoai-{ten}", "giao_thuc": so, "cong": "53,853", "dia_chi": NGOAI_MAY,
                   "mo_ta": "OGK: tài khoản của bé không hỏi thẳng máy chủ DNS bên ngoài, để bộ lọc web có tác dụng."})
        ds.append({"ten": f"OGK-chan-DoH-{ten}", "giao_thuc": so, "cong": "443", "dia_chi": ",".join(DOH_IP),
                   "mo_ta": "OGK: tài khoản của bé không dùng DNS-over-HTTPS của các dịch vụ DNS công cộng."})
    return ds
