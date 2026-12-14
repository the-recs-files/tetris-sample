# Epics for TRF-1

Reification of `TRF-1: Minimum viable command-line Tetris game` in Python 3 under `src/tetris/` and `tests/`.

## Epic 1: Pure-logic Tetris engine and deterministic unit test suite

Build the zero-dependency Python 3 pure-logic engine (`src/tetris/pieces.py`, `src/tetris/state.py`, `src/tetris/engine.py`) and its deterministic `unittest` suite (`tests/`), transforming `UL-8: Game state` (Tetris) without terminal I/O.

- **Records reified**:
  - `ADR-1 §Decision, §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`
  - `DD-1 §v1, §v2, §v3: Game state`
  - `BR-1 §Rule, §1, §2: A piece cannot overlap walls, floor, or locked cells`
  - `BR-2 §Rule, §1, §2: Pieces are drawn from a shuffled seven-bag of standard tetrominoes`
  - `BR-3 §Rule, §1, §2: Movement shifts one cell and rotation applies wall kicks`
  - `BR-4 §Rule, §1, §2: Gravity advances the active piece on a level-dependent interval`
  - `BR-5 §Rule, §1, §2: A piece that cannot descend locks, clears filled rows, and awards points`
  - `BR-6 §Rule, §1, §2: A session ends in top-out when a newly spawned piece overlaps locked blocks`
  - `UC-1 §1, §2, §3, §4, §4a, §4a1: Lock active piece and clear completed lines`
  - `UC-2 §1, §3, §3a, §3a1, §3b, §3b1, §3c, §3c1, §4, §4a, §4a1, §5a: Play a game of Tetris`
  - `UL-1: Playfield` (Tetris), `UL-2: Tetromino` (Tetris), `UL-3: Active piece` (Tetris), `UL-4: Bag` (Tetris), `UL-5: Line clear` (Tetris), `UL-6: Gravity tick` (Tetris), `UL-7: Top-out` (Tetris), `UL-8: Game state` (Tetris)
- **Reification checks**:
  - `PYTHONPATH=src python3 -m unittest discover -s tests -v` passes all pure-logic tests deterministically without requiring a TTY.
  - All modules under `src/tetris/` import only Python 3 standard library modules.

## Epic 2: Curses terminal UI, keyboard input loop, and CLI entry point

Build the thin curses terminal rendering and non-blocking keyboard input adapter (`src/tetris/renderer.py`, `src/tetris/cli.py`, `src/tetris/__main__.py`, and executable `./tetris` launcher) and its unit tests (`tests/test_renderer.py`, `tests/test_cli.py`).

- **Records reified**:
  - `ADR-1 §Decision, §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`
  - `IO-1: Keyboard controls`
  - `UI-1 §1, §2, §3: The terminal screen during a Tetris session`
  - `UC-2 §2, §3, §3a, §3b, §3c, §3d, §4, §5, §5a, §Minimal guarantee, §Success guarantee: Play a game of Tetris`
- **Reification checks**:
  - `PYTHONPATH=src python3 -m unittest discover -s tests -v` passes all engine, renderer, and input-mapping tests.
  - `PYTHONPATH=src python3 -m tetris` and `./tetris` invoke `tetris.cli.main` inside `curses.wrapper` so the terminal is always restored cleanly on exit or exception.
