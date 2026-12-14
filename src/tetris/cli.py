# ADR-1 §Decision, §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
from __future__ import annotations

import curses
import random
import time
from typing import Callable

from tetris.engine import (
    gravity_interval,
    gravity_tick,
    hard_drop,
    move_left,
    move_right,
    new_game,
    restart,
    rotate_ccw,
    rotate_cw,
    soft_drop,
    toggle_pause,
)
from tetris.renderer import init_colors, render
from tetris.state import GameState

# IO-1: Keyboard controls
_KEY_MAP: dict[int, str] = {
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


# IO-1: Keyboard controls
def map_key(key: int) -> str | None:
    return _KEY_MAP.get(key)


# IO-1: Keyboard controls
# UC-2 §3, §3a, §3a1, §3b, §3b1, §3c, §3c1, §5a1: Play a game of Tetris
def apply_command(
    state: GameState,
    command: str | None,
    rng: random.Random | None = None,
) -> GameState:
    if command == "left":
        return move_left(state)
    if command == "right":
        return move_right(state)
    if command == "soft-drop":
        return soft_drop(state)
    if command == "rotate-cw":
        return rotate_cw(state)
    if command == "rotate-ccw":
        return rotate_ccw(state)
    if command == "hard-drop":
        return hard_drop(state, rng)
    if command == "pause":
        return toggle_pause(state)
    if command == "restart":
        return restart(rng)
    return state


# UC-2 §1, §2, §3, §3a, §3b, §3c, §3d, §4, §4a, §5, §5a: Play a game of Tetris
def run_loop(
    stdscr: curses.window,
    rng: random.Random | None = None,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> GameState:
    # IO-1: Keyboard controls
    # ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
    stdscr.nodelay(True)
    stdscr.keypad(True)
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    color_map = init_colors()

    # UC-2 §1: Play a game of Tetris
    state = new_game(rng)
    last_tick = clock()

    while True:
        # UC-2 §2: Play a game of Tetris
        render(stdscr, state, color_map)
        # IO-1: Keyboard controls
        # UC-2 §3: Play a game of Tetris
        key = stdscr.getch()
        command = map_key(key)

        # UC-2 §3d, §3d1, §5a1: Play a game of Tetris
        if command == "quit":
            return state
        # UC-2 §3c, §3c1, §5a1: Play a game of Tetris
        if command == "restart":
            state = restart(rng)
            last_tick = clock()
        # UC-2 §3, §3a, §3a1, §3b, §3b1: Play a game of Tetris
        elif command is not None:
            state = apply_command(state, command, rng)

        # UC-2 §4, §4a, §4a1: Play a game of Tetris
        # BR-4 §Rule: Gravity advances the active piece on a level-dependent interval
        if not state.paused and not state.game_over:
            now = clock()
            if now - last_tick >= gravity_interval(state.level):
                state = gravity_tick(state, rng)
                last_tick = now
        # UC-2 §3b1, §5a1: Play a game of Tetris
        else:
            last_tick = clock()

        # UC-2 §5: Play a game of Tetris
        sleep(0.016)


# UC-2 §Minimal guarantee, §Success guarantee, §3d1: Play a game of Tetris
def main() -> None:
    curses.wrapper(run_loop)
