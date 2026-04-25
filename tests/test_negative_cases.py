import pytest

from romanian_normalization import normalize_numbers
from tests.data.corpus import NEGATIVE_CASES

SIMPLE_NEGATIVE_CASES = tuple(
    case for case in NEGATIVE_CASES if case.reason == "number stem embedded inside a longer token"
)[:20]
INVALID_CONNECTOR_CASES = tuple(
    case for case in NEGATIVE_CASES if case.reason == "malformed compound connector pattern"
)[:20]
MALFORMED_SCALE_ORDER_CASES = tuple(
    case for case in NEGATIVE_CASES if case.reason == "malformed scale ordering"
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
