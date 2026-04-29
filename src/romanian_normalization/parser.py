"""Parsing hooks for turning token streams into numeric replacement spans."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from .lexicon import (
    CARDINAL_VALUES,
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

_COMPOUND_MAX_WORDS = 20
_HUNDRED_SINGULAR = "suta"
_HUNDRED_PLURAL = "sute"
_THOUSAND_SINGULAR = "mie"
_THOUSAND_PLURAL = "mii"
_THOUSAND_CONNECTOR = "de"
_MILLION_SINGULAR = "milion"
_MILLION_PLURAL = "milioane"
_ONE_HUNDRED_FORMS = frozenset({"o"})
_ONE_THOUSAND_FORMS = frozenset({"o"})
_ONE_MILLION_FORMS = frozenset({"un"})
_WORD_JOINERS = frozenset({"-"})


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

    if not _can_start_number_span(tokens, start_index):
        return None

    words, word_indexes = _collect_candidate_words(tokens, start_index)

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

        match = _build_match(tokens, start_index, word_indexes, length, entry.value)
        if match is not None:
            return match

    return None


def _match_compound_number(
    tokens: Sequence[Token],
    start_index: int,
    words: Sequence[str],
    word_indexes: Sequence[int],
) -> tuple[NumberSpan, int] | None:
    normalized_words = [normalize_surface(word) for word in words]

    cardinal_match = _match_cardinal_number(tokens, start_index, normalized_words, word_indexes)
    if cardinal_match is not None:
        return cardinal_match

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


def _match_cardinal_number(
    tokens: Sequence[Token],
    start_index: int,
    normalized_words: Sequence[str],
    word_indexes: Sequence[int],
) -> tuple[NumberSpan, int] | None:
    for length in range(len(normalized_words), 0, -1):
        value = _parse_cardinal_words(normalized_words[:length])
        if value is None:
            continue

        match = _build_match(tokens, start_index, word_indexes, length, value)
        if match is not None:
            return match

    return None


def _parse_cardinal_words(words: Sequence[str]) -> int | None:
    if not words:
        return None

    millions = _parse_millions(words, 0)
    if millions is not None:
        millions_value, index = millions
        total = millions_value * 1_000_000
        if index == len(words):
            return total

        tail = _parse_below_million(words, index)
        if tail is None:
            return None

        tail_value, tail_index = tail
        if tail_index != len(words):
            return None

        return total + tail_value

    below_million = _parse_below_million(words, 0)
    if below_million is None:
        return None

    value, index = below_million
    if index != len(words):
        return None

    return value


def _parse_millions(words: Sequence[str], start: int) -> tuple[int, int] | None:
    return _parse_named_scale(
        words,
        start,
        singular=_MILLION_SINGULAR,
        plural=_MILLION_PLURAL,
        singular_one_forms=_ONE_MILLION_FORMS,
    )


def _parse_below_million(words: Sequence[str], start: int) -> tuple[int, int] | None:
    thousands = _parse_thousands(words, start)
    if thousands is not None:
        thousands_value, index = thousands
        total = thousands_value * 1000

        tail = _parse_under_thousand(words, index)
        if tail is None:
            return total, index

        tail_value, tail_index = tail
        return total + tail_value, tail_index

    return _parse_under_thousand(words, start)


def _parse_thousands(words: Sequence[str], start: int) -> tuple[int, int] | None:
    return _parse_named_scale(
        words,
        start,
        singular=_THOUSAND_SINGULAR,
        plural=_THOUSAND_PLURAL,
        singular_one_forms=_ONE_THOUSAND_FORMS,
    )


def _parse_named_scale(
    words: Sequence[str],
    start: int,
    *,
    singular: str,
    plural: str,
    singular_one_forms: frozenset[str],
) -> tuple[int, int] | None:
    if start + 1 < len(words) and words[start] in singular_one_forms:
        if words[start + 1] == singular:
            return 1, start + 2

    head = _parse_under_thousand(words, start)
    if head is None:
        return None

    head_value, index = head
    if index < len(words) and words[index] == plural and 2 <= head_value < 20:
        return head_value, index + 1

    if (
        index + 1 < len(words)
        and words[index] == _THOUSAND_CONNECTOR
        and words[index + 1] == plural
        and head_value >= 20
    ):
        return head_value, index + 2

    return None


def _parse_under_thousand(words: Sequence[str], start: int) -> tuple[int, int] | None:
    if start >= len(words):
        return None

    if start + 1 < len(words) and words[start] in _ONE_HUNDRED_FORMS:
        if words[start + 1] == _HUNDRED_SINGULAR:
            value = 100
            index = start + 2
            tail = _parse_under_hundred(words, index)
            if tail is not None:
                tail_value, tail_index = tail
                value += tail_value
                index = tail_index
            return value, index

    if start + 1 < len(words) and words[start + 1] == _HUNDRED_PLURAL:
        multiplier = COMPOUND_CARDINAL_UNIT_VALUES.get(words[start])
        if multiplier is not None and 2 <= multiplier <= 9:
            value = multiplier * 100
            index = start + 2
            tail = _parse_under_hundred(words, index)
            if tail is not None:
                tail_value, tail_index = tail
                value += tail_value
                index = tail_index
            return value, index

    return _parse_under_hundred(words, start)


def _parse_under_hundred(words: Sequence[str], start: int) -> tuple[int, int] | None:
    if start >= len(words):
        return None

    tens_value = TENS_VALUES.get(words[start])
    if tens_value is not None:
        if (
            start + 2 < len(words)
            and words[start + 1] == "si"
            and words[start + 2] in COMPOUND_CARDINAL_UNIT_VALUES
        ):
            return tens_value + COMPOUND_CARDINAL_UNIT_VALUES[words[start + 2]], start + 3

        return tens_value, start + 1

    cardinal_value = CARDINAL_VALUES.get(words[start])
    if cardinal_value is not None:
        return cardinal_value, start + 1

    return None


def _build_match(
    tokens: Sequence[Token],
    start_index: int,
    word_indexes: Sequence[int],
    length: int,
    value: int,
) -> tuple[NumberSpan, int] | None:
    end_index = word_indexes[length - 1]
    if not _can_end_number_span(tokens, start_index, end_index, length):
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


def _can_start_number_span(tokens: Sequence[Token], start_index: int) -> bool:
    previous_words = _collect_previous_word_sequence(tokens, start_index)
    if not previous_words:
        context_token = _previous_context_token(tokens, start_index)
        return context_token is None or not _is_word_joiner(context_token)

    if any(not is_number_component(word) for word in previous_words):
        return True

    last_word = previous_words[-1]
    prefix = previous_words[:-1]
    context_token = _previous_context_token(tokens, start_index)

    if last_word == "si":
        if prefix:
            return _is_complete_number_phrase(prefix) and context_token is not None
        return context_token is not None and _is_digit_token(context_token)

    if last_word == "de":
        return not prefix or not _is_complete_number_phrase(prefix)

    if not _is_complete_number_phrase(previous_words):
        return False

    current_candidate = _longest_number_candidate(tokens, start_index)
    if current_candidate is None or current_candidate[0] != len(previous_words):
        return False

    previous_start_index = _previous_adjacent_word_run_start(tokens, start_index)
    if previous_start_index is None:
        return False

    return (
        _normalized_candidate_words(tokens, start_index, current_candidate[0]) == previous_words
        and not _has_longer_number_candidate(
            tokens,
            previous_start_index,
            len(previous_words),
        )
    )


def _can_end_number_span(
    tokens: Sequence[Token],
    start_index: int,
    end_index: int,
    length: int,
) -> bool:
    next_word_index = _next_adjacent_word_index(tokens, end_index)
    if next_word_index is None:
        next_index = _next_significant_index(tokens, end_index)
        if next_index is None:
            return True
        return not _is_word_joiner(tokens[next_index])

    next_token = tokens[next_word_index]
    next_word = normalize_surface(next_token.text)
    if not is_number_component(next_word):
        return True

    if next_word == "de":
        after_de_index = _next_adjacent_word_index(tokens, next_word_index)
        if after_de_index is None:
            return False

        after_de_token = tokens[after_de_index]
        return not is_number_component(normalize_surface(after_de_token.text))

    if next_word == "si":
        if _previous_context_token(tokens, start_index) is None:
            return False

        after_si_index = _next_adjacent_word_index(tokens, next_word_index)
        if after_si_index is None:
            return False

        return _match_simple_number(tokens, after_si_index) is not None

    if _has_longer_number_candidate(tokens, start_index, length):
        return False

    next_candidate = _longest_number_candidate(tokens, next_word_index)
    if next_candidate is None or next_candidate[0] != length:
        return False

    return _normalized_candidate_words(tokens, start_index, length) == _normalized_candidate_words(
        tokens,
        next_word_index,
        next_candidate[0],
    )


def _collect_candidate_words(
    tokens: Sequence[Token],
    start_index: int,
) -> tuple[list[str], list[int]]:
    words: list[str] = []
    word_indexes: list[int] = []
    index = start_index

    while index < len(tokens) and len(words) < max(MAX_SURFACE_WORDS, _COMPOUND_MAX_WORDS):
        token = tokens[index]
        if token.text.isspace():
            if not words:
                return [], []
            if index + 1 >= len(tokens) or not _is_word_token(tokens[index + 1]):
                break
            index += 1
            continue

        if _is_word_joiner(token):
            if not words:
                return [], []
            if index + 1 >= len(tokens) or not _is_word_token(tokens[index + 1]):
                break
            index += 1
            continue

        if not _is_word_token(token):
            break

        words.append(token.text)
        word_indexes.append(index)
        index += 1

    return words, word_indexes


def _longest_number_candidate(
    tokens: Sequence[Token],
    start_index: int,
) -> tuple[int, int] | None:
    if not _is_word_token(tokens[start_index]):
        return None

    words, _ = _collect_candidate_words(tokens, start_index)
    if not words:
        return None

    normalized_words = [normalize_surface(word) for word in words]

    for length in range(len(normalized_words), 0, -1):
        value = _parse_cardinal_words(normalized_words[:length])
        if value is not None:
            return length, value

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
            return 4, TENS_VALUES[normalized_words[1]] + unit_value

    for length in range(len(words), 0, -1):
        if length > MAX_SURFACE_WORDS:
            continue
        surface = " ".join(words[:length])
        entry = lookup(surface)
        if entry is not None:
            return length, entry.value

    return None


def _has_longer_number_candidate(
    tokens: Sequence[Token],
    start_index: int,
    length: int,
) -> bool:
    candidate = _longest_number_candidate(tokens, start_index)
    return candidate is not None and candidate[0] > length


def _normalized_candidate_words(
    tokens: Sequence[Token],
    start_index: int,
    length: int,
) -> tuple[str, ...]:
    words, _ = _collect_candidate_words(tokens, start_index)
    return tuple(normalize_surface(word) for word in words[:length])


def _collect_previous_word_sequence(tokens: Sequence[Token], start_index: int) -> tuple[str, ...]:
    words: list[str] = []

    for cursor in range(start_index - 1, -1, -1):
        token = tokens[cursor]
        if token.text.isspace():
            continue
        if not _is_word_token(token):
            break
        words.append(normalize_surface(token.text))

    words.reverse()
    return tuple(words)


def _is_complete_number_phrase(words: Sequence[str]) -> bool:
    if not words:
        return False

    surface = " ".join(words)
    if lookup(surface) is not None:
        return True

    return _parse_cardinal_words(words) is not None


def _previous_context_token(tokens: Sequence[Token], start_index: int) -> Token | None:
    for cursor in range(start_index - 1, -1, -1):
        token = tokens[cursor]
        if token.text.isspace():
            continue
        if not _is_word_token(token):
            return token
    return None


def _previous_adjacent_word_run_start(tokens: Sequence[Token], start_index: int) -> int | None:
    first_word_index: int | None = None

    for cursor in range(start_index - 1, -1, -1):
        token = tokens[cursor]
        if token.text.isspace():
            continue
        if not _is_word_token(token):
            break
        first_word_index = cursor

    return first_word_index


def _next_significant_index(tokens: Sequence[Token], index: int) -> int | None:
    for cursor in range(index + 1, len(tokens)):
        if not tokens[cursor].text.isspace():
            return cursor
    return None


def _is_digit_token(token: Token) -> bool:
    return token.text.isdigit()


def _is_word_joiner(token: Token) -> bool:
    return token.text in _WORD_JOINERS


def _next_adjacent_word_index(tokens: Sequence[Token], index: int) -> int | None:
    cursor = index + 1

    while cursor < len(tokens):
        token = tokens[cursor]
        if token.text.isspace():
            cursor += 1
            continue
        if _is_word_joiner(token):
            cursor += 1
            continue
        if _is_word_token(token):
            return cursor
        return None

    return None
