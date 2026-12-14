# ADR-1 §Decision: Build the game in Python 3 stdlib and curses with a pure-logic engine
from __future__ import annotations

import curses

from tetris.pieces import ROTATIONS, piece_cells
from tetris.state import BOARD_COLS, BOARD_ROWS, GameState

# UI-1 §3: The terminal screen during a Tetris session
MIN_COLS: int = 44
MIN_ROWS: int = 24
TOO_SMALL_MESSAGE: str = "Terminal too small: need at least 44x24"

# UI-1 §1: The terminal screen during a Tetris session
PAUSED_MESSAGE: str = "PAUSED - Press P to resume"

# UI-1 §2: The terminal screen during a Tetris session
GAME_OVER_MESSAGE: str = "GAME OVER - Press R to restart or Q to quit"

# UI-1: The terminal screen during a Tetris session
_BORDER: str = "+" + "--" * BOARD_COLS + "+"
_SIDEBAR_GAP: str = "  "
_NEXT_PREVIEW_ROW: int = 1
_NEXT_PREVIEW_COL: int = len(_BORDER) + len(_SIDEBAR_GAP)

# ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
_SHAPE_COLORS: tuple[tuple[str, int], ...] = (
    ("I", curses.COLOR_CYAN),
    ("O", curses.COLOR_YELLOW),
    ("T", curses.COLOR_MAGENTA),
    ("S", curses.COLOR_GREEN),
    ("Z", curses.COLOR_RED),
    ("J", curses.COLOR_BLUE),
    ("L", curses.COLOR_WHITE),
)

# UI-1: The terminal screen during a Tetris session
# IO-1: Keyboard controls
_CONTROL_LEGEND: tuple[str, ...] = (
    "CONTROLS",
    "Left:    <- a h",
    "Right:   -> d l",
    "Down:    v s j",
    "Rot CW:  ^ w x k",
    "Rot CCW: z",
    "Drop:    Space",
    "Pause:   p",
    "Restart: r",
    "Quit:    q",
)


# UI-1 §1, §2, §3: The terminal screen during a Tetris session
# ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
def build_frame(state: GameState, rows: int, cols: int) -> list[str]:
    # UI-1 §3: The terminal screen during a Tetris session
    if cols < MIN_COLS or rows < MIN_ROWS:
        return [TOO_SMALL_MESSAGE]

    # UL-1: Playfield
    # UL-3: Active piece
    grid = [list(row) for row in state.board]
    for r, c in piece_cells(
        state.active_shape,
        state.active_rotation,
        state.active_row,
        state.active_col,
    ):
        if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS:
            grid[r][c] = state.active_shape

    # UI-1: The terminal screen during a Tetris session
    playfield_lines = [_BORDER]
    for row in grid:
        cells = "".join("[]" if cell is not None else ". " for cell in row)
        playfield_lines.append(f"|{cells}|")
    playfield_lines.append(_BORDER)

    # UI-1: The terminal screen during a Tetris session
    # UL-2: Tetromino
    next_cells = set(ROTATIONS[state.next_shape][0])
    next_lines = [
        "".join("[]" if (dr, dc) in next_cells else "  " for dc in range(4))
        for dr in range(4)
    ]

    # UI-1: The terminal screen during a Tetris session
    # IO-1: Keyboard controls
    sidebar_lines = [
        "NEXT",
        *next_lines,
        "",
        f"SCORE: {state.score}",
        f"LINES: {state.lines}",
        f"LEVEL: {state.level}",
        "",
        *_CONTROL_LEGEND,
    ]

    lines: list[str] = []
    for idx, left in enumerate(playfield_lines):
        if idx < len(sidebar_lines) and sidebar_lines[idx]:
            lines.append(f"{left}{_SIDEBAR_GAP}{sidebar_lines[idx]}")
        else:
            lines.append(left)

    # UI-1 §1: The terminal screen during a Tetris session
    if state.paused:
        lines.append(PAUSED_MESSAGE)
    # UI-1 §2: The terminal screen during a Tetris session
    elif state.game_over:
        lines.append(GAME_OVER_MESSAGE)

    return lines


# ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine
def init_colors() -> dict[str, int]:
    if not curses.has_colors():
        return {}
    curses.start_color()
    color_map: dict[str, int] = {}
    for pair_id, (shape, fg_color) in enumerate(_SHAPE_COLORS, start=1):
        curses.init_pair(pair_id, fg_color, curses.COLOR_BLACK)
        color_map[shape] = curses.color_pair(pair_id)
    return color_map


def _safe_addstr(
    stdscr: curses.window,
    y: int,
    x: int,
    text: str,
    attr: int | None = None,
) -> None:
    try:
        if attr is None:
            stdscr.addstr(y, x, text)
        else:
            stdscr.addstr(y, x, text, attr)
    except curses.error:
        pass


# UI-1 §1, §2, §3: The terminal screen during a Tetris session
# UC-2 §2: Play a game of Tetris
def render(
    stdscr: curses.window,
    state: GameState,
    color_map: dict[str, int] | None = None,
) -> None:
    rows, cols = stdscr.getmaxyx()
    stdscr.erase()
    lines = build_frame(state, rows, cols)
    for y, line in enumerate(lines):
        _safe_addstr(stdscr, y, 0, line[:cols])

    if color_map and cols >= MIN_COLS and rows >= MIN_ROWS:
        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                shape = state.board[r][c]
                if shape is not None and shape in color_map:
                    _safe_addstr(stdscr, r + 1, 1 + c * 2, "[]", color_map[shape])
        if state.active_shape in color_map:
            active_attr = color_map[state.active_shape]
            for r, c in piece_cells(
                state.active_shape,
                state.active_rotation,
                state.active_row,
                state.active_col,
            ):
                if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS:
                    _safe_addstr(stdscr, r + 1, 1 + c * 2, "[]", active_attr)
        if state.next_shape in color_map:
            next_attr = color_map[state.next_shape]
            for dr, dc in ROTATIONS[state.next_shape][0]:
                _safe_addstr(
                    stdscr,
                    _NEXT_PREVIEW_ROW + dr,
                    _NEXT_PREVIEW_COL + dc * 2,
                    "[]",
                    next_attr,
                )

    stdscr.refresh()
