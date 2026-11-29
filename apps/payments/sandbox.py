"""
Pure stdlib VNPAY sandbox host matching helper.
Must stay free of Django/settings imports so config/settings/production.py can import it safely.
"""

from __future__ import annotations

import urllib.parse

VNPAY_SANDBOX_HOSTS: frozenset[str] = frozenset(
    {
        "sandbox.vnpayment.vn",
        "sandbox.vnpaytest.vn",
    }
)


def is_vnpay_sandbox_url(url: str | None) -> bool:
    """Return True iff url's parsed HTTP(S) hostname is an official VNPAY sandbox host."""
    raw = str(url or "").strip()
    if not raw:
        return False
    try:
        parsed = urllib.parse.urlsplit(raw)
    except ValueError:
        return False
    if parsed.scheme.lower() not in {"http", "https"}:
        return False
    hostname = (parsed.hostname or "").rstrip(".").lower()
    return hostname in VNPAY_SANDBOX_HOSTS
