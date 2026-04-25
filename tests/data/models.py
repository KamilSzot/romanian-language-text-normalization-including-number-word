"""Typed models for normalization corpus data."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

CaseKind = Literal["cardinal", "ordinal"]
SourceKind = Literal["simple", "compound", "regression"]
Gender = Literal["masculine", "feminine"]


@dataclass(frozen=True, slots=True)
class PositiveCase:
    """A number-word surface that should normalize to a numeric value."""

    surface: str
    value: int
    case_kind: CaseKind
    source: SourceKind
    gender: Gender | None = None


@dataclass(frozen=True, slots=True)
class NegativeCase:
    """A text surface that must not be interpreted as a number phrase."""

    text: str
    reason: str


@dataclass(frozen=True, slots=True)
class SentenceCase:
    """A sentence-level normalization expectation."""

    text: str
    expected: str
    value: int
    case_kind: CaseKind
    source_surface: str
    template_name: str


@dataclass(frozen=True, slots=True)
class SentenceTemplate:
    """A reusable sentence pattern populated with concrete examples."""

    name: str
    case_kind: CaseKind
    template: str
    expected_template: str
    examples: tuple[SentenceCase, ...]
