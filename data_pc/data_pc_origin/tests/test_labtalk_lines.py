# -*- coding: utf-8
"""LabTalk line length guard (Origin closes on lines over ~4,096 chars)."""

from __future__ import annotations

import math
import types

import pytest

from data_pc_origin.labtalk_lines import (
    MAX_LABTALK_LINE,
    LabTalkLineTooLong,
    check_labtalk_line,
    check_labtalk_script,
    column_assign_lines,
)
from data_pc_origin.o3_session import _origin_lt_run


def test_short_line_passes():
    assert check_labtalk_line("type ok;") == "type ok;"


def test_line_at_limit_is_refused():
    with pytest.raises(LabTalkLineTooLong):
        check_labtalk_line("x" * MAX_LABTALK_LINE)
    check_labtalk_line("x" * (MAX_LABTALK_LINE - 1))


def test_script_checks_every_line():
    with pytest.raises(LabTalkLineTooLong):
        check_labtalk_script("type a;\n" + "y" * 5000 + "\ntype b;")


def test_column_assign_lines_chunks_360_values_under_limit():
    values = [78.57414671 + i * 1e-7 for i in range(360)]
    lines = column_assign_lines("CO2conversioB", 97, values)
    assert len(lines) == 6
    assert all(len(line) < MAX_LABTALK_LINE for line in lines)
    assert lines[0].startswith("range rr_1=[CO2conversioB]Sheet1!97[1:60];")
    assert lines[-1].startswith("range rr_301=[CO2conversioB]Sheet1!97[301:360];")


def test_column_assign_lines_nan_becomes_missing():
    lines = column_assign_lines("B", 2, [1.0, math.nan, None])
    assert lines == ["range rr_1=[B]Sheet1!2[1:3]; rr_1={1,0/0,0/0};"]


def test_column_assign_lines_refuses_line_over_limit():
    with pytest.raises(LabTalkLineTooLong):
        column_assign_lines("B", 2, [1.123456789] * 500, per_line=500)


def test_origin_lt_run_refuses_long_line_without_calling_origin():
    calls = []
    op = types.SimpleNamespace(LT_execute=lambda cmd: calls.append(cmd))
    ok, msg = _origin_lt_run(op, "z" * 4500)
    assert not ok and "LabTalkLineTooLong" in msg
    assert calls == []
    ok, _ = _origin_lt_run(op, "type ok;")
    assert ok and calls == ["type ok;"]
