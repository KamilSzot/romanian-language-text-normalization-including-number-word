"""Public API for Romanian comparison-oriented text normalization."""

from .parser import parse_number_spans
from .renderer import render_normalized_text
from .text import normalize_for_comparison
from .tokenizer import tokenize


def normalize_numbers(text: str) -> str:
    """Normalize Romanian number words to digits inside free text.

    The result is intended for comparison-oriented normalization rather than
    grammatical rewriting, so surrounding text is preserved as much as possible
    and malformed number phrases are left unchanged when they cannot be parsed
    safely.
    """

    if not isinstance(text, str):
        raise TypeError("text must be a str")

    tokens = tokenize(text)
    matches = parse_number_spans(tokens)
    return render_normalized_text(text, matches)


def normalize_text(text: str) -> str:
    """Normalize Romanian text for comparison purposes."""

    if not isinstance(text, str):
        raise TypeError("text must be a str")

    return normalize_for_comparison(text)


def normalize(text: str) -> str:
    """Apply number normalization first, then text normalization."""

    return normalize_text(normalize_numbers(text))
