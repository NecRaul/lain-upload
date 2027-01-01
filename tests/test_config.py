import argparse
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lain_upload import config


class ConfigTests(unittest.TestCase):
    def setUp(self):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        self.path = Path(temp_dir.name) / "nested" / "config.json"

    def _write(self, data):
        config.save_config(data, self.path)

    def test_save_creates_parent_dirs_and_round_trips(self):
        saved_path = config.save_config(config.DEFAULT_CONFIG, self.path)

        self.assertEqual(saved_path, self.path.absolute())
        self.assertEqual(
            json.loads(self.path.read_text(encoding="utf-8")),
            config.DEFAULT_CONFIG,
        )

    def test_missing_file_returns_independent_defaults(self):
        original = copy.deepcopy(config.DEFAULT_CONFIG)
        cfg = config.load_config(self.path)
        self.assertEqual(cfg, original)

        cfg["hosts"]["catbox"]["auth"] = "changed"
        self.assertEqual(config.DEFAULT_CONFIG, original)

    def test_partial_config_is_merged_with_defaults(self):
        self._write({"hosts": {"litterbox": {"expire_after": "1h"}}})
        cfg = config.load_config(self.path)

        self.assertEqual(cfg["default_host"], config.DEFAULT_CONFIG["default_host"])
        self.assertEqual(cfg["hosts"]["litterbox"]["expire_after"], "1h")
        self.assertFalse(cfg["hosts"]["litterbox"]["long_filenames"])
        self.assertIn("catbox", cfg["hosts"])

    def test_no_config_ignores_file(self):
        self._write({"default_host": "pomf"})
        cfg = config.load_effective_config(path=self.path, no_config=True)
        self.assertEqual(cfg, config.DEFAULT_CONFIG)

    def test_invalid_json_raises(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_text("{not json", encoding="utf-8")
        with self.assertRaises(json.JSONDecodeError):
            config.load_config(self.path)

    def test_host_options_reject_invalid_expiry(self):
        cfg = {"hosts": {"litterbox": {"expire_after": "1d"}}}
        with self.assertRaises(argparse.ArgumentTypeError):
            config.get_host_options(cfg, "litterbox")

    def test_default_path_uses_xdg_config_home_on_linux(self):
        with (
            patch("platform.system", return_value="Linux"),
            patch.dict("os.environ", {"XDG_CONFIG_HOME": "/tmp/xdg"}),
        ):
            self.assertEqual(
                config.get_default_config_path(),
                Path("/tmp/xdg/necraul/lain-upload.json"),
            )


if __name__ == "__main__":
    unittest.main()
