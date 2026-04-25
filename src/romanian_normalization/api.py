"""Public API for Romanian comparison-oriented text normalization."""

from .parser import parse_number_spans
from .renderer import render_normalized_text
from .tokenizer import tokenize


def normalize_numbers(text: str) -> str:
    """Normalize Romanian number words to digits inside free text.

    The placeholder implementation preserves text unchanged until the parsing
    cards populate the lexicon and matching rules.
    """

    if not isinstance(text, str):
        raise TypeError("text must be a str")

    tokens = tokenize(text)
    matches = parse_number_spans(tokens)
    return render_normalized_text(text, matches)
