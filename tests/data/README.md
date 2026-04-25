# Test Data Layout

The test corpus is intentionally structured before the parser is fully implemented so later cards can focus on behavior instead of rebuilding fixtures from scratch.

Files:
- `models.py`: typed case models used by the suite
- `generators.py`: helpers for regular Romanian number phrases and ASCII fallback variants
- `corpus.py`: canonical positive, negative, and sentence-level datasets
- `regressions.py`: dedicated buckets for bug-driven additions

Regression rule:
- Every parser bug should add the failing surface to `regressions.py`.
- Positive parser bugs belong in `REGRESSION_POSITIVE_CASES`.
- False positives belong in `REGRESSION_NEGATIVE_CASES`.
- Sentence-level regressions belong in `REGRESSION_SENTENCE_CASES`.
- Keep the original failing input visible in the regression entry instead of collapsing it into a generated helper.
