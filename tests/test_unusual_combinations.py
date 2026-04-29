import pytest

from romanian_normalization import normalize_numbers

UNUSUAL_VALID_CARDINAL_CASES = (
    ("o mie o suta unu", 1101),
    ("o mie o suta unsprezece", 1111),
    ("nouasprezece mii nouasprezece", 19_019),
    ("douazeci si una de mii douazeci si una", 21_021),
    ("noua sute nouazeci si noua de mii noua sute unu", 999_901),
    ("un milion o suta unu", 1_000_101),
    ("un milion o mie unu", 1_001_001),
    ("un milion nouazeci si noua de mii nouazeci si noua", 1_099_099),
    ("doua milioane doua sute doi", 2_000_202),
    ("doua sute de milioane doua sute de mii doi", 200_200_002),
    (
        "douazeci si una de milioane douazeci si una de mii douazeci si una",
        21_021_021,
    ),
    (
        "doua sute treizeci si patru de milioane cinci sute saizeci si sapte de mii opt sute noua",
        234_567_809,
    ),
)

UNUSUAL_VALID_ORDINAL_CASES = (
    ("al douazeci si unulea", 21),
    ("a douazeci si una", 21),
    ("al nouazeci si noualea", 99),
    ("a nouazeci si noua", 99),
)

UNUSUAL_SENTENCE_CASES = (
    ("am inventariat o mie o suta unu mostre", "am inventariat 1101 mostre"),
    ("raportul mentioneaza un milion o mie unu cazuri", "raportul mentioneaza 1001001 cazuri"),
    ("lotul avea douazeci si una de mii douazeci si una piese", "lotul avea 21021 piese"),
    (
        "registrul noteaza doua sute treizeci si patru de milioane cinci sute saizeci si sapte de mii opt sute noua intrari",
        "registrul noteaza 234567809 intrari",
    ),
    ("etapa a douazeci si una ramane deschisa", "etapa 21 ramane deschisa"),
    ("traseul al douazeci si unulea ramane marcat", "traseul 21 ramane marcat"),
    (
        "am vazut doua milioane doua sute doi marcatori si nouasprezece mii nouasprezece etichete",
        "am vazut 2000202 marcatori si 19019 etichete",
    ),
    (
        "seria un milion o suta unu, apoi un milion o mie unu, ramane valida",
        "seria 1000101, apoi 1001001, ramane valida",
    ),
)

UNUSUAL_REJECTED_CASES = (
    "un milion si unu",
    "o mie si una",
    "douazeci si una de mii si trei",
    "doua sute de mii o mie",
    "douazeci si una milioane",
    "al o suta doilea",
    "a o suta doua",
    "o mie zero unu",
    "mii douazeci",
    "milion o mie milioane",
    "al douazeci si",
    "a douazeci si",
    "doua sute de mii de",
)


@pytest.mark.parametrize(("surface", "value"), UNUSUAL_VALID_CARDINAL_CASES)
def test_unusual_valid_cardinal_combinations(surface: str, value: int) -> None:
    assert normalize_numbers(surface) == str(value)


@pytest.mark.parametrize(("surface", "value"), UNUSUAL_VALID_ORDINAL_CASES)
def test_unusual_valid_ordinal_combinations(surface: str, value: int) -> None:
    assert normalize_numbers(surface) == str(value)


@pytest.mark.parametrize(("text", "expected"), UNUSUAL_SENTENCE_CASES)
def test_unusual_combinations_inside_sentences(text: str, expected: str) -> None:
    assert normalize_numbers(text) == expected


@pytest.mark.parametrize(("text", "expected"), UNUSUAL_SENTENCE_CASES[:4])
def test_unusual_sentence_combinations_are_deterministic(text: str, expected: str) -> None:
    assert normalize_numbers(normalize_numbers(text)) == expected


@pytest.mark.parametrize("text", UNUSUAL_REJECTED_CASES)
def test_unusual_invalid_combinations_stay_unchanged(text: str) -> None:
    assert normalize_numbers(text) == text
