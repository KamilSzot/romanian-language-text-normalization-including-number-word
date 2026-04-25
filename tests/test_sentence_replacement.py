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
PUNCTUATION_BOUNDARY_CASES = (
    ("Treizeci si doi!", "32!"),
    ("(al treilea)", "(3)"),
    ("Am notat: doua sute cinci.", "Am notat: 205."),
    ("Lista, doua mii cinci sute, continua.", "Lista, 2500, continua."),
    ("Un milion, apoi trei.", "1000000, apoi 3."),
    ("Trei? Da, trei.", "3? Da, 3."),
    ('"al milionulea"', '"1000000"'),
    ("capitolul al treilea, sectiunea a doua.", "capitolul 3, sectiunea 2."),
    ("Douazeci si una de milioane.", "21000000."),
    ("O suta trei, la final", "103, la final"),
)
EXISTING_DIGIT_CASES = (
    ("capitolul 3 are 12 pagini", "capitolul 3 are 12 pagini"),
    ("versiunea 2 contine trei fisiere", "versiunea 2 contine 3 fisiere"),
    ("am 4 mere si doua pere", "am 4 mere si 2 pere"),
    ("lotul 2024 include noua probe si 8 martori", "lotul 2024 include 9 probe si 8 martori"),
    ("1, doua, 3, patru", "1, 2, 3, 4"),
    ("formularul 17 are o suta unu campuri", "formularul 17 are 101 campuri"),
    ("setul 9 vine dupa al optulea lot", "setul 9 vine dupa 8 lot"),
    ("1 milion ramane scris numeric, iar doua mii devine text normalizat", "1 milion ramane scris numeric, iar 2000 devine text normalizat"),
)
MULTI_SPAN_SENTENCE_CASES = (
    ("unu, doi si trei", "1, 2 si 3"),
    ("am vazut doua sute cinci exemple si trei mii patru erori", "am vazut 205 exemple si 3004 erori"),
    (
        "prima etapa are zece probe, a doua are douazeci si una, iar al treilea lot are o suta trei.",
        "1 etapa are 10 probe, 2 are 21, iar 3 lot are 103.",
    ),
    ("un milion trei, doua sute cinci si sapte", "1000003, 205 si 7"),
    ("douazeci si una de milioane, doua mii cinci si noua", "21000000, 2005 si 9"),
    ("trei, 4, cinci, 6 si sapte", "3, 4, 5, 6 si 7"),
    ("o suta unu de oameni si nouazeci si noua de cai", "101 de oameni si 99 de cai"),
    ("al treilea, a doua si primul raspund", "3, 2 si 1 raspund"),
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


@pytest.mark.parametrize(("text", "expected"), PUNCTUATION_BOUNDARY_CASES)
def test_punctuation_boundaries(text: str, expected: str) -> None:
    assert normalize_numbers(text) == expected


@pytest.mark.parametrize(("text", "expected"), EXISTING_DIGIT_CASES)
def test_existing_digits_are_preserved(text: str, expected: str) -> None:
    assert normalize_numbers(text) == expected


@pytest.mark.parametrize(("text", "expected"), MULTI_SPAN_SENTENCE_CASES)
def test_multiple_number_spans_in_one_sentence(text: str, expected: str) -> None:
    assert normalize_numbers(text) == expected


@pytest.mark.parametrize(("text", "expected"), MULTI_SPAN_SENTENCE_CASES[:4])
def test_sentence_replacement_is_deterministic(text: str, expected: str) -> None:
    assert normalize_numbers(normalize_numbers(text)) == expected
