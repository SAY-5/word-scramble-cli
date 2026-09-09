# 🧩 Word Scramble CLI Game

A terminal-based word scramble game built in Python with `progressive hints`, `profiles`, and `persistent stats`.

---

# 🚨 Contributors Start Here (Important)

This section is intentionally at the top so you don’t have to scroll.

## 🎯 What This Project Needs Right Now

High-impact areas:

- improve save-file validation and recovery
- broaden terminal compatibility testing
- separate `UI` from `game logic`
- improve `hint progression system`
- implement real `difficulty logic`

---

## 🧩 Good First Contributions

If you want something simple:

- fix UI spacing / readability
- handle empty stats edge cases
- improve hint display formatting
- small bug fixes

---

## 🤝 Contribution Expectations (Important)

I am specifically looking for:

- **human-level reasoning and explanations**
- clear and understandable code
- simple solutions over complex ones

If you submit a PR, please:

- explain _what you changed_
- explain _why you changed it_
- keep changes focused and readable

---

## 🧠 Maintainer Direction (Very Important)

This project was initially built with heavy AI assistance.

Now the direction has changed:

> I am actively trying to move away from blind AI-driven development and toward **real understanding and human guidance**.

### What this means:

- I prefer **thoughtful human contributions**
- I value **clear explanations over fast fixes**
- I want to **learn through real collaboration**

AI usage is not banned, but:

> ❌ blind copy-paste solutions are not useful
> ✅ explained, well-understood contributions are highly valued

---

# 🚀 Overview

This is a **terminal-first word puzzle game** focused on:

- fast keyboard interaction
- hint-driven gameplay
- persistent player progression

It evolved from a simple idea into a **state-driven CLI application**.

---

# 🎮 Features

## 🧠 Core Gameplay

- scrambled word guessing
- terminal interaction (no GUI)
- immediate feedback

---

## 💡 Hint System (`core mechanic`)

- words come from `data/hints.json`
- each word has a custom hint
- progressive reveal system
- cleaned dataset (no inappropriate content)

---

## 🎯 Difficulty System

- `easy`, `medium`, `hard`

Intended to affect:

- attempts
- hint reveal speed
- scoring

⚠️ Not fully implemented yet

---

## 👤 Profile System

- multiple profiles
- optional `casual mode`
- tracks:
  - best score
  - streak
  - games
  - accuracy

---

## 💾 Save System

- stored in `data/save.json`
- contains:
  - global stats
  - player stats
  - current profile

---

## 📊 Stats System

- global stats
- per-player stats
- accuracy calculation
- session tracking

---

## 🧭 Terminal UI

- arrow key navigation
- highlighted selections
- built using `rich`
- multiple screens:
  - menu
  - stats
  - profiles
  - difficulty

---

# 🗂️ Project Structure

```id="c9w4u1"
word-game/
│
├── main.py              # entry point
│
├── game/
│   ├── core.py         # game logic + state
│   ├── menu.py         # UI + input handling
│   ├── stats.py        # stats processing
│   └── __init__.py
│
├── data/
│   └── hints.json      # word → hint mapping
```

---

# ⚙️ Running the Project

### Requirements

- Python 3.12 (tested)
- An interactive terminal on Windows, macOS, or Linux

Install the UI dependency:

```sh
python -m pip install -r requirements.txt
```

### Run

```id="u3nz91"
python main.py
```

---

# Keyboard support

`game/keyboard.py` translates Windows console keys and POSIX terminal sequences into
the same actions. Use arrows to navigate, Enter to select, F2 to skip a word, and
Ctrl+Q or Ctrl+C to return or exit. Profile names accept printable Unicode text.
On macOS and Linux, terminal input settings are restored when a screen closes,
including when an exception occurs.

Windows uses the standard-library `msvcrt` module only on Windows. macOS and Linux
use `termios` and `select`; no additional keyboard dependency is required. Windows
key decoding is covered with a simulated console; real Windows terminal testing
remains welcome.

## Startup and profile repairs

Application imports no longer read or rewrite save files. `main()` loads data once
with `initialize_game()`, which updates the shared `SAVE` dictionary in place. Menus,
profiles, gameplay, and stats therefore see the same state. Creating a profile with
an existing name keeps that player's scores; deleting the active profile also clears
its resumable session. Skipping a resumed word advances to the next word.

Saves are serialized to a temporary file in the same directory, flushed, and
atomically replaced. Failed serialization or replacement preserves the previous
save. Malformed JSON and invalid statistics/session shapes are copied byte for
byte to a `save.corrupt-*.json` recovery file before starting with fresh state.
The recovery path is printed at startup; keep that copy when repairing or restoring
old statistics. Permission or backup failures stop loading instead of silently
discarding data. Concurrent game processes are not coordinated; the last successful
writer wins.

Resuming preserves the saved difficulty and wrong-answer hint cadence. Each
resumable game is counted once, while attempts and correct answers from later play
are added only once. Casual games record their statistics globally. Older named
profile sessions are treated as already counted, matching their previous save
behavior; older casual sessions are counted on their next save.

Run the regression tests with:

```sh
python -m unittest discover -s tests -v
```

Tests use temporary synthetic saves. The POSIX smoke test copies only Python source
into a temporary directory, creates its own word data, then exercises profile setup,
gameplay, saving, and exit through a pseudo-terminal.

---

# 🐞 Known Issues

- UI tightly coupled with logic
- difficulty affects word length, scramble, score, skips, and hint cadence; attempts remain unlimited
- UI readability problems

---

# 🧩 Design Direction

The project is moving toward:

> `hints.json` as the single source of truth

Meaning:

- no separate word list
- every word has a hint
- simpler system design

---

# 🧠 My Story (Why This Repo Exists)

This project was built while I was learning.

- I did not start with strong Python knowledge
- I used tools and guidance to build features
- I focused more on “making it work” than “understanding deeply”

Now I want to change that.

---

## 🎯 Current Goal

> Turn this into a **real, understandable, maintainable project**

That means:

- slowing down development
- learning properly
- improving the system step-by-step

---

## ⚠️ Honest Note

I am **not an experienced Python developer yet**.

So my role here is:

- maintaining the project
- defining direction
- reviewing contributions
- learning from contributors

---

# 🤝 Why You Might Want to Contribute

- small and understandable codebase
- real refactoring experience
- clear problems to solve
- meaningful impact on project direction

---

# 🧩 How to Contribute

1. Fork the repository
2. Create a branch
3. Make a focused change
4. Open a pull request

---

# ⚠️ Guidelines

- keep PRs small
- explain your reasoning
- prefer clarity over cleverness
- avoid over-engineering

---

# ⭐ Support

- star the repo
- share it
- contribute

---

# 📌 Status

- 🚧 in development
- 🧪 experimental
- 🤝 open for contributors
