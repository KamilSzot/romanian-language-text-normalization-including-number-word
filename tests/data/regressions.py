"""Dedicated regression buckets for future parser bugs."""

from __future__ import annotations

from .models import NegativeCase, PositiveCase, SentenceCase

REGRESSION_POSITIVE_CASES: tuple[PositiveCase, ...] = (
    PositiveCase(
        surface="douazeci-si-unu",
        value=21,
        case_kind="cardinal",
        source="regression",
    ),
    PositiveCase(
        surface="nouazeci-si-noua",
        value=99,
        case_kind="cardinal",
        source="regression",
    ),
)
REGRESSION_NEGATIVE_CASES: tuple[NegativeCase, ...] = (
    NegativeCase(
        text="anti-trei",
        reason="hyphenated non-number compound",
    ),
    NegativeCase(
        text="pseudo-doilea",
        reason="hyphenated non-number compound",
    ),
    NegativeCase(
        text="capitol-trei",
        reason="hyphenated non-number compound",
    ),
    NegativeCase(
        text="cod-prima",
        reason="hyphenated non-number compound",
    ),
)
REGRESSION_SENTENCE_CASES: tuple[SentenceCase, ...] = (
    SentenceCase(
        text="unu, doi si trei",
        expected="1, 2 si 3",
        value=3,
        case_kind="cardinal",
        source_surface="unu, doi si trei",
        template_name="regression_multi_span_coordination",
    ),
    SentenceCase(
        text="o suta unu de oameni si nouazeci si noua de cai",
        expected="101 de oameni si 99 de cai",
        value=101,
        case_kind="cardinal",
        source_surface="o suta unu de oameni si nouazeci si noua de cai",
        template_name="regression_plain_de_before_noun",
    ),
    SentenceCase(
        text="traseul cel de-al treilea apare in plan",
        expected="traseul cel 3 apare in plan",
        value=3,
        case_kind="ordinal",
        source_surface="de-al treilea",
        template_name="regression_hyphenated_ordinal_article",
    ),
    SentenceCase(
        text="eticheta cea de-a doua apare in lista",
        expected="eticheta cea 2 apare in lista",
        value=2,
        case_kind="ordinal",
        source_surface="de-a doua",
        template_name="regression_hyphenated_feminine_ordinal",
    ),
    SentenceCase(
        text="am notat douazeci-si-unu exemple",
        expected="am notat 21 exemple",
        value=21,
        case_kind="cardinal",
        source_surface="douazeci-si-unu",
        template_name="regression_hyphenated_compound_cardinal",
    ),
)
