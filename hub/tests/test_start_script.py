"""scripts/start.py 的跨平台启动参数测试。

回归背景：旧实现无条件引用 subprocess.DETACHED_PROCESS /
CREATE_NEW_PROCESS_GROUP，这两个常量只在 Windows 的 CPython 上存在，
Linux/macOS 上一键启动直接 AttributeError 崩溃。
"""
from __future__ import annotations

import importlib.util
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load_start():
    spec = importlib.util.spec_from_file_location(
        "tokriva_start", ROOT / "scripts" / "start.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class SpawnKwargsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.start = _load_start()

    def test_posix_uses_start_new_session(self):
        kwargs = self.start._spawn_kwargs("posix")
        self.assertEqual(kwargs, {"start_new_session": True})
        self.assertNotIn("creationflags", kwargs)

    def test_windows_uses_creationflags(self):
        kwargs = self.start._spawn_kwargs("nt")
        self.assertIn("creationflags", kwargs)
        # DETACHED_PROCESS(0x8) | CREATE_NEW_PROCESS_GROUP(0x200)
        self.assertEqual(kwargs["creationflags"], 0x00000008 | 0x00000200)
        self.assertNotIn("start_new_session", kwargs)

    def test_default_matches_current_platform(self):
        kwargs = self.start._spawn_kwargs()
        if os.name == "nt":
            self.assertIn("creationflags", kwargs)
        else:
            self.assertEqual(kwargs, {"start_new_session": True})


if __name__ == "__main__":
    unittest.main()
