---
carried-out: 3d45a78e9f22b1ceb77c554193c8de8691f1d3d0
---

# Epic 1, Story 1, Task 1: Tetromino shapes, orientations, and seven-bag generator

1. Create `src/tetris/__init__.py` as an empty Python 3 package marker under `ADR-1 §Decision: Build the game in Python 3 stdlib and curses with a pure-logic engine`.
2. Create `src/tetris/pieces.py` using only Python 3 standard library modules (`random`, `typing`), under `ADR-1 §Decision: Build the game in Python 3 stdlib and curses with a pure-logic engine`:
   - Define `SHAPES: tuple[str, ...] = ("I", "O", "T", "S", "Z", "J", "L")` and `ROTATIONS: dict[str, tuple[tuple[tuple[int, int], ...], ...]]` giving four clockwise orientations (`0..3`) of four orthogonally connected `(dr, dc)` unit-block offsets per shape, reifying `UL-2: Tetromino` (Tetris) and `DD-1 §v2: Game state`:
     - `O` uses `((0, 0), (0, 1), (1, 0), (1, 1))` in all four orientations so `(row=0, col=4)` occupies rows `0..1`, columns `4..5` (`BR-1 §1, §2: A piece cannot overlap walls, floor, or locked cells`).
     - `I` uses standard 4x4 SRS offsets: `0: ((1, 0), (1, 1), (1, 2), (1, 3))`, `1: ((0, 2), (1, 2), (2, 2), (3, 2))`, `2: ((2, 0), (2, 1), (2, 2), (2, 3))`, `3: ((0, 1), (1, 1), (2, 1), (3, 1))` (`BR-3 §1: Movement shifts one cell and rotation applies wall kicks`).
     - `T`, `S`, `Z`, `J`, `L` use standard 3x3 SRS clockwise orientations within rows `0..2` and columns `0..2`.
   - Define `piece_cells(shape: str, rotation: int, row: int, col: int) -> tuple[tuple[int, int], ...]` returning the four `(r, c)` playfield coordinates for orientation `rotation % 4` (`DD-1 §v2: Game state`).
   - Define `spawn_position(shape: str) -> tuple[int, int]` returning `(0, 4)` for `"O"` and `(0, 3)` for all other shapes so newly spawned pieces start at top center (`UC-1 §4: Lock active piece and clear completed lines`, `UC-2 §1: Play a game of Tetris`).
   - Define `new_bag(rng: random.Random | None = None) -> list[str]` returning a freshly shuffled list containing one copy of each of the seven standard shapes, and `draw_piece(bag: list[str], rng: random.Random | None = None) -> tuple[str, list[str]]` dealing the next shape from `bag` without mutating the caller's list and refilling with `new_bag(rng)` whenever empty (`BR-2 §Rule, §1, §2: Pieces are drawn from a shuffled seven-bag of standard tetrominoes`).
3. Create `tests/test_pieces.py` using `unittest` (`ADR-1 §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`):
   - Verify all seven shapes have four orientations of four distinct orthogonally connected unit blocks (`UL-2: Tetromino` (Tetris), `DD-1 §v2: Game state`).
   - Verify `O` piece cells at `(0, 4)` and `(0, 3)` match `BR-1 §1: A piece cannot overlap walls, floor, or locked cells`.
   - Verify drawing seven consecutive pieces from a fresh bag yields each of `I, O, T, S, Z, J, L` exactly once (`BR-2 §1: Pieces are drawn from a shuffled seven-bag of standard tetrominoes`).
   - Verify drawing an eighth piece after the bag empties refills a fresh shuffled seven-bag and deals its first piece (`BR-2 §2: Pieces are drawn from a shuffled seven-bag of standard tetrominoes`).
4. Run `PYTHONPATH=src python3 -m unittest tests.test_pieces -v` and confirm all tests pass.
