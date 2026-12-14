# ADR-1 §Decision: Build the game in Python 3 stdlib and curses with a pure-logic engine
from dataclasses import replace
import random

from tetris.pieces import draw_piece, piece_cells, spawn_position
from tetris.state import BOARD_COLS, GameState, empty_board, is_valid_position

# BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
WALL_KICK_OFFSETS: tuple[int, ...] = (0, -1, 1, -2, 2)

# BR-5 §Rule: A piece that cannot descend locks, clears filled rows, and awards points
LINE_CLEAR_POINTS: dict[int, int] = {0: 0, 1: 100, 2: 300, 3: 500, 4: 800}


# BR-4 §Rule, §1, §2: Gravity advances the active piece on a level-dependent interval
def gravity_interval(level: int) -> float:
    return max(0.10, 0.80 - (level - 1) * 0.07)


# UC-2 §1: Play a game of Tetris
# BR-2 §Rule: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
# DD-1 §v1, §v2, §v3: Game state
def new_game(rng: random.Random | None = None) -> GameState:
    active_shape, bag = draw_piece([], rng)
    next_shape, bag = draw_piece(bag, rng)
    active_row, active_col = spawn_position(active_shape)
    return GameState(
        board=empty_board(),
        active_shape=active_shape,
        active_rotation=0,
        active_row=active_row,
        active_col=active_col,
        next_shape=next_shape,
        bag=tuple(bag),
        score=0,
        lines=0,
        level=1,
        paused=False,
        game_over=False,
    )


# BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
# BR-1 §Rule: A piece cannot overlap walls, floor, or locked cells
# UC-2 §3, §3b1, §5a1: Play a game of Tetris
def _shift_horizontal(state: GameState, delta_col: int) -> GameState:
    if state.paused or state.game_over:
        return state
    target_col = state.active_col + delta_col
    if not is_valid_position(
        state.board,
        state.active_shape,
        state.active_rotation,
        state.active_row,
        target_col,
    ):
        return state
    return replace(state, active_col=target_col)


# BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
def move_left(state: GameState) -> GameState:
    return _shift_horizontal(state, -1)


# BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
def move_right(state: GameState) -> GameState:
    return _shift_horizontal(state, 1)


# BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
# IO-1: Keyboard controls
# BR-1 §Rule: A piece cannot overlap walls, floor, or locked cells
# UC-2 §3, §3b1, §5a1: Play a game of Tetris
def soft_drop(state: GameState) -> GameState:
    if state.paused or state.game_over:
        return state
    target_row = state.active_row + 1
    if not is_valid_position(
        state.board,
        state.active_shape,
        state.active_rotation,
        target_row,
        state.active_col,
    ):
        return state
    return replace(state, active_row=target_row, score=state.score + 1)


# BR-3 §Rule, §1, §2: Movement shifts one cell and rotation applies wall kicks
# BR-1 §Rule: A piece cannot overlap walls, floor, or locked cells
# DD-1 §v2: Game state
# UC-2 §3, §3b1, §5a1: Play a game of Tetris
def _rotate(state: GameState, delta_rotation: int) -> GameState:
    if state.paused or state.game_over:
        return state
    target_rotation = (state.active_rotation + delta_rotation) % 4
    for dx in WALL_KICK_OFFSETS:
        target_col = state.active_col + dx
        if is_valid_position(
            state.board,
            state.active_shape,
            target_rotation,
            state.active_row,
            target_col,
        ):
            return replace(
                state,
                active_rotation=target_rotation,
                active_col=target_col,
            )
    return state


# BR-3 §Rule, §1, §2: Movement shifts one cell and rotation applies wall kicks
def rotate_cw(state: GameState) -> GameState:
    return _rotate(state, 1)


# BR-3 §Rule, §1, §2: Movement shifts one cell and rotation applies wall kicks
def rotate_ccw(state: GameState) -> GameState:
    return _rotate(state, -1)


# UC-2 §3b, §3b1, §5a1: Play a game of Tetris
# IO-1: Keyboard controls
def toggle_pause(state: GameState) -> GameState:
    if state.game_over:
        return state
    return replace(state, paused=not state.paused)


# UC-2 §3c, §3c1: Play a game of Tetris
# IO-1: Keyboard controls
def restart(rng: random.Random | None = None) -> GameState:
    return new_game(rng)


# UC-1 §1, §2, §3, §4, §4a, §4a1: Lock active piece and clear completed lines
# BR-5 §Rule, §1, §2: A piece that cannot descend locks, clears filled rows, and awards points
# BR-4 §Rule, §1, §2: Gravity advances the active piece on a level-dependent interval
# BR-2 §Rule: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
# BR-6 §Rule, §1, §2: A session ends in top-out when a newly spawned piece overlaps locked blocks
# UL-5: Line clear
# UL-7: Top-out
# DD-1 §v1, §v3: Game state
def lock_and_clear(
    state: GameState,
    rng: random.Random | None = None,
) -> GameState:
    rows = [list(row) for row in state.board]
    for r, c in piece_cells(
        state.active_shape,
        state.active_rotation,
        state.active_row,
        state.active_col,
    ):
        rows[r][c] = state.active_shape

    remaining_rows = [
        tuple(row) for row in rows if any(cell is None for cell in row)
    ]
    cleared = len(rows) - len(remaining_rows)
    empty_row = (None,) * BOARD_COLS
    new_board = tuple([empty_row] * cleared + remaining_rows)

    new_score = state.score + LINE_CLEAR_POINTS[cleared] * state.level
    new_lines = state.lines + cleared
    new_level = 1 + new_lines // 10

    spawned_shape = state.next_shape
    spawn_row, spawn_col = spawn_position(spawned_shape)
    next_shape, next_bag = draw_piece(list(state.bag), rng)
    game_over = not is_valid_position(
        new_board,
        spawned_shape,
        0,
        spawn_row,
        spawn_col,
    )

    return replace(
        state,
        board=new_board,
        active_shape=spawned_shape,
        active_rotation=0,
        active_row=spawn_row,
        active_col=spawn_col,
        next_shape=next_shape,
        bag=tuple(next_bag),
        score=new_score,
        lines=new_lines,
        level=new_level,
        game_over=game_over,
    )


# BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
# IO-1: Keyboard controls
# UC-2 §3a, §3a1, §3b1, §5a1: Play a game of Tetris
def hard_drop(
    state: GameState,
    rng: random.Random | None = None,
) -> GameState:
    if state.paused or state.game_over:
        return state
    target_row = state.active_row
    while is_valid_position(
        state.board,
        state.active_shape,
        state.active_rotation,
        target_row + 1,
        state.active_col,
    ):
        target_row += 1
    rows_dropped = target_row - state.active_row
    dropped = replace(
        state,
        active_row=target_row,
        score=state.score + 2 * rows_dropped,
    )
    return lock_and_clear(dropped, rng)


# UL-6: Gravity tick
# UC-2 §4, §4a, §4a1, §3b1, §5a1: Play a game of Tetris
# BR-4 §Rule: Gravity advances the active piece on a level-dependent interval
# BR-5 §Rule: A piece that cannot descend locks, clears filled rows, and awards points
def gravity_tick(
    state: GameState,
    rng: random.Random | None = None,
) -> GameState:
    if state.paused or state.game_over:
        return state
    target_row = state.active_row + 1
    if is_valid_position(
        state.board,
        state.active_shape,
        state.active_rotation,
        target_row,
        state.active_col,
    ):
        return replace(state, active_row=target_row)
    return lock_and_clear(state, rng)
