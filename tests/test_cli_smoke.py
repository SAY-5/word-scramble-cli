"""Exercise the real terminal app using only temporary synthetic player data."""

import json
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

import rich


@unittest.skipIf(os.name == "nt", "POSIX pseudo-terminal smoke test")
class CliSmokeTests(unittest.TestCase):
    def test_create_profile_play_save_and_exit(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory)
            (app / "game").mkdir()
            (app / "data").mkdir()
            # Copy source only: never read or copy the repository's save.json.
            shutil.copy2(root / "main.py", app / "main.py")
            for source in (root / "game").glob("*.py"):
                shutil.copy2(source, app / "game" / source.name)
            (app / "data" / "hints.json").write_text(
                '{"apple":"a fruit"}', encoding="utf-8"
            )
            master, slave = os.openpty()
            process = subprocess.Popen(
                [sys.executable, "main.py"],
                cwd=app,
                stdin=slave,
                stdout=slave,
                stderr=slave,
                env={
                    "TERM": "xterm-256color",
                    "PYTHONUTF8": "1",
                    "PATH": os.defpath,
                    "PYTHONPATH": str(Path(rich.__file__).resolve().parents[1]),
                },
            )
            os.close(slave)
            try:

                def wait_for(text):
                    output = bytearray()
                    deadline = time.monotonic() + 8
                    while time.monotonic() < deadline:
                        if select.select([master], [], [], 0.1)[0]:
                            try:
                                chunk = os.read(master, 65536)
                            except OSError:
                                break
                            if not chunk:
                                break
                            output.extend(chunk)
                            if text.encode() in output:
                                return
                    self.fail(
                        f"Did not reach {text!r}; terminal tail: {bytes(output[-1000:])!r}"
                    )

                wait_for("SETUP PROFILE")
                os.write(master, b"Ada\r")
                wait_for("WORD SCRAMBLE")
                os.write(master, b"\r")
                wait_for("Scrambled:")
                os.write(master, b"apple\r")
                wait_for("Correct!")
                os.write(master, b"\x11")
                wait_for("WORD SCRAMBLE")
                os.write(master, b"\x11")
                wait_for("Thanks for playing!")
                self.assertEqual(process.wait(timeout=5), 0)
                saved = json.loads((app / "data" / "save.json").read_text())
                self.assertEqual(saved["current_profile"], "Ada")
                self.assertEqual(saved["players"]["Ada"]["best_score"], 2)
                self.assertEqual(saved["players"]["Ada"]["correct"], 1)
            finally:
                if process.poll() is None:
                    process.kill()
                process.wait()
                os.close(master)


if __name__ == "__main__":
    unittest.main()
