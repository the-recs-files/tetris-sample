# ADR-1 §Decision: Build the game in Python 3 stdlib and curses with a pure-logic engine
from dataclasses import replace
import random

from tetris.pieces import draw_piece, spawn_position
from tetris.state import GameState, empty_board, is_valid_position

# BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
WALL_KICK_OFFSETS: tuple[int, ...] = (0, -1, 1, -2, 2)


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
