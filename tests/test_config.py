"""macOS 配置目录与旧版双平台配置兼容测试。"""

import json
import os
import tempfile
import unittest

import app.utils.config as config
import app.utils.constants as constants


class ConfigTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self._orig_system = config.SYSTEM_CONFIG_PATH
        self._orig_channel = config.CHANNEL_CONFIG_PATH
        config.SYSTEM_CONFIG_PATH = os.path.join(self.tmp, "system_config.json")
        config.CHANNEL_CONFIG_PATH = os.path.join(self.tmp, "channel_config.json")

    def tearDown(self):
        config.SYSTEM_CONFIG_PATH = self._orig_system
        config.CHANNEL_CONFIG_PATH = self._orig_channel

    def test_config_dir_is_documents(self):
        self.assertEqual(
            constants.CONFIG_DIR, os.path.expanduser("~/Documents/AutoBench")
        )

    def test_roundtrip(self):
        config.save_config({**config.DEFAULTS, "dut_location_id": "0x14200000"})
        self.assertTrue(os.path.exists(config.SYSTEM_CONFIG_PATH))
        self.assertEqual(config.load_config()["dut_location_id"], "0x14200000")

    def test_legacy_profiles_flattened(self):
        with open(config.SYSTEM_CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "platform_mode": "windows",
                    "profiles": {
                        "macos": {"channel_count": 6},
                        "windows": {"channel_count": 2},
                    },
                },
                f,
            )
        self.assertEqual(config.load_config()["channel_count"], 6)

    def test_channel_config_flat(self):
        config.save_channel_config({"location_ids": ["0x1"]})
        self.assertEqual(config.load_channel_config()["location_ids"], ["0x1"])


if __name__ == "__main__":
    unittest.main()
