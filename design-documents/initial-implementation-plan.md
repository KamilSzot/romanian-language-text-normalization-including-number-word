# Initial Implementation Plan

## 1. Goal and output contract

The library will normalize Romanian number words and number phrases so text can be compared more reliably across systems and inputs.

The first public contract should be:

```python
def normalize_numbers(text: str) -> str:
    ...
```

Expected behavior:
- Replace recognized Romanian number expressions with Arabic numerals.
- Normalize cardinals and ordinals to the same numeric value.
- Preserve non-numeric text, spacing, and punctuation as much as possible.
- Prefer deterministic replacement over grammatical repair.

Examples:
- `trei mere` -> `3 mere`
- `al treilea capitol` -> `3 capitol`
- `douazeci si una de pagini` -> `21 de pagini`
- `capitolul 3` -> `capitolul 3`

The grammar after replacement may sound unnatural. That is acceptable because the library is for comparison-oriented normalization, not natural-language generation.

## 2. Normalization rules

The initial release should support:
- cardinal forms such as `unu`, `doi`, `doua`, `trei`, `zece`, `suta`, `mie`, `milion`
- ordinal forms such as `primul`, `prima`, `intai`, `al doilea`, `a doua`, `al treilea`, `treia`
- mixed multi-token phrases such as `o suta douazeci si trei`, `al douazeci si treilea`
- common orthographic variants without diacritics when the intent is still obvious
- whitespace and hyphen variants when they appear in real text

Rules to enforce:
- All supported inflected forms map to one integer value.
- The parser should take the longest valid numeric span.
- Optional ordinal articles such as `al`, `a`, `ai`, `ale` may be consumed as part of the number phrase.
- Existing Arabic numerals should pass through unchanged.
- Non-number words must not be rewritten accidentally.

Out of scope for the first release:
- decimals
- fractions
- negative numbers
- Roman numerals
- dates, times, and currency-specific formatting
- full grammatical normalization after replacement

## 3. Proposed package shape

Recommended structure:

```text
src/
  romanian_normalization/
    __init__.py
    api.py
    tokenizer.py
    lexicon.py
    parser.py
    renderer.py
tests/
  data/
  test_api.py
  test_inventory.py
  test_simple_forms.py
  test_compound_forms.py
  test_sentence_replacement.py
  test_negative_cases.py
```

Module responsibilities:
- `api.py`: public entry points such as `normalize_numbers`
- `tokenizer.py`: split text into tokens while preserving offsets and punctuation
- `lexicon.py`: map normalized token forms to numeric atoms and metadata
- `parser.py`: parse contiguous token spans into integer values
- `renderer.py`: replace matched spans in the original text

## 4. Parsing approach

Use a lexicon-plus-parser design instead of a giant dictionary of full phrases.

Parsing pipeline:
1. Tokenize text into words, punctuation, and connectors.
2. Normalize token shapes for lookup:
   - lowercase
   - preserve Romanian letters when present
   - allow alternative lookup forms without diacritics
3. Label tokens with lexicon metadata:
   - cardinal unit
   - ordinal unit
   - teen
   - ten
   - hundred
   - thousand
   - large scale
   - ordinal article / ignorable helper token
4. Walk the token stream and attempt the longest valid numeric parse from each position.
5. If a valid parse is found, emit a replacement span with the computed integer.
6. Render the final string by replacing the matched spans with digits.

Recommended parser behavior:
- Treat `si` as a connector inside compound phrases where it is valid.
- Support composition rules such as:
  - `douazeci si trei` -> 23
  - `o suta trei` -> 103
  - `doua mii cinci sute` -> 2500
  - `un milion doua sute de mii` -> 1200000
- Support ordinal phrases by mapping them back to their cardinal numeric value.

## 5. Test strategy

Testing is the main risk-control mechanism for this project. We should plan for a few hundred normalization cases from the start instead of bolting them on later.

Use `pytest` with parametrized cases and generated fixtures.

Test layers:
- API smoke tests: basic import and passthrough behavior
- Lexicon coverage tests: every supported surface form maps to the expected value
- Compound phrase tests: generated combinations for 20-99, 100-999, and selected large-scale numbers
- Sentence replacement tests: phrases embedded in ordinary text
- Orthography tests: no-diacritic and hyphenation variants
- Negative tests: near-misses and ambiguous words that must stay unchanged
- Regression tests: every bug gets a locked test case

Suggested minimum case counts before calling the first release stable:

| Suite | Minimum cases |
| --- | ---: |
| API smoke | 15 |
| Simple cardinal and ordinal forms | 140 |
| Compound 20-99 forms | 120 |
| Hundreds and thousands | 120 |
| Large-scale phrases | 60 |
| Sentence replacement | 100 |
| Orthography variants | 80 |
| Negative and ambiguity cases | 80 |
| Regression corpus | 40 |
| Total | 755 |

Important test design rules:
- Keep curated examples for irregular forms such as `intai`, `prima`, `primul`, `a doua`.
- Generate broad combinatorial cases for regular composition instead of hand-writing everything.
- Assert both numeric value and exact replacement output in sentence tests.
- Keep a dedicated false-positive suite to prevent aggressive matching from damaging unrelated text.

## 6. Delivery phases

Phase 0 focuses on project scaffolding and the test corpus.

Phase 1 covers the base lexicon:
- irregular ordinal forms
- 0-19 cardinal and ordinal values
- tens and 20-99 compounds

Phase 2 covers hierarchical composition:
- hundreds
- thousands
- millions and larger scales needed for comparison use cases

Phase 3 covers real-text replacement behavior:
- sentence embedding
- punctuation boundaries
- orthographic variants
- false-positive resistance

Phase 4 hardens the library:
- regression expansion
- packaging readiness
- README and usage examples

## 7. Acceptance criteria for the first usable version

The library is ready for early adoption when all of the following are true:
- `normalize_numbers` handles simple cardinals and ordinals reliably.
- Compound phrases at least through millions are normalized.
- The suite contains several hundred assertions, not just a handful of examples.
- False positives are covered by explicit negative tests.
- The API is documented in the README with realistic examples.
