# Romanian Normalization

Python library for Romanian text normalization in comparison workflows.

The current release target focuses on number-word normalization:
- replace recognized Romanian number words and number phrases with Arabic numerals
- normalize both cardinal and ordinal forms to the same numeric value
- preserve surrounding punctuation and unrelated text as much as possible
- stay conservative around malformed or ambiguous input

Supported scope today:
- simple cardinal and ordinal forms such as `trei`, `prima`, `al treilea`
- compound cardinals through hierarchical phrases into the millions
- sentence-level replacement inside ordinary text
- no-diacritic inputs and common hyphen or spacing variants such as `douazeci-si-unu` and `cel de-al treilea`
- existing Arabic numerals pass through unchanged

Known limits:
- no decimals, fractions, negative numbers, Roman numerals, dates, times, or currency-specific formatting
- grammar is not repaired after replacement, so normalized output may sound unnatural
- unsupported or malformed phrases are intentionally left unchanged when the parser cannot match them safely

Planning artifacts live here:
- `design-documents/initial-implementation-plan.md`
- `design-documents/development-process.md`
- `kanban/`

## API

```python
from romanian_normalization import normalize_numbers

normalize_numbers("trei")  # "3"
normalize_numbers("al treilea capitol")  # "3 capitol"
normalize_numbers("douazeci si una de pagini")  # "21 de pagini"
normalize_numbers("traseul cel de-al treilea apare in plan")  # "traseul cel 3 apare in plan"
normalize_numbers("am notat nouazeci-si-noua exemple")  # "am notat 99 exemple"
```

## Internal Packaging

Install the package locally for internal consumers:

```bash
pip install .
```

Install development dependencies:

```bash
pip install .[dev]
```
