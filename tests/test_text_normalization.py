import pytest

from romanian_normalization import normalize, normalize_text

TEXT_NORMALIZATION_CASES = (
    ("\u0218apte mere, dou\u0103 pere \u0219i 12 prune.", "sapte mere doua pere si 12 prune"),
    ("  \u00centrebarea,   poate, r\u0103m\u00e2ne?  ", "intrebarea poate ramane?"),
    ("Salut!!!", "salut"),
    ("Salut.", "salut"),
    ("...Ce faci?", "ce faci?"),
    ("Fraza (cu) semne - \u0219i / slash.", "fraza cu semne si slash"),
    ("Ana are  3  mere , 4 pere .", "ana are 3 mere 4 pere"),
    ("\u201e\u0218tire\u201d despre Rom\u00e2nia.", "stire despre romania"),
    ("S-a dus \u00een ora\u0219!", "s-a dus in oras"),
    ("Valoarea 12.0 r\u0103m\u00e2ne aici.", "valoarea 12.0 ramane aici"),
    ("Am notat 1,25 litri.", "am notat 1,25 litri"),
    (
        "\u00centr-un t\u00e2rziu, \u0219i-a amintit: \u201eNu-i a\u0219a?\u201d",
        "intr-un tarziu si-a amintit nu-i asa?",
    ),
    ("Primul; al doilea: bine!", "primul al doilea bine"),
    ("Ce?!", "ce?"),
)

PIPELINE_CASES = (
    ("\u0218apte sute dou\u0103zeci \u0219i una de pagini.", "721 de pagini"),
    ("Traseul cel de-al treilea apare \u00een plan!", "traseul cel 3 apare in plan"),
    ("\u0218aptezeci \u0219i cinci \u0219aptezeci \u0219i cinci", "75 75"),
    (
        "Am notat dou\u0103zeci-\u0219i-una de mii dou\u0103zeci \u0219i una de exemple.",
        "am notat 21021 de exemple",
    ),
    ("Valoarea 12.0 r\u0103m\u00e2ne aici.", "valoarea 12.0 ramane aici"),
    ("\u00centrebarea a doua r\u0103m\u00e2ne aici?", "intrebarea 2 ramane aici?"),
    ("\u0218i-a ales al treilea drum!", "si-a ales 3 drum"),
)


@pytest.mark.parametrize(("text", "expected"), TEXT_NORMALIZATION_CASES)
def test_normalize_text_for_comparison(text: str, expected: str) -> None:
    assert normalize_text(text) == expected


@pytest.mark.parametrize(("text", "expected"), PIPELINE_CASES)
def test_full_normalization_pipeline(text: str, expected: str) -> None:
    assert normalize(text) == expected


def test_non_semantic_terminal_punctuation_is_collapsed() -> None:
    assert normalize_text("Salut!") == normalize_text("Salut.")
