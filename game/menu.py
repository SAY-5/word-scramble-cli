import msvcrt
import time
from rich.live import Live
from rich.panel import Panel
from rich.align import Align
from rich.text import Text
from rich.console import Console
from rich.layout import Layout
from game.core import load_save


def read_key():
    ch = msvcrt.getch()

    # Arrow keys
    if ch in (b'\x00', b'\xe0'):
        ch2 = msvcrt.getch()

        if ch2 == b'H':
            return "UP"
        elif ch2 == b'P':
            return "DOWN"
        elif ch2 == b'K':
            return "LEFT"
        elif ch2 == b'M':
            return "RIGHT"

    # Ctrl+Q
    if ch == b'\x11':
        return "CTRL_Q"

    # Ctrl+C
    if ch == b'\x03':
        return "CTRL_C"

    # Enter
    if ch == b'\r':
        return "ENTER"

    return None


def build_menu(selected):
    options = [
        "Play",
        "Difficulty",
        "Stats",
        "Profiles",
        "Reset Stats",
        "Exit"
    ]

    text = Text("\n\n")

    styles = [
        "cyan",     # Play
        "magenta",  # Difficulty
        "yellow",   # Stats
        "green",    # Profiles
        "red",      # Reset
        "white"     # Exit
    ]

    from rich.console import Console

    console = Console()
    full_width = console.size.width        # for menu lines
    inner_width = console.size.width - 6   # for header (fixes broken line)
    for i, option in enumerate(options):
        label = f"  ▶ {option}" if i == selected else f"    {option}"

        padded = label.ljust(full_width - 6)  # adjust -10 if needed

        if i == selected:
            text.append(padded + "\n", style=f"bold black on {styles[i]}")
        else:
            text.append(padded + "\n", style=styles[i])
    inner = Layout()

    inner.split(
        Layout(name="top", size=4),
        Layout(name="center"),
        Layout(name="bottom", size=3)
    )



    # Symbols
    left_symbol = "◀"
    right_symbol = "▶"

    title = f"{left_symbol} WORD SCRAMBLE {right_symbol}"
    subtitle = "Unscramble. Outthink. Dominate."

    line = "═" * inner_width   # thicker, more premium

    header = Text()

    # Top line
    header.append(line + "\n", style="cyan")

    # Title (highlighted)
    header.append(title.center(inner_width) + "\n", style="bold white")

    # Subtitle (secondary)
    header.append(subtitle.center(inner_width) + "\n", style="dim cyan")

    # Bottom line
    header.append(line, style="cyan")

    inner["top"].update(
        Align.center(header, vertical="middle")
    )

    inner["center"].update(
        Align.center(text, vertical="middle")
    )

    SAVE = load_save()

    current = SAVE.get("current_profile")
    profile_name = current if current else "Casual"

    if current and current in SAVE["players"]:
        best = SAVE["players"][current].get("best_score", 0)
        difficulty = SAVE["players"][current].get("preferred_difficulty", "medium")
    else:
        best = SAVE["global"].get("best_score", 0)
        difficulty = "medium"

    status = f"Profile: {profile_name} | Mode: {difficulty.upper()} | Best: {best}"
    
    inner["bottom"].update(
        Align.center(
            Text(status + "    |    [↑/↓] Navigate   [Enter] Select", style="dim"),
            vertical="middle"
        )
    )
    panel = Panel(
        inner,
        border_style="cyan",
        padding=(0, 2), # tighter
        expand=True   # ⭐ IMPORTANT
    )

    layout = Layout()

    layout.update(panel)

    return layout


def show_menu():
    selected = 0

    with Live(refresh_per_second=20, screen=True) as live:
        while True:
            try:
                live.update(build_menu(selected))

                if msvcrt.kbhit():
                    key = read_key()

                    if key == "UP":
                        selected = (selected - 1) % 6

                    elif key == "DOWN":
                        selected = (selected + 1) % 6

                    elif key == "ENTER":
                        return str(selected + 1)

                else:
                    time.sleep(0.03)
                    continue

            except KeyboardInterrupt:
                return "6"   # behave like Exit

def show_difficulty_menu(current):
    options = ["Easy", "Medium", "Hard"]
    selected = options.index(current.capitalize())

    def build(selected):
        text = Text("\n\n")

        styles = ["green", "yellow", "red"]

        from rich.console import Console
        console = Console()
        width = console.size.width

        for i, option in enumerate(options):
            label = f"  ▶ {option}" if i == selected else f"    {option}"
            padded = label.ljust(width - 6)

            if i == selected:
                text.append(padded + "\n", style=f"bold black on {styles[i]}")
            else:
                text.append(padded + "\n", style=styles[i])

        panel = Panel(
            Align.center(text, vertical="middle"),
            title="SELECT DIFFICULTY",
            border_style="cyan",
            padding=(1, 2),
            expand=True
        )

        return panel

    with Live(refresh_per_second=20, screen=True) as live:
        while True:
            try:
                live.update(build(selected))

                if msvcrt.kbhit():
                    key = read_key()

                    if key == "UP":
                        selected = (selected - 1) % 3

                    elif key == "DOWN":
                        selected = (selected + 1) % 3

                    elif key == "ENTER":
                        return options[selected].lower()

                else:
                    time.sleep(0.03)

            except KeyboardInterrupt:
                return current


