"""Parsing hooks for turning token streams into numeric replacement spans."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from .tokenizer import Token


@dataclass(frozen=True, slots=True)
class NumberSpan:
    """A span in the original text that should be replaced by a number."""

    start: int
    end: int
    value: int


def parse_number_spans(tokens: Sequence[Token]) -> tuple[NumberSpan, ...]:
    """Return numeric spans discovered in the token stream.

    The initial scaffold returns no matches, which makes the API a safe
    pass-through until the lexicon and parser rules are implemented.
    """

    _ = tokens
    return ()
