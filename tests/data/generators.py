"""Helpers for generating predictable Romanian number-word test cases."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
import unicodedata

from .models import NegativeCase, PositiveCase

_CARDINAL_UNITS = {
    0: "zero",
    1: "unu",
    2: "doi",
    3: "trei",
    4: "patru",
    5: "cinci",
    6: "șase",
    7: "șapte",
    8: "opt",
    9: "nouă",
}
_CARDINAL_UNITS_FEM = {1: "una", 2: "două"}
_TEENS = {
    10: "zece",
    11: "unsprezece",
    12: "douăsprezece",
    13: "treisprezece",
    14: "paisprezece",
    15: "cincisprezece",
    16: "șaisprezece",
    17: "șaptesprezece",
    18: "optsprezece",
    19: "nouăsprezece",
}
_TENS = {
    20: "douăzeci",
    30: "treizeci",
    40: "patruzeci",
    50: "cincizeci",
    60: "șaizeci",
    70: "șaptezeci",
    80: "optzeci",
    90: "nouăzeci",
}


def strip_diacritics(text: str) -> str:
    """Return a Romanian-friendly ASCII fallback for a surface form."""

    normalized = unicodedata.normalize("NFKD", text)
    return "".join(char for char in normalized if not unicodedata.combining(char))


def surface_variants(surface: str) -> tuple[str, ...]:
    """Return the canonical and ASCII-fallback versions of a surface."""

    variants = [surface]
    ascii_surface = strip_diacritics(surface)
    if ascii_surface != surface:
        variants.append(ascii_surface)

    return tuple(dict.fromkeys(variants))


def build_cardinal_under_hundred(value: int, *, feminine_units: bool = False) -> str:
    """Build a regular Romanian cardinal phrase for 0-99."""

    if not 0 <= value < 100:
        raise ValueError("value must be between 0 and 99")

    if value < 10:
        if feminine_units and value in _CARDINAL_UNITS_FEM:
            return _CARDINAL_UNITS_FEM[value]
        return _CARDINAL_UNITS[value]

    if value < 20:
        return _TEENS[value]

    tens, units = divmod(value, 10)
    tens_surface = _TENS[tens * 10]
    if units == 0:
        return tens_surface

    return (
        f"{tens_surface} și "
        f"{build_cardinal_under_hundred(units, feminine_units=feminine_units)}"
    )


def build_cardinal_under_thousand(value: int) -> str:
    """Build a regular Romanian cardinal phrase for 0-999."""

    if not 0 <= value < 1000:
        raise ValueError("value must be between 0 and 999")

    if value < 100:
        return build_cardinal_under_hundred(value)

    hundreds, remainder = divmod(value, 100)
    if hundreds == 1:
        head = "o sută"
    else:
        head = f"{build_cardinal_under_hundred(hundreds, feminine_units=True)} sute"

    if remainder == 0:
        return head

    return f"{head} {build_cardinal_under_hundred(remainder)}"


def build_thousands_phrase(thousands: int, remainder: int = 0) -> str:
    """Build a regular Romanian cardinal phrase for 1-9 thousand plus a tail."""

    if not 1 <= thousands <= 9:
        raise ValueError("thousands must be between 1 and 9")
    if not 0 <= remainder < 1000:
        raise ValueError("remainder must be between 0 and 999")

    if thousands == 1:
        head = "o mie"
    else:
        head = f"{build_cardinal_under_hundred(thousands, feminine_units=True)} mii"

    if remainder == 0:
        return head

    return f"{head} {build_cardinal_under_thousand(remainder)}"


def dedupe_positive_cases(cases: Iterable[PositiveCase]) -> tuple[PositiveCase, ...]:
    """Keep the first occurrence of each unique positive case."""

    seen: set[tuple[str, int, str, str | None]] = set()
    deduped: list[PositiveCase] = []

    for case in cases:
        key = (case.surface.casefold(), case.value, case.case_kind, case.gender)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(case)

    return tuple(deduped)


def dedupe_negative_cases(cases: Iterable[NegativeCase]) -> tuple[NegativeCase, ...]:
    """Keep the first occurrence of each unique negative string."""

    seen: set[str] = set()
    deduped: list[NegativeCase] = []

    for case in cases:
        key = case.text.casefold()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(case)

    return tuple(deduped)


def batch(sequence: Sequence[PositiveCase], size: int) -> tuple[tuple[PositiveCase, ...], ...]:
    """Split a sequence into fixed-size chunks."""

    if size <= 0:
        raise ValueError("size must be positive")

    return tuple(
        tuple(sequence[index : index + size])
        for index in range(0, len(sequence), size)
        if sequence[index : index + size]
    )


def apply_surface_variants(
    value: int,
    surfaces: Iterable[str],
    *,
    case_kind: str,
    source: str,
    gender: str | None = None,
) -> tuple[PositiveCase, ...]:
    """Expand canonical surfaces into case records with ASCII variants."""

    expanded: list[PositiveCase] = []
    for surface in surfaces:
        for variant in surface_variants(surface):
            expanded.append(
                PositiveCase(
                    surface=variant,
                    value=value,
                    case_kind=case_kind,  # type: ignore[arg-type]
                    source=source,  # type: ignore[arg-type]
                    gender=gender,  # type: ignore[arg-type]
                )
            )

    return tuple(expanded)


def map_unique_texts(
    values: Iterable[str],
    *,
    reason: str,
    transform: Callable[[str], str] | None = None,
) -> tuple[NegativeCase, ...]:
    """Convert text strings into negative-case records."""

    transform = transform or (lambda value: value)
    return tuple(NegativeCase(text=transform(value), reason=reason) for value in values)
