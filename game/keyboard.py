"""One key vocabulary for Windows consoles and POSIX terminals."""

import os
import select
import sys
from contextlib import contextmanager


@contextmanager
def keyboard_mode():
    """Read keys immediately and restore the terminal even on errors or nested screens."""
    if os.name == "nt" or not sys.stdin.isatty():
        yield
        return

    import termios
    import tty

    fd = sys.stdin.fileno()
    previous = termios.tcgetattr(fd)
    try:
        tty.setraw(fd, when=termios.TCSANOW)
        current = termios.tcgetattr(fd)
        current[1] = previous[1]  # Keep normal newline rendering for Rich.
        termios.tcsetattr(fd, termios.TCSANOW, current)
        yield
    finally:
        termios.tcsetattr(fd, termios.TCSANOW, previous)


def key_available():
    if os.name == "nt":
        import msvcrt

        return msvcrt.kbhit()
    return bool(select.select([sys.stdin], [], [], 0)[0])


def _posix_key():
    fd = sys.stdin.fileno()
    raw = os.read(fd, 1)
    if not raw:
        return "\x04"
    if raw == b"\x1b":
        while len(raw) < 12 and select.select([fd], [], [], 0.05)[0]:
            chunk = os.read(fd, 1)
            if not chunk:
                break
            raw += chunk
            if len(raw) >= 3 and (raw[-1:] == b"~" or raw[-1:].isalpha()):
                break
        return {
            b"\x1b[A": "UP",
            b"\x1b[B": "DOWN",
            b"\x1b[C": "RIGHT",
            b"\x1b[D": "LEFT",
            b"\x1bOA": "UP",
            b"\x1bOB": "DOWN",
            b"\x1bOC": "RIGHT",
            b"\x1bOD": "LEFT",
            b"\x1bOQ": "SKIP",
            b"\x1b[12~": "SKIP",
        }.get(raw, "")
    # os.read avoids text buffering hiding the rest of a pasted/queued key sequence.
    for _ in range(3):
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            if exc.reason != "unexpected end of data":
                return ""
            if not select.select([fd], [], [], 0.05)[0]:
                return ""
            raw += os.read(fd, 1)
    return raw.decode("utf-8", errors="ignore")


def read_key():
    if os.name == "nt":
        import msvcrt

        char = msvcrt.getwch()
        if char in ("\x00", "\xe0"):
            return {"H": "UP", "P": "DOWN", "K": "LEFT", "M": "RIGHT", "<": "SKIP"}.get(
                msvcrt.getwch(), ""
            )
    else:
        char = _posix_key()
    return {
        "\x11": "CTRL_Q",
        "\x03": "CTRL_C",
        "\x04": "CTRL_C",
        "\x08": "BACKSPACE",
        "\x7f": "BACKSPACE",
        "\r": "ENTER",
        "\n": "ENTER",
    }.get(char, char if char.isprintable() else "")
