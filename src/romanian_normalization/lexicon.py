"""Lexicon structures for Romanian number-word metadata."""

from __future__ import annotations

from dataclasses import dataclass
import unicodedata


@dataclass(frozen=True, slots=True)
class LexiconEntry:
    """Metadata for a recognized number-word surface form."""

    surface: str
    value: int
    kind: str


_CARDINAL_FORMS: dict[int, tuple[str, ...]] = {
    0: ("zero",),
    1: ("unu", "una"),
    2: ("doi", "doua"),
    3: ("trei",),
    4: ("patru",),
    5: ("cinci",),
    6: ("sase",),
    7: ("sapte",),
    8: ("opt",),
    9: ("noua",),
    10: ("zece",),
    11: ("unsprezece",),
    12: ("doisprezece", "douasprezece"),
    13: ("treisprezece",),
    14: ("paisprezece",),
    15: ("cincisprezece",),
    16: ("saisprezece",),
    17: ("saptesprezece",),
    18: ("optsprezece",),
    19: ("nouasprezece",),
}
_TENS_FORMS: dict[int, str] = {
    20: "douazeci",
    30: "treizeci",
    40: "patruzeci",
    50: "cincizeci",
    60: "saizeci",
    70: "saptezeci",
    80: "optzeci",
    90: "nouazeci",
}

_ORDINAL_BARE_MASC: dict[int, str] = {
    1: "primul",
    2: "doilea",
    3: "treilea",
    4: "patrulea",
    5: "cincilea",
    6: "saselea",
    7: "saptelea",
    8: "optulea",
    9: "noualea",
    10: "zecelea",
    11: "unsprezecelea",
    12: "douasprezecelea",
    13: "treisprezecelea",
    14: "paisprezecelea",
    15: "cincisprezecelea",
    16: "saisprezecelea",
    17: "saptesprezecelea",
    18: "optsprezecelea",
    19: "nouasprezecelea",
}

_ORDINAL_BARE_FEM: dict[int, str] = {
    1: "prima",
    2: "doua",
    3: "treia",
    4: "patra",
    5: "cincea",
    6: "sasea",
    7: "saptea",
    8: "opta",
    9: "noua",
    10: "zecea",
    11: "unsprezecea",
    12: "douasprezecea",
    13: "treisprezecea",
    14: "paisprezecea",
    15: "cincisprezecea",
    16: "saisprezecea",
    17: "saptesprezecea",
    18: "optsprezecea",
    19: "nouasprezecea",
}
_COMPOUND_CARDINAL_UNIT_FORMS: dict[int, tuple[str, ...]] = {
    1: ("unu", "una"),
    2: ("doi", "doua"),
    3: ("trei",),
    4: ("patru",),
    5: ("cinci",),
    6: ("sase",),
    7: ("sapte",),
    8: ("opt",),
    9: ("noua",),
}
_COMPOUND_ORDINAL_UNIT_FORMS_MASC: dict[int, str] = {
    1: "unulea",
    2: "doilea",
    3: "treilea",
    4: "patrulea",
    5: "cincilea",
    6: "saselea",
    7: "saptelea",
    8: "optulea",
    9: "noualea",
}
_COMPOUND_ORDINAL_UNIT_FORMS_FEM: dict[int, str] = {
    1: "una",
    2: "doua",
    3: "treia",
    4: "patra",
    5: "cincea",
    6: "sasea",
    7: "saptea",
    8: "opta",
    9: "noua",
}
_LARGE_SCALE_ORDINAL_FORMS: dict[int, tuple[str, ...]] = {
    1_000_000: ("al milionulea", "a miliona"),
}

_FUTURE_NUMBER_COMPONENTS = {
    "al",
    "a",
    "si",
    "de",
    "douazeci",
    "treizeci",
    "patruzeci",
    "cincizeci",
    "saizeci",
    "saptezeci",
    "optzeci",
    "nouazeci",
    "suta",
    "sute",
    "mie",
    "mii",
    "milion",
    "milioane",
    "miliard",
    "miliarde",
}


def normalize_surface(surface: str) -> str:
    """Normalize a surface form for lexicon lookup."""

    collapsed = " ".join(surface.casefold().split())
    normalized = unicodedata.normalize("NFKD", collapsed)
    return "".join(char for char in normalized if not unicodedata.combining(char))


