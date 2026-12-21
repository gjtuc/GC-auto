# -*- coding: utf-8
"""LabTalk line length guard for Origin 2025b.

On the data PC, Origin closed or crashed (``ok.dll`` access violation) whenever a
script line was longer than about 4,096 characters (2026-12-22). Shorter lines
never failed. So every LabTalk line sent to Origin must stay under
``MAX_LABTALK_LINE`` characters, and long value lists are written in chunks.
"""

from __future__ import annotations

from typing import List, Sequence

MAX_LABTALK_LINE = 4000
DEFAULT_VALUES_PER_LINE = 60


class LabTalkLineTooLong(ValueError):
    """A LabTalk line is at or over ``MAX_LABTALK_LINE`` characters."""


def check_labtalk_line(line: str, limit: int = MAX_LABTALK_LINE) -> str:
    """Return ``line`` unchanged, or raise if it is too long for Origin."""
    if len(line) >= limit:
        raise LabTalkLineTooLong(
            f"LabTalk line is {len(line)} chars (limit < {limit}); split it "
            "— Origin crashes on long lines"
        )
    return line


def check_labtalk_script(script: str, limit: int = MAX_LABTALK_LINE) -> str:
    """Check every line of a multi-line script; return the script unchanged."""
    for line in script.splitlines():
        check_labtalk_line(line, limit)
    return script


def _fmt(value: object) -> str:
    if value is None:
        return "0/0"
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        raise ValueError(f"not a number: {value!r}") from None
    if number != number or number in (float("inf"), float("-inf")):
        return "0/0"  # Origin missing value
    return f"{number:.10g}"


def column_assign_lines(
    book: str,
    column: int,
    values: Sequence[object],
    *,
    sheet: str = "Sheet1",
    var: str = "rr",
    per_line: int = DEFAULT_VALUES_PER_LINE,
    limit: int = MAX_LABTALK_LINE,
) -> List[str]:
    """LabTalk lines that write ``values`` into a column, rows 1..N, in chunks.

    ``column`` is the 1-based LabTalk column number. NaN/None become ``0/0``
    (Origin's missing value). Each line is checked against ``limit``.
    """
    if column < 1:
        raise ValueError("column is 1-based")
    if per_line < 1:
        raise ValueError("per_line must be >= 1")
    lines: List[str] = []
    for start in range(0, len(values), per_line):
        chunk = values[start : start + per_line]
        end = start + len(chunk)
        name = f"{var}_{start + 1}"
        text = ",".join(_fmt(v) for v in chunk)
        line = (
            f"range {name}=[{book}]{sheet}!{column}[{start + 1}:{end}]; "
            f"{name}={{{text}}};"
        )
        lines.append(check_labtalk_line(line, limit))
    return lines

