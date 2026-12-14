---
carried-out: 575fbe411779ec81464f388e4fc292bb02ad127b
---

# Epic 1, Story 1, Task 2: GameState model and playfield collision checks

1. Create `src/tetris/state.py` using only Python 3 standard library modules (`dataclasses`) and `tetris.pieces.piece_cells`, under `ADR-1 §Decision: Build the game in Python 3 stdlib and curses with a pure-logic engine`:
   - Define `BOARD_ROWS = 20` and `BOARD_COLS = 10` (`UL-1: Playfield` (Tetris), `DD-1 §v1: Game state`).
   - Define `Board = tuple[tuple[str | None, ...], ...]` and `empty_board() -> Board` returning twenty rows of ten `None` cells (`UL-1: Playfield` (Tetris), `DD-1 §v1: Game state`).
   - Define `@dataclass(frozen=True) class GameState` holding the complete deterministic snapshot (`UL-8: Game state` (Tetris), `DD-1: Game state`):
     - `board: Board`
     - `active_shape: str`
     - `active_rotation: int`
     - `active_row: int`
     - `active_col: int`
     - `next_shape: str`
     - `bag: tuple[str, ...]`
     - `score: int`
     - `lines: int`
     - `level: int`
     - `paused: bool`
     - `game_over: bool`
   - Enforce invariants in `__post_init__`, raising `ValueError` on violation:
     - `len(self.board) == BOARD_ROWS` and every row has length `BOARD_COLS` (`DD-1 §v1: Game state`, `UL-1: Playfield` (Tetris)).
     - `0 <= self.active_rotation < 4` (`DD-1 §v2: Game state`).
     - `self.level >= 1` (`DD-1 §v3: Game state`).
   - Define `is_valid_position(board: Board, shape: str, rotation: int, row: int, col: int) -> bool` returning `True` iff every `(r, c)` in `piece_cells(shape, rotation, row, col)` satisfies `0 <= c < BOARD_COLS`, `0 <= r < BOARD_ROWS`, and `board[r][c] is None` (`BR-1 §Rule, §1, §2: A piece cannot overlap walls, floor, or locked cells`).
2. Create `tests/test_state.py` using `unittest` (`ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`):
   - Verify `empty_board()` has 20 rows of 10 `None` cells (`UL-1: Playfield` (Tetris), `DD-1 §v1: Game state`).
   - Verify `GameState` accepts valid fields and rejects wrong board row/column counts (`DD-1 §v1: Game state`), `active_rotation` outside `0..3` (`DD-1 §v2: Game state`), and `level < 1` (`DD-1 §v3: Game state`).
   - Verify an O-piece at row 0, column 4 shifting left to column 3 is valid on an empty playfield (`BR-1 §1: A piece cannot overlap walls, floor, or locked cells`).
   - Verify an O-piece at row 18, column 0 shifting left to column -1 or down to row 19 is rejected, and overlap with the right wall (column 10) or a locked cell is rejected (`BR-1 §2: A piece cannot overlap walls, floor, or locked cells`).
3. Run `PYTHONPATH=src python3 -m unittest discover -s tests -v` and confirm all tests pass.
