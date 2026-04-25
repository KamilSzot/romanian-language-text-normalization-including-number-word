from romanian_normalization import normalize_numbers


def test_normalize_numbers_keeps_plain_text_unchanged() -> None:
    assert normalize_numbers("aceasta este doar o propozitie simpla") == (
        "aceasta este doar o propozitie simpla"
    )


def test_normalize_numbers_leaves_existing_digits_unchanged() -> None:
    assert normalize_numbers("capitolul 3 are 12 pagini") == "capitolul 3 are 12 pagini"


def test_public_api_is_importable() -> None:
    assert callable(normalize_numbers)
