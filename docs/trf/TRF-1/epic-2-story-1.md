# Tasks for Epic 2, Story 1: Terminal screen renderer, keyboard input adapter, and CLI entry point

1. **Task 1 (`epic-2-story-1-task-1.md`)**: Implement `src/tetris/renderer.py` (pure frame builder for the bordered 10x20 playfield, 4x4 next-piece preview, score/lines/level/controls sidebar, paused and game-over banners, 44x24 minimum terminal size check, and curses drawing adapter) with unit tests in `tests/test_renderer.py`.
2. **Task 2 (`epic-2-story-1-task-2.md`)**: Implement `src/tetris/cli.py` (keyboard control mapping and non-blocking curses game loop with clean terminal restoration), `src/tetris/__main__.py`, and executable `./tetris` launcher, with unit tests in `tests/test_cli.py`.
