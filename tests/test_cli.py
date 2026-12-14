from __future__ import annotations

import curses
from pathlib import Path
import random
import sys
import unittest
from unittest.mock import patch

_SRC = str(Path(__file__).resolve().parent.parent / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from tetris.cli import apply_command, main, map_key, run_loop
from tetris.engine import gravity_interval, new_game
from tetris.renderer import MIN_COLS, MIN_ROWS
from tetris.state import GameState


class _FakeStdscr:
    def __init__(
        self,
        keys: list[int],
        rows: int = MIN_ROWS,
        cols: int = MIN_COLS,
    ) -> None:
        self._keys = list(keys)
        self._rows = rows
        self._cols = cols
        self.nodelay_calls: list[bool] = []
        self.keypad_calls: list[bool] = []
        self.erase_count: int = 0
        self.refresh_count: int = 0
        self.writes: list[tuple[int, int, str, int | None]] = []

    def nodelay(self, flag: bool) -> None:
        self.nodelay_calls.append(flag)

    def keypad(self, flag: bool) -> None:
        self.keypad_calls.append(flag)

    def getmaxyx(self) -> tuple[int, int]:
        return (self._rows, self._cols)

    def erase(self) -> None:
        self.erase_count += 1

    def addstr(self, y: int, x: int, text: str, attr: int | None = None) -> None:
        self.writes.append((y, x, text, attr))

    def refresh(self) -> None:
        self.refresh_count += 1

    def getch(self) -> int:
        if self._keys:
            return self._keys.pop(0)
        return ord("q")


class _FakeClock:
    def __init__(self, times: list[float]) -> None:
        self._times = list(times)
        self._last = times[-1]

    def __call__(self) -> float:
        if self._times:
            self._last = self._times.pop(0)
        return self._last


class TestCli(unittest.TestCase):
    def test_map_key_maps_every_bound_key_and_ignores_unbound_keys(self) -> None:
        expected = {
            curses.KEY_LEFT: "left",
            ord("a"): "left",
            ord("h"): "left",
            curses.KEY_RIGHT: "right",
            ord("d"): "right",
            ord("l"): "right",
            curses.KEY_DOWN: "soft-drop",
            ord("s"): "soft-drop",
            ord("j"): "soft-drop",
            curses.KEY_UP: "rotate-cw",
            ord("w"): "rotate-cw",
            ord("x"): "rotate-cw",
            ord("k"): "rotate-cw",
            ord("z"): "rotate-ccw",
            ord(" "): "hard-drop",
            ord("p"): "pause",
            ord("r"): "restart",
            ord("q"): "quit",
        }
        for key, command in expected.items():
            # IO-1: Keyboard controls
            self.assertEqual(
                map_key(key),
                command,
                f"key {key} maps to command '{command}'",
            )
        # IO-1: Keyboard controls
        self.assertIsNone(map_key(ord("m")), "unbound key 'm' returns None")
        # IO-1: Keyboard controls
        self.assertIsNone(map_key(-1), "no-input sentinel -1 returns None")

    def test_apply_command_dispatches_movement_rotation_drops_pause_and_restart(
        self,
    ) -> None:
        base = new_game(random.Random(10))

        left = apply_command(base, "left")
        # IO-1: Keyboard controls
        # UC-2 §3: Play a game of Tetris
        self.assertEqual(
            left.active_col,
            base.active_col - 1,
            "apply_command 'left' moves the active piece one column left",
        )

        right = apply_command(base, "right")
        # IO-1: Keyboard controls
        # UC-2 §3: Play a game of Tetris
        self.assertEqual(
            right.active_col,
            base.active_col + 1,
            "apply_command 'right' moves the active piece one column right",
        )

        dropped = apply_command(base, "soft-drop")
        # IO-1: Keyboard controls
        # UC-2 §3: Play a game of Tetris
        self.assertEqual(
            dropped.active_row,
            base.active_row + 1,
            "apply_command 'soft-drop' moves the active piece one row down",
        )
        # IO-1: Keyboard controls
        self.assertEqual(
            dropped.score,
            base.score + 1,
            "apply_command 'soft-drop' awards one point",
        )

        cw = apply_command(base, "rotate-cw")
        # IO-1: Keyboard controls
        # UC-2 §3: Play a game of Tetris
        self.assertEqual(
            cw.active_rotation,
            1,
            "apply_command 'rotate-cw' rotates the active piece clockwise",
        )

        ccw = apply_command(base, "rotate-ccw")
        # IO-1: Keyboard controls
        # UC-2 §3: Play a game of Tetris
        self.assertEqual(
            ccw.active_rotation,
            3,
            "apply_command 'rotate-ccw' rotates the active piece counter-clockwise",
        )

        hard = apply_command(base, "hard-drop", random.Random(11))
        # IO-1: Keyboard controls
        # UC-2 §3a, §3a1: Play a game of Tetris
        self.assertGreater(
            hard.score,
            base.score,
            "apply_command 'hard-drop' awards drop points and locks the piece",
        )
        # UC-2 §3a, §3a1: Play a game of Tetris
        self.assertEqual(
            hard.active_shape,
            base.next_shape,
            "apply_command 'hard-drop' spawns the next piece after locking",
        )

        paused = apply_command(base, "pause")
        # IO-1: Keyboard controls
        # UC-2 §3b, §3b1: Play a game of Tetris
        self.assertTrue(paused.paused, "apply_command 'pause' sets paused to True")

        restarted = apply_command(hard, "restart", random.Random(10))
        # IO-1: Keyboard controls
        # UC-2 §3c, §3c1: Play a game of Tetris
        self.assertEqual(
            restarted,
            base,
            "apply_command 'restart' resets to a fresh initial game state",
        )

        # IO-1: Keyboard controls
        self.assertEqual(
            apply_command(base, None),
            base,
            "apply_command with None leaves game state unchanged",
        )
        # IO-1: Keyboard controls
        self.assertEqual(
            apply_command(base, "unknown"),
            base,
            "apply_command with an unknown command leaves game state unchanged",
        )

    def test_run_loop_configures_terminal_renders_processes_input_and_exits_on_quit(
        self,
    ) -> None:
        win = _FakeStdscr([ord("d"), ord("q")])
        clock = _FakeClock([0.0, 0.1, 0.2])
        sleeps: list[float] = []
        expected_initial = new_game(random.Random(7))

        with (
            patch("tetris.cli.curses.curs_set", side_effect=curses.error("no cursor")) as curs_set,
            patch("tetris.cli.init_colors", return_value={}) as init_colors_mock,
        ):
            final_state = run_loop(
                win,
                rng=random.Random(7),
                clock=clock,
                sleep=sleeps.append,
            )

        # IO-1: Keyboard controls
        # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
        self.assertEqual(
            win.nodelay_calls,
            [True],
            "run_loop enables non-blocking input on stdscr",
        )
        # IO-1: Keyboard controls
        # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
        self.assertEqual(
            win.keypad_calls,
            [True],
            "run_loop enables keypad mode on stdscr",
        )
        # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
        curs_set.assert_called_once_with(0)
        # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
        init_colors_mock.assert_called_once()
        # UC-2 §2, §3d, §3d1: Play a game of Tetris
        self.assertEqual(
            win.refresh_count,
            2,
            "run_loop renders before each key read until quit",
        )
        # UC-2 §3: Play a game of Tetris
        self.assertEqual(
            final_state.active_col,
            expected_initial.active_col + 1,
            "run_loop applies player input before quitting",
        )
        # UC-2 §5: Play a game of Tetris
        self.assertEqual(
            sleeps,
            [0.016],
            "run_loop sleeps 0.016 seconds between iterations",
        )

    def test_run_loop_advances_gravity_when_interval_elapses(self) -> None:
        interval = gravity_interval(1)
        win = _FakeStdscr([-1, -1, ord("q")])
        clock = _FakeClock([0.0, interval / 2, interval + 0.01])
        expected_initial = new_game(random.Random(3))

        with (
            patch("tetris.cli.curses.curs_set"),
            patch("tetris.cli.init_colors", return_value={}),
        ):
            final_state = run_loop(
                win,
                rng=random.Random(3),
                clock=clock,
                sleep=lambda _: None,
            )

        # UC-2 §4: Play a game of Tetris
        # BR-4 §Rule: Gravity advances the active piece on a level-dependent interval
        self.assertEqual(
            final_state.active_row,
            expected_initial.active_row + 1,
            "run_loop advances the active piece down one row once the gravity interval elapses",
        )

    def test_run_loop_suspends_gravity_while_paused(self) -> None:
        interval = gravity_interval(1)
        win = _FakeStdscr([ord("p"), -1, ord("p"), -1, ord("q")])
        clock = _FakeClock([0.0, 10.0, 20.0, 20.0 + interval / 2, 20.0 + interval / 2])
        expected_initial = new_game(random.Random(5))

        with (
            patch("tetris.cli.curses.curs_set"),
            patch("tetris.cli.init_colors", return_value={}),
        ):
            final_state = run_loop(
                win,
                rng=random.Random(5),
                clock=clock,
                sleep=lambda _: None,
            )

        # UC-2 §3b, §3b1: Play a game of Tetris
        self.assertFalse(final_state.paused, "second pause keypress resumes the session")
        # UC-2 §3b1: Play a game of Tetris
        self.assertEqual(
            final_state.active_row,
            expected_initial.active_row,
            "gravity does not fire during pause or immediately upon resume",
        )

    def test_run_loop_restarts_session_on_restart_key(self) -> None:
        win = _FakeStdscr([ord(" "), ord("r"), ord("q")])
        clock = _FakeClock([0.0, 0.1, 0.2, 0.3])

        with (
            patch("tetris.cli.curses.curs_set"),
            patch("tetris.cli.init_colors", return_value={}),
        ):
            final_state = run_loop(
                win,
                rng=random.Random(12),
                clock=clock,
                sleep=lambda _: None,
            )

        # UC-2 §3c, §3c1: Play a game of Tetris
        self.assertEqual(
            final_state.score,
            0,
            "pressing restart resets the score to zero",
        )
        # UC-2 §3c, §3c1: Play a game of Tetris
        self.assertEqual(
            final_state.lines,
            0,
            "pressing restart resets cleared lines to zero",
        )
        # UC-2 §3c, §3c1: Play a game of Tetris
        self.assertEqual(
            final_state.level,
            1,
            "pressing restart resets the level to one",
        )
        # UC-2 §3c, §3c1: Play a game of Tetris
        self.assertTrue(
            all(cell is None for row in final_state.board for cell in row),
            "pressing restart clears all locked cells from the playfield",
        )

    def test_main_invokes_curses_wrapper_with_run_loop(self) -> None:
        with patch("tetris.cli.curses.wrapper") as wrapper_mock:
            main()
        # UC-2 §Minimal guarantee, §Success guarantee, §3d1: Play a game of Tetris
        wrapper_mock.assert_called_once_with(run_loop)


if __name__ == "__main__":
    unittest.main()
