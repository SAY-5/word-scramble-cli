import msvcrt
import time

from rich.live import Live
from rich.panel import Panel
from rich.align import Align
from rich.text import Text

from game.menu import read_key
from game.core import SAVE, load_save, save_data

# `load_save` is re-exported here for backwards compat with any caller that
# may have imported it via `from game.stats import load_save`. The module
# itself reaches into `SAVE` directly (sourced from `game.core`) so that
# mutations made here stay visible to the rest of the game.
_ = load_save


# 🔥 PLAYER SELECTOR WITH PREVIEW
def select_player_with_preview(title="Select Player"):

    names = list(SAVE["players"].keys())

    if not names:
        return None

    selected = 0

    with Live(refresh_per_second=20, screen=True) as live:
        while True:
            text = Text("\n")

            for i, name in enumerate(names):
                if i == selected:
                    text.append(f" ▶ {name}\n", style="bold green")
                else:
                    text.append(f"   {name}\n", style="white")

            # 🔥 PREVIEW
            p = SAVE["players"][names[selected]]
            text.append("\n📊 Preview\n", style="cyan")
            text.append(f"Score: {p.get('best_score', 0)}\n", style="green")
            text.append(f"Streak: {p.get('best_streak', 0)}\n", style="yellow")
            text.append(f"Games: {p.get('games', 0)}\n", style="magenta")

            panel = Panel(
                Align.center(text, vertical="middle"),
                title=title,
                border_style="cyan",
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
                selected = (selected - 1) % len(names)

            elif ch in ("DOWN", "RIGHT"):
                selected = (selected + 1) % len(names)

            elif ch == "ENTER":
                return names[selected]

            elif ch in ("CTRL_Q", "CTRL_C"):
                return None


# 🔥 CONFIRM POPUP
def confirm_action(message):
    options = ["Yes", "No"]
    selected = 1

    with Live(refresh_per_second=20, screen=True) as live:
        while True:
            text = Text("\n\n")
            text.append(message + "\n\n", style="bold yellow")

            for i, opt in enumerate(options):
                if i == selected:
                    text.append(f" ▶ {opt}\n", style="bold red")
                else:
                    text.append(f"   {opt}\n", style="white")

            panel = Panel(
                Align.center(text, vertical="middle"),
                title="Confirm",
                border_style="red",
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
                return False

            if ch in ("UP", "LEFT"):
                selected = (selected - 1) % 2

            elif ch in ("DOWN", "RIGHT"):
                selected = (selected + 1) % 2

            elif ch == "ENTER":
                return selected == 0

            elif ch in ("CTRL_Q", "CTRL_C"):
                return False


# 🔥 RESET MENU (FINAL)
def show_reset_menu():
    options = [
        "Reset ALL stats",
        "Reset global stats",
        "Reset a player",
        "Delete a player",
        "Back"
    ]

    selected = 0

    with Live(refresh_per_second=20, screen=True) as live:
        while True:
            text = Text("\n\n")

            for i, opt in enumerate(options):
                if i == selected:
                    text.append(f" ▶ {opt}\n", style="bold red")
                else:
                    text.append(f"   {opt}\n", style="white")

            panel = Panel(
                Align.center(text, vertical="middle"),
                title="RESET STATS",
                border_style="red",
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
                return 4

            if ch in ("UP", "LEFT"):
                selected = (selected - 1) % len(options)

            elif ch in ("DOWN", "RIGHT"):
                selected = (selected + 1) % len(options)

            elif ch == "ENTER":
                return selected

            elif ch in ("CTRL_Q", "CTRL_C"):
                return 4

def setup_profile():


    options = ["Add Profile", "Play Casual"]
    selected = 0
    name_input = ""

    with Live(refresh_per_second=20, screen=True) as live:
        while True:
            text = Text("\n")

            text.append("🔐 PROFILE SETUP\n\n", style="bold cyan")
            text.append("Your progress is saved locally.\n", style="dim")
            text.append("No data is uploaded anywhere.\n\n", style="dim")

            for i, opt in enumerate(options):
                if i == selected:
                    text.append(f" ▶ {opt}\n", style="bold green")
                else:
                    text.append(f"   {opt}\n", style="white")

            if selected == 0:
                text.append(f"\nEnter name: {name_input}", style="cyan")

            panel = Panel(
                Align.center(text, vertical="middle"),
                title="SETUP PROFILE",
                border_style="green",
                expand=True
            )

            live.update(panel)

            if msvcrt.kbhit():
                ch = msvcrt.getch()

                # 🔥 SPECIAL KEYS (arrows)
                if ch in (b'\x00', b'\xe0'):
                    ch2 = msvcrt.getch()

                    if ch2 == b'H':  # UP
                        selected = (selected - 1) % 2
                    elif ch2 == b'P':  # DOWN
                        selected = (selected + 1) % 2
                    elif ch2 == b'K':  # LEFT
                        selected = (selected - 1) % 2
                    elif ch2 == b'M':  # RIGHT
                        selected = (selected + 1) % 2
                    continue

                # 🔥 ENTER
                if ch == b'\r':
                    if selected == 0 and name_input.strip():
                        name = name_input.strip()

                        SAVE["players"][name] = {
                            "best_score": 0,
                            "best_streak": 0,
                            "games": 0,
                            "attempts": 0,
                            "correct": 0,
                            "skips_used": 0,
                            "last_score": 0,
                            "last_streak": 0
                        }

                        SAVE["current_profile"] = name
                        save_data(SAVE)
                        return name

                    elif selected == 1:
                        SAVE["current_profile"] = None
                        save_data(SAVE)
                        return None

                # 🔥 BACKSPACE
                elif ch == b'\x08':
                    name_input = name_input[:-1]

                else:
                    try:
                        char = ch.decode()
                        if selected == 0 and char.isprintable():
                            name_input += char
                    except:
                        pass

def profile_menu():


    options = [
        "Select Profile",
        "Add Profile",
        "Delete Profile",
        "Play Casual",
        "Back"
    ]

    selected = 0

    with Live(refresh_per_second=20, screen=True) as live:
        while True:
            try:
                text = Text("\n")

                text.append("👤 PROFILE MANAGER\n\n", style="bold cyan")

                for i, opt in enumerate(options):
                    if i == selected:
                        text.append(f" ▶ {opt}\n", style="bold green")
                    else:
                        text.append(f"   {opt}\n", style="white")

                current = SAVE.get("current_profile")
                current_text = current if current else "Casual"
                
                text.append(f"\nCurrent: {current_text}\n", style="yellow")
                text.append("\n[Enter = Select | Ctrl+Q = Back]", style="dim")

                panel = Panel(
                    Align.center(text, vertical="middle"),
                    title="PROFILES",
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
                    return

                if ch in ("UP", "LEFT"):
                    selected = (selected - 1) % len(options)

                elif ch in ("DOWN", "RIGHT"):
                    selected = (selected + 1) % len(options)

                elif ch == "ENTER":

                    # 🔹 SELECT PROFILE
                    if selected == 0:
                        name = select_player_with_preview("Select Profile")
                        if name:
                            SAVE["current_profile"] = name
                            save_data(SAVE)

                    # 🔹 ADD PROFILE
                    elif selected == 1:
                        name = ""
                        while True:
                            popup = Panel(
                                f"Enter name:\n\n{name}",
                                title="New Profile",
                                border_style="cyan"
                            )
                            live.update(Align.center(popup, vertical="middle"))

                            if msvcrt.kbhit():
                                ch = msvcrt.getch()

                                if ch == b'\r' and name.strip():
                                    SAVE["players"][name] = {
                                        "best_score": 0,
                                        "best_streak": 0,
                                        "games": 0,
                                        "attempts": 0,
                                        "correct": 0,
                                        "skips_used": 0,
                                        "last_score": 0,
                                        "last_streak": 0
                                    }
                                    SAVE["current_profile"] = name
                                    save_data(SAVE)
                                    break

                                elif ch == b'\x08':
                                    name = name[:-1]

                                else:
                                    try:
                                        c = ch.decode()
                                        if c.isprintable():
                                            name += c
                                    except:
                                        pass

                    # 🔹 DELETE PROFILE
                    elif selected == 2:
                        name = select_player_with_preview("Delete Profile")
                        if name:
                            if confirm_action(f"Delete {name}?"):
                                del SAVE["players"][name]

                                if SAVE.get("current_profile") == name:
                                    SAVE["current_profile"] = None

                                save_data(SAVE)

                    # 🔹 CASUAL MODE
                    elif selected == 3:
                        SAVE["current_profile"] = None
                        save_data(SAVE)

                    # 🔹 BACK
                    elif selected == 4:
                        return

                elif ch in ("CTRL_Q", "CTRL_C"):
                    return
            except KeyboardInterrupt:
                # The `try` opened at the top of this loop iteration has been
                # missing its `except`/`finally`, so the file failed to parse
                # at all. Catching KeyboardInterrupt here matches the pattern
                # used in `select_player_with_preview` and `confirm_action`
                # above and gives the menu a clean exit on Ctrl+C.
                return