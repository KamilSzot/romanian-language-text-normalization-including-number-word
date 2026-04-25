# Romanian Normalization

Python library for Romanian text normalization in comparison workflows.

Current first milestone:
- detect Romanian number words and number phrases in free text
- replace them with Arabic numerals
- normalize both cardinal and ordinal forms to the same numeric value

Examples:
- `trei` -> `3`
- `al treilea` -> `3`
- `douazeci si una` -> `21`

Planning artifacts live here:
- `design-documents/initial-implementation-plan.md`
- `design-documents/development-process.md`
- `kanban/`

## API

```python
from romanian_normalization import normalize_numbers

normalize_numbers("capitolul 3")
```

Current status:
- the public API is in place
- the placeholder pipeline returns text unchanged until the parsing cards are implemented
