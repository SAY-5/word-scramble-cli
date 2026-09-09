from game.core import start_game, SAVE, save_data, initialize_game, delete_profile
from game.menu import show_menu, show_difficulty_menu, show_stats, show_player_detail, select_profile
from game.stats import show_reset_menu, select_player_with_preview, confirm_action, setup_profile

from rich.console import Console
from rich.panel import Panel
from rich.align import Align
from rich.text import Text
import time


def main():
    initialize_game()
    console = Console()
    difficulty = "medium"

    # 🔥 FIRST TIME PROFILE SETUP
    if SAVE.get("current_profile") is None:
        profile = setup_profile()
        SAVE["current_profile"] = profile
        save_data(SAVE)

    difficulty = SAVE["players"].get(SAVE.get("current_profile"), {}).get(
        "preferred_difficulty", "medium"
    )

    while True:
        choice = show_menu()

        # 🎮 PLAY
        if choice == "1":
            start_game(difficulty, SAVE.get("current_profile"))

        # ⚙️ DIFFICULTY
        elif choice == "2":
            difficulty = show_difficulty_menu(difficulty)

            profile = SAVE.get("current_profile")
            if profile and profile in SAVE["players"]:
                SAVE["players"][profile]["preferred_difficulty"] = difficulty
                save_data(SAVE)

        # 📊 STATS
        elif choice == "3":
            while True:
                name = show_stats()
                if not name:
                    break
                console.clear()
                show_player_detail(name)

        # 👤 PROFILES
        elif choice == "4":
            from game.stats import profile_menu
            profile_menu()
            difficulty = SAVE["players"].get(SAVE.get("current_profile"), {}).get(
                "preferred_difficulty", "medium"
            )

        # 🔄 RESET
        elif choice == "5":
            action = show_reset_menu()

            if action == 0:
                if confirm_action("Reset ALL stats?"):
                    SAVE["global"] = {"best_score": 0, "best_streak": 0, "games": 0}
                    SAVE["players"] = {}
                    SAVE["current_profile"] = None
                    SAVE["session"] = {"active": False}

            elif action == 1:
                if confirm_action("Reset global stats?"):
                    SAVE["global"] = {"best_score": 0, "best_streak": 0, "games": 0}

            elif action == 2:
                name = select_player_with_preview("Reset Player")
                if name and confirm_action(f"Reset {name}?"):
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

            elif action == 3:
                name = select_player_with_preview("Delete Player")
                if name and confirm_action(f"Delete {name}?"):
                    delete_profile(name)

            difficulty = SAVE["players"].get(SAVE.get("current_profile"), {}).get(
                "preferred_difficulty", "medium"
            )
            save_data(SAVE)

        # 🚪 EXIT
        elif choice == "6":
            console.clear()

            panel = Panel(
                Align.center(
                    Text("👋 Thanks for playing!", style="bold cyan"),
                    vertical="middle"
                ),
                border_style="cyan",
                expand=True
            )

            console.print(panel)
            time.sleep(1.5)
            break


if __name__ == "__main__":
    main()
