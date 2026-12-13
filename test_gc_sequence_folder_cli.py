"""--sequence-folder 만 주고 --data-path 는 생략한 CLI 호출 회귀 테스트.

예전에는 config_from_args 가 args.data_path(None) 로 검증해 TypeError 로 죽었다.
"""
import os
import tempfile
import unittest
from unittest import mock

import gc_automation


class SequenceFolderWithoutDataPathTest(unittest.TestCase):
    def test_sequence_folder_validated_against_default_data_root(self):
        with tempfile.TemporaryDirectory() as data_root:
            sample = os.path.join(data_root, "20261026")
            os.makedirs(sample)
            args = gc_automation.build_parser().parse_args(["--sequence-folder", sample])
            with mock.patch.object(gc_automation, "resolve_data_path", return_value=data_root):
                config = gc_automation.config_from_args(args, gc_automation.SCRIPT_DIR)
            self.assertEqual(os.path.normpath(config.data_path), os.path.normpath(data_root))
            self.assertEqual(os.path.normpath(config.sequence_folder), os.path.normpath(sample))

    def test_sequence_folder_outside_data_root_still_rejected(self):
        with tempfile.TemporaryDirectory() as data_root, tempfile.TemporaryDirectory() as other:
            args = gc_automation.build_parser().parse_args(["--sequence-folder", other])
            with mock.patch.object(gc_automation, "resolve_data_path", return_value=data_root):
                with self.assertRaises(SystemExit):
                    gc_automation.config_from_args(args, gc_automation.SCRIPT_DIR)


if __name__ == "__main__":
    unittest.main()
