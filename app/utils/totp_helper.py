import base64
import io

import pyotp
import qrcode

from app.constants.enums.tenant_user_auth_setting_enums import TotpAppName


def generate_totp_secret() -> str:
    return pyotp.random_base32(length=16)


def build_provisioning_uri(name: str, secret: str) -> str:
    totp = pyotp.TOTP(secret)
    return totp.provisioning_uri(name=name, issuer_name=TotpAppName.ONEHAUL.value)


def qr_png_bytes(otpauth_uri: str) -> bytes:
    qr = qrcode.QRCode(box_size=8, border=2)
    qr.add_data(otpauth_uri)
    qr.make(fit=True)
    img = qr.make_image()
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.getvalue()


def get_qr_image_base64_bytes(otpauth_uri: str) -> str:
    png = qr_png_bytes(otpauth_uri)
    b64 = base64.b64encode(png).decode("utf-8")
    return b64


def setup_2fa(secret: str, tenant_name: str, user_email: str) -> str:
    name = f" {tenant_name} {user_email}"
    uri = build_provisioning_uri(name, secret)
    b64 = get_qr_image_base64_bytes(uri)
    return b64


def verify_2fa(secret: str, topt: str) -> bool:
    totp = pyotp.TOTP(secret)
    if totp.verify(topt, valid_window=1):
        return True
    return False
