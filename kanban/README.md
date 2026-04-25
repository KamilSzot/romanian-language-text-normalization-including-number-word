# Kanban Board

Board columns:
- `todo/`
- `in-progress/`
- `review/`
- `done/`

Rules:
- Keep only one card in `in-progress/` at a time.
- Process cards in numeric order.
- Do not move a card to `review/` or `done/` until the full test suite passes.
- Each card should add or strengthen tests.

Card naming:
- `{phase}_{slice}.md`
- Example: `1_2.md`
