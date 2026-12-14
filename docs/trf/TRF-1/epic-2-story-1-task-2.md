---
carried-out: d37f52f
---

# Epic 2, Story 1, Task 2: Keyboard input adapter, curses game loop, and CLI entry point

1. Create `src/tetris/cli.py` using only Python 3 standard library modules (`curses`, `random`, `time`, `typing.Callable`), `tetris.engine` (`gravity_interval`, `gravity_tick`, `hard_drop`, `move_left`, `move_right`, `new_game`, `restart`, `rotate_ccw`, `rotate_cw`, `soft_drop`, `toggle_pause`), `tetris.renderer` (`init_colors`, `render`), and `tetris.state` (`GameState`), under `ADR-1 §Decision, §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`:
   - Define `map_key(key: int) -> str | None` mapping each keystroke from `IO-1: Keyboard controls` to its command name (`"left"`, `"right"`, `"soft-drop"`, `"rotate-cw"`, `"rotate-ccw"`, `"hard-drop"`, `"pause"`, `"restart"`, `"quit"`), and returning `None` for `-1` or any unbound keystroke:
     - `curses.KEY_LEFT`, `ord("a")`, `ord("h")` -> `"left"`
     - `curses.KEY_RIGHT`, `ord("d")`, `ord("l")` -> `"right"`
     - `curses.KEY_DOWN`, `ord("s")`, `ord("j")` -> `"soft-drop"`
     - `curses.KEY_UP`, `ord("w")`, `ord("x")`, `ord("k")` -> `"rotate-cw"`
     - `ord("z")` -> `"rotate-ccw"`
     - `ord(" ")` -> `"hard-drop"`
     - `ord("p")` -> `"pause"`
     - `ord("r")` -> `"restart"`
     - `ord("q")` -> `"quit"`
   - Define `apply_command(state: GameState, command: str | None, rng: random.Random | None = None) -> GameState` dispatching `"left"`, `"right"`, `"soft-drop"`, `"rotate-cw"`, `"rotate-ccw"`, `"hard-drop"`, `"pause"`, and `"restart"` to the corresponding pure-logic `tetris.engine` function, and returning `state` unchanged for `None` or unknown commands (`IO-1: Keyboard controls`, `UC-2 §3, §3a, §3a1, §3b, §3b1, §3c, §3c1, §5a1: Play a game of Tetris`).
   - Define `run_loop(stdscr: curses.window, rng: random.Random | None = None, clock: Callable[[], float] = time.monotonic, sleep: Callable[[float], None] = time.sleep) -> GameState` implementing `UC-2 §1, §2, §3, §3a, §3b, §3c, §3d, §4, §4a, §5, §5a: Play a game of Tetris`:
     - Configure non-blocking input (`stdscr.nodelay(True)`), keypad mode (`stdscr.keypad(True)`), hidden cursor (`curses.curs_set(0)` guarded against `curses.error`), and `color_map = init_colors()` (`IO-1: Keyboard controls`, `ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`).
     - Initialize `state = new_game(rng)` and `last_tick = clock()` (`UC-2 §1: Play a game of Tetris`).
     - In each iteration:
       - Call `render(stdscr, state, color_map)` (`UC-2 §2: Play a game of Tetris`).
       - Read `key = stdscr.getch()` and map via `command = map_key(key)` (`IO-1: Keyboard controls`, `UC-2 §3: Play a game of Tetris`).
       - If `command == "quit"`, return `state` (`UC-2 §3d, §3d1, §5a1: Play a game of Tetris`).
       - If `command == "restart"`, set `state = restart(rng)` and `last_tick = clock()` (`UC-2 §3c, §3c1, §5a1: Play a game of Tetris`).
       - Otherwise if `command is not None`, set `state = apply_command(state, command, rng)` (`UC-2 §3, §3a, §3a1, §3b, §3b1: Play a game of Tetris`).
       - When `not state.paused and not state.game_over`, check `now = clock()`: if `now - last_tick >= gravity_interval(state.level)`, advance `state = gravity_tick(state, rng)` and set `last_tick = now` (`UC-2 §4, §4a, §4a1: Play a game of Tetris`, `BR-4 §Rule: Gravity advances the active piece on a level-dependent interval`). While `state.paused` or `state.game_over`, refresh `last_tick = clock()` so gravity remains suspended (`UC-2 §3b1, §5a1: Play a game of Tetris`).
       - Call `sleep(0.016)` (`UC-2 §5: Play a game of Tetris`).
   - Define `main() -> None` invoking `curses.wrapper(run_loop)` so the terminal is restored cleanly on exit or error (`UC-2 §Minimal guarantee, §Success guarantee, §3d1: Play a game of Tetris`).
2. Create `src/tetris/__main__.py` invoking `tetris.cli.main()` under `if __name__ == "__main__":` (`UC-2 §Trigger: Play a game of Tetris`, `ADR-1 §Decision: Build the game in Python 3 stdlib and curses with a pure-logic engine`).
3. Create executable `./tetris` at the repository root (`#!/usr/bin/env python3`, mode `0755`) that adds `<repo>/src` to `sys.path` and calls `tetris.cli.main()` (`UC-2 §Trigger: Play a game of Tetris`, `ADR-1 §Decision: Build the game in Python 3 stdlib and curses with a pure-logic engine`).
4. Create `tests/test_cli.py` using `unittest` (`ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`):
   - Verify `map_key` maps every bound key in `IO-1: Keyboard controls` (`KEY_LEFT`, `a`, `h`, `KEY_RIGHT`, `d`, `l`, `KEY_DOWN`, `s`, `j`, `KEY_UP`, `w`, `x`, `k`, `z`, space, `p`, `r`, `q`) and returns `None` for unbound keys like `m` and `-1` (`IO-1: Keyboard controls`).
   - Verify `apply_command` dispatches movement, rotation, soft drop, hard drop, pause, restart, and ignores `None` (`IO-1: Keyboard controls`, `UC-2 §3, §3a, §3b, §3c: Play a game of Tetris`).
   - Verify `run_loop` with a fake `stdscr`, deterministic `rng`, fake `clock`, and no-op `sleep`: renders frames, processes input commands, advances gravity once `gravity_interval(level)` elapses, suspends gravity while paused, restarts on `r`, and exits cleanly on `q` (`UC-2 §1, §2, §3, §3b, §3c, §3d, §4, §5: Play a game of Tetris`, `BR-4 §Rule: Gravity advances the active piece on a level-dependent interval`).
5. Run `PYTHONPATH=src python3 -m unittest discover -s tests -v` and confirm all tests pass, and verify `./tetris` is executable and `PYTHONPATH=src python3 -c "import tetris, tetris.cli, tetris.__main__"` succeeds.
