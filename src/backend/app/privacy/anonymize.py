"""Hachage d'identifiants pour exports ou logs publics (démo)."""

from __future__ import annotations

import hashlib


def msisdn_token(msisdn: str, salt: str = "pfe-demo") -> str:
    h = hashlib.sha256(f"{salt}:{msisdn}".encode("utf-8")).hexdigest()
    return f"anon_{h[:12]}"


def redact_features(row: dict, drop_keys: tuple[str, ...] = ("MSISDN",)) -> dict:
    return {k: v for k, v in row.items() if k not in drop_keys}
