"""Password hasher implemented with the standard library (PBKDF2-HMAC-SHA256).

Chosen for the development path so the app runs with no native dependencies. The
``PasswordHasher`` port lets this be swapped for bcrypt/argon2 in production without
touching any use case. Hash format: ``pbkdf2_sha256$<iterations>$<salt_hex>$<hash_hex>``.
"""

from __future__ import annotations

import hashlib
import hmac
import os

_ALGO = "pbkdf2_sha256"
_ITERATIONS = 390_000
_SALT_BYTES = 16


class Pbkdf2PasswordHasher:
    def __init__(self, iterations: int = _ITERATIONS) -> None:
        self._iterations = iterations

    def hash(self, plain: str) -> str:
        salt = os.urandom(_SALT_BYTES)
        digest = self._derive(plain, salt, self._iterations)
        return f"{_ALGO}${self._iterations}${salt.hex()}${digest.hex()}"

    def verify(self, plain: str, hashed: str) -> bool:
        try:
            algo, iterations_s, salt_hex, digest_hex = hashed.split("$")
            if algo != _ALGO:
                return False
            iterations = int(iterations_s)
            salt = bytes.fromhex(salt_hex)
            expected = bytes.fromhex(digest_hex)
        except (ValueError, AttributeError):
            return False
        actual = self._derive(plain, salt, iterations)
        return hmac.compare_digest(actual, expected)

    @staticmethod
    def _derive(plain: str, salt: bytes, iterations: int) -> bytes:
        return hashlib.pbkdf2_hmac("sha256", plain.encode("utf-8"), salt, iterations)
