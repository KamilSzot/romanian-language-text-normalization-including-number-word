"""Parsing hooks for turning token streams into numeric replacement spans."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from .lexicon import MAX_SURFACE_WORDS, is_number_component, lookup
from .tokenizer import Token


@dataclass(frozen=True, slots=True)
class NumberSpan:
    """A span in the original text that should be replaced by a number."""

    start: int
    end: int
    value: int


def parse_number_spans(tokens: Sequence[Token]) -> tuple[NumberSpan, ...]:
    """Return numeric spans discovered in the token stream."""

    matches: list[NumberSpan] = []
    index = 0

    while index < len(tokens):
        match = _match_simple_number(tokens, index)
        if match is None:
            index += 1
            continue

        span, next_index = match
        matches.append(span)
        index = next_index

    return tuple(matches)


def _match_simple_number(
    tokens: Sequence[Token],
    start_index: int,
) -> tuple[NumberSpan, int] | None:
    if not _is_word_token(tokens[start_index]):
        return None

    previous_word = _previous_word_token(tokens, start_index)
    if previous_word is not None and is_number_component(previous_word.text):
        return None

    words: list[str] = []
    word_indexes: list[int] = []
    index = start_index

    while index < len(tokens) and len(words) < MAX_SURFACE_WORDS:
        token = tokens[index]
        if token.text.isspace():
            if not words:
                return None
            if index + 1 >= len(tokens) or not _is_word_token(tokens[index + 1]):
                break
            index += 1
            continue

        if not _is_word_token(token):
            break

        words.append(token.text)
        word_indexes.append(index)
        index += 1

    for length in range(len(words), 0, -1):
        surface = " ".join(words[:length])
        entry = lookup(surface)
        if entry is None:
            continue

        end_index = word_indexes[length - 1]
        next_word = _next_word_token(tokens, end_index)
        if next_word is not None and is_number_component(next_word.text):
            continue

        return (
            NumberSpan(
                start=tokens[start_index].start,
                end=tokens[end_index].end,
                value=entry.value,
            ),
            end_index + 1,
        )

    return None


def _is_word_token(token: Token) -> bool:
    return token.text.isalpha()


def _previous_word_token(tokens: Sequence[Token], index: int) -> Token | None:
    for cursor in range(index - 1, -1, -1):
        token = tokens[cursor]
        if token.text.isspace():
            continue
        if _is_word_token(token):
            return token
        return None
    return None


def _next_word_token(tokens: Sequence[Token], index: int) -> Token | None:
    for cursor in range(index + 1, len(tokens)):
        token = tokens[cursor]
        if token.text.isspace():
            continue
        if _is_word_token(token):
            return token
        return None
    return None
