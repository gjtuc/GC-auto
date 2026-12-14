# -*- coding: utf-8 -*-
"""heartbeat MMDDHHmm.txt 위치 — GC2/GC3 는 Desktop\\KCH, 예전 바탕화면 파일은 정리."""

import os
import tempfile
import unittest
from datetime import datetime
from unittest import mock

import gc_status


class HeartbeatDirTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        root = self._tmp.name
        self.desktop = os.path.join(root, "Desktop")
        self.kch = os.path.join(self.desktop, "KCH")
        os.makedirs(self.kch)
        self._env = mock.patch.dict(
            os.environ,
            {"GC_INSTANCE": "gc2", "EXCEL_OUTPUT_DIR": self.kch, "GC_HEARTBEAT_ON_DESKTOP": ""},
        )
        self._env.start()
        self._desk = mock.patch.object(gc_status, "get_user_desktop_dir", return_value=self.desktop)
        self._desk.start()
        gc_status._last_desktop_heartbeat_path = None

    def tearDown(self):
        gc_status._last_desktop_heartbeat_path = None
        self._desk.stop()
        self._env.stop()
        self._tmp.cleanup()

    def test_gc2_uses_kch(self):
        self.assertEqual(os.path.normpath(gc_status.get_desktop_dir()), os.path.normpath(self.kch))

    def test_gc3_uses_kch(self):
        with mock.patch.dict(os.environ, {"GC_INSTANCE": "gc3"}):
            self.assertEqual(os.path.normpath(gc_status.get_desktop_dir()), os.path.normpath(self.kch))

    def test_missing_kch_falls_back_to_desktop(self):
        missing = os.path.join(self.desktop, "없음")
        with mock.patch.dict(os.environ, {"EXCEL_OUTPUT_DIR": missing}):
            self.assertEqual(gc_status.get_desktop_dir(), self.desktop)

    def test_env_switch_keeps_desktop(self):
        with mock.patch.dict(os.environ, {"GC_HEARTBEAT_ON_DESKTOP": "1"}):
            self.assertEqual(gc_status.get_desktop_dir(), self.desktop)

    def test_gc4_unchanged(self):
        with mock.patch.dict(os.environ, {"GC_INSTANCE": "gc4"}):
            got = os.path.normpath(gc_status.get_desktop_dir())
        self.assertNotEqual(got, os.path.normpath(self.kch))

    def test_update_writes_kch_and_removes_old_desktop_file(self):
        old = os.path.join(self.desktop, "11021650.txt")
        with open(old, "w", encoding="utf-8") as f:
            f.write("GC 자동 감시 실행 중\n")
        now = datetime.now().replace(second=0, microsecond=0)
        gc_status._update_desktop_heartbeat(alive=True, message="ok", now=now)
        name = now.strftime("%m%d%H%M") + ".txt"
        self.assertTrue(os.path.isfile(os.path.join(self.kch, name)))
        self.assertFalse(os.path.exists(old))
        self.assertFalse(os.path.exists(os.path.join(self.desktop, name)))

    def test_verify_reads_kch(self):
        now = datetime.now().replace(second=0, microsecond=0)
        gc_status._update_desktop_heartbeat(alive=True, message="ok", now=now)
        check = gc_status.verify_desktop_heartbeat()
        self.assertTrue(check.ok, check.reason)
        self.assertEqual(check.filename, now.strftime("%m%d%H%M") + ".txt")

    def test_user_file_in_kch_is_kept_and_ignored(self):
        user_file = os.path.join(self.kch, "20261207.txt")
        with open(user_file, "w", encoding="utf-8") as f:
            f.write("메모\n")
        now = datetime.now().replace(second=0, microsecond=0)
        gc_status._update_desktop_heartbeat(alive=True, message="ok", now=now)
        os.utime(user_file, None)  # 가장 최근 mtime 이어도 heartbeat 로 보지 않음
        self.assertTrue(os.path.isfile(user_file))
        self.assertTrue(gc_status.verify_desktop_heartbeat().ok)

    def test_previous_kch_heartbeat_replaced(self):
        t1 = datetime(datetime.now().year, 1, 2, 3, 4)
        gc_status._update_desktop_heartbeat(alive=True, message="ok", now=t1)
        t2 = datetime.now().replace(second=0, microsecond=0)
        gc_status._update_desktop_heartbeat(alive=True, message="ok", now=t2)
        names = sorted(n for n in os.listdir(self.kch) if n.endswith(".txt"))
        self.assertEqual(names, [t2.strftime("%m%d%H%M") + ".txt"])


if __name__ == "__main__":
    unittest.main()
