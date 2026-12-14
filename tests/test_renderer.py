import curses
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

_SRC = str(Path(__file__).resolve().parent.parent / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from tetris.pieces import ROTATIONS, SHAPES
from tetris.renderer import (
    GAME_OVER_MESSAGE,
    MIN_COLS,
    MIN_ROWS,
    PAUSED_MESSAGE,
    TOO_SMALL_MESSAGE,
    build_frame,
    init_colors,
    render,
)
from tetris.state import BOARD_COLS, BOARD_ROWS, GameState, empty_board


def _make_state(
    *,
    locked: tuple[tuple[int, int, str], ...] = (),
    active_shape: str = "O",
    active_rotation: int = 0,
    active_row: int = 0,
    active_col: int = 4,
    next_shape: str = "T",
    score: int = 0,
    lines: int = 0,
    level: int = 1,
    paused: bool = False,
    game_over: bool = False,
) -> GameState:
    rows = [list(row) for row in empty_board()]
    for r, c, shape in locked:
        rows[r][c] = shape
    board = tuple(tuple(row) for row in rows)
    return GameState(
        board=board,
        active_shape=active_shape,
        active_rotation=active_rotation,
        active_row=active_row,
        active_col=active_col,
        next_shape=next_shape,
        bag=("I", "S", "Z", "J", "L"),
        score=score,
        lines=lines,
        level=level,
        paused=paused,
        game_over=game_over,
    )


class _FakeWindow:
    def __init__(self, rows: int, cols: int, fail_on_edge: bool = False) -> None:
        self._rows = rows
        self._cols = cols
        self._fail_on_edge = fail_on_edge
        self.erased = False
        self.refreshed = False
        self.writes: list[tuple[int, int, str, int | None]] = []

    def getmaxyx(self) -> tuple[int, int]:
        return (self._rows, self._cols)

    def erase(self) -> None:
        self.erased = True

    def addstr(self, y: int, x: int, text: str, attr: int | None = None) -> None:
        if self._fail_on_edge and y >= self._rows - 1:
            raise curses.error("edge write")
        self.writes.append((y, x, text, attr))

    def refresh(self) -> None:
        self.refreshed = True


class TestRenderer(unittest.TestCase):
    def test_constants_match_screen_record(self) -> None:
        # UI-1 §3: The terminal screen during a Tetris session
        self.assertEqual(MIN_COLS, 44, "minimum terminal width is 44 columns")
        # UI-1 §3: The terminal screen during a Tetris session
        self.assertEqual(MIN_ROWS, 24, "minimum terminal height is 24 rows")
        # UI-1 §3: The terminal screen during a Tetris session
        self.assertEqual(
            TOO_SMALL_MESSAGE,
            "Terminal too small: need at least 44x24",
            "too-small message matches UI-1",
        )
        # UI-1 §1: The terminal screen during a Tetris session
        self.assertEqual(
            PAUSED_MESSAGE,
            "PAUSED - Press P to resume",
            "paused message matches UI-1",
        )
        # UI-1 §2: The terminal screen during a Tetris session
        self.assertEqual(
            GAME_OVER_MESSAGE,
            "GAME OVER - Press R to restart or Q to quit",
            "game-over message matches UI-1",
        )

    def test_build_frame_renders_playfield_active_piece_locked_cells_and_sidebar(
        self,
    ) -> None:
        state = _make_state(
            locked=((19, 0, "I"), (19, 9, "L")),
            active_shape="O",
            active_rotation=0,
            active_row=0,
            active_col=4,
            next_shape="T",
            score=1200,
            lines=6,
            level=1,
        )
        frame = build_frame(state, MIN_ROWS, MIN_COLS)
        # UI-1: The terminal screen during a Tetris session
        self.assertEqual(
            len(frame),
            BOARD_ROWS + 2,
            "active session frame has 22 rows for top border, 20 playfield rows, and bottom border",
        )
        # UI-1: The terminal screen during a Tetris session
        self.assertTrue(
            frame[0].startswith("+--------------------+  NEXT"),
            "top row renders top playfield border followed by NEXT header",
        )
        # UI-1: The terminal screen during a Tetris session
        self.assertTrue(
            frame[BOARD_ROWS + 1].startswith("+--------------------+"),
            "bottom row renders bottom playfield border",
        )
        # UI-1: The terminal screen during a Tetris session
        # UL-1: Playfield
        # UL-3: Active piece
        self.assertTrue(
            frame[1].startswith("|. . . . [][]. . . . |"),
            "row 0 renders active O piece blocks as [] and empty cells as '. '",
        )
        # UI-1: The terminal screen during a Tetris session
        # UL-1: Playfield
        # UL-3: Active piece
        self.assertTrue(
            frame[2].startswith("|. . . . [][]. . . . |"),
            "row 1 renders second row of active O piece",
        )
        # UI-1: The terminal screen during a Tetris session
        # UL-1: Playfield
        self.assertTrue(
            frame[20].startswith("|[]. . . . . . . . []|"),
            "row 19 renders locked cells at columns 0 and 9 as []",
        )
        for row_index in range(1, BOARD_ROWS + 1):
            # UI-1: The terminal screen during a Tetris session
            # UL-1: Playfield
            self.assertEqual(
                frame[row_index][0],
                "|",
                f"playfield row {row_index - 1} starts with left border",
            )
            # UI-1: The terminal screen during a Tetris session
            # UL-1: Playfield
            self.assertEqual(
                frame[row_index][BOARD_COLS * 2 + 1],
                "|",
                f"playfield row {row_index - 1} ends with right border",
            )

        expected_t_preview = []
        t_cells = set(ROTATIONS["T"][0])
        for dr in range(4):
            expected_t_preview.append(
                "".join("[]" if (dr, dc) in t_cells else "  " for dc in range(4))
            )
        for dr, expected_row in enumerate(expected_t_preview):
            # UI-1: The terminal screen during a Tetris session
            # UL-2: Tetromino
            self.assertEqual(
                frame[1 + dr][24:32],
                expected_row,
                f"next-piece preview row {dr} renders T orientation 0 in a 4x4 grid",
            )

        joined = "\n".join(frame)
        # UI-1: The terminal screen during a Tetris session
        self.assertIn("SCORE: 1200", joined, "sidebar displays current score")
        # UI-1: The terminal screen during a Tetris session
        self.assertIn("LINES: 6", joined, "sidebar displays cleared lines count")
        # UI-1: The terminal screen during a Tetris session
        self.assertIn("LEVEL: 1", joined, "sidebar displays current level")

        for binding_fragment in ("a", "h", "d", "l", "s", "j", "w", "x", "k", "z", "p", "r", "q"):
            # UI-1: The terminal screen during a Tetris session
            # IO-1: Keyboard controls
            self.assertIn(
                binding_fragment,
                joined,
                f"control legend lists key binding '{binding_fragment}'",
            )
        # UI-1: The terminal screen during a Tetris session
        # IO-1: Keyboard controls
        self.assertIn(
            "Space",
            joined,
            "control legend lists Space for hard drop",
        )
        for line in frame:
            # UI-1 §3: The terminal screen during a Tetris session
            self.assertLessEqual(
                len(line),
                MIN_COLS,
                "every rendered line fits within 44 columns",
            )

    def test_build_frame_includes_paused_message_when_paused(self) -> None:
        state = _make_state(paused=True)
        frame = build_frame(state, MIN_ROWS, MIN_COLS)
        # UI-1 §1: The terminal screen during a Tetris session
        self.assertIn(
            "PAUSED - Press P to resume",
            frame,
            "paused frame includes the paused message",
        )

    def test_build_frame_includes_game_over_message_when_game_over(self) -> None:
        state = _make_state(game_over=True)
        frame = build_frame(state, MIN_ROWS, MIN_COLS)
        # UI-1 §2: The terminal screen during a Tetris session
        self.assertIn(
            "GAME OVER - Press R to restart or Q to quit",
            frame,
            "game-over frame includes the game-over message",
        )

    def test_build_frame_returns_too_small_message_below_minimum_dimensions(self) -> None:
        state = _make_state()
        # UI-1 §3: The terminal screen during a Tetris session
        self.assertEqual(
            build_frame(state, MIN_ROWS, MIN_COLS - 1),
            ["Terminal too small: need at least 44x24"],
            "terminal narrower than 44 columns returns the too-small message",
        )
        # UI-1 §3: The terminal screen during a Tetris session
        self.assertEqual(
            build_frame(state, MIN_ROWS - 1, MIN_COLS),
            ["Terminal too small: need at least 44x24"],
            "terminal shorter than 24 rows returns the too-small message",
        )

    def test_render_writes_frame_and_refreshes_fake_window(self) -> None:
        state = _make_state(
            locked=((19, 0, "I"),),
            active_shape="O",
            active_row=0,
            active_col=4,
            next_shape="T",
        )
        win = _FakeWindow(MIN_ROWS, MIN_COLS)
        color_map = {shape: idx + 1 for idx, shape in enumerate(SHAPES)}
        render(win, state, color_map=color_map)

        # UC-2 §2: Play a game of Tetris
        # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
        self.assertTrue(win.erased, "render erases the window before drawing")
        # UC-2 §2: Play a game of Tetris
        # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
        self.assertTrue(win.refreshed, "render calls refresh on the window")

        expected_frame = build_frame(state, MIN_ROWS, MIN_COLS)
        written_lines = [text for _, x, text, attr in win.writes if x == 0 and attr is None]
        # UC-2 §2: Play a game of Tetris
        # UI-1: The terminal screen during a Tetris session
        self.assertEqual(
            written_lines,
            expected_frame,
            "render writes every line produced by build_frame",
        )

        colored_writes = [(y, x, text, attr) for y, x, text, attr in win.writes if attr is not None]
        # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
        self.assertIn(
            (20, 1, "[]", color_map["I"]),
            colored_writes,
            "render applies shape color attribute to locked playfield cells",
        )
        # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
        self.assertIn(
            (1, 9, "[]", color_map["O"]),
            colored_writes,
            "render applies shape color attribute to active piece cells",
        )
        # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
        self.assertIn(
            (1, 26, "[]", color_map["T"]),
            colored_writes,
            "render applies shape color attribute to next-piece preview cells",
        )

    def test_render_ignores_curses_error_on_edge_writes(self) -> None:
        state = _make_state(paused=True)
        win = _FakeWindow(MIN_ROWS, MIN_COLS, fail_on_edge=True)
        render(win, state)
        # UC-2 §2: Play a game of Tetris
        # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
        self.assertTrue(
            win.refreshed,
            "render completes and refreshes even when an edge addstr raises curses.error",
        )

    def test_render_small_terminal_writes_only_too_small_message(self) -> None:
        state = _make_state()
        win = _FakeWindow(MIN_ROWS - 1, MIN_COLS - 1)
        color_map = {shape: idx + 1 for idx, shape in enumerate(SHAPES)}
        render(win, state, color_map=color_map)
        # UI-1 §3: The terminal screen during a Tetris session
        self.assertEqual(
            win.writes,
            [(0, 0, TOO_SMALL_MESSAGE, None)],
            "render writes only the too-small message when terminal is below 44x24",
        )
        # UC-2 §2: Play a game of Tetris
        self.assertTrue(win.refreshed, "render refreshes after writing the too-small message")

    def test_init_colors_returns_empty_dict_without_color_support(self) -> None:
        with patch("tetris.renderer.curses.has_colors", return_value=False):
            # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
            self.assertEqual(
                init_colors(),
                {},
                "init_colors falls back to an empty dict when terminal lacks color support",
            )

    def test_init_colors_initializes_pairs_for_all_shapes_with_color_support(self) -> None:
        with (
            patch("tetris.renderer.curses.has_colors", return_value=True),
            patch("tetris.renderer.curses.start_color") as start_color,
            patch("tetris.renderer.curses.init_pair") as init_pair,
            patch("tetris.renderer.curses.color_pair", side_effect=lambda i: i * 256),
        ):
            colors = init_colors()
            # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
            start_color.assert_called_once()
            # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
            self.assertEqual(
                init_pair.call_count,
                len(SHAPES),
                "init_colors initializes one curses color pair per standard tetromino",
            )
            # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
            self.assertEqual(
                set(colors.keys()),
                set(SHAPES),
                "init_colors maps every standard tetromino shape to a curses attribute",
            )


if __name__ == "__main__":
    unittest.main()
