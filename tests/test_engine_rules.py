from pathlib import Path
import random
import sys
import unittest

_SRC = str(Path(__file__).resolve().parent.parent / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from tetris.engine import (
    LINE_CLEAR_POINTS,
    gravity_interval,
    gravity_tick,
    hard_drop,
    lock_and_clear,
)
from tetris.pieces import SHAPES, spawn_position
from tetris.state import BOARD_COLS, BOARD_ROWS, Board, GameState, empty_board


def _make_state(
    *,
    board: Board | None = None,
    active_shape: str = "O",
    active_rotation: int = 0,
    active_row: int = 0,
    active_col: int = 4,
    next_shape: str = "T",
    bag: tuple[str, ...] = ("I", "S", "Z", "J", "L"),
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


def _board_with_cells(
    cells: list[tuple[int, int, str]],
) -> Board:
    rows = [list(r) for r in empty_board()]
    for r, c, shape in cells:
        rows[r][c] = shape
    return tuple(tuple(r) for r in rows)


class TestEngineRules(unittest.TestCase):
    def test_gravity_interval_by_level_and_floor_clamp(self) -> None:
        # BR-4 §1: Gravity advances the active piece on a level-dependent interval
        self.assertAlmostEqual(
            gravity_interval(1),
            0.80,
            places=9,
            msg="gravity_interval returns 0.80 seconds at level 1",
        )
        # BR-4 §2: Gravity advances the active piece on a level-dependent interval
        self.assertAlmostEqual(
            gravity_interval(2),
            0.73,
            places=9,
            msg="gravity_interval returns 0.73 seconds at level 2",
        )
        # BR-4 §Rule: Gravity advances the active piece on a level-dependent interval
        self.assertAlmostEqual(
            gravity_interval(11),
            0.10,
            places=9,
            msg="gravity_interval reaches 0.10 seconds at level 11",
        )
        # BR-4 §Rule: Gravity advances the active piece on a level-dependent interval
        self.assertAlmostEqual(
            gravity_interval(20),
            0.10,
            places=9,
            msg="gravity_interval clamps at 0.10 seconds for high levels",
        )

    def test_line_clear_points_table_matches_rule(self) -> None:
        # BR-5 §Rule: A piece that cannot descend locks, clears filled rows, and awards points
        self.assertEqual(
            LINE_CLEAR_POINTS,
            {0: 0, 1: 100, 2: 300, 3: 500, 4: 800},
            "LINE_CLEAR_POINTS maps 0..4 cleared rows to 0, 100, 300, 500, 800",
        )

    def test_lock_and_clear_two_rows_at_level_two_shifts_board_and_adds_600(
        self,
    ) -> None:
        cells = [(17, 0, "Z")]
        for r in (18, 19):
            for c in range(8):
                cells.append((r, c, "J"))
        state = _make_state(
            board=_board_with_cells(cells),
            active_shape="O",
            active_rotation=0,
            active_row=18,
            active_col=8,
            next_shape="T",
            bag=("I", "S", "Z", "J", "L"),
            score=100,
            lines=10,
            level=2,
        )

        result = lock_and_clear(state, random.Random(1))

        # DD-1 §v1: Game state
        self.assertEqual(
            len(result.board),
            BOARD_ROWS,
            "board retains 20 rows after clearing two rows",
        )
        # BR-5 §1: A piece that cannot descend locks, clears filled rows, and awards points
        self.assertEqual(
            result.board[0],
            (None,) * BOARD_COLS,
            "top row 0 is empty after two-row line clear",
        )
        # BR-5 §1: A piece that cannot descend locks, clears filled rows, and awards points
        self.assertEqual(
            result.board[1],
            (None,) * BOARD_COLS,
            "top row 1 is empty after two-row line clear",
        )
        # BR-5 §1: A piece that cannot descend locks, clears filled rows, and awards points
        # UL-5: Line clear
        self.assertEqual(
            result.board[19][0],
            "Z",
            "row 17 shifts down by two into row 19 after removing rows 18 and 19",
        )
        # BR-5 §1: A piece that cannot descend locks, clears filled rows, and awards points
        self.assertEqual(
            result.board[18],
            (None,) * BOARD_COLS,
            "row 16 shifts down into row 18 as empty",
        )
        # BR-5 §1: A piece that cannot descend locks, clears filled rows, and awards points
        self.assertEqual(
            result.score,
            700,
            "clearing two rows at level 2 adds 600 points",
        )
        # UC-1 §3: Lock active piece and clear completed lines
        self.assertEqual(
            result.lines,
            12,
            "total cleared lines increases by 2",
        )
        # UC-1 §4: Lock active piece and clear completed lines
        self.assertEqual(
            result.active_shape,
            "T",
            "queued next_shape becomes the newly spawned active_shape",
        )
        # UC-1 §4: Lock active piece and clear completed lines
        self.assertEqual(
            (result.active_row, result.active_col),
            spawn_position("T"),
            "newly spawned active piece starts at top-center spawn coordinates",
        )
        # UC-1 §4: Lock active piece and clear completed lines
        self.assertEqual(
            result.active_rotation,
            0,
            "newly spawned active piece starts at rotation 0",
        )
        # BR-2 §Rule: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertEqual(
            result.next_shape,
            "I",
            "next_shape is drawn from the front of the bag",
        )
        # BR-2 §Rule: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertEqual(
            result.bag,
            ("S", "Z", "J", "L"),
            "remaining bag holds the undrawn shapes",
        )

    def test_lock_and_clear_awards_points_for_one_three_and_four_lines(self) -> None:
        one_line_cells = [(19, c, "J") for c in range(8)]
        one_line_state = _make_state(
            board=_board_with_cells(one_line_cells),
            active_shape="O",
            active_rotation=0,
            active_row=18,
            active_col=8,
            score=0,
            lines=20,
            level=3,
        )
        one_result = lock_and_clear(one_line_state, random.Random(2))
        # BR-5 §Rule: A piece that cannot descend locks, clears filled rows, and awards points
        self.assertEqual(
            one_result.score,
            300,
            "clearing 1 line at level 3 awards 100 * 3 = 300 points",
        )

        three_line_cells = [
            (r, c, "L") for r in (17, 18, 19) for c in range(9)
        ]
        three_line_state = _make_state(
            board=_board_with_cells(three_line_cells),
            active_shape="I",
            active_rotation=1,
            active_row=16,
            active_col=7,
            score=0,
            lines=10,
            level=2,
        )
        three_result = lock_and_clear(three_line_state, random.Random(2))
        # BR-5 §Rule: A piece that cannot descend locks, clears filled rows, and awards points
        self.assertEqual(
            three_result.score,
            1000,
            "clearing 3 lines at level 2 awards 500 * 2 = 1000 points",
        )

        four_line_cells = [
            (r, c, "S") for r in (16, 17, 18, 19) for c in range(9)
        ]
        four_line_state = _make_state(
            board=_board_with_cells(four_line_cells),
            active_shape="I",
            active_rotation=1,
            active_row=16,
            active_col=7,
            score=0,
            lines=20,
            level=3,
        )
        four_result = lock_and_clear(four_line_state, random.Random(2))
        # BR-5 §Rule: A piece that cannot descend locks, clears filled rows, and awards points
        self.assertEqual(
            four_result.score,
            2400,
            "clearing 4 lines at level 3 awards 800 * 3 = 2400 points",
        )

    def test_lock_and_clear_with_no_completed_rows_adds_zero_points(self) -> None:
        state = _make_state(
            board=empty_board(),
            active_shape="O",
            active_rotation=0,
            active_row=18,
            active_col=4,
            next_shape="L",
            bag=(),
            score=42,
            lines=3,
            level=1,
        )
        result = lock_and_clear(state, random.Random(9))
        # UC-1 §1: Lock active piece and clear completed lines
        self.assertEqual(
            (
                result.board[18][4],
                result.board[18][5],
                result.board[19][4],
                result.board[19][5],
            ),
            ("O", "O", "O", "O"),
            "active piece blocks are locked into the playfield",
        )
        # BR-5 §2: A piece that cannot descend locks, clears filled rows, and awards points
        self.assertEqual(
            result.lines,
            3,
            "no rows are removed when no row is completely filled",
        )
        # BR-5 §2: A piece that cannot descend locks, clears filled rows, and awards points
        self.assertEqual(
            result.score,
            42,
            "zero line-clear points are added when no rows are completed",
        )
        # BR-2 §2: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertEqual(
            set([result.next_shape, *result.bag]),
            set(SHAPES),
            "empty bag refills with all seven distinct tetrominoes when drawing next_shape",
        )

    def test_clearing_tenth_total_line_advances_level_from_one_to_two(self) -> None:
        cells = [(19, c, "J") for c in range(8)]
        state = _make_state(
            board=_board_with_cells(cells),
            active_shape="O",
            active_rotation=0,
            active_row=18,
            active_col=8,
            score=500,
            lines=9,
            level=1,
        )
        result = lock_and_clear(state, random.Random(3))
        # UC-1 §3: Lock active piece and clear completed lines
        self.assertEqual(
            result.lines,
            10,
            "lines reaches 10 after clearing the tenth row",
        )
        # BR-4 §2: Gravity advances the active piece on a level-dependent interval
        # UC-1 §3: Lock active piece and clear completed lines
        self.assertEqual(
            result.level,
            2,
            "clearing the tenth total line advances level from 1 to 2",
        )
        # UC-1 §2: Lock active piece and clear completed lines
        # BR-5 §Rule: A piece that cannot descend locks, clears filled rows, and awards points
        self.assertEqual(
            result.score,
            600,
            "line-clear points use the level prior to incrementing lines",
        )

    def test_hard_drop_moves_to_lowest_row_awards_drop_points_and_locks(self) -> None:
        state = _make_state(
            board=empty_board(),
            active_shape="O",
            active_rotation=0,
            active_row=0,
            active_col=4,
            next_shape="I",
            bag=("T", "S", "Z", "J", "L"),
            score=10,
            lines=0,
            level=1,
        )
        result = hard_drop(state, random.Random(4))
        # UC-2 §3a1: Play a game of Tetris
        # BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            (
                result.board[18][4],
                result.board[18][5],
                result.board[19][4],
                result.board[19][5],
            ),
            ("O", "O", "O", "O"),
            "hard_drop locks the O-piece at the lowest valid rows 18 and 19",
        )
        # UC-2 §3a1: Play a game of Tetris
        # IO-1: Keyboard controls
        self.assertEqual(
            result.score,
            46,
            "hard_drop adds 2 points per row dropped (10 + 2 * 18 = 46)",
        )
        # UC-2 §3a1: Play a game of Tetris
        self.assertEqual(
            result.active_shape,
            "I",
            "hard_drop spawns the queued next piece after locking",
        )
        # UC-2 §3a1: Play a game of Tetris
        self.assertEqual(
            (result.active_row, result.active_col),
            spawn_position("I"),
            "hard_drop spawns the next piece at top-center spawn coordinates",
        )

    def test_hard_drop_is_noop_when_paused_or_game_over(self) -> None:
        paused = _make_state(active_row=0, active_col=4, paused=True)
        # UC-2 §3b1: Play a game of Tetris
        self.assertEqual(
            hard_drop(paused, random.Random(5)),
            paused,
            "hard_drop returns state unchanged when paused",
        )

        over = _make_state(active_row=0, active_col=4, game_over=True)
        # UC-2 §5a1: Play a game of Tetris
        self.assertEqual(
            hard_drop(over, random.Random(5)),
            over,
            "hard_drop returns state unchanged when game_over is True",
        )

    def test_gravity_tick_advances_down_without_points_when_open(self) -> None:
        state = _make_state(
            active_shape="O",
            active_row=3,
            active_col=4,
            score=15,
        )
        ticked = gravity_tick(state, random.Random(6))
        # UC-2 §4: Play a game of Tetris
        # UL-6: Gravity tick
        # BR-4 §Rule: Gravity advances the active piece on a level-dependent interval
        self.assertEqual(
            ticked.active_row,
            4,
            "gravity_tick advances active_row down by one when space is open",
        )
        # UC-2 §4: Play a game of Tetris
        self.assertEqual(
            ticked.score,
            15,
            "gravity_tick awards zero points when advancing downward",
        )

    def test_gravity_tick_locks_and_clears_when_resting(self) -> None:
        cells = [(19, c, "J") for c in range(8)]
        state = _make_state(
            board=_board_with_cells(cells),
            active_shape="O",
            active_row=18,
            active_col=8,
            next_shape="S",
            score=0,
            lines=0,
            level=1,
        )
        ticked = gravity_tick(state, random.Random(7))
        # UC-2 §4a1: Play a game of Tetris
        # BR-5 §Rule: A piece that cannot descend locks, clears filled rows, and awards points
        self.assertEqual(
            ticked.lines,
            1,
            "gravity_tick locks and clears completed rows when resting",
        )
        # UC-2 §4a1: Play a game of Tetris
        # BR-5 §Rule: A piece that cannot descend locks, clears filled rows, and awards points
        self.assertEqual(
            ticked.score,
            100,
            "gravity_tick awards line-clear points when locking completes a row",
        )
        # UC-2 §4a1: Play a game of Tetris
        self.assertEqual(
            ticked.active_shape,
            "S",
            "gravity_tick spawns the next piece after locking",
        )

    def test_gravity_tick_is_noop_when_paused_or_game_over(self) -> None:
        paused = _make_state(active_row=3, active_col=4, paused=True)
        # UC-2 §3b1: Play a game of Tetris
        self.assertEqual(
            gravity_tick(paused, random.Random(8)),
            paused,
            "gravity_tick returns state unchanged when paused",
        )

        over = _make_state(active_row=3, active_col=4, game_over=True)
        # UC-2 §5a1: Play a game of Tetris
        self.assertEqual(
            gravity_tick(over, random.Random(8)),
            over,
            "gravity_tick returns state unchanged when game_over is True",
        )

    def test_spawn_into_clear_top_center_keeps_game_over_false(self) -> None:
        state = _make_state(
            board=empty_board(),
            active_shape="O",
            active_row=18,
            active_col=4,
            next_shape="T",
        )
        result = lock_and_clear(state, random.Random(10))
        # BR-6 §1: A session ends in top-out when a newly spawned piece overlaps locked blocks
        self.assertFalse(
            result.game_over,
            "spawning into a clear top center keeps game_over False",
        )

    def test_spawn_into_locked_top_center_sets_game_over_true(self) -> None:
        state = _make_state(
            board=_board_with_cells([(1, 4, "J")]),
            active_shape="O",
            active_row=18,
            active_col=0,
            next_shape="T",
        )
        result = lock_and_clear(state, random.Random(11))
        # BR-6 §2: A session ends in top-out when a newly spawned piece overlaps locked blocks
        # UC-1 §4a, §4a1: Lock active piece and clear completed lines
        # UL-7: Top-out
        self.assertTrue(
            result.game_over,
            "spawning into locked blocks at the top center sets game_over True",
        )


if __name__ == "__main__":
    unittest.main()
