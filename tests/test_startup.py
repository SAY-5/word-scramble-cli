import importlib
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch

import rich.live  # Load the UI dependency before guarding application data access.


ROOT = Path(__file__).resolve().parents[1]


def unload_game():
    for name in list(sys.modules):
        if name == "main" or name == "game" or name.startswith("game."):
            del sys.modules[name]


class StartupTests(unittest.TestCase):
    def tearDown(self):
        unload_game()

    def test_sources_compile(self):
        for path in [ROOT / "main.py", *sorted((ROOT / "game").glob("*.py"))]:
            with self.subTest(path=path.name):
                compile(path.read_text(encoding="utf-8"), str(path), "exec")

    def test_core_import_does_not_read_or_write_data(self):
        unload_game()
        # Lets the baseline Windows-only import reach its file I/O on any host.
        windows_stub = types.SimpleNamespace()
        with patch.dict(sys.modules, {"msvcrt": windows_stub}):
            with patch(
                "builtins.open", side_effect=AssertionError("import opened a data file")
            ):
                importlib.import_module("game.core")

    @unittest.skipIf(sys.platform == "win32", "POSIX startup check")
    def test_main_imports_on_posix_without_data_access(self):
        unload_game()
        with patch(
            "builtins.open", side_effect=AssertionError("import opened a data file")
        ):
            importlib.import_module("main")


if __name__ == "__main__":
    unittest.main()
