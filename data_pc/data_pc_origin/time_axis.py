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


# ---------------------------------------------------------------------------
# Actual injection times (rule of 2026-12-22, replaces the average interval)
#
# The raw GC Excel (KCH mail attachment, sheet "TCD") stamps every injection
# with its date-time (column Symmetry on peak rows). Cycle numbering follows
# parse_gc_sheet: the first block is cycle 1, every "#" header starts the next
# cycle, and a gap marker skips N cycles.
#
# Time of cycle n = 2 × interval + (stamp_n − stamp_1) in hours, where
# interval = (stamp_last − stamp_1) / (N − 1). So the first point stays where
# the average rule put it, and every later point sits at its real elapsed time.
# Cycles without a stamp (gap-marker cycles) are interpolated between their
# stamped neighbours, or extrapolated by the interval at the ends.
# ---------------------------------------------------------------------------

import re as _re
from datetime import datetime as _datetime
from typing import Dict, Sequence

_STAMP_RE = _re.compile(r"^\s*(\d{4}-\d\d-\d\d[ T]\d\d:\d\d(?::\d\d)?)")


def _parse_stamp(value: object) -> Optional[_datetime]:
    if isinstance(value, _datetime):
        return value
    m = _STAMP_RE.match(str(value)) if value is not None else None
    if not m:
        return None
    try:
        return _datetime.fromisoformat(m.group(1).replace("T", " "))
    except ValueError:
        return None


def injection_stamps(df_raw) -> Dict[int, Optional[_datetime]]:
    """Cycle number → injection date-time from one raw GC sheet (DataFrame)."""
    from gc_gap_contract import is_cycle_header_row, parse_gap_missing_cycles

    rows = [r for _i, r in df_raw.iterrows()]
    stamps: Dict[int, Optional[_datetime]] = {}
    cycle, i = 1, 0
    while i < len(rows):
        row = rows[i]
        if is_cycle_header_row(row):
            if i + 1 < len(rows) and parse_gap_missing_cycles(rows[i + 1]) is not None:
                missing = parse_gap_missing_cycles(rows[i + 1])
                for k in range(cycle + 1, cycle + missing + 1):
                    stamps.setdefault(k, None)
                cycle += missing
                i += 2
                continue
            cycle += 1
            stamps.setdefault(cycle, None)
            i += 1
            continue
        if stamps.get(cycle) is None:
            for value in row.values:
                st = _parse_stamp(value)
                if st is not None:
                    stamps[cycle] = st
                    break
        i += 1
    stamps.setdefault(1, stamps.get(1))
    return dict(sorted(stamps.items()))


def read_injection_stamps(xlsx_path: str, sheet: str = "TCD") -> Dict[int, Optional[_datetime]]:
    import pandas as pd

    xls = pd.ExcelFile(xlsx_path)
    name = sheet if sheet in xls.sheet_names else xls.sheet_names[0]
    return injection_stamps(pd.read_excel(xls, sheet_name=name))


def actual_time_values(stamps: Sequence[Optional[_datetime]]) -> List[float]:
    """Hours for each cycle (index 0 = cycle 1) from its real injection time."""
    known = [(k, s) for k, s in enumerate(stamps) if s is not None]
    if len(known) < 2:
        raise ValueError("need at least two stamped injections")
    (k0, s0), (k1, s1) = known[0], known[-1]
    interval = (s1 - s0).total_seconds() / 3600.0 / (k1 - k0)
    if interval <= 0:
        raise ValueError("injection times are not increasing")
    elapsed: List[Optional[float]] = [
        None if s is None else (s - s0).total_seconds() / 3600.0 for s in stamps
    ]
    # fill unstamped cycles: linear between neighbours, else by the interval
    for k, v in enumerate(elapsed):
        if v is not None:
            continue
        prev = next(((j, elapsed[j]) for j in range(k - 1, -1, -1) if elapsed[j] is not None), None)
        nxt = next(((j, elapsed[j]) for j in range(k + 1, len(elapsed)) if elapsed[j] is not None), None)
        if prev and nxt:
            elapsed[k] = prev[1] + (nxt[1] - prev[1]) * (k - prev[0]) / (nxt[0] - prev[0])
        elif prev:
            elapsed[k] = prev[1] + (k - prev[0]) * interval
        else:
            elapsed[k] = nxt[1] - (nxt[0] - k) * interval  # type: ignore[index]
    first = 2 * interval - (k0 * interval)  # cycle 1 at 2 × interval
    return [round(first + v, 6) for v in elapsed]  # type: ignore[operator]


def display_end_row_from_times(times: Sequence[float], limit_h: float = DISPLAY_LIMIT_H) -> Optional[int]:
    """Last 1-based row with time ≤ ``limit_h``, or None when every row is within it."""
    last = 0
    for k, t in enumerate(times, start=1):
        if t <= limit_h + _EPS:
            last = k
    if last >= len(times):
        return None
    return last


def time_column_lines_from_values(
    book: str, column: int, label: str, values: Sequence[float], *, sheet: str = "Sheet1"
) -> List[str]:
    """Like ``time_column_lines`` but with given hours (e.g. ``actual_time_values``)."""
    head = check_labtalk_line(
        f'win -o {book} {{ if(wks.ncols<{column}) wks.ncols={column}; '
        f'wks.col{column}.type=4; wks.col{column}.lname$="Time {label} (h)"; }};'
    )
    return [head] + column_assign_lines(book, column, list(values), sheet=sheet, var=f"t{column}")


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI: real-time axis from a raw GC Excel.

    python -m data_pc_origin.time_axis <raw GC xlsx> [--rows N]
        [--book H2yieldAB --col 101 --label 1217 --ogs out.ogs]

    Prints each cycle's hours and the 120 h end row. With --book/--col/--label
    it also writes the LabTalk lines (each under 4,000 characters) to --ogs.
    """
    import argparse

    ap = argparse.ArgumentParser(prog="python -m data_pc_origin.time_axis")
    ap.add_argument("xlsx", help="raw GC Excel (mail attachment, sheet TCD)")
    ap.add_argument("--rows", type=int, help="book rows (cycles) to keep; default all")
    ap.add_argument("--book")
    ap.add_argument("--col", type=int)
    ap.add_argument("--label")
    ap.add_argument("--ogs", help="write LabTalk lines here (UTF-8 BOM)")
    args = ap.parse_args(argv)

    stamps = read_injection_stamps(args.xlsx)
    times = actual_time_values([stamps[k] for k in sorted(stamps)])
    if args.rows:
        times = times[: args.rows]
    end = display_end_row_from_times(times)
    print(f"cycles={len(times)} first={times[0]} last={times[-1]} "
          f"120h_end_row={end if end is not None else 'none (all within 120 h)'}")
    for k, t in enumerate(times, start=1):
        print(f"{k}\t{t}")
    if args.book or args.col or args.label or args.ogs:
        if not (args.book and args.col and args.label and args.ogs):
            ap.error("--book, --col, --label and --ogs go together")
        lines = time_column_lines_from_values(args.book, args.col, args.label, times)
        with open(args.ogs, "w", encoding="utf-8-sig") as fh:
            fh.write("\n".join(lines) + "\n")
        print(f"wrote {len(lines)} LabTalk lines to {args.ogs}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
