"""Chứng chỉ TLS cho phòng lab, tạo bằng Python nên Windows không cần cài openssl.

Có hai tầng: một CA (nơi ký) dùng lâu dài, và chứng chỉ của server do CA đó ký. Cài CA vào máy một lần
thì trình duyệt hết cảnh báo; đổi mạng, đổi IP thì server tự xin CA ký lại, không phải cài lại.
"""

import ipaddress
import socket
from datetime import datetime, timedelta, timezone

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

from server.cau_hinh import ghi_rieng


def dia_chi_may():
    """Tên và địa chỉ IP mà máy này có thể được gọi tới."""
    ten, ip = {"localhost"}, {"127.0.0.1", "::1"}
    may = socket.gethostname()
    if may.isascii():
        ten.add(may.lower())
    try:
        ip |= {x[4][0].split("%")[0] for x in socket.getaddrinfo(may, None)}
    except OSError:
        pass
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))  # UDP: chỉ hỏi hệ điều hành sẽ đi ra bằng IP nào, không gửi gói tin nào
            ip.add(s.getsockname()[0])
        except OSError:
            pass
    return sorted(ten), sorted(ip)


def _ten(chu):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, chu)])


def _luu_khoa(tep, khoa):
    ghi_rieng(tep, khoa.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                      serialization.NoEncryption()).decode())


def _luu_chung_chi(tep, *ds):
    tep.write_bytes(b"".join(c.public_bytes(serialization.Encoding.PEM) for c in ds))


def _ky(chu_the, khoa_chu_the, nguoi_ky, khoa_ky, so_ngay, *mo_rong):
    nay = datetime.now(timezone.utc)
    b = (x509.CertificateBuilder().subject_name(_ten(chu_the)).issuer_name(_ten(nguoi_ky)).public_key(khoa_chu_the.public_key())
         .serial_number(x509.random_serial_number())
         .not_valid_before(nay - timedelta(days=1))  # lùi một ngày, để thử lùi đồng hồ vài giờ không làm hỏng kết nối
         .not_valid_after(nay + timedelta(days=so_ngay))
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(khoa_chu_the.public_key()), False)
         .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(khoa_ky.public_key()), False))
    for gia_tri, bat_buoc in mo_rong:
        b = b.add_extension(gia_tri, bat_buoc)
    return b.sign(khoa_ky, hashes.SHA256())


def _dung_khoa(**bat):
    ten = ("digital_signature", "content_commitment", "key_encipherment", "data_encipherment", "key_agreement", "key_cert_sign",
           "crl_sign", "encipher_only", "decipher_only")
    return x509.KeyUsage(**{t: bat.get(t, False) for t in ten})


def _doc(tep):
    return x509.load_pem_x509_certificate(tep.read_bytes())


def _con_han(chung_chi, so_ngay=7):
    return chung_chi.not_valid_after_utc > datetime.now(timezone.utc) + timedelta(days=so_ngay)


def chuan_bi(thu_muc, dia_chi=None, them_ip=()):
    """Trả (tệp chứng chỉ, tệp khóa, tệp CA). Tạo mới khi chưa có, sắp hết hạn, hoặc IP của máy đã đổi."""
    ten, ip = dia_chi or dia_chi_may()
    ip = sorted({*ip, *them_ip})
    tep_ca, khoa_ca = thu_muc / "ogk-ca.crt", thu_muc / "ogk-ca.key"
    tep, khoa = thu_muc / "server.crt", thu_muc / "server.key"

    if not (tep_ca.exists() and khoa_ca.exists() and _con_han(_doc(tep_ca))):
        k = ec.generate_private_key(ec.SECP256R1())
        ca = _ky("OGK CA phong lab", k, "OGK CA phong lab", k, 5 * 365, (x509.BasicConstraints(ca=True, path_length=0), True),
                 (_dung_khoa(key_cert_sign=True, crl_sign=True), True))
        _luu_khoa(khoa_ca, k)
        _luu_chung_chi(tep_ca, ca)
        tep.unlink(missing_ok=True)

    if tep.exists() and khoa.exists() and _con_han(_doc(tep)):
        san = _doc(tep).extensions.get_extension_for_class(x509.SubjectAlternativeName).value
        if set(ip) <= {str(i) for i in san.get_values_for_type(x509.IPAddress)} and set(ten) <= set(san.get_values_for_type(x509.DNSName)):
            return tep, khoa, tep_ca

    ca_key = serialization.load_pem_private_key(khoa_ca.read_bytes(), None)
    k = ec.generate_private_key(ec.SECP256R1())
    san = [x509.DNSName(t) for t in ten] + [x509.IPAddress(ipaddress.ip_address(i)) for i in ip]
    c = _ky("OGK Server", k, "OGK CA phong lab", ca_key, 397, (x509.BasicConstraints(ca=False, path_length=None), True),
            (_dung_khoa(digital_signature=True), True), (x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), False),
            (x509.SubjectAlternativeName(san), False))
    _luu_khoa(khoa, k)
    _luu_chung_chi(tep, c, _doc(tep_ca))
    return tep, khoa, tep_ca
