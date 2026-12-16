# RelateDB Records Store Snapshot (`records-store`)

This orphan branch holds a clean snapshot of the RelateDB store (`store-tetris/`)
for [`the-recs-files/tetris-sample`](https://github.com/the-recs-files/tetris-sample)
(21 standing records from proposal `TRF-1`).

To inspect it locally from the `congruence` branch:

```sh
git fetch origin records-store
git worktree add ../tetris-records-store origin/records-store
./relate-ui --database ../tetris-records-store/store-tetris
```
