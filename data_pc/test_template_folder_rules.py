# -*- coding: utf-8 -*-
"""템플릿 폴더 규칙 (2026-12-21): 같은 반응 루트 · 이름 앞 날짜 최신 · 반응 표시 없는 폴더는 한 번 묻고 저장."""

import importlib.util
import json
import os
import sys
import tempfile
import time
import unittest
from unittest import mock

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)


def _load_calc_module():
    path = os.path.join(SCRIPT_DIR, "촉매 반응 계산.py")
    spec = importlib.util.spec_from_file_location("catalyst_calc_tpl", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _FolderFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.calc = _load_calc_module()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = self.tmp.name
        self.roots = {
            "DRE": os.path.join(base, "DRE"),
            "DRM": os.path.join(base, "DRM"),
            "DRME": os.path.join(base, "DRME"),
        }
        for root in self.roots.values():
            os.makedirs(root)
        self.rules_path = os.path.join(base, "KCH", ".data_pc_template_folder_rules.json")
        self.patches = [
            mock.patch.object(self.calc, "REACTION_ROOTS", self.roots),
            mock.patch.object(self.calc, "TEMPLATE_FOLDER_RULES_PATH", self.rules_path),
            mock.patch.object(self.calc, "_require_g_drive_access", lambda *_a, **_k: None),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def _folder(self, reaction, name, mtime=None, opju=True):
        d = os.path.join(self.roots[reaction], name)
        os.makedirs(d)
        if opju:
            f = os.path.join(d, f"{name}.opju")
            with open(f, "wb") as fh:
                fh.write(b"x")
            if mtime is not None:
                os.utime(f, (mtime, mtime))
        return d

    def _pick(self, reaction, interactive=False):
        return self.calc._find_latest_experiment_folder(reaction, interactive=interactive)[1]


class TestTemplateFolderRules(_FolderFixture):
    def test_newest_date_in_same_reaction_only(self):
        self._folder("DRME", "20261015 DRME(3%)@600C Ni0.1-Ni5-Al2O3")
        self._folder("DRME", "20261020 DRME(3%)@600C Ni0.03-Ni5-Al2O3")
        self._folder("DRE", "20261201 DRE(1.5%)@600C Ni5-Al2O3")  # 다른 반응이 더 최근
        self.assertEqual(self._pick("DRME"), "20261020 DRME(3%)@600C Ni0.03-Ni5-Al2O3")
        self.assertEqual(self._pick("DRE"), "20261201 DRE(1.5%)@600C Ni5-Al2O3")

    def test_folder_name_date_beats_opju_mtime(self):
        now = time.time()
        self._folder("DRME", "20261005 DRME(3%)@600C A", mtime=now)          # 최근 수정
        self._folder("DRME", "20261020 DRME(3%)@600C B", mtime=now - 86400 * 60)
        self.assertEqual(self._pick("DRME"), "20261020 DRME(3%)@600C B")

    def test_same_date_newer_opju_wins(self):
        now = time.time()
        self._folder("DRME", "20261020 DRME(3%)@600C Z", mtime=now - 3600)
        self._folder("DRME", "20261020 DRME(3%)@600C A", mtime=now)
        self.assertEqual(self._pick("DRME"), "20261020 DRME(3%)@600C A")

    def test_folder_without_opju_or_date_is_skipped(self):
        self._folder("DRE", "20261101 DRE(1.5%)@600C no-opju", opju=False)
        self._folder("DRE", "tool")
        self._folder("DRE", "20261001 DRE(1.5%)@600C ok")
        self.assertEqual(self._pick("DRE"), "20261001 DRE(1.5%)@600C ok")

    def test_unattended_run_skips_unmarked_folder_without_asking_or_saving(self):
        self._folder("DRE", "20260716 DRE(1.5%)@600C Ni_CVD")
        self._folder("DRE", "20260903 GC cali_OCM 장비")
        with mock.patch("builtins.input", side_effect=AssertionError("asked")):
            self.assertEqual(self._pick("DRE", interactive=False), "20260716 DRE(1.5%)@600C Ni_CVD")
        self.assertFalse(os.path.exists(self.rules_path))

    def test_interactive_no_is_saved_and_not_asked_again(self):
        self._folder("DRE", "20260716 DRE(1.5%)@600C Ni_CVD")
        self._folder("DRE", "20260903 GC cali_OCM 장비")
        with mock.patch("builtins.input", return_value="n") as ask:
            self.assertEqual(self._pick("DRE", interactive=True), "20260716 DRE(1.5%)@600C Ni_CVD")
            self.assertEqual(ask.call_count, 1)
        with open(self.rules_path, encoding="utf-8") as fh:
            saved = json.load(fh)
        self.assertFalse(saved["folders"]["DRE/20260903 GC cali_OCM 장비"]["use"])
        with mock.patch("builtins.input", side_effect=AssertionError("asked again")):
            self.assertEqual(self._pick("DRE", interactive=True), "20260716 DRE(1.5%)@600C Ni_CVD")

    def test_interactive_yes_uses_unmarked_folder(self):
        self._folder("DRE", "20260716 DRE(1.5%)@600C Ni_CVD")
        self._folder("DRE", "20260903 Ni5 reaction test")
        with mock.patch("builtins.input", return_value="y"):
            self.assertEqual(self._pick("DRE", interactive=True), "20260903 Ni5 reaction test")
        # 저장된 답은 물을 사람이 없을 때도 쓴다
        self.assertEqual(self._pick("DRE", interactive=False), "20260903 Ni5 reaction test")

    def test_eof_on_input_does_not_crash(self):
        self._folder("DRE", "20260716 DRE(1.5%)@600C Ni_CVD")
        self._folder("DRE", "20260903 GC cali_OCM 장비")
        with mock.patch("builtins.input", side_effect=EOFError):
            self.assertEqual(self._pick("DRE", interactive=True), "20260716 DRE(1.5%)@600C Ni_CVD")
        self.assertFalse(os.path.exists(self.rules_path))

    def test_no_candidate_raises(self):
        with self.assertRaises(FileNotFoundError):
            self._pick("DRM")


class TestReactionChangeQuestion(_FolderFixture):
    """바로 앞 날짜 실험의 반응이 다르면 참조 폴더를 묻는다 (2026-12-21)."""

    def _pick_on(self, reaction, new_date, interactive):
        return self.calc._find_latest_experiment_folder(
            reaction, interactive=interactive, new_experiment_date=new_date
        )[1]

    def _setup_dre_then_drme(self):
        self._folder("DRME", "20261020 DRME(3%)@600C A")
        self._folder("DRE", "20261101 DRE(1.5%)@600C B")

    def test_same_reaction_as_previous_does_not_ask(self):
        self._folder("DRE", "20261001 DRE(1.5%)@600C X")
        self._folder("DRME", "20261020 DRME(3%)@600C A")
        with mock.patch("builtins.input", side_effect=AssertionError("asked")):
            self.assertEqual(
                self._pick_on("DRME", "20261104", True), "20261020 DRME(3%)@600C A"
            )

    def test_reaction_change_asks_and_enter_keeps_same_reaction_default(self):
        self._setup_dre_then_drme()
        with mock.patch("builtins.input", return_value="") as ask:
            self.assertEqual(
                self._pick_on("DRME", "20261104", True), "20261020 DRME(3%)@600C A"
            )
            self.assertEqual(ask.call_count, 1)
        self.assertFalse(os.path.exists(self.rules_path))  # 답은 저장하지 않음

    def test_reaction_change_can_pick_previous_other_reaction_folder(self):
        self._setup_dre_then_drme()
        with mock.patch("builtins.input", return_value="2"):
            self.assertEqual(
                self._pick_on("DRME", "20261104", True), "20261101 DRE(1.5%)@600C B"
            )

    def test_reaction_change_unattended_uses_same_reaction_default(self):
        self._setup_dre_then_drme()
        with mock.patch("builtins.input", side_effect=AssertionError("asked")):
            self.assertEqual(
                self._pick_on("DRME", "20261104", False), "20261020 DRME(3%)@600C A"
            )

    def test_reaction_change_eof_falls_back_to_default(self):
        self._setup_dre_then_drme()
        with mock.patch("builtins.input", side_effect=EOFError):
            self.assertEqual(
                self._pick_on("DRME", "20261104", True), "20261020 DRME(3%)@600C A"
            )

    def test_previous_is_by_date_before_new_experiment(self):
        # 새 실험(1030)보다 뒤 날짜인 DRE(1101)는 「바로 앞 실험」이 아니다
        self._setup_dre_then_drme()
        with mock.patch("builtins.input", side_effect=AssertionError("asked")):
            self.assertEqual(
                self._pick_on("DRME", "20261030", True), "20261020 DRME(3%)@600C A"
            )

    def test_unmarked_folder_is_not_previous_experiment(self):
        self._folder("DRME", "20261020 DRME(3%)@600C A")
        self._folder("DRE", "20261101 GC cali")
        with mock.patch("builtins.input", side_effect=AssertionError("asked")):
            self.assertEqual(
                self._pick_on("DRME", "20261104", True), "20261020 DRME(3%)@600C A"
            )

    def test_first_experiment_of_new_reaction_can_pick_other_reaction(self):
        self._folder("DRE", "20261101 DRE(1.5%)@600C B")
        with mock.patch("builtins.input", return_value=""):
            self.assertEqual(
                self._pick_on("DRM", "20261104", True), "20261101 DRE(1.5%)@600C B"
            )
        with self.assertRaises(FileNotFoundError):
            self._pick_on("DRM", "20261104", False)


if __name__ == "__main__":
    unittest.main()
