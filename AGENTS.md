# How to work with this project

This project keeps records as the source of truth for its code, and uses strict
taxonomy and terminology. Speak using this language, refer to these concepts.
Where a concept or a word is missing, first attempt to combine existing concepts,
or build on top of it.

The records are the source of truth for the code. The record keeper is the
source of truth for the records. During autonomous runs directed by the record
keeper, proposals are still drafted, checked with `recs-db check form`, proposed
with `recs-db propose` (or `supersede`), and accepted with `recs-db accept`.

## The reification modality

This project's reification modality is `code`: Python 3 command-line application
under `src/tetris/` and tests under `tests/`, run with `python3 -m unittest discover -s tests -v`.

## The records store (`recs-db`)

The records are kept in the records store at `/home/stag/.local/share/recs/store-tetris`,
behind the service on `127.0.0.1:4792` (Relate Bolt on `127.0.0.1:17689`), and
read/written with `recs-db`, run from `recs_db/` with `RECS_SERVICE=http://127.0.0.1:4792 ./recs-db`:

- `show ID`: a record, its text and its status.
- `search WORDS`: the records whose text holds the words.
- `uses ID`, `cites ID`, `cited-by ID`: the edges of a record.
- `lineage ID`: the records a record supersedes, and its successors.
- `context USE-CASE`: the neighbourhood of a use case.
- `projection KIND`: the standing records of a kind (UC, BR, UI, SG, IO, DD, PERF, UL, BC, ADR); `--proposed` lists its proposals.
- `proposals`, `proposal TRF-N`: the open proposals and a proposal.
- `check form FILE`, `check citations`: a proposal file as a dry run, and the standing records that cite one no longer standing.

The vision is `docs/vision.org`, a single file with no identifiers.
Proposal files are committed under `docs/proposals/`.

If `curl -s http://127.0.0.1:4792/projections/ADR` answers nothing, start the
service from `service/`:

```sh
RECS_PORT=4792 RECS_RELATE_ADDRESS=bolt://127.0.0.1:17689 RECS_RELATE_BIN=$PWD/../.relate/bin/relate RECS_STORE=$HOME/.local/share/recs/store-tetris nohup mix run --no-halt </dev/null >/tmp/recs-service-tetris.log 2>&1 &
```

## Records are read through recs-db

Open a record with `RECS_SERVICE=http://127.0.0.1:4792 ./recs-db show ID` before
you cite a section of it, measure code, a test, a plan or a design against it,
assert its text, propose a change to it, or frame a question with it. Its title
tells you which records bear on the work; it is never the evidence that
something conforms.

## Citing a record

- A citation is the record name, with every section the sentence means after
  the identifier, each written out with its key, in the record's order, in
  backticks, on one line: `UC-1 §2, §3a: Play a game of Tetris`. A term is given
  with its bounded context after its citation: `UL-1: Playfield` (Game).
- The first time a reply refers to a record or a section, cite it with its full
  title and quote or summarize its sections below.
- Later, refer to it by its citation, its title in backticks, or a description
  of it; never by the identifier alone.

## How to work on the reification

A comment in code or a test is a citation and nothing else, one to a line, of
one of two kinds: a record, by its record name and the section carrying the
claim (`# BR-1 §Rule: A piece cannot overlap walls, floor, or locked cells`); or
a heading of `docs/knowledge-base/`, where the code performs a technical
operation whose reason the code does not show. It never restates what it points
at. Where the claim rests on a business rule, the business rule is cited. A
test's check message says what the check asserts; the record it rests on is a
citation line above the check. Any other comment is replaced by the citation a
record supports, or removed.

## Which skills to use

This project's development flow lives in the `recs-*` skills under `skills/`:
`recs-brainstorming`, `recs-writing-records`, `recs-writing-plans`,
`recs-executing-plans`, `recs-subagent-driven-development`,
`recs-test-driven-development`, `recs-systematic-debugging`,
`recs-requesting-code-review`, `recs-receiving-code-review`,
`recs-verification-before-completion`, `recs-using-git-worktrees`,
`recs-finishing-a-development-branch`.
