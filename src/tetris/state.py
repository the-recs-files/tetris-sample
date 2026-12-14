# ADR-1 §Decision: Build the game in Python 3 stdlib and curses with a pure-logic engine
from dataclasses import dataclass

from tetris.pieces import piece_cells

# UL-1: Playfield
# DD-1 §v1: Game state
BOARD_ROWS: int = 20
BOARD_COLS: int = 10

# UL-1: Playfield
# DD-1 §v1: Game state
Board = tuple[tuple[str | None, ...], ...]


# UL-1: Playfield
# DD-1 §v1: Game state
def empty_board() -> Board:
    return tuple(tuple(None for _ in range(BOARD_COLS)) for _ in range(BOARD_ROWS))


# UL-8: Game state
# DD-1: Game state
@dataclass(frozen=True)
class GameState:
    board: Board
    active_shape: str
    active_rotation: int
    active_row: int
    active_col: int
    next_shape: str
    bag: tuple[str, ...]
    score: int
    lines: int
    level: int
    paused: bool
    game_over: bool

    def __post_init__(self) -> None:
        # DD-1 §v1: Game state
        # UL-1: Playfield
        if len(self.board) != BOARD_ROWS or any(
            len(row) != BOARD_COLS for row in self.board
        ):
            raise ValueError(
                f"board must have {BOARD_ROWS} rows of {BOARD_COLS} columns"
            )
        # DD-1 §v2: Game state
        if not (0 <= self.active_rotation < 4):
            raise ValueError("active_rotation must be between 0 and 3")
        # DD-1 §v3: Game state
        if self.level < 1:
            raise ValueError("level must be at least 1")


# BR-1 §Rule, §1, §2: A piece cannot overlap walls, floor, or locked cells
def is_valid_position(
    board: Board,
    shape: str,
    rotation: int,
    row: int,
    col: int,
) -> bool:
    for r, c in piece_cells(shape, rotation, row, col):
        if not (0 <= c < BOARD_COLS and 0 <= r < BOARD_ROWS):
            return False
        if board[r][c] is not None:
            return False
    return True
