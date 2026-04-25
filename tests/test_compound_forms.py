import pytest

from romanian_normalization import normalize_numbers
from tests.data.corpus import COMPOUND_CASES

CARDINAL_20_TO_99_CASES = tuple(
    case
    for case in COMPOUND_CASES
    if case.case_kind == "cardinal" and 20 <= case.value <= 99
)
ORDINAL_20_TO_99_CASES = tuple(
    case
    for case in COMPOUND_CASES
    if case.case_kind == "ordinal" and 21 <= case.value <= 99
)
HUNDREDS_CASES = tuple(
    case
    for case in COMPOUND_CASES
    if case.case_kind == "cardinal" and 100 <= case.value <= 999
)
THOUSANDS_CASES = tuple(
    case
    for case in COMPOUND_CASES
    if case.case_kind == "cardinal" and 1_000 <= case.value <= 99_999
)
EXPLICIT_FIVE_DIGIT_CASES = (
    ("zece mii", 10_000),
    ("douazeci si una de mii", 21_000),
    ("douazeci si una de mii trei sute doi", 21_302),
    ("patruzeci si doua de mii sase sute zece", 42_610),
    ("nouazeci si noua de mii noua sute nouazeci si noua", 99_999),
)


@pytest.mark.parametrize("case", CARDINAL_20_TO_99_CASES)
def test_tens_and_20_to_99_cardinals(case) -> None:
    assert normalize_numbers(case.surface) == str(case.value)


@pytest.mark.parametrize("case", ORDINAL_20_TO_99_CASES)
def test_tens_and_20_to_99_ordinals(case) -> None:
    assert normalize_numbers(case.surface) == str(case.value)


@pytest.mark.parametrize("case", HUNDREDS_CASES)
def test_hundreds(case) -> None:
    assert normalize_numbers(case.surface) == str(case.value)


@pytest.mark.parametrize("case", THOUSANDS_CASES)
def test_thousands(case) -> None:
    assert normalize_numbers(case.surface) == str(case.value)


@pytest.mark.parametrize(("surface", "value"), EXPLICIT_FIVE_DIGIT_CASES)
def test_five_digit_thousands_support(surface: str, value: int) -> None:
    assert normalize_numbers(surface) == str(value)
