from pathlib import Path
import random
import sys
import unittest

_SRC = str(Path(__file__).resolve().parent.parent / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from tetris.engine import (
    WALL_KICK_OFFSETS,
    move_left,
    move_right,
    new_game,
    restart,
    rotate_ccw,
    rotate_cw,
    soft_drop,
    toggle_pause,
)
from tetris.pieces import SHAPES, piece_cells, spawn_position
from tetris.state import Board, GameState, empty_board, is_valid_position


def _make_state(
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


def _board_with_locked_cells(
    cells: list[tuple[int, int]],
    shape: str = "J",
) -> Board:
    rows = [list(r) for r in empty_board()]
    for r, c in cells:
        rows[r][c] = shape
    return tuple(tuple(r) for r in rows)


class TestEngineMovement(unittest.TestCase):
    def test_wall_kick_offsets_match_rule(self) -> None:
        # BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            WALL_KICK_OFFSETS,
            (0, -1, 1, -2, 2),
            "WALL_KICK_OFFSETS tests horizontal kick offsets 0, -1, +1, -2, +2",
        )

    def test_new_game_initializes_empty_playfield_and_seven_bag(self) -> None:
        state = new_game(random.Random(42))
        # UC-2 §1: Play a game of Tetris
        # DD-1 §v1: Game state
        self.assertEqual(
            state.board,
            empty_board(),
            "new_game starts with an empty 10x20 playfield",
        )
        # UC-2 §1: Play a game of Tetris
        self.assertEqual(state.score, 0, "new_game starts with score 0")
        # UC-2 §1: Play a game of Tetris
        self.assertEqual(state.lines, 0, "new_game starts with 0 cleared lines")
        # DD-1 §v3: Game state
        self.assertEqual(state.level, 1, "new_game starts at level 1")
        # UC-2 §1: Play a game of Tetris
        self.assertFalse(state.paused, "new_game starts unpaused")
        # UC-2 §1: Play a game of Tetris
        self.assertFalse(state.game_over, "new_game starts not game over")
        # DD-1 §v2: Game state
        self.assertEqual(
            state.active_rotation,
            0,
            "new_game spawns active piece at rotation 0",
        )
        # UC-2 §1: Play a game of Tetris
        self.assertEqual(
            (state.active_row, state.active_col),
            spawn_position(state.active_shape),
            "new_game spawns active piece at top-center spawn coordinates",
        )
        # BR-2 §1: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertIsInstance(
            state.bag,
            tuple,
            "new_game stores remaining bag as an immutable tuple",
        )
        # BR-2 §1: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertEqual(
            len(state.bag),
            5,
            "new_game leaves five shapes in the bag after drawing active and next",
        )
        drawn_and_remaining = [state.active_shape, state.next_shape, *state.bag]
        # BR-2 §1: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertEqual(
            set(drawn_and_remaining),
            set(SHAPES),
            "active_shape, next_shape, and bag contain all seven distinct tetrominoes",
        )
        # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
        self.assertEqual(
            new_game(random.Random(42)),
            state,
            "new_game with the same seeded RNG produces identical initial state",
        )

    def test_move_left_and_move_right_shift_one_column(self) -> None:
        state = _make_state(active_shape="O", active_row=0, active_col=4)
        left_state = move_left(state)
        # BR-1 §1: A piece cannot overlap walls, floor, or locked cells
        # BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            left_state.active_col,
            3,
            "move_left shifts active_col left by one column",
        )
        right_state = move_right(state)
        # BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            right_state.active_col,
            5,
            "move_right shifts active_col right by one column",
        )

    def test_move_left_and_move_right_reject_wall_and_locked_cell_collisions(
        self,
    ) -> None:
        at_left_wall = _make_state(active_shape="O", active_row=18, active_col=0)
        # BR-1 §2: A piece cannot overlap walls, floor, or locked cells
        self.assertEqual(
            move_left(at_left_wall),
            at_left_wall,
            "move_left rejects crossing the left wall",
        )

        at_right_wall = _make_state(active_shape="O", active_row=0, active_col=8)
        # BR-1 §2: A piece cannot overlap walls, floor, or locked cells
        self.assertEqual(
            move_right(at_right_wall),
            at_right_wall,
            "move_right rejects crossing the right wall",
        )

        locked_board = _board_with_locked_cells([(5, 3), (5, 6)])
        between_locked = _make_state(
            board=locked_board,
            active_shape="O",
            active_row=5,
            active_col=4,
        )
        # BR-1 §2: A piece cannot overlap walls, floor, or locked cells
        self.assertEqual(
            move_left(between_locked),
            between_locked,
            "move_left rejects overlapping a locked cell",
        )
        # BR-1 §2: A piece cannot overlap walls, floor, or locked cells
        self.assertEqual(
            move_right(between_locked),
            between_locked,
            "move_right rejects overlapping a locked cell",
        )

    def test_soft_drop_moves_down_and_awards_one_point_when_valid(self) -> None:
        state = _make_state(active_shape="O", active_row=0, active_col=4, score=10)
        dropped = soft_drop(state)
        # BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            dropped.active_row,
            1,
            "soft_drop moves active piece down by one row",
        )
        # IO-1: Keyboard controls
        self.assertEqual(
            dropped.score,
            11,
            "soft_drop awards one point when the piece descends",
        )

    def test_soft_drop_leaves_position_and_score_unchanged_when_blocked(self) -> None:
        at_floor = _make_state(active_shape="O", active_row=18, active_col=0, score=25)
        # BR-1 §2: A piece cannot overlap walls, floor, or locked cells
        # IO-1: Keyboard controls
        self.assertEqual(
            soft_drop(at_floor),
            at_floor,
            "soft_drop leaves position and score unchanged at the floor",
        )

        locked_below = _make_state(
            board=_board_with_locked_cells([(7, 4)]),
            active_shape="O",
            active_row=5,
            active_col=4,
            score=25,
        )
        # BR-1 §2: A piece cannot overlap walls, floor, or locked cells
        # IO-1: Keyboard controls
        self.assertEqual(
            soft_drop(locked_below),
            locked_below,
            "soft_drop leaves position and score unchanged when blocked by a locked cell",
        )

    def test_rotate_cw_applies_negative_wall_kick_for_vertical_i_against_right_wall(
        self,
    ) -> None:
        state = _make_state(
            active_shape="I",
            active_rotation=1,
            active_row=5,
            active_col=7,
        )
        # BR-3 §1: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            {c for _, c in piece_cells("I", 1, 5, 7)},
            {9},
            "vertical I-piece starts flush against the right wall at column 9",
        )
        rotated = rotate_cw(state)
        # BR-3 §1: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            rotated.active_rotation,
            2,
            "rotate_cw advances I-piece orientation from 1 to 2",
        )
        # BR-3 §1: Movement shifts one cell and rotation applies wall kicks
        self.assertLess(
            rotated.active_col,
            state.active_col,
            "rotate_cw applies a negative horizontal wall kick to fit inside column 9",
        )
        # BR-1 §Rule: A piece cannot overlap walls, floor, or locked cells
        self.assertTrue(
            is_valid_position(
                rotated.board,
                rotated.active_shape,
                rotated.active_rotation,
                rotated.active_row,
                rotated.active_col,
            ),
            "rotated I-piece occupies a valid position inside the playfield",
        )

    def test_rotate_ccw_wraps_orientation_from_zero_to_three_with_wall_kick(
        self,
    ) -> None:
        open_state = _make_state(
            active_shape="T",
            active_rotation=0,
            active_row=5,
            active_col=3,
        )
        wrapped = rotate_ccw(open_state)
        # DD-1 §v2: Game state
        # BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            wrapped.active_rotation,
            3,
            "rotate_ccw wraps orientation 0 to 3",
        )
        # BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            wrapped.active_col,
            3,
            "rotate_ccw keeps column unchanged when offset 0 is valid",
        )

        kicked_state = _make_state(
            board=_board_with_locked_cells([(7, 4)]),
            active_shape="T",
            active_rotation=0,
            active_row=5,
            active_col=3,
        )
        kicked = rotate_ccw(kicked_state)
        # BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            kicked.active_rotation,
            3,
            "rotate_ccw wraps orientation 0 to 3 via wall kick when offset 0 is blocked",
        )
        # BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            kicked.active_col,
            2,
            "rotate_ccw selects first valid horizontal wall kick offset (-1)",
        )

    def test_rotate_cw_leaves_surrounded_t_piece_unchanged(self) -> None:
        locked_cells = [(7, c) for c in range(10)]
        state = _make_state(
            board=_board_with_locked_cells(locked_cells),
            active_shape="T",
            active_rotation=0,
            active_row=5,
            active_col=4,
        )
        rotated = rotate_cw(state)
        # BR-3 §2: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            rotated,
            state,
            "rotate_cw leaves T-piece position and orientation unchanged when every kick fails",
        )

    def test_toggle_pause_suspends_movement_and_resumes_when_toggled_again(
        self,
    ) -> None:
        state = _make_state(active_shape="T", active_row=4, active_col=4, score=5)
        paused = toggle_pause(state)
        # UC-2 §3b1: Play a game of Tetris
        # IO-1: Keyboard controls
        self.assertTrue(paused.paused, "toggle_pause sets paused to True")
        # UC-2 §3b1: Play a game of Tetris
        self.assertEqual(
            move_left(paused),
            paused,
            "move_left is a no-op while paused",
        )
        # UC-2 §3b1: Play a game of Tetris
        self.assertEqual(
            move_right(paused),
            paused,
            "move_right is a no-op while paused",
        )
        # UC-2 §3b1: Play a game of Tetris
        self.assertEqual(
            soft_drop(paused),
            paused,
            "soft_drop is a no-op while paused",
        )
        # UC-2 §3b1: Play a game of Tetris
        self.assertEqual(
            rotate_cw(paused),
            paused,
            "rotate_cw is a no-op while paused",
        )
        # UC-2 §3b1: Play a game of Tetris
        self.assertEqual(
            rotate_ccw(paused),
            paused,
            "rotate_ccw is a no-op while paused",
        )

        resumed = toggle_pause(paused)
        # UC-2 §3b1: Play a game of Tetris
        self.assertFalse(resumed.paused, "toggle_pause clears paused on resume")
        # BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            move_left(resumed).active_col,
            3,
            "movement works again after resuming from pause",
        )

    def test_game_over_blocks_controls_and_toggle_pause_while_restart_resets(
        self,
    ) -> None:
        over = _make_state(
            active_shape="T",
            active_row=4,
            active_col=4,
            score=500,
            lines=4,
            level=2,
            paused=False,
            game_over=True,
        )
        # UC-2 §5a1: Play a game of Tetris
        # IO-1: Keyboard controls
        self.assertEqual(
            toggle_pause(over),
            over,
            "toggle_pause does nothing when game_over is True",
        )
        # UC-2 §5a1: Play a game of Tetris
        self.assertEqual(
            move_left(over),
            over,
            "move_left does nothing when game_over is True",
        )
        # UC-2 §5a1: Play a game of Tetris
        self.assertEqual(
            move_right(over),
            over,
            "move_right does nothing when game_over is True",
        )
        # UC-2 §5a1: Play a game of Tetris
        self.assertEqual(
            soft_drop(over),
            over,
            "soft_drop does nothing when game_over is True",
        )
        # UC-2 §5a1: Play a game of Tetris
        self.assertEqual(
            rotate_cw(over),
            over,
            "rotate_cw does nothing when game_over is True",
        )
        # UC-2 §5a1: Play a game of Tetris
        self.assertEqual(
            rotate_ccw(over),
            over,
            "rotate_ccw does nothing when game_over is True",
        )

        fresh = restart(random.Random(7))
        # UC-2 §3c1: Play a game of Tetris
        # IO-1: Keyboard controls
        self.assertEqual(
            fresh,
            new_game(random.Random(7)),
            "restart returns a fresh initial game state",
        )


if __name__ == "__main__":
    unittest.main()
