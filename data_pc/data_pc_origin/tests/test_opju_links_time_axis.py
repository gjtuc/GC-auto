# -*- coding: utf-8
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from data_pc_origin.labtalk_lines import MAX_LABTALK_LINE  # noqa: E402
from data_pc_origin.opju_links import (  # noqa: E402
    find_excel_links_in_bytes,
    warn_excel_links,
)
from data_pc_origin.time_axis import (  # noqa: E402
    cycle_hours,
    display_cut_line,
    display_end_row,
    run_time_values,
    time_column_lines,
)

LINK = (
    "\x00\n[R2C10:R130C10] [G:\\연구\\데이터\\20260101 X\\[20260101 X.xlsx]Sheet1] [Excel] \x00"
).encode("utf-8")


def test_finds_dde_link():
    links = find_excel_links_in_bytes(b"abc" + LINK + b"def")
    assert len(links) == 1
    assert links[0].cells == "R2C10:R130C10"
    assert links[0].source.endswith("[20260101 X.xlsx]Sheet1")
    assert "연구" in links[0].source


def test_no_link():
    assert find_excel_links_in_bytes(b"[Excel] plain text R2C10") == []


def test_warn_on_file(tmp_path):
    p = tmp_path / "a.opju"
    p.write_bytes(LINK)
    buf = io.StringIO()
    assert len(warn_excel_links(str(p), out=buf)) == 1
    assert "Remove Links" in buf.getvalue()


def test_warn_missing_file_is_quiet(tmp_path):
    buf = io.StringIO()
    assert warn_excel_links(str(tmp_path / "none.opju"), out=buf) == []
    assert buf.getvalue() == ""


def test_cycle_hours():
    assert cycle_hours(1, 0.5) == 1.0
    assert run_time_values(3, 1.0) == [2.0, 3.0, 4.0]


def test_display_end_rows_match_2026_12_22():
    # rows actually cut on 2026-12-22
    assert display_end_row(121, 1.0408) == 114
    assert display_end_row(124, 1.0422) == 114
    assert display_end_row(130, 1.0453) == 113
    # runs that never reach 120 h are not cut
    assert display_end_row(77, 1.0514) is None
    assert display_end_row(41, 1.0414) is None


def test_exact_boundary_included():
    assert display_end_row(200, 1.0) == 119  # row 119 → 120 h


def test_time_column_lines_short():
    lines = time_column_lines("H2yieldAB", 95, "1203", 360, 0.3036)
    assert all(len(x) < MAX_LABTALK_LINE for x in lines)
    assert 'lname$="Time 1203 (h)"' in lines[0]
    assert len(lines) == 1 + 6


def test_actual_times_even_spacing_matches_average_rule():
    from datetime import datetime, timedelta

    from data_pc_origin.time_axis import actual_time_values

    t0 = datetime(2026, 1, 1, 8, 0)
    stamps = [t0 + timedelta(hours=1.5 * k) for k in range(5)]
    assert actual_time_values(stamps) == run_time_values(5, 1.5)


def test_actual_times_keep_a_pause():
    from datetime import datetime, timedelta

    from data_pc_origin.time_axis import actual_time_values, display_end_row_from_times

    t0 = datetime(2026, 1, 1)
    hours = [0, 1, 2, 10, 11]  # GC stopped between cycle 3 and 4
    times = actual_time_values([t0 + timedelta(hours=h) for h in hours])
    interval = 11 / 4
    assert times[0] == round(2 * interval, 6)
    assert times[3] - times[2] == 8.0
    assert display_end_row_from_times(times, limit_h=14) == 3
    assert display_end_row_from_times(times, limit_h=16) == 4
    assert display_end_row_from_times(times, limit_h=100) is None


def test_actual_times_fill_missing_stamp():
    from datetime import datetime, timedelta

    from data_pc_origin.time_axis import actual_time_values

    t0 = datetime(2026, 1, 1)
    times = actual_time_values([t0, None, t0 + timedelta(hours=2)])
    assert times == [2.0, 3.0, 4.0]


def test_injection_stamps_from_sheet():
    import pandas as pd

    from data_pc_origin.time_axis import injection_stamps

    df = pd.DataFrame(
        [
            {"#": 1, "Time": 0.7, "Area": 10.0, "Symmetry": "2026-01-01 08:00:00"},
            {"#": "#", "Time": "Time", "Area": "Area", "Symmetry": "Symmetry"},
            {"#": 1, "Time": 0.7, "Area": 11.0, "Symmetry": "2026-01-01 09:00:00"},
            {"#": "#", "Time": "Time", "Area": "Area", "Symmetry": "Symmetry"},
            {"#": 1, "Time": 0.7, "Area": 12.0, "Symmetry": "2026-01-01 10:30:00"},
        ]
    )
    stamps = injection_stamps(df)
    assert list(stamps) == [1, 2, 3]
    assert stamps[3].hour == 10 and stamps[3].minute == 30


def test_cut_line():
    assert display_cut_line("H2yieldAB_CM", 121, 1.0408) == "set H2yieldAB_CM -e 114;"
    assert display_cut_line("H2yieldAB_CN", 77, 1.0514) is None


def test_cli_writes_times_and_ogs(tmp_path, capsys):
    import pandas as pd

    from data_pc_origin.time_axis import main

    rows = []
    for k in range(4):
        if k:
            rows.append({"#": "#", "Time": "Time", "Area": "Area", "Symmetry": "Symmetry"})
        rows.append({"#": 1, "Time": 0.7, "Area": 10.0 + k, "Symmetry": f"2026-01-01 0{8 + k}:00:00"})
    xlsx = tmp_path / "raw.xlsx"
    with pd.ExcelWriter(xlsx) as w:
        pd.DataFrame(rows).to_excel(w, sheet_name="TCD", index=False)
    ogs = tmp_path / "t.ogs"
    assert main([str(xlsx), "--book", "H2yieldAB", "--col", "9", "--label", "X", "--ogs", str(ogs)]) == 0
    out = capsys.readouterr().out
    assert "cycles=4 first=2.0 last=5.0" in out
    text = ogs.read_text(encoding="utf-8-sig")
    assert 'lname$="Time X (h)"' in text and "{2,3,4,5}" in text
