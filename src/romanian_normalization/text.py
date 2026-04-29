"""Romanian text normalization helpers for comparison workflows."""

from __future__ import annotations

import re
import unicodedata

_RETAINED_PUNCTUATION = "?"
_INTERNAL_HYPHEN_PLACEHOLDER = "\uE000"
_NUMERIC_PUNCTUATION_PLACEHOLDERS = {
    ".": "\uE001",
    ",": "\uE002",
}


def remove_diacritics(text: str) -> str:
    """Remove Romanian diacritics from text."""

    normalized = unicodedata.normalize("NFKD", text)
    return "".join(char for char in normalized if not unicodedata.combining(char))


def normalize_for_comparison(text: str) -> str:
    """Normalize Romanian text for comparison-oriented matching.

    - Removes Romanian diacritics
    - Lowercases all characters
    - Preserves question marks as the main speech-level punctuation signal
    - Preserves internal Romanian hyphenation such as ``s-a`` or ``de-al``
    - Removes other punctuation that is usually prosodic or editorial
    - Deduplicates repeated question marks
    - Removes whitespace before retained punctuation
    - Deduplicates whitespace
    - Trims leading and trailing whitespace
    - Strips decorative leading/trailing punctuation
    """

    text = remove_diacritics(text)
    text = text.lower()
    text = re.sub(r"(?<=\w)-(?=\w)", _INTERNAL_HYPHEN_PLACEHOLDER, text)
    for punctuation, placeholder in _NUMERIC_PUNCTUATION_PLACEHOLDERS.items():
        text = re.sub(rf"(?<=\d){re.escape(punctuation)}(?=\d)", placeholder, text)
    text = re.sub(
        rf"[^\w\s{re.escape(_RETAINED_PUNCTUATION)}"
        rf"{_INTERNAL_HYPHEN_PLACEHOLDER}"
        rf"{''.join(_NUMERIC_PUNCTUATION_PLACEHOLDERS.values())}]",
        "",
        text,
    )
    text = re.sub(rf"([{re.escape(_RETAINED_PUNCTUATION)}])\1+", r"\1", text)
    text = re.sub(rf"\s+([{re.escape(_RETAINED_PUNCTUATION)}])", r"\1", text)
    text = re.sub(r"\s+", " ", text)
    text = text.strip()
    has_question = "?" in text
    text = text.replace("?", "")
    if has_question:
        text = text.rstrip() + "?"
    text = text.replace(_INTERNAL_HYPHEN_PLACEHOLDER, "-")
    for punctuation, placeholder in _NUMERIC_PUNCTUATION_PLACEHOLDERS.items():
        text = text.replace(placeholder, punctuation)
    return text
