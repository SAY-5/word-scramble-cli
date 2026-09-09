import os
import json
import random
import time
import sys
import shutil
import tempfile
from game.keyboard import key_available, keyboard_mode, read_key as read_char

from rich.live import Live
from rich.layout import Layout
from rich.panel import Panel
from rich.text import Text
from rich.align import Align

# ===== Difficulty Settings =====

DIFFICULTY_SETTINGS = {
    "easy": {
        "skips": 7,
        "reveal_step": 2,   # reveal faster
        "score": 1
    },
    "medium": {
        "skips": 5,
        "reveal_step": 3,
        "score": 2
    },
    "hard": {
        "skips": 3,
        "reveal_step": 4,   # reveal slower
        "score": 3
    }
}

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"


BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAVE_PATH = os.path.join(BASE, "data", "save.json")
HINTS_PATH = os.path.join(BASE, "data", "hints.json")


def valid(w):
    return w.isalpha() and 4 <= len(w) <= 10




# Data is loaded explicitly at startup, never as an import side effect.
HINTS = {}
WORDS = []


def initialize_game():
    loaded = load_save()
    SAVE.clear()
    SAVE.update(loaded)
    try:
        with open(HINTS_PATH, encoding="utf-8") as f:
            hints = json.load(f)
    except (OSError, ValueError):
        hints = {}
    HINTS.clear()
    HINTS.update(hints if isinstance(hints, dict) else {})
    WORDS[:] = [w for w in HINTS if valid(w)]


def get_meaning(word):
    if word in HINTS:
        return HINTS[word]
    return f"{len(word)} letters, starts with '{word[0]}'"


# ===== STRONGER PROMPT =====

def _fresh_save():
    return {
        "global": {"best_score": 0, "best_streak": 0, "games": 0},
        "players": {}, "session": {"active": False}, "current_profile": None,
    }


def _validate_save(data):
    """Reject shapes that would crash the profile, statistics, or resume UI."""
    if not isinstance(data, dict):
        raise ValueError("save must contain an object")
    players = data.get("players", {})
    global_stats = data.get("global", data)
    session = data.get("session", {"active": False})
    if not all(isinstance(value, dict) for value in (players, global_stats, session)):
        raise ValueError("invalid save sections")
    numeric = ("best_score", "best_streak", "games", "attempts", "correct",
               "skips_used", "last_score", "last_streak")
    for name, stats in [(None, global_stats), *players.items()]:
        if name is not None and (not isinstance(name, str) or not name.strip()):
            raise ValueError("invalid profile name")
        if not isinstance(stats, dict):
            raise ValueError("invalid player statistics")
        for field in numeric:
            value = stats.get(field, 0)
            if type(value) is not int or value < 0:
                raise ValueError("statistics must be nonnegative integers")
        difficulty = stats.get("preferred_difficulty", "medium")
        if not isinstance(difficulty, str) or difficulty not in DIFFICULTY_SETTINGS:
            raise ValueError("invalid preferred difficulty")
    profile = data.get("current_profile")
    if profile is not None and (not isinstance(profile, str) or profile not in players):
        raise ValueError("invalid current profile")
    if type(session.get("active", False)) is not bool:
        raise ValueError("invalid session status")
    if session.get("active"):
        word = session.get("word")
        scrambled = session.get("scrambled")
        revealed = session.get("revealed")
        if not isinstance(word, str) or not valid(word):
            raise ValueError("invalid resumable word")
        if not isinstance(scrambled, str) or sorted(scrambled) != sorted(word):
            raise ValueError("invalid resumable scramble")
        if not isinstance(revealed, list) or len(revealed) != len(word) or any(type(v) is not bool for v in revealed):
            raise ValueError("invalid hint state")
        difficulty = session.get("difficulty", "medium")
        if not isinstance(difficulty, str) or difficulty not in DIFFICULTY_SETTINGS:
            raise ValueError("invalid saved difficulty")
        owner = session.get("profile")
        if owner is not None and (not isinstance(owner, str) or owner not in players):
            raise ValueError("invalid session profile")
        for field in ("score", "streak", "skips", "attempts"):
            if type(session.get(field)) is not int or session[field] < 0:
                raise ValueError("invalid session counters")
        if type(session.get("wrong", 0)) is not int or session.get("wrong", 0) < 0:
            raise ValueError("invalid hint counter")
        if type(session.get("counted", False)) is not bool:
            raise ValueError("invalid session accounting")


