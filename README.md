# Romanian Normalization

Text normalization library for comparing Romanian texts. It can normalize number words to digits, normalize text for comparison, or run both steps as a single pipeline.

## Installation

Install locally in another project:

```bash
pip install .
```

Build a wheel first if you want the same workflow as `../normalizacja-liczebnikow/`:

```bash
# Windows
./build.ps1

# Linux/macOS
./build.sh
```

## API

Three functions are exposed:

### `normalize_numbers(text)`

```python
from romanian_normalization import normalize_numbers

normalize_numbers("trei")  # "3"
normalize_numbers("al treilea capitol")  # "3 capitol"
normalize_numbers("douazeci si una de pagini")  # "21 de pagini"
normalize_numbers("traseul cel de-al treilea apare in plan")  # "traseul cel 3 apare in plan"
normalize_numbers("am notat nouazeci-si-noua exemple")  # "am notat 99 exemple"
```

### `normalize_text(text)`

```python
from romanian_normalization import normalize_text

normalize_text("Sapte mere, doua pere si 12 prune.")  # "sapte mere doua pere si 12 prune"
normalize_text("Intrebarea, poate, ramane?")  # "intrebarea poate ramane?"
normalize_text("S-a dus in oras!")  # "s-a dus in oras"
```

### `normalize(text)`

```python
from romanian_normalization import normalize

normalize("Sapte sute douazeci si una de pagini.")  # "721 de pagini"
normalize("Traseul cel de-al treilea apare in plan!")  # "traseul cel 3 apare in plan"
```

## What's Supported

- simple cardinal and ordinal forms such as `trei`, `prima`, `al treilea`
- compound cardinals through hierarchical phrases into the millions
- sentence-level replacement inside ordinary text
- no-diacritic inputs and common hyphen or spacing variants such as `douazeci-si-unu` and `cel de-al treilea`
- Romanian diacritic removal, lowercasing, question-mark retention, internal hyphen preservation, and whitespace normalization for transcription-oriented comparison use cases
- existing Arabic numerals pass through unchanged

## Limitations

- no decimals, fractions, negative numbers, Roman numerals, dates, times, or currency-specific formatting
- grammar is not repaired after replacement, so normalized output may sound unnatural
- unsupported or malformed phrases are intentionally left unchanged when the parser cannot match them safely
- punctuation that is mostly prosodic in transcripts, such as `.`, `!`, `,`, `:`, and `;`, is normalized away

## Development

Install development dependencies:

```bash
pip install .[dev]
```
