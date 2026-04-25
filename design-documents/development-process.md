# Development Process

## 1. Core workflow

Work one kanban card at a time.

For every implementation card:
1. Read the card and the referenced sections of `design-documents/initial-implementation-plan.md`.
2. Add or extend tests first.
3. Run the targeted tests and confirm they fail for the intended reason.
4. Implement the smallest change that makes the tests pass.
5. Re-run the targeted tests.
6. Re-run the full suite before moving the card forward.

## 2. Testing rules

This repository should stay test-heavy at every step.

Rules:
- No parser behavior should be added without corresponding tests.
- Every irregular Romanian form gets an explicit curated test.
- Regular phrase patterns should be covered with parametrized or generated tests.
- Every bug fix adds a regression test in the same change.
- Negative cases are required on cards that expand parser breadth.

Target commands once the skeleton exists:
- `python -m pytest`
- `python -m pytest tests/test_inventory.py -q`
- `python -m pytest tests/test_sentence_replacement.py -q`

## 3. Card completion checklist

A card can move to `kanban/review/` only when:
- the scoped implementation is complete
- the new tests are present
- the full test suite passes
- the code path is understandable and not over-abstracted

A card can move to `kanban/done/` only when:
- self-review is complete
- the full suite still passes
- the card outcome is reflected in code and tests

## 4. Test-data guidance

Prefer data-driven tests over repetitive manual test functions.

Recommended patterns:
- store curated irregular forms in structured datasets
- generate predictable composition cases in helper functions
- keep sentence templates separate from numeric-value fixtures
- separate positive and negative corpora so failures are easy to diagnose

## 5. Quality guardrails

Avoid these failure modes:
- matching only dictionary phrases and missing inflected variants
- broad regex replacements that rewrite non-number words
- adding dozens of examples without covering the true grammar rules
- hiding gaps behind a tiny smoke suite

The safest path is:
- clear lexicon metadata
- deterministic parsing rules
- broad parametrized test coverage