def _recover_save():
    """Keep every original byte before returning a fresh, usable state."""
    directory = os.path.dirname(os.path.abspath(SAVE_PATH))
    descriptor, backup = tempfile.mkstemp(prefix="save.corrupt-", suffix=".json", dir=directory)
    os.close(descriptor)
    try:
        shutil.copyfile(SAVE_PATH, backup)
    except BaseException:
        os.unlink(backup)
        raise
    print(f"The save file could not be loaded. Its original contents are preserved at {backup}.", file=sys.stderr)
    return _fresh_save()


def load_save():
    if os.path.exists(SAVE_PATH):
        try:
            with open(SAVE_PATH, encoding="utf-8") as f:
                data = json.load(f)
            _validate_save(data)
        except (ValueError, RecursionError):
            return _recover_save()

        # ✅ ensure correct structure
        if not isinstance(data, dict):
            data = {}

        # 🔥 MIGRATION: old format → new format
        if "global" not in data:
            data = {
                "global": {
                    "best_score": data.get("best_score", 0),
                    "best_streak": data.get("best_streak", 0),
                    "games": data.get("games", 0)
                },
                "players": data.get("players", {}),
                "session": data.get("session", {"active": False}),
                "current_profile": data.get("current_profile"),
            }

        # 🔥 SAFETY FIXES
        if "players" not in data or not isinstance(data["players"], dict):
            data["players"] = {}

        if "global" not in data or not isinstance(data["global"], dict):
            data["global"] = {"best_score": 0, "best_streak": 0, "games": 0}
        for field in ("best_score", "best_streak", "games"):
            data["global"].setdefault(field, 0)

        # 🔥 SESSION STORAGE
        if "session" not in data or not isinstance(data["session"], dict):
            data["session"] = {
                "active": False
            }
        # FIX missing fields for old players
        for name, p in data["players"].items():
            if "best_score" not in p: p["best_score"] = 0
            if "best_streak" not in p: p["best_streak"] = 0
            if "games" not in p: p["games"] = 0
            if "attempts" not in p: p["attempts"] = 0
            if "correct" not in p: p["correct"] = 0
            if "skips_used" not in p: p["skips_used"] = 0
            if "last_score" not in p: p["last_score"] = 0
            if "last_streak" not in p: p["last_streak"] = 0
        if "current_profile" not in data:
            data["current_profile"] = None
        return data

    # ✅ fresh file
    return _fresh_save()


def create_profile(name):
    """Select a trimmed name, preserving stats if that profile already exists."""
    name = name.strip()
    if not name:
        raise ValueError("profile name must not be empty")
    SAVE["players"].setdefault(name, {
        "best_score": 0, "best_streak": 0, "games": 0,
        "attempts": 0, "correct": 0, "skips_used": 0,
        "last_score": 0, "last_streak": 0, "preferred_difficulty": "medium",
    })
    SAVE["current_profile"] = name
    return name


def delete_profile(name):
    SAVE["players"].pop(name, None)
    if SAVE.get("current_profile") == name:
        SAVE["current_profile"] = None
    if SAVE.get("session", {}).get("profile") == name:
        SAVE["session"] = {"active": False}


