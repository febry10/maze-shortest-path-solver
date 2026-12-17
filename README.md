# maze-shortest-path-solver

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/febry10/maze-shortest-path-solver/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/febry10/maze-shortest-path-solver/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Fastest Python 3.13 maze shortest-path solver — entry for the
[make.fun bounty](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
"Fastest Python 3.13 Maze Shortest-Path Solver". Reads mazes from
`/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes one answer line
per maze to `/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`): the fewest
4-directional moves from `S` to `E`, or `-1` if `E` cannot be reached.

## How it is fast

- **Bidirectional BFS, one level at a time** — the smaller frontier is
  expanded first; the search stops as soon as the frontiers meet, and
  the best candidate of that whole meeting level is the exact
  shortest-path length.
- **Corridor walk** — when a frontier narrows to a single cell, the
  search walks the corridor step by step with no per-level list
  allocation, which is where long thin serpentine mazes used to lose
  time against plain BFS.
- **Padded byte grid** — the maze is copied into a grid with a wall
  border, so the inner loop needs no bounds checks (no wrapping bugs
  at the edges either).
- **One lookup per neighbour** — wall cells are pre-marked in the
  visited array, so each neighbour test is a single array lookup.
- **Open grids answered directly** — a maze with no walls at all is
  answered with the Manhattan distance (one C-speed scan for `#`).
- **Fast parsing** — the whole input file is read as bytes once;
  `S`/`E` are found with `bytes.find`.

Standard library only, no network.

## Run it

```sh
python3 -P -s main.py
```

## License

MIT — see [LICENSE](LICENSE).

---

<sub>Entered on [make.fun](https://make.fun/?ref=xttqesbf&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
