from pathlib import Path
import random
import sys
import unittest

_SRC = str(Path(__file__).resolve().parent.parent / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from tetris.pieces import (
    ROTATIONS,
    SHAPES,
    draw_piece,
    new_bag,
    piece_cells,
    spawn_position,
)


def _is_orthogonally_connected(cells: tuple[tuple[int, int], ...]) -> bool:
    if not cells:
        return False
    remaining = set(cells)
    stack = [cells[0]]
    visited = {cells[0]}
    while stack:
        r, c = stack.pop()
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if (nr, nc) in remaining and (nr, nc) not in visited:
                visited.add((nr, nc))
                stack.append((nr, nc))
    return visited == remaining


class TestPieces(unittest.TestCase):
    def test_standard_tetromino_shapes_and_orientations(self) -> None:
        # UL-2: Tetromino
        self.assertEqual(
            SHAPES,
            ("I", "O", "T", "S", "Z", "J", "L"),
            "SHAPES contains the seven standard tetrominoes",
        )
        # UL-2: Tetromino
        self.assertEqual(
            set(ROTATIONS.keys()),
            set(SHAPES),
            "ROTATIONS defines orientations for every standard tetromino",
        )
        for shape in SHAPES:
            orientations = ROTATIONS[shape]
            # DD-1 §v2: Game state
            self.assertEqual(
                len(orientations),
                4,
                f"{shape} defines four clockwise orientations",
            )
            for rotation, cells in enumerate(orientations):
                # UL-2: Tetromino
                self.assertEqual(
                    len(cells),
                    4,
                    f"{shape} orientation {rotation} has four unit blocks",
                )
                # UL-2: Tetromino
                self.assertEqual(
                    len(set(cells)),
                    4,
                    f"{shape} orientation {rotation} has four distinct cells",
                )
                # UL-2: Tetromino
                self.assertTrue(
                    _is_orthogonally_connected(cells),
                    f"{shape} orientation {rotation} blocks are orthogonally connected",
                )

    def test_i_tetromino_clockwise_srs_orientations(self) -> None:
        # BR-3 §1: Movement shifts one cell and rotation applies wall kicks
        self.assertEqual(
            ROTATIONS["I"],
            (
                ((1, 0), (1, 1), (1, 2), (1, 3)),
                ((0, 2), (1, 2), (2, 2), (3, 2)),
                ((2, 0), (2, 1), (2, 2), (2, 3)),
                ((0, 1), (1, 1), (2, 1), (3, 1)),
            ),
            "I tetromino uses standard 4x4 clockwise SRS offsets",
        )

    def test_three_by_three_tetrominoes_stay_within_three_by_three_bounds(self) -> None:
        for shape in ("T", "S", "Z", "J", "L"):
            for rotation, cells in enumerate(ROTATIONS[shape]):
                for dr, dc in cells:
                    # BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
                    self.assertIn(
                        dr,
                        (0, 1, 2),
                        f"{shape} orientation {rotation} row offset stays in 0..2",
                    )
                    # BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks
                    self.assertIn(
                        dc,
                        (0, 1, 2),
                        f"{shape} orientation {rotation} column offset stays in 0..2",
                    )

    def test_o_piece_cells_at_row_zero_columns_four_and_three(self) -> None:
        # BR-1 §1: A piece cannot overlap walls, floor, or locked cells
        self.assertEqual(
            piece_cells("O", 0, 0, 4),
            ((0, 4), (0, 5), (1, 4), (1, 5)),
            "O piece at (0, 4) occupies rows 0..1 and columns 4..5",
        )
        # BR-1 §1: A piece cannot overlap walls, floor, or locked cells
        self.assertEqual(
            piece_cells("O", 0, 0, 3),
            ((0, 3), (0, 4), (1, 3), (1, 4)),
            "O piece at (0, 3) occupies rows 0..1 and columns 3..4",
        )

    def test_piece_cells_wraps_rotation_modulo_four(self) -> None:
        # DD-1 §v2: Game state
        self.assertEqual(
            piece_cells("T", 4, 2, 3),
            piece_cells("T", 0, 2, 3),
            "rotation 4 wraps to orientation 0",
        )
        # DD-1 §v2: Game state
        self.assertEqual(
            piece_cells("T", -1, 2, 3),
            piece_cells("T", 3, 2, 3),
            "rotation -1 wraps to orientation 3",
        )

    def test_spawn_position_places_active_piece_at_top_center(self) -> None:
        # UC-2 §1: Play a game of Tetris
        self.assertEqual(
            spawn_position("O"),
            (0, 4),
            "O spawns at row 0, column 4",
        )
        for shape in ("I", "T", "S", "Z", "J", "L"):
            # UC-1 §4: Lock active piece and clear completed lines
            self.assertEqual(
                spawn_position(shape),
                (0, 3),
                f"{shape} spawns at row 0, column 3",
            )

    def test_drawing_seven_consecutive_pieces_yields_each_shape_once(self) -> None:
        rng = random.Random(42)
        bag = new_bag(rng)
        drawn: list[str] = []
        current_bag = bag
        for _ in range(7):
            shape, current_bag = draw_piece(current_bag, rng)
            drawn.append(shape)
        # BR-2 §1: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertEqual(
            len(drawn),
            7,
            "seven draws yield seven pieces",
        )
        # BR-2 §1: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertEqual(
            set(drawn),
            set(SHAPES),
            "seven consecutive draws contain each standard tetromino once",
        )
        # BR-2 §Rule: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertEqual(
            current_bag,
            [],
            "bag is empty after drawing all seven pieces",
        )
        # BR-2 §Rule: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertEqual(
            len(bag),
            7,
            "draw_piece does not mutate the caller's bag",
        )

    def test_drawing_eighth_piece_refills_and_deals_from_fresh_bag(self) -> None:
        rng = random.Random(99)
        bag = new_bag(rng)
        for _ in range(7):
            _, bag = draw_piece(bag, rng)
        eighth, remaining = draw_piece(bag, rng)
        # BR-2 §2: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertIn(
            eighth,
            SHAPES,
            "eighth piece is a standard tetromino from the refilled bag",
        )
        # BR-2 §2: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertEqual(
            len(remaining),
            6,
            "refilled bag retains six remaining pieces after dealing the first",
        )
        # BR-2 §2: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertEqual(
            set([eighth, *remaining]),
            set(SHAPES),
            "refilled bag contains all seven standard tetrominoes exactly once",
        )
        # BR-2 §Rule: Pieces are drawn from a shuffled seven-bag of standard tetrominoes
        self.assertEqual(
            bag,
            [],
            "caller's empty bag is not mutated on refill",
        )


if __name__ == "__main__":
    unittest.main()
