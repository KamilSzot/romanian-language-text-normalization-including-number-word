"""Render numeric replacements back into the original text."""

from __future__ import annotations

from collections.abc import Sequence

from .parser import NumberSpan


def render_normalized_text(text: str, matches: Sequence[NumberSpan]) -> str:
    """Replace matched spans with digits while preserving surrounding text."""

    if not matches:
        return text

    parts: list[str] = []
    cursor = 0

    for match in sorted(matches, key=lambda item: item.start):
        if match.start < cursor:
            raise ValueError("number spans must not overlap")

        parts.append(text[cursor : match.start])
        parts.append(str(match.value))
        cursor = match.end

    parts.append(text[cursor:])
    return "".join(parts)
