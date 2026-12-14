# Epic 2: Curses terminal UI, keyboard input loop, and CLI entry point

## Story 1: Terminal screen renderer, keyboard input adapter, and CLI entry point

- **Stakeholder**: Player (launching the command-line Tetris game, viewing the playfield, next piece, score, and status banners clearly, and controlling the session with responsive keyboard input and clean terminal restoration).
- **Records reified**:
  - `ADR-1 §Decision, §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`
  - `IO-1: Keyboard controls`
  - `UI-1 §1, §2, §3: The terminal screen during a Tetris session`
  - `UC-2 §2, §3, §3a, §3b, §3c, §3d, §4, §5, §5a, §Minimal guarantee, §Success guarantee: Play a game of Tetris`
- **Reification checks**:
  - `PYTHONPATH=src python3 -m unittest discover -s tests -v` passes all engine, renderer, and input-mapping tests without requiring a live TTY.
  - `PYTHONPATH=src python3 -c "import tetris, tetris.renderer, tetris.cli"` succeeds with zero external dependencies, and `./tetris` is executable.
