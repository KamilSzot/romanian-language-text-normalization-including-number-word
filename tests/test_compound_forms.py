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


@pytest.mark.parametrize("case", CARDINAL_20_TO_99_CASES)
def test_tens_and_20_to_99_cardinals(case) -> None:
    assert normalize_numbers(case.surface) == str(case.value)


@pytest.mark.parametrize("case", ORDINAL_20_TO_99_CASES)
def test_tens_and_20_to_99_ordinals(case) -> None:
    assert normalize_numbers(case.surface) == str(case.value)
