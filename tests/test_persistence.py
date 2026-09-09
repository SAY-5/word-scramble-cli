import importlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


class PersistenceTests(unittest.TestCase):
    def setUp(self):
        self.core = importlib.import_module("game.core")
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "save.json"
        self.saved = {"global": {"best_score": 12}, "players": {}}
        self.path.write_text(json.dumps(self.saved))
        self.patch = patch.object(self.core, "SAVE_PATH", str(self.path))
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_serialization_failure_preserves_the_previous_save(self):
        original = self.path.read_bytes()
        with self.assertRaises(TypeError):
            self.core.save_data({"unsupported": object()})
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_failed_atomic_replace_preserves_previous_save(self):
        original = self.path.read_bytes()
        with patch.object(
            self.core.os, "replace", side_effect=OSError("synthetic failure")
        ):
            with self.assertRaises(OSError):
                self.core.save_data({"global": {"best_score": 99}})
        self.assertEqual(self.path.read_bytes(), original)

    def test_malformed_json_is_preserved_before_recovery(self):
        self.path.write_bytes(b'{"global":')
        with patch("builtins.print"):
            recovered = self.core.load_save()
        backups = list(self.path.parent.glob("save.corrupt-*.json"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), b'{"global":')
        self.assertEqual(recovered["global"]["games"], 0)

    def test_invalid_player_shape_recovers_without_destroying_original(self):
        self.path.write_text('{"global":{},"players":{"Ada":7}}')
        original = self.path.read_bytes()
        with patch("builtins.print"):
            recovered = self.core.load_save()
        self.assertEqual(recovered["players"], {})
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(len(list(self.path.parent.glob("save.corrupt-*.json"))), 1)

    def test_unreadable_save_does_not_silently_start_fresh(self):
        with patch(
            "builtins.open", side_effect=PermissionError("synthetic access error")
        ):
            with self.assertRaises(PermissionError):
                self.core.load_save()
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_failed_recovery_backup_preserves_original_and_refuses_fresh_state(self):
        self.path.write_bytes(b"not-json")
        with patch.object(
            self.core.shutil, "copyfile", side_effect=OSError("synthetic copy error")
        ):
            with self.assertRaises(OSError):
                self.core.load_save()
        self.assertEqual(self.path.read_bytes(), b"not-json")
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])
