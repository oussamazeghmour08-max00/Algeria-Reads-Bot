from __future__ import annotations

import re
import unicodedata

# Directional isolates keep Arabic, French and mixed names stable inside RTL messages.
_FSI = "\u2068"
_PDI = "\u2069"
_BIDI_CONTROLS = {
    "\u061c",  # Arabic letter mark
    "\u200e",  # LRM
    "\u200f",  # RLM
    "\u202a",  # LRE
    "\u202b",  # RLE
    "\u202c",  # PDF
    "\u202d",  # LRO
    "\u202e",  # RLO
    "\u2066",  # LRI
    "\u2067",  # RLI
    "\u2068",  # FSI
    "\u2069",  # PDI
}
_WHITESPACE_RE = re.compile(r"\s+")


def normalize_display_name(
    value: object | None,
    *,
    fallback: str = "قارئ",
    max_length: int = 64,
) -> str:
    """Return a safe, normalized human name for UI and rankings.

    Arabic and Latin characters are preserved. Invisible bidirectional override
    characters are removed to avoid malformed or misleading leaderboard names.
    """
    raw = unicodedata.normalize("NFC", str(value or ""))
    raw = "".join(
        char
        for char in raw
        if char not in _BIDI_CONTROLS
        and (unicodedata.category(char)[0] != "C" or char in {"\u200c", "\u200d"})
    )
    name = _WHITESPACE_RE.sub(" ", raw).strip()
    if not name:
        name = fallback
    if max_length > 1 and len(name) > max_length:
        name = name[: max_length - 1].rstrip() + "…"
    return name


def text_direction(value: object | None, *, default: str = "rtl") -> str:
    """Detect the base direction from the first strong Unicode character."""
    text = normalize_display_name(value, fallback="", max_length=10_000)
    for char in text:
        bidi = unicodedata.bidirectional(char)
        if bidi in {"R", "AL", "AN"}:
            return "rtl"
        if bidi == "L":
            return "ltr"
    return default


def isolate_bidi(value: object | None, *, fallback: str = "قارئ", max_length: int = 64) -> str:
    """Wrap normalized text in a first-strong directional isolate."""
    name = normalize_display_name(value, fallback=fallback, max_length=max_length)
    return f"{_FSI}{name}{_PDI}"


__all__ = ["isolate_bidi", "normalize_display_name", "text_direction"]
