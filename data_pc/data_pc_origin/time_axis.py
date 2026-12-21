# -*- coding: utf-8
"""Per-run time axis for Origin books (rule set 2026-12-22).

- Each run gets its own time X column: cycle n (row n, 1-based) is at
  ``(n + 1) * interval`` hours, where ``interval`` is that run's cycle interval.
- The graph shows each run only up to 120 h. Values past 120 h stay in the book;
  the plot's display range ends at the last row at or under 120 h
  (LabTalk ``set <plot> -e <row>``).

LabTalk lines are built with ``labtalk_lines.column_assign_lines`` so no line
reaches 4,000 characters.
"""

from __future__ import annotations

from typing import List, Optional

from .labtalk_lines import check_labtalk_line, column_assign_lines

DISPLAY_LIMIT_H = 120.0
_EPS = 1e-9


def cycle_hours(row: int, interval_h: float) -> float:
    """Time in hours of 1-based ``row`` (cycle n → (n + 1) × interval)."""
    if row < 1:
        raise ValueError("row is 1-based")
    if interval_h <= 0:
        raise ValueError("interval must be > 0")
    return (row + 1) * interval_h


def run_time_values(n_rows: int, interval_h: float) -> List[float]:
    return [round(cycle_hours(r, interval_h), 6) for r in range(1, n_rows + 1)]


def display_end_row(n_rows: int, interval_h: float, limit_h: float = DISPLAY_LIMIT_H) -> Optional[int]:
    """Last row to show (≤ ``limit_h``), or None when every row is within it."""
    if n_rows < 1:
        return None
    last = int((limit_h + _EPS) / interval_h) - 1
    if last >= n_rows:
        return None
    return max(last, 0)


def time_column_lines(
    book: str,
    column: int,
    label: str,
    n_rows: int,
    interval_h: float,
    *,
    sheet: str = "Sheet1",
) -> List[str]:
    """LabTalk lines that set up and fill one run's time column."""
    head = check_labtalk_line(
        f'win -o {book} {{ if(wks.ncols<{column}) wks.ncols={column}; '
        f'wks.col{column}.type=4; wks.col{column}.lname$="Time {label} (h)"; }};'
    )
    values = run_time_values(n_rows, interval_h)
    return [head] + column_assign_lines(book, column, values, sheet=sheet, var=f"t{column}")


def display_cut_line(plot_name: str, n_rows: int, interval_h: float) -> Optional[str]:
    """``set <plot> -e <row>`` for the 120 h cut, or None when not needed."""
    end = display_end_row(n_rows, interval_h)
    if end is None:
        return None
    return check_labtalk_line(f"set {plot_name} -e {end};")
