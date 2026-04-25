"""Structured Romanian number-word corpus for normalization tests."""

from __future__ import annotations

from collections import defaultdict

from .generators import (
    apply_surface_variants,
    batch,
    build_cardinal_under_hundred,
    build_cardinal_under_thousand,
    build_thousands_phrase,
    dedupe_negative_cases,
    dedupe_positive_cases,
    map_unique_texts,
)
from .models import NegativeCase, PositiveCase, SentenceCase, SentenceTemplate
from .regressions import (
    REGRESSION_NEGATIVE_CASES,
    REGRESSION_POSITIVE_CASES,
    REGRESSION_SENTENCE_CASES,
)

_CARDINAL_UNDER_TWENTY: dict[int, tuple[str, ...]] = {
    0: ("zero",),
    1: ("unu", "un", "o", "una"),
    2: ("doi", "două"),
    3: ("trei",),
    4: ("patru",),
    5: ("cinci",),
    6: ("șase",),
    7: ("șapte",),
    8: ("opt",),
    9: ("nouă",),
    10: ("zece",),
    11: ("unsprezece",),
    12: ("doisprezece", "douăsprezece"),
    13: ("treisprezece",),
    14: ("paisprezece",),
    15: ("cincisprezece",),
    16: ("șaisprezece",),
    17: ("șaptesprezece",),
    18: ("optsprezece",),
    19: ("nouăsprezece",),
}

_ORDINAL_BARE_MASC: dict[int, str] = {
    1: "primul",
    2: "doilea",
    3: "treilea",
    4: "patrulea",
    5: "cincilea",
    6: "șaselea",
    7: "șaptelea",
    8: "optulea",
    9: "nouălea",
    10: "zecelea",
    11: "unsprezecelea",
    12: "douăsprezecelea",
    13: "treisprezecelea",
    14: "paisprezecelea",
    15: "cincisprezecelea",
    16: "șaisprezecelea",
    17: "șaptesprezecelea",
    18: "optsprezecelea",
    19: "nouăsprezecelea",
}

_ORDINAL_BARE_FEM: dict[int, str] = {
    1: "prima",
    2: "doua",
    3: "treia",
    4: "patra",
    5: "cincea",
    6: "șasea",
    7: "șaptea",
    8: "opta",
    9: "noua",
    10: "zecea",
    11: "unsprezecea",
    12: "douăsprezecea",
    13: "treisprezecea",
    14: "paisprezecea",
    15: "cincisprezecea",
    16: "șaisprezecea",
    17: "șaptesprezecea",
    18: "optsprezecea",
    19: "nouăsprezecea",
}

_COMPOUND_ORDINAL_UNITS_MASC: dict[int, str] = {
    1: "unulea",
    2: "doilea",
    3: "treilea",
    4: "patrulea",
    5: "cincilea",
    6: "șaselea",
    7: "șaptelea",
    8: "optulea",
    9: "nouălea",
}

_COMPOUND_ORDINAL_UNITS_FEM: dict[int, str] = {
    1: "una",
    2: "doua",
    3: "treia",
    4: "patra",
    5: "cincea",
    6: "șasea",
    7: "șaptea",
    8: "opta",
    9: "noua",
}

_TENS = (20, 30, 40, 50, 60, 70, 80, 90)
_HUNDRED_TAILS = (1, 2, 5, 11, 19, 20, 21, 37)
_THOUSAND_TAILS = (1, 2, 5, 11, 20, 21, 105)


