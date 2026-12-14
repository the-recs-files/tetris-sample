# ADR-1 §Decision: Build the game in Python 3 stdlib and curses with a pure-logic engine
import random

# UL-2: Tetromino
SHAPES: tuple[str, ...] = ("I", "O", "T", "S", "Z", "J", "L")

# UL-2: Tetromino
# DD-1 §v2: Game state
ROTATIONS: dict[str, tuple[tuple[tuple[int, int], ...], ...]] = {
    # BR-3 §1: Movement shifts one cell and rotation applies wall kicks
    "I": (
        ((1, 0), (1, 1), (1, 2), (1, 3)),
        ((0, 2), (1, 2), (2, 2), (3, 2)),
        ((2, 0), (2, 1), (2, 2), (2, 3)),
        ((0, 1), (1, 1), (2, 1), (3, 1)),
    ),
    # BR-1 §1, §2: A piece cannot overlap walls, floor, or locked cells
    "O": (
        ((0, 0), (0, 1), (1, 0), (1, 1)),
        ((0, 0), (0, 1), (1, 0), (1, 1)),
        ((0, 0), (0, 1), (1, 0), (1, 1)),
        ((0, 0), (0, 1), (1, 0), (1, 1)),
    ),
    "T": (
        ((0, 1), (1, 0), (1, 1), (1, 2)),
        ((0, 1), (1, 1), (1, 2), (2, 1)),
        ((1, 0), (1, 1), (1, 2), (2, 1)),
        ((0, 1), (1, 0), (1, 1), (2, 1)),
    ),
    "S": (
        ((0, 1), (0, 2), (1, 0), (1, 1)),
        ((0, 1), (1, 1), (1, 2), (2, 2)),
        ((1, 1), (1, 2), (2, 0), (2, 1)),
        ((0, 0), (1, 0), (1, 1), (2, 1)),
    ),
    "Z": (
        ((0, 0), (0, 1), (1, 1), (1, 2)),
        ((0, 2), (1, 1), (1, 2), (2, 1)),
        ((1, 0), (1, 1), (2, 1), (2, 2)),
        ((0, 1), (1, 0), (1, 1), (2, 0)),
    ),
    "J": (
        ((0, 0), (1, 0), (1, 1), (1, 2)),
        ((0, 1), (0, 2), (1, 1), (2, 1)),
        ((1, 0), (1, 1), (1, 2), (2, 2)),
        ((0, 1), (1, 1), (2, 0), (2, 1)),
    ),
    "L": (
        ((0, 2), (1, 0), (1, 1), (1, 2)),
        ((0, 1), (1, 1), (2, 1), (2, 2)),
        ((1, 0), (1, 1), (1, 2), (2, 0)),
        ((0, 0), (0, 1), (1, 1), (2, 1)),
    ),
}


# DD-1 §v2: Game state
def piece_cells(
    shape: str,
    rotation: int,
    row: int,
    col: int,
) -> tuple[tuple[int, int], ...]:
    offsets = ROTATIONS[shape][rotation % 4]
    return tuple((row + dr, col + dc) for dr, dc in offsets)


# UC-1 §4: Lock active piece and clear completed lines
# UC-2 §1: Play a game of Tetris
def spawn_position(shape: str) -> tuple[int, int]:
    if shape == "O":
        return (0, 4)
    return (0, 3)


# BR-2 §Rule, §1: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
def new_bag(rng: random.Random | None = None) -> list[str]:
    bag = list(SHAPES)
    shuffler = rng if rng is not None else random
    shuffler.shuffle(bag)
    return bag


# BR-2 §Rule, §1, §2: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
def draw_piece(
    bag: list[str],
    rng: random.Random | None = None,
) -> tuple[str, list[str]]:
    current = list(bag) if bag else new_bag(rng)
    return current[0], current[1:]
