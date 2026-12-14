# -*- coding: utf-8 -*-
"""GC2 KCH 위치 — 환경변수 EXCEL_OUTPUT_DIR 우선, 없으면 ChemStation 옆 KCH(env 있을 때만)."""

import os
import tempfile
import unittest
from unittest import mock

import gc_profiles
import gc_status


class Gc2KchLocationTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        root = self._tmp.name
        self.desktop = os.path.join(root, "Desktop")
        os.makedirs(self.desktop)
        self.public_kch = os.path.join(root, "ChemStation", "1", "KCH")
        os.makedirs(self.public_kch)
        self.patches = [
            mock.patch.object(gc_profiles, "DESKTOP", self.desktop),
            mock.patch.object(gc_profiles, "DEFAULT_GC1_OUTPUT", os.path.join(self.desktop, "박은규")),
            mock.patch.object(gc_profiles, "DEFAULT_GC2_OUTPUT", os.path.join(self.desktop, "KCH")),
            mock.patch.object(gc_profiles, "GC2_CHEMSTATION_KCH", self.public_kch),
            mock.patch.object(gc_status, "get_user_desktop_dir", return_value=self.desktop),
        ]
        for p in self.patches:
            p.start()
        # 테스트가 env 를 실제로 읽으므로 관련 변수는 비우고, 끝나면 되돌림
        self._env = mock.patch.dict(os.environ, {}, clear=False)
        self._env.start()
        for key in ("EXCEL_OUTPUT_DIR", "GC_INSTANCE", "GC_HEARTBEAT_ON_DESKTOP"):
            os.environ.pop(key, None)

    def tearDown(self):
        self._env.stop()
        for p in reversed(self.patches):
            p.stop()
        self._tmp.cleanup()

    def _write_env(self, folder):
        with open(os.path.join(folder, "gc_automation.env"), "w", encoding="utf-8") as f:
            f.write("GC_INSTANCE=gc2\n")
            f.write(f"EXCEL_OUTPUT_DIR={folder}\n")

    def test_env_var_wins(self):
        os.environ["EXCEL_OUTPUT_DIR"] = self.public_kch
        self.assertEqual(gc_profiles.candidate_env_dirs("/nonexistent")[0], os.path.normpath(self.public_kch))

    def test_public_kch_used_when_env_var_missing(self):
        self._write_env(self.public_kch)
        out, env_file = gc_profiles.bootstrap_env("/nonexistent")
        self.assertEqual(os.path.normpath(out), os.path.normpath(self.public_kch))
        self.assertEqual(os.path.dirname(env_file), self.public_kch)

    def test_public_kch_ignored_without_env_file(self):
        self.assertNotIn(os.path.normpath(self.public_kch), gc_profiles.candidate_env_dirs("/nonexistent"))

    def test_desktop_kch_still_first_on_other_pcs(self):
        desk_kch = os.path.join(self.desktop, "KCH")
        os.makedirs(desk_kch)
        self._write_env(desk_kch)
        self._write_env(self.public_kch)
        out, _ = gc_profiles.bootstrap_env("/nonexistent")
        self.assertEqual(os.path.normpath(out), os.path.normpath(desk_kch))

    def test_operator_and_state_paths_follow_output_dir(self):
        self._write_env(self.public_kch)
        profile = gc_profiles.resolve_profile("/nonexistent")
        paths = gc_profiles.paths_for_output_dir(profile.excel_output_dir, gc_instance="gc2")
        self.assertEqual(os.path.dirname(paths["send_state"]), os.path.normpath(self.public_kch))
        from gc_operator import operator_file_path

        self.assertEqual(
            os.path.dirname(operator_file_path(profile.excel_output_dir)), os.path.normpath(self.public_kch)
        )
        self.assertFalse(os.path.exists(os.path.join(self.desktop, "KCH")))

    def test_heartbeat_dir_without_env_var(self):
        self._write_env(self.public_kch)
        os.environ["GC_INSTANCE"] = "gc2"
        self.assertEqual(os.path.normpath(gc_status.get_desktop_dir()), os.path.normpath(self.public_kch))


if __name__ == "__main__":
    unittest.main()
