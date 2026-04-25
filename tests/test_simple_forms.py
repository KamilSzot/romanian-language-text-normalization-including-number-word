import pytest

from romanian_normalization import normalize_numbers
from tests.data.corpus import SIMPLE_CASES

AMBIGUOUS_ARTICLE_FORMS = {"un", "o"}

SIMPLE_CARDINAL_CASES = tuple(
    case
    for case in SIMPLE_CASES
    if case.case_kind == "cardinal" and case.surface not in AMBIGUOUS_ARTICLE_FORMS
)
IRREGULAR_ORDINAL_CASES = tuple(
    case
    for case in SIMPLE_CASES
    if case.case_kind == "ordinal"
    and case.value in {1, 2, 3}
    and not case.surface.startswith(("cel ", "cea "))
)


@pytest.mark.parametrize("case", SIMPLE_CARDINAL_CASES)
def test_simple_cardinal_forms(case) -> None:
    assert normalize_numbers(case.surface) == str(case.value)


@pytest.mark.parametrize("case", IRREGULAR_ORDINAL_CASES)
def test_irregular_ordinal_forms(case) -> None:
    assert normalize_numbers(case.surface) == str(case.value)
