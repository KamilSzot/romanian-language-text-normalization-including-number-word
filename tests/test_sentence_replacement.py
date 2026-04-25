import pytest

from romanian_normalization import normalize_numbers
from tests.data.corpus import COMPOUND_CASES, SENTENCE_CASES

AMBIGUOUS_ARTICLE_FORMS = {"un", "o"}

SIMPLE_SENTENCE_CASES = tuple(
    case
    for case in SENTENCE_CASES
    if case.value <= 19
    and case.source_surface not in AMBIGUOUS_ARTICLE_FORMS
    and not case.source_surface.startswith(("cel ", "cea "))
)
COMPOUND_PUNCTUATION_CASES = tuple(
    case
    for case in COMPOUND_CASES
    if 20 <= case.value <= 99 and case.case_kind in {"cardinal", "ordinal"}
)[:24]
HUNDREDS_AND_THOUSANDS_SENTENCE_CASES = tuple(
    case
    for case in COMPOUND_CASES
    if case.case_kind == "cardinal" and (100 <= case.value <= 999 or 1_000 <= case.value <= 99_999)
)[:32]
LARGE_SCALE_SENTENCE_CASES = tuple(
    case
    for case in COMPOUND_CASES
    if case.case_kind == "cardinal" and case.value >= 1_000_000
)
EXPLICIT_LARGE_SCALE_SENTENCE_CASES = (
    ("douazeci de milioane", 20_000_000),
    ("douazeci si una de milioane", 21_000_000),
    ("douazeci de milioane trei", 20_000_003),
    ("douazeci de milioane o mie", 20_001_000),
    ("douazeci de milioane zece mii cinci", 20_010_005),
    ("douazeci si una de milioane trei sute de mii", 21_300_000),
    ("patruzeci si cinci de milioane doisprezece mii", 45_012_000),
    ("o suta de milioane", 100_000_000),
    ("doua sute de milioane o mie trei", 200_001_003),
    ("nouazeci si noua de milioane noua sute nouazeci si noua de mii noua sute nouazeci si noua", 99_999_999),
)


@pytest.mark.parametrize("case", SIMPLE_SENTENCE_CASES)
def test_simple_forms_inside_sentences(case) -> None:
    assert normalize_numbers(case.text) == case.expected


@pytest.mark.parametrize("case", COMPOUND_PUNCTUATION_CASES)
def test_compound_forms_preserve_punctuation(case) -> None:
    assert normalize_numbers(f"({case.surface}),") == f"({case.value}),"


@pytest.mark.parametrize("case", HUNDREDS_AND_THOUSANDS_SENTENCE_CASES)
def test_hundreds_and_thousands_inside_sentences(case) -> None:
    assert normalize_numbers(f"am vazut {case.surface} exemple ieri") == (
        f"am vazut {case.value} exemple ieri"
    )


@pytest.mark.parametrize("case", LARGE_SCALE_SENTENCE_CASES)
def test_longest_match_replaces_full_large_scale_span(case) -> None:
    assert normalize_numbers(f"am vazut {case.surface} exemple ieri") == (
        f"am vazut {case.value} exemple ieri"
    )


@pytest.mark.parametrize(("surface", "value"), EXPLICIT_LARGE_SCALE_SENTENCE_CASES)
def test_additional_large_scale_sentence_replacement(surface: str, value: int) -> None:
    assert normalize_numbers(f"am vazut {surface} exemple ieri") == (
        f"am vazut {value} exemple ieri"
    )
