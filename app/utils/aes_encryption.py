# app/utils/aes_encryption.py

import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class AESEncryption:
    def __init__(self, key: bytes = None):
        # AES-256 key (32 bytes)
        self.key = key or AESGCM.generate_key(bit_length=256)
        self.aesgcm = AESGCM(self.key)

    def encrypt(self, plaintext: str) -> str:
        nonce = os.urandom(12)  # 96-bit nonce
        ct = self.aesgcm.encrypt(nonce, plaintext.encode(), None)
        return base64.urlsafe_b64encode(nonce + ct).decode()

    def decrypt(self, encrypted_data: str) -> str:
        decoded = base64.urlsafe_b64decode(encrypted_data.encode())
        nonce, ct = decoded[:12], decoded[12:]
        plaintext = self.aesgcm.decrypt(nonce, ct, None)
        return plaintext.decode()
