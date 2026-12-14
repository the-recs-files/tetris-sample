from dataclasses import FrozenInstanceError
from pathlib import Path
import sys
import unittest

_SRC = str(Path(__file__).resolve().parent.parent / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from tetris.state import (
    BOARD_COLS,
    BOARD_ROWS,
    Board,
    GameState,
    empty_board,
    is_valid_position,
)


def _valid_state(
    *,
    board: Board | None = None,
    active_shape: str = "T",
    active_rotation: int = 0,
    active_row: int = 0,
    active_col: int = 3,
    next_shape: str = "I",
    bag: tuple[str, ...] = ("O", "S", "Z", "J", "L"),
    score: int = 0,
    lines: int = 0,
    level: int = 1,
    paused: bool = False,
    game_over: bool = False,
) -> GameState:
    return GameState(
        board=empty_board() if board is None else board,
        active_shape=active_shape,
        active_rotation=active_rotation,
        active_row=active_row,
        active_col=active_col,
        next_shape=next_shape,
        bag=bag,
        score=score,
        lines=lines,
        level=level,
        paused=paused,
        game_over=game_over,
    )


def _board_with_locked_cell(row: int, col: int, shape: str = "I") -> Board:
    rows = [list(r) for r in empty_board()]
    rows[row][col] = shape
    return tuple(tuple(r) for r in rows)


class TestState(unittest.TestCase):
    def test_empty_board_has_twenty_rows_of_ten_empty_cells(self) -> None:
        board = empty_board()
        # UL-1: Playfield
        self.assertEqual(
            BOARD_ROWS,
            20,
            "playfield height constant is twenty rows",
        )
        # UL-1: Playfield
        self.assertEqual(
            BOARD_COLS,
            10,
            "playfield width constant is ten columns",
        )
        # DD-1 §v1: Game state
        self.assertEqual(
            len(board),
            20,
            "empty_board returns twenty rows",
        )
        for index, row in enumerate(board):
            # UL-1: Playfield
            self.assertEqual(
                len(row),
                10,
                f"row {index} has ten columns",
            )
            # UL-1: Playfield
            self.assertTrue(
                all(cell is None for cell in row),
                f"row {index} contains only empty None cells",
            )

    def test_game_state_accepts_valid_snapshot_and_is_frozen(self) -> None:
        state = _valid_state()
        # UL-8: Game state
        self.assertEqual(
            state.active_shape,
            "T",
            "GameState stores active_shape",
        )
        # DD-1 §v2: Game state
        self.assertEqual(
            state.active_rotation,
            0,
            "GameState stores active_rotation within 0..3",
        )
        # DD-1 §v3: Game state
        self.assertEqual(
            state.level,
            1,
            "GameState stores level at least 1",
        )
        # ADR-1 §Decision: Build the game in Python 3 stdlib and curses with a pure-logic engine
        with self.assertRaises(
            FrozenInstanceError,
            msg="GameState is immutable",
        ):
            setattr(state, "score", 100)

    def test_game_state_rejects_wrong_board_row_count(self) -> None:
        short_board = empty_board()[:-1]
        tall_board = empty_board() + ((None,) * BOARD_COLS,)
        # DD-1 §v1: Game state
        with self.assertRaises(
            ValueError,
            msg="GameState rejects a board with fewer than twenty rows",
        ):
            _valid_state(board=short_board)
        # DD-1 §v1: Game state
        with self.assertRaises(
            ValueError,
            msg="GameState rejects a board with more than twenty rows",
        ):
            _valid_state(board=tall_board)

    def test_game_state_rejects_wrong_board_column_count(self) -> None:
        narrow_row_board = ((None,) * 9,) + empty_board()[1:]
        wide_row_board = ((None,) * 11,) + empty_board()[1:]
        # UL-1: Playfield
        # DD-1 §v1: Game state
        with self.assertRaises(
            ValueError,
            msg="GameState rejects a board containing a row with fewer than ten columns",
        ):
            _valid_state(board=narrow_row_board)
        # UL-1: Playfield
        # DD-1 §v1: Game state
        with self.assertRaises(
            ValueError,
            msg="GameState rejects a board containing a row with more than ten columns",
        ):
            _valid_state(board=wide_row_board)

    def test_game_state_rejects_active_rotation_outside_zero_to_three(self) -> None:
        # DD-1 §v2: Game state
        with self.assertRaises(
            ValueError,
            msg="GameState rejects negative active_rotation",
        ):
            _valid_state(active_rotation=-1)
        # DD-1 §v2: Game state
        with self.assertRaises(
            ValueError,
            msg="GameState rejects active_rotation equal to 4",
        ):
            _valid_state(active_rotation=4)

    def test_game_state_rejects_level_below_one(self) -> None:
        # DD-1 §v3: Game state
        with self.assertRaises(
            ValueError,
            msg="GameState rejects level 0",
        ):
            _valid_state(level=0)
        # DD-1 §v3: Game state
        with self.assertRaises(
            ValueError,
            msg="GameState rejects negative level",
        ):
            _valid_state(level=-1)

    def test_o_piece_shifting_left_on_empty_playfield_is_valid(self) -> None:
        board = empty_board()
        # BR-1 §1: A piece cannot overlap walls, floor, or locked cells
        self.assertTrue(
            is_valid_position(board, "O", 0, 0, 4),
            "O piece at row 0, column 4 is valid on an empty playfield",
        )
        # BR-1 §1: A piece cannot overlap walls, floor, or locked cells
        self.assertTrue(
            is_valid_position(board, "O", 0, 0, 3),
            "O piece shifted left to row 0, column 3 is valid on an empty playfield",
        )

    def test_o_piece_crossing_left_wall_or_floor_is_rejected(self) -> None:
        board = empty_board()
        # BR-1 §Rule: A piece cannot overlap walls, floor, or locked cells
        self.assertTrue(
            is_valid_position(board, "O", 0, 18, 0),
            "O piece at row 18, column 0 rests inside the bottom-left corner",
        )
        # BR-1 §2: A piece cannot overlap walls, floor, or locked cells
        self.assertFalse(
            is_valid_position(board, "O", 0, 18, -1),
            "O piece shifted left to column -1 crosses the left wall and is rejected",
        )
        # BR-1 §2: A piece cannot overlap walls, floor, or locked cells
        self.assertFalse(
            is_valid_position(board, "O", 0, 19, 0),
            "O piece shifted down to row 19 reaches row 20 and is rejected",
        )

    def test_piece_crossing_right_wall_above_top_or_overlapping_locked_cell_is_rejected(
        self,
    ) -> None:
        board = empty_board()
        # BR-1 §2: A piece cannot overlap walls, floor, or locked cells
        self.assertFalse(
            is_valid_position(board, "O", 0, 0, 9),
            "O piece at column 9 reaches column 10 and is rejected",
        )
        # BR-1 §Rule: A piece cannot overlap walls, floor, or locked cells
        self.assertFalse(
            is_valid_position(board, "O", 0, -1, 4),
            "O piece at row -1 leaves rows 0..19 and is rejected",
        )
        locked_board = _board_with_locked_cell(1, 4)
        # BR-1 §2: A piece cannot overlap walls, floor, or locked cells
        self.assertFalse(
            is_valid_position(locked_board, "O", 0, 0, 4),
            "O piece overlapping a locked cell at (1, 4) is rejected",
        )


if __name__ == "__main__":
    unittest.main()
