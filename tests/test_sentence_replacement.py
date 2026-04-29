import pytest

from romanian_normalization import normalize_numbers
from tests.data.corpus import COMPOUND_CASES, SENTENCE_CASES
from tests.data.generators import (
    build_cardinal_under_hundred,
    build_cardinal_under_thousand,
    strip_diacritics,
)
from tests.data.regressions import REGRESSION_SENTENCE_CASES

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
    ("saptezeci si cinci saptezeci si cinci", "75 75"),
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


def _build_no_diacritic_variant_cases() -> tuple[tuple[str, str], ...]:
    cases: list[tuple[str, str]] = []
    values = list(range(6, 100)) + [
        106,
        107,
        116,
        117,
        119,
        120,
        121,
        122,
        126,
        127,
        129,
        206,
        207,
        216,
        217,
        219,
        260,
        261,
        270,
        271,
        290,
        291,
    ]

    for value in values:
        surface = (
            build_cardinal_under_hundred(value)
            if value < 100
            else build_cardinal_under_thousand(value)
        )
        ascii_surface = strip_diacritics(surface)
        if ascii_surface == surface:
            continue
        cases.append(
            (f"am notat {ascii_surface} exemple astazi", f"am notat {value} exemple astazi")
        )

    return tuple(cases)


def _hyphenate_number_phrase(surface: str) -> str:
    return strip_diacritics(surface).replace(" si ", "-si-").replace(" de ", "-de-")


def _build_hyphen_and_spacing_variant_cases() -> tuple[tuple[str, str], ...]:
    cases = [
        (
            f"am notat {_hyphenate_number_phrase(build_cardinal_under_hundred(value))} exemple",
            f"am notat {value} exemple",
        )
        for value in (
            *range(21, 30),
            *range(31, 40),
            *range(61, 70),
            *range(91, 100),
        )
    ]
    cases.extend(
        (
            ("traseul cel de-al treilea apare in plan", "traseul cel 3 apare in plan"),
            ("eticheta cea de-a doua apare in lista", "eticheta cea 2 apare in lista"),
            ("segmentul de-al saselea ramane marcat", "segmentul 6 ramane marcat"),
            ("pozitia de-a saptea ramane valida", "pozitia 7 ramane valida"),
            ("traseul cel de al patrulea apare in plan", "traseul cel 4 apare in plan"),
            ("eticheta cea de a cincea apare in lista", "eticheta cea 5 apare in lista"),
        )
    )
    return tuple(cases)


NO_DIACRITIC_VARIANT_CASES = _build_no_diacritic_variant_cases()
HYPHEN_AND_SPACING_VARIANT_CASES = _build_hyphen_and_spacing_variant_cases()

if len(NO_DIACRITIC_VARIANT_CASES) + len(HYPHEN_AND_SPACING_VARIANT_CASES) < 80:
    raise AssertionError("orthography variant suites must cover at least 80 positive cases")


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


@pytest.mark.parametrize(("text", "expected"), NO_DIACRITIC_VARIANT_CASES)
def test_no_diacritic_variants(text: str, expected: str) -> None:
    assert normalize_numbers(text) == expected


@pytest.mark.parametrize(("text", "expected"), HYPHEN_AND_SPACING_VARIANT_CASES)
def test_hyphen_and_spacing_variants(text: str, expected: str) -> None:
    assert normalize_numbers(text) == expected


@pytest.mark.parametrize("case", REGRESSION_SENTENCE_CASES)
def test_regression_sentence_cases(case) -> None:
    assert normalize_numbers(case.text) == case.expected
