"""Public API for Romanian comparison-oriented text normalization."""

from .parser import parse_number_spans
from .renderer import render_normalized_text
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
