"""AES-GCM encrypted JSON serializer for RQ job payloads."""

from __future__ import annotations

import base64
import json
import os
from typing import Any

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from django.conf import settings
from rq.serializers import JSONSerializer


def _encryption_key() -> bytes:
    raw = getattr(settings, "OCMO_MASTER_KEY", "") or ""
    if not raw:
        raise RuntimeError("OCMO_MASTER_KEY is required for task queue encryption")
    try:
        master = base64.b64decode(raw)
    except Exception as exc:
        raise RuntimeError("OCMO_MASTER_KEY must be base64") from exc
    if len(master) != 32:
        raise RuntimeError("OCMO_MASTER_KEY must decode to 32 bytes")
    return HKDF(
        algorithm=SHA256(),
        length=32,
        salt=None,
        info=b"ocmo-rq-job-v1",
    ).derive(master)


def _json_default(obj: Any) -> Any:
    if isinstance(obj, (bytes, bytearray, memoryview)):
        return {"__ocmo_bytes__": base64.b64encode(bytes(obj)).decode("ascii")}
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def _json_object_hook(obj: Any) -> Any:
    if isinstance(obj, dict) and set(obj.keys()) == {"__ocmo_bytes__"}:
        return base64.b64decode(obj["__ocmo_bytes__"])
    return obj


class EncryptedJSONSerializer(JSONSerializer):
    """JSON job payloads encrypted at rest in Redis with AES-GCM."""

    @staticmethod
    def dumps(obj: Any) -> bytes:
        plaintext = json.dumps(obj, default=_json_default, separators=(",", ":")).encode()
        key = _encryption_key()
        nonce = os.urandom(12)
        ciphertext = AESGCM(key).encrypt(nonce, plaintext, None)
        return b"ocmo1:" + nonce + ciphertext

    @staticmethod
    def loads(data: bytes) -> Any:
        if not data.startswith(b"ocmo1:"):
            raise ValueError("Invalid encrypted task payload header")
        blob = data[6:]
        if len(blob) < 12:
            raise ValueError("Encrypted task payload too short")
        nonce, ciphertext = blob[:12], blob[12:]
        key = _encryption_key()
        plaintext = AESGCM(key).decrypt(nonce, ciphertext, None)
        return json.loads(plaintext.decode(), object_hook=_json_object_hook)


_TEXT_PREFIX = "ocmo1:"


def encrypt_text(text: str) -> str:
    return _TEXT_PREFIX + base64.b64encode(EncryptedJSONSerializer.dumps(text)).decode("ascii")


def decrypt_text(text: str) -> str:
    """Inverse of encrypt_text; text RQ wrote on its own (without the prefix) is returned unchanged."""
    if not text.startswith(_TEXT_PREFIX):
        return text
    return EncryptedJSONSerializer.loads(base64.b64decode(text[len(_TEXT_PREFIX) :]))
