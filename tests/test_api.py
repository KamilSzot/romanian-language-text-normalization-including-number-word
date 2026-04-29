from pathlib import Path

from romanian_normalization import normalize, normalize_numbers, normalize_text

README_NUMBER_EXAMPLES = (
    ("trei", "3"),
    ("al treilea capitol", "3 capitol"),
    ("douazeci si una de pagini", "21 de pagini"),
    ("traseul cel de-al treilea apare in plan", "traseul cel 3 apare in plan"),
    ("am notat nouazeci-si-noua exemple", "am notat 99 exemple"),
)
README_TEXT_EXAMPLES = (
    ("Sapte mere, doua pere si 12 prune.", "sapte mere doua pere si 12 prune"),
    ("Intrebarea, poate, ramane?", "intrebarea poate ramane?"),
    ("S-a dus in oras!", "s-a dus in oras"),
)
README_PIPELINE_EXAMPLES = (
    ("Sapte sute douazeci si una de pagini.", "721 de pagini"),
    ("Traseul cel de-al treilea apare in plan!", "traseul cel 3 apare in plan"),
)


def test_normalize_numbers_keeps_plain_text_unchanged() -> None:
    assert normalize_numbers("aceasta este doar o propozitie simpla") == (
        "aceasta este doar o propozitie simpla"
    )


def test_normalize_numbers_leaves_existing_digits_unchanged() -> None:
    assert normalize_numbers("capitolul 3 are 12 pagini") == "capitolul 3 are 12 pagini"


def test_public_api_is_importable() -> None:
    assert callable(normalize_numbers)
    assert callable(normalize_text)
    assert callable(normalize)


def test_readme_examples() -> None:
    readme = Path(__file__).resolve().parents[1].joinpath("README.md").read_text(
        encoding="utf-8"
    )

    for source, expected in README_NUMBER_EXAMPLES:
        assert source in readme
        assert expected in readme
        assert normalize_numbers(source) == expected

    for source, expected in README_TEXT_EXAMPLES:
        assert source in readme
        assert expected in readme
        assert normalize_text(source) == expected

    for source, expected in README_PIPELINE_EXAMPLES:
        assert source in readme
        assert expected in readme
        assert normalize(source) == expected