def _generate_simple_cases() -> tuple[PositiveCase, ...]:
    cases: list[PositiveCase] = []

    for value, surfaces in _CARDINAL_UNDER_TWENTY.items():
        cases.extend(
            apply_surface_variants(
                value,
                surfaces,
                case_kind="cardinal",
                source="simple",
            )
        )

    for value, surface in _ORDINAL_BARE_MASC.items():
        cases.extend(
            apply_surface_variants(
                value,
                (surface,),
                case_kind="ordinal",
                source="simple",
                gender="masculine",
            )
        )

    for value, surface in _ORDINAL_BARE_FEM.items():
        cases.extend(
            apply_surface_variants(
                value,
                (surface,),
                case_kind="ordinal",
                source="simple",
                gender="feminine",
            )
        )

    for value, surface in _ORDINAL_BARE_MASC.items():
        if value == 1:
            continue
        cases.extend(
            apply_surface_variants(
                value,
                (f"al {surface}",),
                case_kind="ordinal",
                source="simple",
                gender="masculine",
            )
        )

    for value, surface in _ORDINAL_BARE_FEM.items():
        if value == 1:
            continue
        cases.extend(
            apply_surface_variants(
                value,
                (f"a {surface}",),
                case_kind="ordinal",
                source="simple",
                gender="feminine",
            )
        )

    cases.extend(
        apply_surface_variants(
            1,
            ("întâi",),
            case_kind="ordinal",
            source="simple",
            gender="masculine",
        )
    )

    for value in range(1, 11):
        masc_surface = _ORDINAL_BARE_MASC[value]
        fem_surface = _ORDINAL_BARE_FEM[value]
        if value == 1:
            masc_emphatic = "cel dintâi"
            fem_emphatic = "cea dintâi"
        else:
            masc_emphatic = f"cel de-al {masc_surface}"
            fem_emphatic = f"cea de-a {fem_surface}"

        cases.extend(
            apply_surface_variants(
                value,
                (masc_emphatic,),
                case_kind="ordinal",
                source="simple",
                gender="masculine",
            )
        )
        cases.extend(
            apply_surface_variants(
                value,
                (fem_emphatic,),
                case_kind="ordinal",
                source="simple",
                gender="feminine",
            )
        )

    return dedupe_positive_cases(cases)


def _generate_compound_cases() -> tuple[PositiveCase, ...]:
    cases: list[PositiveCase] = []

    for value in _TENS:
        cases.extend(
            apply_surface_variants(
                value,
                (build_cardinal_under_hundred(value),),
                case_kind="cardinal",
                source="compound",
            )
        )

    for tens in _TENS:
        for units in range(1, 10):
            value = tens + units
            cardinal_surfaces = {
                build_cardinal_under_hundred(value),
                build_cardinal_under_hundred(value, feminine_units=True),
            }
            cases.extend(
                apply_surface_variants(
                    value,
                    sorted(cardinal_surfaces),
                    case_kind="cardinal",
                    source="compound",
                )
            )

            ordinal_masc = f"al {build_cardinal_under_hundred(tens)} și {_COMPOUND_ORDINAL_UNITS_MASC[units]}"
            ordinal_fem = f"a {build_cardinal_under_hundred(tens)} și {_COMPOUND_ORDINAL_UNITS_FEM[units]}"
            cases.extend(
                apply_surface_variants(
                    value,
                    (ordinal_masc,),
                    case_kind="ordinal",
                    source="compound",
                    gender="masculine",
                )
            )
            cases.extend(
                apply_surface_variants(
                    value,
                    (ordinal_fem,),
                    case_kind="ordinal",
                    source="compound",
                    gender="feminine",
                )
            )

    for hundreds in range(1, 10):
        base_value = hundreds * 100
        cases.extend(
            apply_surface_variants(
                base_value,
                (build_cardinal_under_thousand(base_value),),
                case_kind="cardinal",
                source="compound",
            )
        )
        for tail in _HUNDRED_TAILS:
            value = base_value + tail
            cases.extend(
                apply_surface_variants(
                    value,
                    (build_cardinal_under_thousand(value),),
                    case_kind="cardinal",
                    source="compound",
                )
            )

    for thousands in range(1, 10):
        base_value = thousands * 1000
        cases.extend(
            apply_surface_variants(
                base_value,
                (build_thousands_phrase(thousands),),
                case_kind="cardinal",
                source="compound",
            )
        )
        for tail in _THOUSAND_TAILS:
            value = base_value + tail
            cases.extend(
                apply_surface_variants(
                    value,
                    (build_thousands_phrase(thousands, tail),),
                    case_kind="cardinal",
                    source="compound",
                )
            )

    large_scale_samples = (
        (1_000_000, ("un milion",)),
        (1_000_001, ("un milion unu",)),
        (1_000_021, ("un milion douăzeci și unu",)),
        (1_000_100, ("un milion o sută",)),
        (1_001_000, ("un milion o mie",)),
        (1_010_000, ("un milion zece mii",)),
        (1_010_005, ("un milion zece mii cinci",)),
        (1_200_000, ("un milion două sute de mii",)),
        (2_000_000, ("două milioane",)),
        (2_001_003, ("două milioane o mie trei",)),
        (
            2_345_607,
            ("două milioane trei sute patruzeci și cinci de mii șase sute șapte",),
        ),
        (9_999_999, ("nouă milioane nouă sute nouăzeci și nouă de mii nouă sute nouăzeci și nouă",)),
    )

    for value, surfaces in large_scale_samples:
        cases.extend(
            apply_surface_variants(
                value,
                surfaces,
                case_kind="cardinal",
                source="compound",
            )
        )

    cases.extend(
        apply_surface_variants(
            1_000_000,
            ("al milionulea",),
            case_kind="ordinal",
            source="compound",
            gender="masculine",
        )
    )
    cases.extend(
        apply_surface_variants(
            1_000_000,
            ("a miliona",),
            case_kind="ordinal",
            source="compound",
            gender="feminine",
        )
    )

    return dedupe_positive_cases(cases)


