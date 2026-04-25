import pytest

from romanian_normalization import normalize_numbers
from tests.data.corpus import NEGATIVE_CASES

SIMPLE_NEGATIVE_CASES = tuple(
    case for case in NEGATIVE_CASES if case.reason == "number stem embedded inside a longer token"
)[:20]


@pytest.mark.parametrize("case", SIMPLE_NEGATIVE_CASES)
def test_simple_non_number_text_stays_unchanged(case) -> None:
    assert normalize_numbers(case.text) == case.text
