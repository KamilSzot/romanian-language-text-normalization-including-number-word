# romanian-normalization

A text normalization library for Romanian comparison workflows. It replaces Romanian number words with digits, normalizes text for comparison, or runs both steps as one pipeline.

## Setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then sync the project:

```bash
uv sync
```

Build a distributable package:

```bash
# Windows
./build.ps1

# Linux/macOS
./build.sh

# or directly
uv build
```

## API

### `normalize_numbers(text)`

Replaces Romanian number words with digits inside free text.

```python
from romanian_normalization import normalize_numbers

normalize_numbers("trei")  # "3"
normalize_numbers("al treilea capitol")  # "3 capitol"
normalize_numbers("douazeci si una de pagini")  # "21 de pagini"
normalize_numbers("traseul cel de-al treilea apare in plan")  # "traseul cel 3 apare in plan"
normalize_numbers("am notat nouazeci-si-noua exemple")  # "am notat 99 exemple"
```

### `normalize_text(text)`

Normalizes Romanian text for comparison.

```python
from romanian_normalization import normalize_text

normalize_text("Sapte mere, doua pere si 12 prune.")  # "sapte mere doua pere si 12 prune"
normalize_text("Intrebarea, poate, ramane?")  # "intrebarea poate ramane?"
normalize_text("S-a dus in oras!")  # "s-a dus in oras"
```

### `normalize(text)`

Runs `normalize_numbers()` and then `normalize_text()`.

```python
from romanian_normalization import normalize

normalize("Sapte sute douazeci si una de pagini.")  # "721 de pagini"
normalize("Traseul cel de-al treilea apare in plan!")  # "traseul cel 3 apare in plan"
```

## What's Supported

- cardinal, ordinal, and compound number phrases in ordinary text
- thousands and millions, including common no-diacritic, hyphen, and spacing variants
- comparison-oriented text normalization: diacritic removal, lowercasing, whitespace cleanup, and question-mark retention
- existing Arabic numerals pass through unchanged

## Limitations

- no decimals, fractions, negative numbers, dates, times, or currency formatting
- grammar is not repaired after replacement
- malformed or ambiguous phrases are left unchanged when they cannot be matched safely

## Development

```bash
uv run pytest -q -s
```
