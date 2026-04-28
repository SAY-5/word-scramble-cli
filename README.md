# 🧩 Word Scramble CLI Game

A terminal-based word scramble game built in Python with `progressive hints`, `profiles`, and `persistent stats`.

---

# 🚨 Contributors Start Here (Important)

This section is intentionally at the top so you don’t have to scroll.

## 🎯 What This Project Needs Right Now

High-impact areas:

- fix `state management` issues (`SAVE` vs `load_save()`)
- replace `msvcrt` → make project work on `macOS` and `Linux`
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

- Python 3.x

### Run

```id="u3nz91"
python main.py
```

---

# ⚠️ Platform Limitation

Current input system:

```id="8z1lvd"
msvcrt
```

This means:

- ✅ Windows → works
- ❌ macOS → not supported
- ❌ Linux → not supported

---

## 🎯 Needed Fix

Replace `msvcrt` with a cross-platform solution (e.g. `readchar`).

---

# 🐞 Known Issues

- inconsistent state handling (`SAVE` vs `load_save()`)
- UI tightly coupled with logic
- stats navigation bugs
- difficulty system incomplete
- hint progression inconsistencies
- skip system issues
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
