"""Tokenization helpers for future normalization passes."""

from __future__ import annotations

from dataclasses import dataclass
import re

TOKEN_PATTERN = re.compile(r"\s+|[\w]+|[^\w\s]", re.UNICODE)


@dataclass(frozen=True, slots=True)
class Token:
    """A token with offsets into the original string."""

    text: str
    start: int
    end: int


def tokenize(text: str) -> tuple[Token, ...]:
    """Split text into whitespace, word, and punctuation tokens."""

    return tuple(
        Token(text=match.group(0), start=match.start(), end=match.end())
        for match in TOKEN_PATTERN.finditer(text)
    )
