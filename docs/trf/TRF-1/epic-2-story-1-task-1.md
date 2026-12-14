---
carried-out: 2e0b63a
---

# Epic 2, Story 1, Task 1: Terminal screen renderer

1. Create `src/tetris/renderer.py` using only Python 3 standard library modules (`curses`), `tetris.pieces` (`ROTATIONS`, `piece_cells`), and `tetris.state` (`BOARD_COLS`, `BOARD_ROWS`, `GameState`), under `ADR-1 §Decision, §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`:
   - Define constants matching `UI-1 §1, §2, §3: The terminal screen during a Tetris session`:
     - `MIN_COLS = 44` and `MIN_ROWS = 24` (`UI-1 §3: The terminal screen during a Tetris session`).
     - `TOO_SMALL_MESSAGE = "Terminal too small: need at least 44x24"` (`UI-1 §3: The terminal screen during a Tetris session`).
     - `PAUSED_MESSAGE = "PAUSED - Press P to resume"` (`UI-1 §1: The terminal screen during a Tetris session`).
     - `GAME_OVER_MESSAGE = "GAME OVER - Press R to restart or Q to quit"` (`UI-1 §2: The terminal screen during a Tetris session`).
   - Define `build_frame(state: GameState, rows: int, cols: int) -> list[str]` as a pure function rendering the terminal screen lines from `state` (`UI-1 §1, §2, §3: The terminal screen during a Tetris session`, `ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`):
     - If `cols < MIN_COLS` or `rows < MIN_ROWS`, return `[TOO_SMALL_MESSAGE]` (`UI-1 §3: The terminal screen during a Tetris session`).
     - Overlay the active piece (`piece_cells(state.active_shape, state.active_rotation, state.active_row, state.active_col)`) onto a copy of `state.board` (for in-bounds cells) and format the 10x20 playfield with `+--------------------+` top/bottom borders and `|` side borders, rendering occupied cells as `[]` and empty cells as `. ` (`UI-1: The terminal screen during a Tetris session`, `UL-1: Playfield` (Tetris), `UL-3: Active piece` (Tetris)).
     - Build the right sidebar (separated by two spaces from the playfield) showing:
       - `NEXT` followed by a 4x4 grid of `ROTATIONS[state.next_shape][0]` (`[]` for block, `  ` for empty) (`UI-1: The terminal screen during a Tetris session`, `UL-2: Tetromino` (Tetris)).
       - `SCORE: {state.score}`, `LINES: {state.lines}`, `LEVEL: {state.level}` (`UI-1: The terminal screen during a Tetris session`).
       - Control legend listing the bindings from `IO-1: Keyboard controls` (left/right, soft drop, rotate CW/CCW, hard drop, pause, restart, quit) (`UI-1: The terminal screen during a Tetris session`, `IO-1: Keyboard controls`).
     - Append `PAUSED_MESSAGE` when `state.paused` is `True` (`UI-1 §1: The terminal screen during a Tetris session`), or `GAME_OVER_MESSAGE` when `state.game_over` is `True` (`UI-1 §2: The terminal screen during a Tetris session`).
   - Define `init_colors() -> dict[str, int]` initializing curses color pairs for the seven tetromino shapes when `curses.has_colors()` is true (falling back cleanly to `{}` otherwise) (`ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`).
   - Define `render(stdscr: curses.window, state: GameState, color_map: dict[str, int] | None = None) -> None` that reads `rows, cols = stdscr.getmaxyx()`, erases the screen, writes `build_frame(state, rows, cols)` safely (ignoring `curses.error` on edge writes), applies shape color attributes to occupied playfield/next-piece cells when `color_map` is provided and terminal is large enough, and calls `stdscr.refresh()` (`UI-1 §1, §2, §3: The terminal screen during a Tetris session`, `UC-2 §2: Play a game of Tetris`).
2. Create `tests/test_renderer.py` using `unittest` (`ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`):
   - Verify `build_frame` on a 44x24 terminal renders the `+--------------------+` top/bottom borders, 20 playfield rows with locked cells and active piece as `[]`, `NEXT` with the 4x4 preview, `SCORE:`, `LINES:`, `LEVEL:`, and control legend (`UI-1: The terminal screen during a Tetris session`, `IO-1: Keyboard controls`).
   - Verify `build_frame` includes `PAUSED - Press P to resume` when `state.paused` is `True` (`UI-1 §1: The terminal screen during a Tetris session`).
   - Verify `build_frame` includes `GAME OVER - Press R to restart or Q to quit` when `state.game_over` is `True` (`UI-1 §2: The terminal screen during a Tetris session`).
   - Verify `build_frame` returns `Terminal too small: need at least 44x24` when `cols < 44` or `rows < 24` (`UI-1 §3: The terminal screen during a Tetris session`).
   - Verify `render` writes frame lines and calls `refresh()` on a fake `stdscr` object without requiring a live TTY (`UC-2 §2: Play a game of Tetris`, `ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`).
3. Run `PYTHONPATH=src python3 -m unittest discover -s tests -v` and confirm all tests pass.
