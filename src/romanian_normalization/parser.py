"""Parsing hooks for turning token streams into numeric replacement spans."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from .lexicon import (
    COMPOUND_CARDINAL_UNIT_VALUES,
    COMPOUND_ORDINAL_UNIT_VALUES_FEM,
    COMPOUND_ORDINAL_UNIT_VALUES_MASC,
    MAX_SURFACE_WORDS,
    TENS_VALUES,
    is_number_component,
    lookup,
    normalize_surface,
)
from .tokenizer import Token

_COMPOUND_MAX_WORDS = 4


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

    while index < len(tokens) and len(words) < max(MAX_SURFACE_WORDS, _COMPOUND_MAX_WORDS):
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

    compound_match = _match_compound_number(tokens, start_index, words, word_indexes)
    if compound_match is not None:
        return compound_match

    for length in range(len(words), 0, -1):
        if length > MAX_SURFACE_WORDS:
            continue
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


def _match_compound_number(
    tokens: Sequence[Token],
    start_index: int,
    words: Sequence[str],
    word_indexes: Sequence[int],
) -> tuple[NumberSpan, int] | None:
    normalized_words = [normalize_surface(word) for word in words]

    if normalized_words and normalized_words[0] in TENS_VALUES:
        tens_value = TENS_VALUES[normalized_words[0]]
        match = _build_match(tokens, start_index, word_indexes, 1, tens_value)

        if (
            len(normalized_words) >= 3
            and normalized_words[1] == "si"
            and normalized_words[2] in COMPOUND_CARDINAL_UNIT_VALUES
        ):
            match = _build_match(
                tokens,
                start_index,
                word_indexes,
                3,
                tens_value + COMPOUND_CARDINAL_UNIT_VALUES[normalized_words[2]],
            )

        if match is not None:
            return match

    if (
        len(normalized_words) >= 4
        and normalized_words[0] in {"al", "a"}
        and normalized_words[1] in TENS_VALUES
        and normalized_words[2] == "si"
    ):
        unit_map = (
            COMPOUND_ORDINAL_UNIT_VALUES_MASC
            if normalized_words[0] == "al"
            else COMPOUND_ORDINAL_UNIT_VALUES_FEM
        )
        unit_value = unit_map.get(normalized_words[3])
        if unit_value is not None:
            return _build_match(
                tokens,
                start_index,
                word_indexes,
                4,
                TENS_VALUES[normalized_words[1]] + unit_value,
            )

    return None


def _build_match(
    tokens: Sequence[Token],
    start_index: int,
    word_indexes: Sequence[int],
    length: int,
    value: int,
) -> tuple[NumberSpan, int] | None:
    end_index = word_indexes[length - 1]
    next_word = _next_word_token(tokens, end_index)
    if next_word is not None and is_number_component(next_word.text):
        return None

    return (
        NumberSpan(
            start=tokens[start_index].start,
            end=tokens[end_index].end,
            value=value,
        ),
        end_index + 1,
    )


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
