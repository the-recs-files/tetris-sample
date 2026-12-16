# the-recs-files: Tetris

A minimum viable command-line Tetris game in Python 3 (standard library + `curses`, zero external dependencies), laid out as standing records and reified as code using the [`the-recs-files`](https://github.com/Trevoke/the-recs-files) agentic workflow.

## Live Records Showcase (GitHub Pages)

Browse the interactive standing-records graph — all **21 standing records**, **66 RelateDB edges**, and **361 clickable code & test citations** linking every rule and use case directly to `src/tetris/` and `tests/` — at:

**https://the-recs-files.github.io/tetris-sample/**

The site lives under `site/` and deploys automatically via [`.github/workflows/pages.yml`](.github/workflows/pages.yml) on push to `congruence`. To regenerate `site/records-graph.json` from a local RelateDB store:

```sh
python3 tools/export_records_graph.py --database ~/.local/share/recs/store-tetris
```

## Play Tetris

```sh
./tetris
# or
PYTHONPATH=src python3 -m tetris
```

**Controls:**
- `Left` / `Right` or `A` / `D` — Move active piece
- `Down` or `S` — Soft drop (+1 pt/row)
- `Up` / `W` / `X` — Rotate clockwise (with wall kicks)
- `Z` — Rotate counter-clockwise (with wall kicks)
- `Space` — Hard drop (+2 pts/row)
- `P` — Pause / resume
- `R` — Restart
- `Q` — Quit

## Run Tests

```sh
python3 -m unittest discover -s tests -v
```

All 58 unit tests verify the pure-logic game engine (`pieces.py`, `state.py`, `engine.py`), terminal renderer (`renderer.py`), and curses input/loop adapter (`cli.py`) deterministically without requiring a live TTY.

## Exploring the RelateDB Store (`records-store` branch)

A clean snapshot of the project's RelateDB store (`store-tetris/`) is published on a separate orphan branch, **[`records-store`](../../tree/records-store)**, keeping binary database files off the primary `congruence` branch.

To fetch the store snapshot and explore it live with the included self-contained local graph explorer (`./relate-ui`, which wraps `relate serve --read-only=live --http`):

```sh
git fetch origin records-store
git worktree add ../tetris-records-store origin/records-store
./relate-ui --database ../tetris-records-store/store-tetris
```

Then open `http://127.0.0.1:4795/` to browse the full RelateDB graph and run live Cypher queries.

*(Requires the `relate` binary at `.relate/bin/relate` or via `--relate-bin` / `RECS_RELATE_BIN`.)*

## How This Codebase Was Put Together

1. **Vision:** [`docs/vision.org`](docs/vision.org)
2. **Standing records (`TRF-1`):** [`docs/proposals/mvp-tetris.org`](docs/proposals/mvp-tetris.org) — 21 accepted records (`BC-1`, `UL-1`–`UL-8`, `ADR-1`, `DD-1`, `IO-1`, `UI-1`, `BR-1`–`BR-6`, `UC-1`, `UC-2`) verified with `recs-db check citations`.
3. **JIT planning:** [`docs/trf/TRF-1/epics.md`](docs/trf/TRF-1/epics.md) — planned one epic, story, and task at a time against the live codebase, with every task marked `carried-out` at its commit SHA.
4. **TDD reification:** `src/tetris/` and `tests/`, where every comment is a citation pointing to the standing record section it reifies.
