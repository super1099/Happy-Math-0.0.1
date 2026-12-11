# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Happy Math is a beginner's pygame math quiz game made of two files. The user wants the math logic kept in `math.py` and the game/UI kept in `Happy Math beta-0.0.1.py`, with `Happy Math beta-0.0.1.py` importing `math.py`. Keep that split.

## Running

```
python3 "Happy Math beta-0.0.1.py"          # run from this folder
```

- Python 3.14. pygame is installed as **`pygame-ce`**: the regular `pygame` package fails to build a wheel on 3.14. Code still uses `import pygame`.
- There is no test suite or linter.
- `./build_app.sh` packages the game as `dist/Happy Math.app` with PyInstaller (icon: `assets/icon.icns`). PyInstaller must run from outside this folder, or `math.py` shadows stdlib `math` and it crashes; the script handles that. Rebuild after changing `Happy Math beta-0.0.1.py` or `math.py`.
- To check the game without opening a window, run with `SDL_VIDEODRIVER=dummy` and drive `HappyMath` directly: create the instance, call `handle_event()` with synthetic `pygame.KEYDOWN`/`MOUSEBUTTONDOWN` events, call `draw()`, and save `self.screen` with `pygame.image.save`.

## The `math.py` name collision (important)

`math.py` shadows Python's standard-library `math` module (`math` is not a built-in module on this Python), so `import math` anywhere in a process started from this folder loads the local file.
- Do **not** use the `random` module in either file: `random` imports from the stdlib `math` and breaks. `math.py` makes its own randomness with `os.urandom` (`random_number`, `random_choice`). Use those.
- Stdlib `math` functions (`sqrt`, `pi`, etc.) are unavailable. pygame-ce itself has been verified to import and work fine alongside the local `math.py`.
- Renaming the file (e.g. `happy_math.py`) would remove these limits, but only do it if the user agrees, since they asked for `math.py` by name.

## Architecture

- `math.py` is pure logic with no pygame. `make_problem(operation, difficulty)` returns `(question_text, answer)`. Operations are `"+"`, `"-"`, `"x"`, `"÷"`. Difficulties are keys of `DIFFICULTY_MAX` (`easy`/`medium`/`hard`). Problems are built so answers are never negative (subtraction) and always whole (division is generated from a multiplication).
- `Happy Math beta-0.0.1.py` contains a single `HappyMath` class run as a state machine driven by `self.state`: `name → difficulty → operation → question ⇄ feedback → results`, and from `results` back to `difficulty` on "Play again". Every frame runs `handle_event()` → `update()` → `draw()`, and each branches on `state`. `update()` only advances `feedback` to the next question after `FEEDBACK_TIME` ms. "Mix" mode is the operation value `"mix"` and calls `math.make_random_problem`.
- Text uses pygame's default font (`pygame.font.Font(None, ...)`), which cannot draw emoji, so keep on-screen text plain.