import json
import os
from rich.console import Console

console = Console()

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAVE_PATH = os.path.join(BASE, "data", "save.json")


def show_stats():
    SAVE = load_save()
    selected = 0

    with Live(refresh_per_second=20, screen=True) as live:
        while True:
            players = list(SAVE["players"].keys())
            total_items = len(players) if players else 1

            if selected >= total_items:
                selected = 0

            text = Text("\n")

            # 🌍 GLOBAL
            g = SAVE["global"]
            text.append("🌍 GLOBAL STATS\n\n", style="bold cyan")
            text.append(f"Score: {g['best_score']}\n", style="green")
            text.append(f"Streak: {g['best_streak']}\n", style="yellow")
            text.append(f"Games: {g['games']}\n", style="magenta")

            text.append("\n👤 PLAYERS\n\n", style="bold cyan")

            # 👤 PLAYER LIST
            if players:
                for i, name in enumerate(players):
                    if i == selected:
                        text.append(f" ▶ {name}\n", style="bold green")
                    else:
                        text.append(f"   {name}\n", style="white")

                # 📊 PREVIEW (summary only)
                p = SAVE["players"][players[selected]]
                text.append("\nSelected Player:\n", style="cyan")
                text.append(f"Score: {p['best_score']}\n", style="green")
                text.append(f"Streak: {p['best_streak']}\n", style="yellow")
                text.append(f"Games: {p['games']}\n", style="magenta")

            else:
                text.append("No players yet\n", style="dim")

            text.append("\n[Enter = View Details | Ctrl+Q = Back]", style="dim")
            panel = Panel(
                Align.center(text, vertical="middle"),
                title="STATS",
                border_style="cyan",
                expand=True
            )

            live.update(panel)

            try:
                if msvcrt.kbhit():
                    ch = read_key()

                    if ch in ("UP", "LEFT"):
                        selected = (selected - 1) % total_items

                    elif ch in ("DOWN", "RIGHT"):
                        selected = (selected + 1) % total_items

                    elif ch == "ENTER":
                        if players:
                            return players[selected]

                    elif ch in ("CTRL_C", "CTRL_Q"):
                        return
                else:
                    time.sleep(0.03)
                    continue

            except KeyboardInterrupt:
                return


def show_player_detail(name):
    SAVE = load_save()
    p = SAVE["players"][name]

    with Live(refresh_per_second=20, screen=True) as live:
        while True:
            text = Text("\n")

            text.append(f"👤 {name}\n\n", style="bold cyan")

            text.append("📊 ALL TIME\n", style="yellow")
            text.append(f"Score: {p.get('best_score', 0)}\n", style="green")
            text.append(f"Streak: {p.get('best_streak', 0)}\n", style="yellow")
            text.append(f"Games: {p.get('games', 0)}\n", style="magenta")

            text.append("\n⚡ PERFORMANCE\n", style="cyan")
            text.append(f"Attempts: {p.get('attempts', 0)}\n", style="white")
            text.append(f"Correct: {p.get('correct', 0)}\n", style="green")
            if p.get("attempts", 0) > 0:
                acc = int((p.get("correct", 0) / p.get("attempts", 1)) * 100)
            else:
                acc = 0

            text.append(f"Accuracy: {acc}%\n", style="bold cyan")
            text.append(f"Skips Used: {p.get('skips_used', 0)}\n", style="red")

            text.append("\n🕒 LAST SESSION\n", style="yellow")
            text.append(f"Score: {p.get('last_score', 0)}\n", style="green")
            text.append(f"Streak: {p.get('last_streak', 0)}\n", style="yellow")

            text.append("\n[Enter = Back | Ctrl+Q = Back]", style="dim")

            panel = Panel(
                Align.center(text, vertical="middle"),
                title="PLAYER DETAILS",
                border_style="cyan",
                expand=True
            )

            live.update(panel)

            try:
                if msvcrt.kbhit():
                    key = read_key()

                    if key in ("ENTER", "CTRL_Q", "CTRL_C"):
                        return
                else:
                    time.sleep(0.03)
                    continue
            except KeyboardInterrupt:
                return


def select_profile():
    SAVE = load_save()

    options = list(SAVE["players"].keys()) + ["Casual"]
    selected = 0

    with Live(refresh_per_second=20, screen=True) as live:
        while True:
            text = Text("\n\n")

            text.append("Select Profile\n\n", style="bold cyan")

            for i, name in enumerate(options):
                if i == selected:
                    text.append(f" ▶ {name}\n", style="bold green")
                else:
                    text.append(f"   {name}\n", style="white")

            panel = Panel(
                Align.center(text, vertical="middle"),
                title="PROFILE",
                border_style="green",
                expand=True
            )

            live.update(panel)

            try:
                if msvcrt.kbhit():
                    ch = read_key()
                else:
                    time.sleep(0.03)
                    continue
            except KeyboardInterrupt:
                return None

            if ch in ("UP", "LEFT"):
                selected = (selected - 1) % len(options)

            elif ch in ("DOWN", "RIGHT"):
                selected = (selected + 1) % len(options)

            elif ch == "ENTER":
                if options[selected] == "Casual":
                    return None
                return options[selected]

            elif ch in ("CTRL_Q", "CTRL_C"):
                return None