# Week 7: Load encryption key from environment not hardcoding secrets
# Encrypt and decrypt sensitive note bodies at rest
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def get_key() -> bytes:
    raw_key = os.environ.get("NOTES_ENCRYPTION_KEY", "").strip()
    if not raw_key:
        raise RuntimeError("NOTES_ENCRYPTION_KEY environment variable is not set")

    key = bytes.fromhex(raw_key)
    if len(key) not in (16, 24, 32):
        raise ValueError("NOTES_ENCRYPTION_KEY must decode to 16, 24, or 32 bytes")
    return key


def encrypt_body(plaintext: str) -> bytes:
    aesgcm = AESGCM(get_key())
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
    return nonce + ciphertext

# A08 Software or Data Integrity Failures
def decrypt_body(encrypted_body) -> str:
    if not encrypted_body:
        return ""

    aesgcm = AESGCM(get_key())
    nonce = encrypted_body[:12]
    ciphertext = encrypted_body[12:]
    return aesgcm.decrypt(nonce, ciphertext, None).decode("utf-8")