def save_data(data):
    directory = os.path.dirname(os.path.abspath(SAVE_PATH))
    os.makedirs(directory, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".save-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, allow_nan=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporary, SAVE_PATH)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

def update_stats(name, score, streak, attempts=0, correct=0, skips_used=0, *, count_game=True):
    if name is None:
        target = SAVE["global"]
    else:
        if name not in SAVE["players"]:
            SAVE["players"][name] = {
                "best_score": 0,
                "best_streak": 0,
                "games": 0,
                "attempts": 0,
                "correct": 0,
                "skips_used": 0,
                "last_score": 0,
                "last_streak": 0,
                "preferred_difficulty": "medium",
            }
        target = SAVE["players"][name]

    target["best_score"] = max(target.get("best_score", 0), score)
    target["best_streak"] = max(target.get("best_streak", 0), streak)
    target["games"] = target.get("games", 0) + int(count_game)

    target["attempts"] = target.get("attempts", 0) + attempts
    target["correct"] = target.get("correct", 0) + correct
    target["skips_used"] = target.get("skips_used", 0) + skips_used

    target["last_score"] = score
    target["last_streak"] = streak


def choose_existing_player(live):
    names = list(SAVE["players"].keys())
    if not names:
        return None

    selected = 0

    while True:
        text = Text("\n\n")

        for i, name in enumerate(names):
            if i == selected:
                text.append(f" ▶ {name}\n", style="bold green")
            else:
                text.append(f"   {name}\n", style="white")

        panel = Panel(
            Align.center(text, vertical="middle"),
            title="Select Player",
            border_style="cyan"
        )

        live.update(Align.center(panel, vertical="middle"))

        # 🔥 INPUT HANDLING (FIXED)
        try:
            if key_available():
                ch = read_char()
            else:
                time.sleep(0.03)
                continue
        except KeyboardInterrupt:
            return None

        # 🔥 NAVIGATION
        if ch in ("UP", "LEFT"):
            selected = (selected - 1) % len(names)

        elif ch in ("DOWN", "RIGHT"):
            selected = (selected + 1) % len(names)

        elif ch == "ENTER":
            return names[selected]

        # 🔥 EXIT KEYS (IMPORTANT)
        elif ch in ("CTRL_Q", "CTRL_C"):
            return None


def save_prompt(live, score, streak):
    options = [
        "Save with new name",
        "Save with existing name",
        "Save globally",
        "Don't save"
    ]

    selected = 0
    current_input = ""
    error = ""

    while True:
        text = Text("\n\n")

        for i, opt in enumerate(options):
            if i == selected:
                text.append(f" ▶ {opt}\n", style="bold green")
            else:
                text.append(f"   {opt}\n", style="white")

        if selected == 0:
            text.append(f"\nEnter name: {current_input}", style="cyan")

        if error:
            text.append(f"\n{error}\n", style="bold red")

        panel = Panel(
            Align.center(text, vertical="middle"),
            title="Save Progress?",
            border_style="yellow"
        )

        live.update(Align.center(panel, vertical="middle"))

        try:
            if key_available():
                ch = read_char()
            else:
                time.sleep(0.03)
                continue
        except KeyboardInterrupt:
            return "cancel"  # safely exit prompt


        # ✅ THIS MUST BE OUTSIDE except
        if ch in ("LEFT", "UP"):
            selected = (selected - 1) % 4

        elif ch in ("RIGHT", "DOWN"):
            selected = (selected + 1) % 4

        elif ch == "ENTER":
            if selected == 0:
                if not current_input.strip():
                    error = "Enter a name!"
                else:
                    name = current_input.strip()

                    if name in SAVE["players"]:
                        error = "Name already exists!"
                    else:
                        return ("save_new", name)
            elif selected == 1:
                return "choose_existing"
            elif selected == 2:
                return "save_global"
            elif selected == 3:
                return "no_save"

        elif ch == "BACKSPACE":
            current_input = current_input[:-1]

        elif len(ch) == 1 and selected == 0:
            current_input += ch


SAVE = {"global": {"best_score": 0, "best_streak": 0, "games": 0},
        "players": {}, "session": {"active": False}, "current_profile": None}
CURRENT_PROFILE = None

def scramble(w, difficulty):
    if difficulty == "easy":
        # keep first & last fixed
        if len(w) <= 3:
            return w

        middle = list(w[1:-1])
        for _ in range(10):
            old = "".join(middle)
            random.shuffle(middle)
            if "".join(middle) != old:
                break
        return w[0] + "".join(middle) + w[-1]

    else:
        # strong shuffle
        for _ in range(20):
            s = ''.join(random.sample(w, len(w)))

            # reject weak scrambles
            if s != w:
                same_pos = sum(1 for i in range(len(w)) if w[i] == s[i])

                # ensure at least half letters moved
                if same_pos <= len(w) // 3:
                    return s

        return w[::-1]


def category(word):
    if len(word) <= 5:
        return "Basic"
    elif len(word) <= 7:
        return "Common"
    else:
        return "Advanced"


# ===== BETTER HINT FORMAT =====
def format_hint(word, revealed):
    return " ".join(
        word[i] if revealed[i] else "_"
        for i in range(len(word))
    )


from rich.align import Align

def show_popup(live, message):
    popup = Panel(
        Text(message, justify="center", style="bold yellow"),
        border_style="yellow",
        title="System",
        width=40,
        height=5
    )

    # Clear screen + center
    layout = Layout()
    layout.update(Align.center(popup, vertical="middle"))

    live.update(layout)
    time.sleep(1.2)


def build_ui(difficulty, score, streak, skips, max_skips, sc, hint, meaning, attempts, cat, feedback, current_input, cursor_pos):
    layout = Layout()


    player_text = f"Player: {CURRENT_PROFILE}" if CURRENT_PROFILE else "Player: Casual"

    header = Text(
        f" {player_text} | Mode:{difficulty.upper()} | Score:{score} | Streak:{streak}🔥 | Skips:{skips}/{max_skips} ",
        style="bold cyan"
    )

    body = Text()
    body.append(f"\n🔀 Scrambled: {sc}\n", style="bold yellow")
    body.append(f"\n📂 Category: {cat}\n", style="cyan")
    body.append(f"\n🧩 Hint: {hint}\n", style="white")
    body.append(f"\n💡 Meaning: {meaning}\n", style="dim")
    body.append(f"\n🔁 Attempts: {attempts}\n", style="green")

    # 👉 INPUT FIRST (fixed position)
    body.append("\n")
    display = (
        current_input[:cursor_pos] +
        "│" +
        current_input[cursor_pos:]
    )
    body.append(f"❯ {display}", style="bold green")

    # 👉 FEEDBACK ALWAYS BELOW INPUT
    if feedback:
        if "✔" in feedback:
            body.append(f"\n\n{feedback}", style="bold green")
        elif "✖" in feedback:
            body.append(f"\n\n{feedback}", style="bold red")
        else:
            body.append(f"\n\n{feedback}", style="bold yellow")

    body.append("\n\n")


    layout.split(
        Layout(Panel(header), size=3),
        Layout(name="main"),
    )

    inner = Layout()

    inner.split(
        Layout(name="content"),
        Layout(name="bottom", size=1)
    )

    inner["content"].update(body)

    inner["bottom"].update(
        Align.right(Text("[F2 = Skip | Ctrl+Q = Menu]", style="dim"))
    )

    layout["main"].update(
        Panel(inner)
    )

    return layout


# ===== GAME STATE =====
def start_game(difficulty, profile):
    global CURRENT_PROFILE
    CURRENT_PROFILE = profile
    session = SAVE.get("session", {})

    resume_mode = False

    if session.get("active") and session.get("profile") == profile:

        print("\nResume previous session?")
        print("1. Resume")
        print("2. Fresh Start")

        choice = input("Choose: ").strip()

        if choice == "1":
            resume_mode = True

            score = session["score"]
            streak = session["streak"]
            skips = session["skips"]
            difficulty = session.get("difficulty", difficulty)

        else:
            SAVE["session"] = {"active": False}
            save_data(SAVE)

            score = 0
            streak = 0
    else:
        score = 0
        streak = 0
    if not resume_mode and profile and profile in SAVE["players"]:
        difficulty = SAVE["players"][profile].get("preferred_difficulty", difficulty)

    settings = DIFFICULTY_SETTINGS[difficulty]

    if not resume_mode:
        skips = settings["skips"]
    score_value = settings["score"]
    reveal_step = settings["reveal_step"]

    used = set()
    total_correct = 0
    total_wrong = 0
    total_attempts = 0
    total_skips = 0
    fastest = None
    # Older named-profile saves already counted the game; casual saves did not.
    game_counted = resume_mode and session.get("counted", profile is not None)



    while True:

        pool = list(set(WORDS) - used)
        if difficulty == "easy":
            pool = [w for w in pool if 4 <= len(w) <= 5]

        elif difficulty == "medium":
            pool = [w for w in pool if 4 <= len(w) <= 10]

        elif difficulty == "hard":
            pool = [w for w in pool if len(w) >= 6]
        if not pool:
            used.clear()

            if difficulty == "easy":
                pool = [w for w in WORDS if 4 <= len(w) <= 5]

            elif difficulty == "medium":
                pool = WORDS[:]

            elif difficulty == "hard":
                pool = [w for w in WORDS if len(w) >= 6]

        if not pool and not resume_mode:
            print(f"No words available for {difficulty} mode. Check data/hints.json.")
            return "menu"

        if resume_mode:
            word = session["word"]
        else:
            word = random.choice(pool)
        used.add(word)

        if resume_mode:
            sc = session["scrambled"]
        else:
            sc = scramble(word, difficulty)
        cat = category(word)

        meaning_hint = get_meaning(word)

        if resume_mode:
            attempts = session["attempts"]
        else:
            attempts = 0
        wrong = session.get("wrong", attempts) if resume_mode else 0
        start_time = time.time()

        if resume_mode:
            revealed = session["revealed"]
        else:
            revealed = [False] * len(word)
        hint = format_hint(word, revealed)

        feedback = ""
        feedback_time = 0
        current_input = ""
        cursor_pos = 0

        with keyboard_mode(), Live(refresh_per_second=30, screen=True) as live:

            while True:
                if feedback and time.time() - feedback_time > 1:
                    feedback = ""
                live.update(build_ui(
                    difficulty, score, streak, skips, settings["skips"],
                    sc, hint, meaning_hint,
                    attempts, cat,
                    feedback,
                    current_input,
                    cursor_pos
                ))

                try:
                    if key_available():
                        ch = read_char()
                    else:
                        time.sleep(0.03)
                        continue

                except KeyboardInterrupt:
                    ch = "CTRL_C"

                if ch == "SKIP":
                    if skips > 0:
                        skips -= 1
                        total_skips += 1
                        resume_mode = False
                        feedback = f"⤼ Skipped! Remaining: {skips}"
                        feedback_time = time.time()

                        live.update(build_ui(
                            difficulty,                # level (just keep 0)
                            score,
                            streak,
                            skips,
                            settings["skips"],
                            sc,
                            hint,
                            meaning_hint,
                            attempts,
                            cat,
                            feedback,
                            current_input,
                            cursor_pos
                        ))

                        time.sleep(0.8)
                        break
                    else:
                        feedback = "⤼ No skips left!"
                        feedback_time = time.time()
                    continue

                elif ch in ("CTRL_Q", "CTRL_C"):

                    # 🔥 SAVE SESSION STATE
                    SAVE["session"] = {
                        "active": True,
                        "profile": profile,
                        "word": word,
                        "scrambled": sc,
                        "revealed": revealed,
                        "score": score,
                        "streak": streak,
                        "skips": skips,
                        "attempts": attempts,
                        "wrong": wrong,
                        "counted": True,
                        "difficulty": difficulty
                    }

                    # 🔥 ALSO SAVE STATS (optional but good)
                    update_stats(profile, score, streak, total_attempts, total_correct, total_skips,
                                 count_game=not game_counted)

                    save_data(SAVE)

                    return "menu"

                elif ch == "ENTER":
                    g = current_input.strip()
                    current_input = ""
                    cursor_pos = 0
                    if not g:
                        continue


                    attempts += 1
                    total_attempts += 1

                    if g == word:
                        total_correct += 1
                        t = time.time() - start_time
                        fastest = min(fastest or t, t)

                        feedback = "✔ Correct!"
                        feedback_time = time.time()
                        score += score_value
                        streak += 1

                        SAVE["session"] = {"active": False}
                        save_data(SAVE)

                        resume_mode = False   # ✅ ADD THIS

                        if skips < settings["skips"]:
                            skips += 1
                        live.update(build_ui(
                            difficulty,                # level (just keep 0)
                            score,
                            streak,
                            skips,
                            settings["skips"],
                            sc,
                            hint,
                            meaning_hint,
                            attempts,
                            cat,
                            feedback,
                            current_input,
                            cursor_pos
                        ))

                        time.sleep(0.8)
                        break

                    else:
                        feedback = "✖ Try again"
                        feedback_time = time.time()
                        streak = 0
                        wrong += 1
                        total_wrong += 1

                    if wrong % reveal_step == 0:
                        max_reveal = int(len(word) * 0.6)
                        revealed_count = sum(revealed)

                        if revealed_count < max_reveal:
                            idxs = [i for i, v in enumerate(revealed) if not v]
                            if idxs:
                                i = random.choice(idxs)
                                revealed[i] = True

                        hint = format_hint(word, revealed)
                elif ch == "LEFT":
                    if cursor_pos > 0:
                        cursor_pos -= 1

                elif ch == "RIGHT":
                    if cursor_pos < len(current_input):
                        cursor_pos += 1
                elif ch == "BACKSPACE":
                    if cursor_pos > 0:
                        current_input = (
                            current_input[:cursor_pos-1] +
                            current_input[cursor_pos:]
                        )
                        cursor_pos -= 1

                elif len(ch) == 1 and ch.isprintable():
                    current_input = (
                        current_input[:cursor_pos] +
                        ch +
                        current_input[cursor_pos:]
                    )
                    cursor_pos += 1

    # if round_correct == 0:
    #     print("\nYou failed this level. Retry.")
    #     input("Press Enter → Retry Level...")
    #     continue