def _generate_negative_cases() -> tuple[NegativeCase, ...]:
    negatives: list[NegativeCase] = []

    connector_tens = tuple(build_cardinal_under_hundred(value) for value in _TENS[:5])
    connector_units = ("unu", "doi", "trei", "patru", "cinci")

    for tens in connector_tens:
        for unit in connector_units:
            negatives.extend(
                map_unique_texts(
                    (
                        f"{tens} și și {unit}",
                        f"{unit} și {tens}",
                        f"{tens} {unit}",
                    ),
                    reason="malformed compound connector pattern",
                )
            )

    negatives.extend(
        map_unique_texts(
            (
                "două mii mii",
                "o sută mie",
                "mie sută doi",
                "milion mii",
                "două sute milioane",
                "al și treilea",
                "a și doua",
                "douăzeci al treilea",
                "un milion de de mii",
                "o mie sute",
            ),
            reason="malformed scale ordering",
        )
    )

    stem_surfaces = (
        "trei",
        "patru",
        "cinci",
        "șase",
        "șapte",
        "opt",
        "nouă",
        "zece",
        "prima",
        "doilea",
    )
    for surface in stem_surfaces:
        negatives.extend(
            map_unique_texts(
                ("anti", "pseudo", "extra", "neo"),
                reason="number stem embedded inside a longer token",
                transform=lambda prefix, token=surface: f"{prefix}{token}",
            )
        )
        negatives.extend(
            map_unique_texts(
                ("ism", "ist", "izare", "esc"),
                reason="number stem embedded inside a longer token",
                transform=lambda suffix, token=surface: f"{token}{suffix}",
            )
        )

    return dedupe_negative_cases((*negatives, *REGRESSION_NEGATIVE_CASES))


def _make_sentence_template(
    *,
    name: str,
    case_kind: str,
    template: str,
    expected_template: str,
    cases: tuple[PositiveCase, ...],
) -> SentenceTemplate:
    examples = tuple(
        SentenceCase(
            text=template.format(surface=case.surface),
            expected=expected_template.format(value=case.value),
            value=case.value,
            case_kind=case.case_kind,
            source_surface=case.surface,
            template_name=name,
        )
        for case in cases
    )
    return SentenceTemplate(
        name=name,
        case_kind=case_kind,  # type: ignore[arg-type]
        template=template,
        expected_template=expected_template,
        examples=examples,
    )


