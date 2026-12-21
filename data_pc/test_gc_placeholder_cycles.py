# -*- coding: utf-8 -*-
"""빈 주입(# Time Area … 반복) → gap_cycles 미수집 처리 검증."""

import importlib.util
import os
import sys
import unittest

import pandas as pd

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from gc_gap_contract import (  # noqa: E402
    GAP_MARKER_FIRST_COL,
    format_missing_cycle_warnings,
    is_empty_injection_placeholder_row,
)


def _load_calc_module():
    path = os.path.join(SCRIPT_DIR, "촉매 반응 계산.py")
    spec = importlib.util.spec_from_file_location("catalyst_calc", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _header_row():
    return pd.Series(
        {
            "#": "#",
            "Time": "Time",
            "Area": "Area",
            "Height": "Height",
            "Width": "Width",
            "Area%": "Area%",
            "Symmetry": "Symmetry",
        }
    )


def _peak_row(time=0.72, area=100.0):
    return pd.Series(
        {
            "#": 1,
            "Time": time,
            "Area": area,
            "Height": 1.0,
            "Width": 1.0,
            "Area%": 1.0,
            "Symmetry": "",
        }
    )


def _gap_row(n=2):
    return pd.Series(
        {
            "#": GAP_MARKER_FIRST_COL,
            "Time": f"약 {n}사이클 미수집",
            "Area": "공백",
            "Height": "",
            "Width": "",
            "Area%": "",
            "Symmetry": f"GC_GAP:N={n}",
        }
    )


class TestPlaceholderContract(unittest.TestCase):
    def test_placeholder_detected(self):
        self.assertTrue(is_empty_injection_placeholder_row(_header_row()))

    def test_peak_not_placeholder(self):
        self.assertFalse(is_empty_injection_placeholder_row(_peak_row()))

    def test_warning_range(self):
        msgs = format_missing_cycle_warnings(set(range(5, 14)), "피크 미기록 (빈 주입)")
        self.assertEqual(len(msgs), 1)
        self.assertIn("Cycle 5~13", msgs[0])
        self.assertIn("9사이클", msgs[0])


class TestParseGcSheetPlaceholders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.calc = _load_calc_module()

    def test_nine_headers_then_peak_is_eight_empty_injections(self):
        # 머리줄 1개 = 주입 1개. 피크 없는 머리줄 8개 = 빈 주입 8개(Cycle 2~9),
        # 피크가 따라오는 9번째 머리줄 = 정상 주입(Cycle 10).
        rows = [
            _peak_row(),
            *[_header_row() for _ in range(9)],
            _peak_row(time=0.73, area=120.0),
        ]
        df = pd.DataFrame(rows)
        df_p, warnings, gap_cycles = self.calc.parse_gc_sheet(
            df, "TCD", "GC3", self.calc.GC3_TIME_TCD
        )
        self.assertEqual(gap_cycles, set(range(2, 10)))
        self.assertTrue(any("피크 미기록" in w for w in warnings))
        self.assertIn(1, df_p.index)
        self.assertEqual(df_p.loc[10, "H2 Area"], 120.0)
        self.assertNotIn(11, df_p.index)
        for cyc in range(2, 10):
            self.assertTrue(pd.isna(df_p.loc[cyc, "H2 Area"]))

    def test_placeholder_plus_gap_marker(self):
        rows = [
            _peak_row(),
            *[_header_row() for _ in range(9)],
            _header_row(),
            _gap_row(2),
            _peak_row(time=0.74, area=130.0),
        ]
        df = pd.DataFrame(rows)
        df_p, warnings, gap_cycles = self.calc.parse_gc_sheet(
            df, "TCD", "GC3", self.calc.GC3_TIME_TCD
        )
        self.assertEqual(gap_cycles, set(range(2, 13)))
        self.assertTrue(any("피크 미기록" in w for w in warnings))
        self.assertTrue(any("분석 중단" in w for w in warnings))
        self.assertIn(13, df_p.index)

    def test_header_with_peaks_not_gap(self):
        rows = [_header_row(), _peak_row(), _header_row(), _peak_row(time=0.75, area=90.0)]
        df = pd.DataFrame(rows)
        df_p, warnings, gap_cycles = self.calc.parse_gc_sheet(
            df, "TCD", "GC3", self.calc.GC3_TIME_TCD
        )
        self.assertEqual(gap_cycles, set())
        self.assertFalse(any("피크 미기록" in w for w in warnings))
        self.assertGreater(df_p.loc[2, "H2 Area"], 0)

    def test_single_header_run_before_peaks_is_delimiter(self):
        rows = [_peak_row(), _header_row(), _peak_row(time=0.73, area=120.0)]
        df = pd.DataFrame(rows)
        df_p, warnings, gap_cycles = self.calc.parse_gc_sheet(
            df, "TCD", "GC3", self.calc.GC3_TIME_TCD
        )
        self.assertEqual(gap_cycles, set())
        self.assertIn(2, df_p.index)
        self.assertGreater(df_p.loc[2, "H2 Area"], 0)


def _fid_peak_row(area):
    return _peak_row(time=5.4, area=area)  # GC3 FID C2H6 창


def _sheet(peak_fn, n_inj, missing):
    """KCH 원본 모양: 첫 주입엔 머리줄 없음, 이후 주입마다 머리줄 1개 + 피크."""
    rows = []
    for k in range(1, n_inj + 1):
        if k > 1:
            rows.append(_header_row())
        if k not in missing:
            rows.append(peak_fn(k))
    return pd.DataFrame(rows)


class TestFidTcdCyclePairing(unittest.TestCase):
    """FID만/TCD만 빠져도 같은 주입 번호끼리 짝이 맞아야 한다 (값 = 주입 번호로 식별)."""

    @classmethod
    def setUpClass(cls):
        cls.calc = _load_calc_module()

    def _parse(self, tcd_missing=(), fid_missing=(), n_inj=6):
        df_t, _, gap_t = self.calc.parse_gc_sheet(
            _sheet(lambda k: _peak_row(area=100.0 + k), n_inj, set(tcd_missing)),
            "TCD", "GC3", self.calc.GC3_TIME_TCD,
        )
        df_f, _, gap_f = self.calc.parse_gc_sheet(
            _sheet(lambda k: _fid_peak_row(1000.0 + k), n_inj, set(fid_missing)),
            "FID", "GC3", self.calc.GC3_TIME_FID,
        )
        return df_t, gap_t, df_f, gap_f

    def _assert_paired(self, df_t, df_f, tcd_missing, fid_missing, n_inj=6):
        self.assertEqual(max(df_t.index), n_inj)
        self.assertEqual(max(df_f.index), n_inj)
        for k in range(1, n_inj + 1):
            t = df_t.loc[k, "H2 Area"]
            f = df_f.loc[k, "C2H6 Area"]
            if k in tcd_missing:
                self.assertTrue(pd.isna(t), f"TCD Cycle {k}")
            else:
                self.assertEqual(t, 100.0 + k, f"TCD Cycle {k}")
            if k in fid_missing:
                self.assertTrue(pd.isna(f), f"FID Cycle {k}")
            else:
                self.assertEqual(f, 1000.0 + k, f"FID Cycle {k}")

    def test_fid_only_missing(self):
        df_t, gap_t, df_f, gap_f = self._parse(fid_missing={3})
        self.assertEqual(gap_t, set())
        self.assertEqual(gap_f, {3})
        self._assert_paired(df_t, df_f, set(), {3})

    def test_tcd_only_missing(self):
        df_t, gap_t, df_f, gap_f = self._parse(tcd_missing={4})
        self.assertEqual(gap_t, {4})
        self.assertEqual(gap_f, set())
        self._assert_paired(df_t, df_f, {4}, set())

    def test_two_consecutive_missing(self):
        df_t, gap_t, df_f, gap_f = self._parse(fid_missing={3, 4})
        self.assertEqual(gap_f, {3, 4})
        self._assert_paired(df_t, df_f, set(), {3, 4})

    def test_last_injection_missing(self):
        df_t, gap_t, df_f, gap_f = self._parse(fid_missing={6})
        self.assertEqual(gap_f, {6})
        self._assert_paired(df_t, df_f, set(), {6})

    def test_gap_marker_after_fid_missing_keeps_pairing(self):
        # FID: 주입3 빠짐 + 주입4~5 분석 중단(Chem32 [머리줄][중단 N=2]) + 주입6 정상.
        # TCD: 6주입 모두 정상.
        fid_rows = [
            _fid_peak_row(1001.0),
            _header_row(), _fid_peak_row(1002.0),
            _header_row(),                       # 주입3 피크 없음
            _header_row(), _gap_row(2),          # 주입4~5 중단
            _fid_peak_row(1006.0),
        ]
        df_f, warn_f, gap_f = self.calc.parse_gc_sheet(
            pd.DataFrame(fid_rows), "FID", "GC3", self.calc.GC3_TIME_FID
        )
        self.assertEqual(gap_f, {3, 4, 5})
        self.assertTrue(any("분석 중단" in w for w in warn_f))
        self.assertEqual(df_f.loc[2, "C2H6 Area"], 1002.0)
        self.assertEqual(df_f.loc[6, "C2H6 Area"], 1006.0)
        self.assertEqual(max(df_f.index), 6)


if __name__ == "__main__":
    unittest.main()
