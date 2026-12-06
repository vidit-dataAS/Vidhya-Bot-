"""Automatic language detection.

Uses Unicode-script heuristics first (fast, dependency-free and reliable for
Indic scripts), then falls back to `langdetect` when available.
"""
from __future__ import annotations

from .languages import is_supported

# Unicode block ranges for Indic scripts -> language code
_SCRIPT_RANGES = [
    ("hi", 0x0900, 0x097F),  # Devanagari (Hindi/Marathi/Sanskrit share this)
    ("bn", 0x0980, 0x09FF),  # Bengali / Assamese
    ("pa", 0x0A00, 0x0A7F),  # Gurmukhi (Punjabi)
    ("gu", 0x0A80, 0x0AFF),  # Gujarati
    ("or", 0x0B00, 0x0B7F),  # Odia
    ("ta", 0x0B80, 0x0BFF),  # Tamil
    ("te", 0x0C00, 0x0C7F),  # Telugu
    ("kn", 0x0C80, 0x0CFF),  # Kannada
    ("ml", 0x0D00, 0x0D7F),  # Malayalam
    ("ur", 0x0600, 0x06FF),  # Arabic script (Urdu)
]


def _script_guess(text: str) -> str | None:
    counts: dict[str, int] = {}
    for ch in text:
        cp = ord(ch)
        for code, lo, hi in _SCRIPT_RANGES:
            if lo <= cp <= hi:
                counts[code] = counts.get(code, 0) + 1
                break
    if not counts:
        return None
    return max(counts, key=counts.get)


def detect_language(text: str, default: str = "en") -> str:
    """Best-effort language detection, returns a supported language code."""
    text = (text or "").strip()
    if not text:
        return default

    guess = _script_guess(text)
    if guess:
        return guess

    # Latin script -> try langdetect, else assume English
    try:
        from langdetect import detect  # type: ignore

        code = detect(text)
        # langdetect uses some non-ISO codes; normalise a couple
        code = {"pa-IN": "pa"}.get(code, code)
        if is_supported(code):
            return code
    except Exception:
        pass

    return default
