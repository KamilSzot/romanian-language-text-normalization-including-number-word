"""Lexicon structures for Romanian number-word metadata."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class LexiconEntry:
    """Metadata for a recognized number-word surface form."""

    surface: str
    value: int
    kind: str


ROMANIAN_NUMBER_LEXICON: dict[str, LexiconEntry] = {}


def lookup(surface: str) -> LexiconEntry | None:
    """Return metadata for a normalized token surface, if any."""

    return ROMANIAN_NUMBER_LEXICON.get(surface.casefold())
