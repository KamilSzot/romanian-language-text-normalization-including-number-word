import pytest

from romanian_normalization import normalize_numbers
from tests.data.corpus import NEGATIVE_CASES
from tests.data.regressions import REGRESSION_NEGATIVE_CASES

SIMPLE_NEGATIVE_CASES = tuple(
    case for case in NEGATIVE_CASES if case.reason == "number stem embedded inside a longer token"
)[:20]
INVALID_CONNECTOR_CASES = tuple(
    case for case in NEGATIVE_CASES if case.reason == "malformed compound connector pattern"
)[:20]
MALFORMED_SCALE_ORDER_CASES = tuple(
    case for case in NEGATIVE_CASES if case.reason == "malformed scale ordering"
)
PARTIAL_LARGE_SCALE_MATCH_CASES = (
    "milion mii",
    "doua sute milioane",
    "un milion de de mii",
    "un milion doua sute de",
    "un milion si mii",
    "doua milioane milioane",
    "doua milioane de de",
    "doua milioane si",
    "noua milioane de mii",
    "o mie milioane",
    "o suta milioane",
    "douazeci de milioane mii",
    "un milion doua sute de mii mii",
    "doua milioane o mie mii",
    "un milion o suta mie",
    "milion doua sute",
    "milioane doua sute",
    "un milion de milioane",
    "doua milioane de mii trei",
    "un milion mii cinci",
)
AMBIGUOUS_WORD_CASES = tuple(
    f"{prefix}-{surface}"
    for prefix in (
        "anti",
        "pseudo",
        "extra",
        "neo",
        "capitol",
        "model",
        "lotul",
        "cod",
    )
    for surface in (
        "trei",
        "patru",
        "cinci",
        "sase",
        "sapte",
        "opt",
        "noua",
        "zece",
        "prima",
        "doilea",
    )
)


@pytest.mark.parametrize("case", SIMPLE_NEGATIVE_CASES)
def test_simple_non_number_text_stays_unchanged(case) -> None:
    assert normalize_numbers(case.text) == case.text


@pytest.mark.parametrize("case", INVALID_CONNECTOR_CASES)
def test_invalid_connector_patterns_are_ignored(case) -> None:
    assert normalize_numbers(case.text) == case.text


@pytest.mark.parametrize("case", MALFORMED_SCALE_ORDER_CASES)
def test_invalid_scale_ordering_is_ignored(case) -> None:
    assert normalize_numbers(case.text) == case.text


@pytest.mark.parametrize("text", PARTIAL_LARGE_SCALE_MATCH_CASES)
def test_partial_large_scale_matches_are_not_emitted(text: str) -> None:
    assert normalize_numbers(text) == text


@pytest.mark.parametrize("text", AMBIGUOUS_WORD_CASES)
def test_ambiguous_words_stay_unchanged(text: str) -> None:
    assert normalize_numbers(text) == text


@pytest.mark.parametrize("case", REGRESSION_NEGATIVE_CASES)
def test_regression_cases(case) -> None:
    assert normalize_numbers(case.text) == case.text
