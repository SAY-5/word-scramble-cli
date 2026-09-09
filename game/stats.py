from game.keyboard import key_available, keyboard_mode
import time

from rich.live import Live
from rich.panel import Panel
from rich.align import Align
from rich.text import Text

from game.menu import read_key
from game.core import SAVE, save_data, create_profile, delete_profile


# 🔥 PLAYER SELECTOR WITH PREVIEW
def select_player_with_preview(title="Select Player"):

    names = list(SAVE["players"].keys())

    if not names:
        return None

    selected = 0

    with keyboard_mode(), Live(refresh_per_second=20, screen=True) as live:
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
                if key_available():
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

    with keyboard_mode(), Live(refresh_per_second=20, screen=True) as live:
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
                if key_available():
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

    with keyboard_mode(), Live(refresh_per_second=20, screen=True) as live:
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
                if key_available():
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

    with keyboard_mode(), Live(refresh_per_second=20, screen=True) as live:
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

            try:
                if not key_available():
                    time.sleep(0.03)
                    continue
                ch = read_key()
            except KeyboardInterrupt:
                return None

            if ch in ("UP", "LEFT", "DOWN", "RIGHT"):
                selected = (selected + 1) % 2
            elif ch == "ENTER":
                if selected == 0 and name_input.strip():
                    name = create_profile(name_input)
                    save_data(SAVE)
                    return name
                elif selected == 1:
                    SAVE["current_profile"] = None
                    save_data(SAVE)
                    return None
            elif ch in ("CTRL_Q", "CTRL_C"):
                return None
            elif ch == "BACKSPACE":
                name_input = name_input[:-1]
            elif selected == 0 and len(ch) == 1 and ch.isprintable():
                name_input += ch


def profile_menu():


    options = [
        "Select Profile",
        "Add Profile",
        "Delete Profile",
        "Play Casual",
        "Back"
    ]

    selected = 0

    with keyboard_mode(), Live(refresh_per_second=20, screen=True) as live:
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
                    if key_available():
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

                            if not key_available():
                                time.sleep(0.03)
                                continue
                            ch = read_key()
                            if ch == "ENTER" and name.strip():
                                create_profile(name)
                                save_data(SAVE)
                                break
                            elif ch in ("CTRL_Q", "CTRL_C"):
                                break
                            elif ch == "BACKSPACE":
                                name = name[:-1]
                            elif len(ch) == 1 and ch.isprintable():
                                name += ch

                    # 🔹 DELETE PROFILE
                    elif selected == 2:
                        name = select_player_with_preview("Delete Profile")
                        if name:
                            if confirm_action(f"Delete {name}?"):
                                delete_profile(name)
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
                return
