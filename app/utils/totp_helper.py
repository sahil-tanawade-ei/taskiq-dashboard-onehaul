import pathlib

import pyotp
import qrcode
import io
import base64
from app.constants.enums.tenant_user_auth_setting_enums import TotpAppName


def generate_totp_secret() -> str:
    return pyotp.random_base32()

def build_provisioning_uri(tenant_user_id: str, secret: str) -> str:
    totp = pyotp.TOTP(secret)
    return totp.provisioning_uri(name=tenant_user_id, issuer_name=TotpAppName.EAGLEINBRIT.value)

def qr_png_bytes(otpauth_uri: str) -> bytes:
    qr = qrcode.QRCode(box_size=8, border=2)
    qr.add_data(otpauth_uri)
    qr.make(fit=True)
    img = qr.make_image()  # Pillow image
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def get_qr_image_base64_bytes(otpauth_uri: str) -> str:
    png = qr_png_bytes(otpauth_uri)
    b64 = base64.b64encode(png).decode("utf-8")
    return b64


def setup_2fa(tenant_user_id: int, secret: str):
    uri = build_provisioning_uri(str(tenant_user_id), secret)
    b64 = get_qr_image_base64_bytes(uri)
    return b64

def verify_2fa(secret: str, topt: str) -> bool:
    totp = pyotp.TOTP(secret)
    if totp.verify(topt, valid_window=1):
        return True
    return False

# def generate_qr_code_image_url(b64: str, file_path: str, file_name: str):
#     file_path = pathlib.Path(file_path)
#     png_bytes = base64.b64decode(b64)
#     with open(file_path, "wb") as f:
#         f.write(png_bytes)
#
