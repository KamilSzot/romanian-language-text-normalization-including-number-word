"""Dedicated regression buckets for future parser bugs."""

from __future__ import annotations

from .models import NegativeCase, PositiveCase, SentenceCase

REGRESSION_POSITIVE_CASES: tuple[PositiveCase, ...] = ()
REGRESSION_NEGATIVE_CASES: tuple[NegativeCase, ...] = ()
REGRESSION_SENTENCE_CASES: tuple[SentenceCase, ...] = ()
