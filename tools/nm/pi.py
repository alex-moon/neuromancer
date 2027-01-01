"""Generate digits of pi after the decimal point (Chudnovsky binary splitting)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CACHE = REPO_ROOT / "tmp" / "pi_digits_100k.txt"

DIGITS_PER_TERM = 14.1816474627254776555
C3_OVER_24 = 640320**3 // 24
GUARD_DIGITS = 20


def compute_pi_digits(count: int, guard: int = GUARD_DIGITS) -> str:
    """Return the first `count` digits of pi after the decimal point."""
    if count <= 0:
        return ""
    sys.set_int_max_str_digits(0)
    digits = count + guard

    def bs(a: int, b: int):
        if b - a == 1:
            if a == 0:
                pab = qab = 1
            else:
                pab = (6 * a - 5) * (2 * a - 1) * (6 * a - 1)
                qab = a * a * a * C3_OVER_24
            tab = pab * (13591409 + 545140134 * a)
            if a & 1:
                tab = -tab
        else:
            m = (a + b) // 2
            pam, qam, tam = bs(a, m)
            pmb, qmb, tmb = bs(m, b)
            pab = pam * pmb
            qab = qam * qmb
            tab = qmb * tam + pam * tmb
        return pab, qab, tab

    terms = int(digits / DIGITS_PER_TERM) + 1
    _, q, t = bs(0, terms)
    one = 10**digits
    sqrt_c = math.isqrt(10005 * one * one)
    pi_scaled = (q * 426880 * sqrt_c) // t
    text = str(pi_scaled)
    if not text.startswith("3"):
        raise ArithmeticError("pi computation produced an unexpected integer")
    return text[1 : 1 + count]


def get_pi_digits(
    count: int = 100000,
    cache_path: Path | str | None = DEFAULT_CACHE,
) -> str:
    """Return at least `count` pi digits after the decimal, caching to disk."""
    if cache_path is not None:
        cache = Path(cache_path)
        if cache.exists():
            cached = cache.read_text(encoding="utf-8").strip()
            if len(cached) >= count:
                return cached[:count]
    digits = compute_pi_digits(count)
    if cache_path is not None:
        cache = Path(cache_path)
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(digits, encoding="utf-8")
    return digits