def _build_sentence_templates(
    simple_cases: tuple[PositiveCase, ...],
    compound_cases: tuple[PositiveCase, ...],
) -> tuple[SentenceTemplate, ...]:
    cardinal_cases = tuple(
        case for case in (*simple_cases, *compound_cases) if case.case_kind == "cardinal"
    )[:60]
    ordinal_masc_cases = tuple(
        case
        for case in (*simple_cases, *compound_cases)
        if case.case_kind == "ordinal" and case.gender == "masculine"
    )[:40]
    ordinal_fem_cases = tuple(
        case
        for case in (*simple_cases, *compound_cases)
        if case.case_kind == "ordinal" and case.gender == "feminine"
    )[:40]

    cardinal_batches = batch(cardinal_cases, 20)
    ordinal_masc_batches = batch(ordinal_masc_cases, 20)
    ordinal_fem_batches = batch(ordinal_fem_cases, 20)

    templates = (
        _make_sentence_template(
            name="cardinal_inventory_note",
            case_kind="cardinal",
            template="am notat {surface} exemple în caiet",
            expected_template="am notat {value} exemple în caiet",
            cases=cardinal_batches[0],
        ),
        _make_sentence_template(
            name="cardinal_box_count",
            case_kind="cardinal",
            template="în cutie sunt {surface} bile albastre",
            expected_template="în cutie sunt {value} bile albastre",
            cases=cardinal_batches[1],
        ),
        _make_sentence_template(
            name="cardinal_report_count",
            case_kind="cardinal",
            template="raportul menționează {surface} capitole separate",
            expected_template="raportul menționează {value} capitole separate",
            cases=cardinal_batches[2],
        ),
        _make_sentence_template(
            name="ordinal_masculine_segment",
            case_kind="ordinal",
            template="segmentul {surface} rămâne marcat",
            expected_template="segmentul {value} rămâne marcat",
            cases=ordinal_masc_batches[0],
        ),
        _make_sentence_template(
            name="ordinal_masculine_traseu",
            case_kind="ordinal",
            template="traseul {surface} apare în plan",
            expected_template="traseul {value} apare în plan",
            cases=ordinal_masc_batches[1],
        ),
        _make_sentence_template(
            name="ordinal_feminine_pozitie",
            case_kind="ordinal",
            template="poziția {surface} rămâne validă",
            expected_template="poziția {value} rămâne validă",
            cases=ordinal_fem_batches[0],
        ),
        _make_sentence_template(
            name="ordinal_feminine_lista",
            case_kind="ordinal",
            template="eticheta {surface} apare în listă",
            expected_template="eticheta {value} apare în listă",
            cases=ordinal_fem_batches[1],
        ),
    )

    return templates


SIMPLE_CASES = _generate_simple_cases()
COMPOUND_CASES = dedupe_positive_cases((*_generate_compound_cases(), *REGRESSION_POSITIVE_CASES))
NEGATIVE_CASES = _generate_negative_cases()
SENTENCE_TEMPLATES = _build_sentence_templates(SIMPLE_CASES, COMPOUND_CASES)
SENTENCE_CASES = tuple(
    [example for template in SENTENCE_TEMPLATES for example in template.examples]
    + list(REGRESSION_SENTENCE_CASES)
)


def inventory_counts() -> dict[str, int]:
    """Return summary counts for the current corpus."""

    return {
        "simple": len(SIMPLE_CASES),
        "compound": len(COMPOUND_CASES),
        "sentence_examples": len(SENTENCE_CASES),
        "negative": len(NEGATIVE_CASES),
        "total": len(SIMPLE_CASES) + len(COMPOUND_CASES) + len(SENTENCE_CASES) + len(NEGATIVE_CASES),
    }


def conflicting_surfaces() -> dict[str, tuple[int, ...]]:
    """List positive surfaces that map to multiple numeric values."""

    values_by_surface: defaultdict[str, set[int]] = defaultdict(set)
    for case in (*SIMPLE_CASES, *COMPOUND_CASES):
        values_by_surface[case.surface.casefold()].add(case.value)

    conflicts = {
        surface: tuple(sorted(values))
        for surface, values in values_by_surface.items()
        if len(values) > 1
    }
    return dict(sorted(conflicts.items()))
