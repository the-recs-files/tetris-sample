# Inferences for TRF-1

Decisions not stated in a single record, inferred from combining the standing records of `TRF-1`.

## 1. Tetromino rotation matrices and spawn coordinates

- **Records combined**: `UL-2: Tetromino` (Tetris), `DD-1 §v2: Game state`, `BR-1 §1, §2: A piece cannot overlap walls, floor, or locked cells`, `BR-3 §Rule, §1: Movement shifts one cell and rotation applies wall kicks`, `UI-1: The terminal screen during a Tetris session`.
- **Inference**:
  - Each of the seven standard `UL-2: Tetromino` (Tetris) shapes (`I`, `O`, `T`, `S`, `Z`, `J`, `L`) defines four clockwise orientation states (`0..3`) as relative `(dr, dc)` cell offsets within a 4x4 bounding box (matching the `[next piece 4x4]` preview in `UI-1: The terminal screen during a Tetris session`).
  - The `O` tetromino uses offsets `(0, 0), (0, 1), (1, 0), (1, 1)` across all four orientations so that at `(activeRow=0, activeCol=4)` its blocks occupy rows `0..1` and columns `4..5`, and at `(activeRow=18, activeCol=0)` shifting left to `-1` or down to `19` leaves columns `0..9` or reaches row `20`, matching `BR-1 §1, §2: A piece cannot overlap walls, floor, or locked cells`.
  - The `I` tetromino uses standard 4x4 SRS offsets: orientation 0 `[(1, 0), (1, 1), (1, 2), (1, 3)]`, orientation 1 `[(0, 2), (1, 2), (2, 2), (3, 2)]`, orientation 2 `[(2, 0), (2, 1), (2, 2), (2, 3)]`, orientation 3 `[(0, 1), (1, 1), (2, 1), (3, 1)]`. When oriented vertically against the right wall (blocks at column 9), clockwise rotation crosses column 9 at offset `0` and succeeds with a negative horizontal kick (`-1` or `-2`) from `0, -1, +1, -2, +2`, matching `BR-3 §Rule, §1: Movement shifts one cell and rotation applies wall kicks`.
  - The `T`, `S`, `Z`, `J`, and `L` tetrominoes use standard 3x3 SRS clockwise orientations within rows `0..2` and columns `0..2`.
  - At spawn, `activeRotation = 0`, `activeRow = 0`, and `activeCol = 4` for `O` or `activeCol = 3` for all other shapes, placing every newly spawned `UL-3: Active piece` (Tetris) at the top center of the 10-column `UL-1: Playfield` (Tetris).

## 2. Deterministic RNG injection for seven-bag shuffling

- **Records combined**: `ADR-1 §Decision, §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`, `BR-2 §Rule: Pieces are drawn from a shuffled seven-bag of standard tetrominoes`.
- **Inference**: Seven-bag functions (`new_bag`, `draw_piece`) accept an optional `rng: random.Random | None = None` parameter and return fresh lists without mutating the caller's bag so `unittest` suites can verify shuffling and refilling deterministically.

## 3. Input and soft-drop guards while paused, at top-out, or blocked

- **Records combined**: `IO-1: Keyboard controls`, `BR-1 §Rule: A piece cannot overlap walls, floor, or locked cells`, `BR-3 §Rule: Movement shifts one cell and rotation applies wall kicks`, `UC-2 §3b1, §5a1: Play a game of Tetris`.
- **Inference**:
  - `soft_drop` awards `1` point only when the `UL-3: Active piece` (Tetris) actually descends by one row; if blocked by the floor or a locked cell, the position and score remain unchanged.
  - While `paused` is `True`, movement, rotation, and drops are no-ops; `toggle_pause` and `restart` remain active.
  - While `game_over` is `True`, movement, rotation, drops, and `toggle_pause` are no-ops; only `restart` acts.

## 4. Line-clear scoring uses the level prior to incrementing cleared lines

- **Records combined**: `UC-1 §2, §3: Lock active piece and clear completed lines`, `BR-4 §Rule: Gravity advances the active piece on a level-dependent interval`, `BR-5 §Rule: A piece that cannot descend locks, clears filled rows, and awards points`.
- **Inference**: In `UC-1 §2, §3: Lock active piece and clear completed lines`, step 2 removes filled rows and adds line-clear points multiplied by the current level before step 3 updates `lines` and recalculates `level`. Therefore `lock_and_clear` multiplies `LINE_CLEAR_POINTS[cleared]` by `state.level` before recalculating `new_level = 1 + new_lines // 10`.

## 5. Package entry point and CLI launcher

- **Records combined**: `ADR-1 §Decision: Build the game in Python 3 stdlib and curses with a pure-logic engine`, `UC-2 §Trigger: Play a game of Tetris`.
- **Inference**: Provide `src/tetris/__main__.py` so the game launches via `PYTHONPATH=src python3 -m tetris`, and an executable `./tetris` script at the repository root that prepends `src/` to `sys.path` and invokes `tetris.cli.main()`.
