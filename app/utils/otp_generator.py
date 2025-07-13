import random
import string
from enum import StrEnum

from app.core.error_handler import AppValidationError


class OtpType(StrEnum):
    NUMERIC = "numeric"
    ALPHANUMERIC = "alphanumeric"
    ALPHA = "alpha"
    HEX = "hex"


def generate_otp(length: int = 6, otp_type: OtpType = OtpType.NUMERIC) -> str:
    if length <= 0:
        raise AppValidationError("OTP length must be greater than 0")

    if otp_type == OtpType.NUMERIC:
        chars = string.digits
    elif otp_type == OtpType.ALPHA:
        chars = string.ascii_letters
    elif otp_type == OtpType.ALPHANUMERIC:
        chars = string.ascii_letters + string.digits
    elif otp_type == OtpType.HEX:
        chars = string.hexdigits.lower()
    else:
        raise AppValidationError(f"Unsupported OTP type: {otp_type}")

    return ''.join(random.choices(chars, k=length))
