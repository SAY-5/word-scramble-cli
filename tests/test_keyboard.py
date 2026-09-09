import importlib
import os
import sys
import types
import unittest
from unittest.mock import Mock, patch


class KeyboardTests(unittest.TestCase):
    def setUp(self):
        self.keyboard = importlib.import_module("game.keyboard")

    def test_windows_extended_and_unicode_keys(self):
        console = types.SimpleNamespace(
            getwch=Mock(side_effect=["\xe0", "H", "é", "\x11"])
        )
        with (
            patch.object(self.keyboard.os, "name", "nt"),
            patch.dict(sys.modules, {"msvcrt": console}),
        ):
            self.assertEqual(self.keyboard.read_key(), "UP")
            self.assertEqual(self.keyboard.read_key(), "é")
            self.assertEqual(self.keyboard.read_key(), "CTRL_Q")

    def test_incomplete_escape_at_eof_terminates(self):
        with patch.object(self.keyboard.sys, "stdin") as stdin:
            stdin.fileno.return_value = 42
            with patch.object(self.keyboard.os, "read", side_effect=[b"\x1b", b""]):
                with patch.object(
                    self.keyboard.select, "select", return_value=([42], [], [])
                ):
                    self.assertEqual(self.keyboard._posix_key(), "")

    @unittest.skipIf(os.name == "nt", "POSIX pseudo-terminal check")
    def test_posix_keys_and_terminal_restoration(self):
        import termios

        master, slave = os.openpty()
        self.addCleanup(os.close, master)
        terminal = os.fdopen(slave, "r", encoding="utf-8")
        self.addCleanup(terminal.close)
        before = termios.tcgetattr(terminal.fileno())
        with patch.object(self.keyboard.sys, "stdin", terminal):
            with self.assertRaisesRegex(RuntimeError, "leave screen"):
                with self.keyboard.keyboard_mode():
                    os.write(
                        master,
                        b"\x1b[A\x1b[B\x1b[C\x1b[D\x1bOQ\x1b[12~\r\x7f\x11\x03"
                        + "é".encode(),
                    )
                    expected = [
                        "UP",
                        "DOWN",
                        "RIGHT",
                        "LEFT",
                        "SKIP",
                        "SKIP",
                        "ENTER",
                        "BACKSPACE",
                        "CTRL_Q",
                        "CTRL_C",
                        "é",
                    ]
                    for key in expected:
                        self.assertTrue(self.keyboard.key_available())
                        self.assertEqual(self.keyboard.read_key(), key)
                    with self.keyboard.keyboard_mode():
                        pass
                    self.assertFalse(termios.tcgetattr(slave)[3] & termios.ICANON)
                    raise RuntimeError("leave screen")
        restored = termios.tcgetattr(slave)
        # macOS sets this bookkeeping flag when switching back to canonical input,
        # including with a direct stdlib tcsetattr restore and no application code.
        pending = getattr(termios, "PENDIN", 0)
        restored[3] &= ~pending
        before[3] &= ~pending
        self.assertEqual(restored, before)


if __name__ == "__main__":
    unittest.main()
