from pathlib import Path

from romanian_normalization import normalize_numbers

README_EXAMPLES = (
    ("trei", "3"),
    ("al treilea capitol", "3 capitol"),
    ("douazeci si una de pagini", "21 de pagini"),
    ("traseul cel de-al treilea apare in plan", "traseul cel 3 apare in plan"),
    ("am notat nouazeci-si-noua exemple", "am notat 99 exemple"),
)


def test_normalize_numbers_keeps_plain_text_unchanged() -> None:
    assert normalize_numbers("aceasta este doar o propozitie simpla") == (
        "aceasta este doar o propozitie simpla"
    )


def test_normalize_numbers_leaves_existing_digits_unchanged() -> None:
    assert normalize_numbers("capitolul 3 are 12 pagini") == "capitolul 3 are 12 pagini"


def test_public_api_is_importable() -> None:
    assert callable(normalize_numbers)


def test_readme_examples() -> None:
    readme = Path(__file__).resolve().parents[1].joinpath("README.md").read_text(
        encoding="utf-8"
    )

    for source, expected in README_EXAMPLES:
        assert source in readme
        assert expected in readme
        assert normalize_numbers(source) == expected
