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
