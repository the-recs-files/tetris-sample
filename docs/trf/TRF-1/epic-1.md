# Epic 1: Pure-logic Tetris engine and deterministic unit test suite

## Story 1: Tetromino definitions, seven-bag generator, and GameState model

- **Stakeholder**: Record keeper (foundational pure-logic domain model and state invariants).
- **Records reified**:
  - `ADR-1 §Decision, §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`
  - `DD-1 §v1, §v2, §v3: Game state`
  - `BR-1 §Rule, §1, §2: A piece cannot overlap walls, floor, or locked cells`
  - `BR-2 §Rule, §1, §2: Pieces are drawn from a shuffled seven-bag of standard tetrominoes`
  - `UL-1: Playfield` (Tetris), `UL-2: Tetromino` (Tetris), `UL-3: Active piece` (Tetris), `UL-4: Bag` (Tetris), `UL-8: Game state` (Tetris)
- **Reification checks**:
  - `PYTHONPATH=src python3 -m unittest tests.test_pieces tests.test_state -v` passes all checks for the seven shapes, 4 clockwise orientations, 7-bag dealing/refilling, `GameState` invariants `v1`..`v3`, and `BR-1` boundary/locked-cell collision rules.

## Story 2: Pure-logic game engine for movement, rotation, gravity, line clears, scoring, and top-out

- **Stakeholder**: Player (complete classic Tetris gameplay rules verified deterministically).
- **Records reified**:
  - `ADR-1 §Decision, §Consequences: Build the game in Python 3 stdlib and curses with a pure-logic engine`
  - `BR-1 §Rule, §1, §2: A piece cannot overlap walls, floor, or locked cells`
  - `BR-2 §Rule, §1, §2: Pieces are drawn from a shuffled seven-bag of standard tetrominoes`
  - `BR-3 §Rule, §1, §2: Movement shifts one cell and rotation applies wall kicks`
  - `BR-4 §Rule, §1, §2: Gravity advances the active piece on a level-dependent interval`
  - `BR-5 §Rule, §1, §2: A piece that cannot descend locks, clears filled rows, and awards points`
  - `BR-6 §Rule, §1, §2: A session ends in top-out when a newly spawned piece overlaps locked blocks`
  - `UC-1 §1, §2, §3, §4, §4a, §4a1: Lock active piece and clear completed lines`
  - `UC-2 §1, §3, §3a, §3a1, §3b, §3b1, §3c, §3c1, §4, §4a, §4a1, §5a: Play a game of Tetris`
  - `UL-5: Line clear` (Tetris), `UL-6: Gravity tick` (Tetris), `UL-7: Top-out` (Tetris), `UL-8: Game state` (Tetris)
- **Reification checks**:
  - `PYTHONPATH=src python3 -m unittest discover -s tests -v` passes all movement, wall-kick rotation, soft/hard drop, pause/restart, gravity interval/tick, line-clear scoring, level progression, and top-out tests.