def _build_lexicon() -> dict[str, LexiconEntry]:
    lexicon: dict[str, LexiconEntry] = {}

    for value, surfaces in _CARDINAL_FORMS.items():
        for surface in surfaces:
            lexicon[normalize_surface(surface)] = LexiconEntry(
                surface=surface,
                value=value,
                kind="cardinal",
            )

    for value, surface in _TENS_FORMS.items():
        lexicon[normalize_surface(surface)] = LexiconEntry(
            surface=surface,
            value=value,
            kind="cardinal",
        )

    for value, surface in _ORDINAL_BARE_MASC.items():
        lexicon[normalize_surface(surface)] = LexiconEntry(
            surface=surface,
            value=value,
            kind="ordinal",
        )
        if value != 1:
            phrase = f"al {surface}"
            lexicon[normalize_surface(phrase)] = LexiconEntry(
                surface=phrase,
                value=value,
                kind="ordinal",
            )
            de_phrase = f"de {phrase}"
            lexicon[normalize_surface(de_phrase)] = LexiconEntry(
                surface=de_phrase,
                value=value,
                kind="ordinal",
            )

    for value, surface in _ORDINAL_BARE_FEM.items():
        lexicon[normalize_surface(surface)] = LexiconEntry(
            surface=surface,
            value=value,
            kind="ordinal",
        )
        if value != 1:
            phrase = f"a {surface}"
            lexicon[normalize_surface(phrase)] = LexiconEntry(
                surface=phrase,
                value=value,
                kind="ordinal",
            )
            de_phrase = f"de {phrase}"
            lexicon[normalize_surface(de_phrase)] = LexiconEntry(
                surface=de_phrase,
                value=value,
                kind="ordinal",
            )

    lexicon[normalize_surface("intai")] = LexiconEntry(
        surface="intai",
        value=1,
        kind="ordinal",
    )

    for value, surfaces in _LARGE_SCALE_ORDINAL_FORMS.items():
        for surface in surfaces:
            lexicon[normalize_surface(surface)] = LexiconEntry(
                surface=surface,
                value=value,
                kind="ordinal",
            )
            if surface.startswith(("al ", "a ")):
                de_surface = f"de {surface}"
                lexicon[normalize_surface(de_surface)] = LexiconEntry(
                    surface=de_surface,
                    value=value,
                    kind="ordinal",
                )

    return lexicon


ROMANIAN_NUMBER_LEXICON = _build_lexicon()
MAX_SURFACE_WORDS = max(surface.count(" ") + 1 for surface in ROMANIAN_NUMBER_LEXICON)
TENS_VALUES = {
    normalize_surface(surface): value for value, surface in _TENS_FORMS.items()
}
COMPOUND_CARDINAL_UNIT_VALUES = {
    normalize_surface(surface): value
    for value, surfaces in _COMPOUND_CARDINAL_UNIT_FORMS.items()
    for surface in surfaces
}
COMPOUND_ORDINAL_UNIT_VALUES_MASC = {
    normalize_surface(surface): value
    for value, surface in _COMPOUND_ORDINAL_UNIT_FORMS_MASC.items()
}
COMPOUND_ORDINAL_UNIT_VALUES_FEM = {
    normalize_surface(surface): value
    for value, surface in _COMPOUND_ORDINAL_UNIT_FORMS_FEM.items()
}
CARDINAL_VALUES = {
    normalize_surface(surface): value
    for value, surfaces in _CARDINAL_FORMS.items()
    for surface in surfaces
}
AMBIGUOUS_CARDINAL_ONE_VALUES = frozenset({"o", "un"})
NUMBER_SEQUENCE_TOKENS = frozenset(
    {
        *ROMANIAN_NUMBER_LEXICON.keys(),
        *CARDINAL_VALUES.keys(),
        *AMBIGUOUS_CARDINAL_ONE_VALUES,
        *TENS_VALUES.keys(),
        *COMPOUND_CARDINAL_UNIT_VALUES.keys(),
        *COMPOUND_ORDINAL_UNIT_VALUES_MASC.keys(),
        *COMPOUND_ORDINAL_UNIT_VALUES_FEM.keys(),
        *_FUTURE_NUMBER_COMPONENTS,
    }
)


def lookup(surface: str) -> LexiconEntry | None:
    """Return metadata for a normalized token surface, if any."""

    return ROMANIAN_NUMBER_LEXICON.get(normalize_surface(surface))


def is_number_component(surface: str) -> bool:
    """Return whether a token can participate in a number phrase."""

    return normalize_surface(surface) in NUMBER_SEQUENCE_TOKENS
