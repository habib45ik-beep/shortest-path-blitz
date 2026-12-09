# Shortest Path Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/habib45ik-beep/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/habib45ik-beep/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast single-source shortest path solver for large sparse directed graphs
with non-negative integer edge weights, written in Python 3.13 (standard
library only).

## The task

One case per run: the first line holds `N M Q`, then `M` lines `u v w`
(a directed edge from `u` to `v` of weight `w`), then `Q` lines `s t`
(a query). For every query the program writes one line with the exact
minimum total weight from `s` to `t`, or `-1` when `t` is unreachable.
`s == t` answers `0`. Answers are exact integers (paths can pass 2^53).

The program reads the case from `/input/<id>.in` (the only file in
`/input`) and writes its answers to `/output/<id>.out`. Standard input
and output are not used.

## Solver approach

Dijkstra with a binary heap (`heapq`), once per distinct query source,
stopping as soon as every target of that source is settled — so work is
bounded by the sources' reach, never by `N * sources` or `Q * search`:

- **Fast parsing:** the whole input is read as bytes and converted with
  one `map(int, data.split())` pass.
- **Adjacency lists** of `(v, w)` tuples; parallel edges and self-loops
  are kept as-is (Dijkstra handles them; a self-loop can never improve
  a non-negative shortest path).
- **No per-source O(N) reset:** distances live in one array with a
  big-int `INF` sentinel (`1 << 62`, above any possible path total of
  ~10^16); a `touched` list records every node whose distance was set
  so only those entries are reset to `INF` after the source finishes.
- **Targets stamped, not searched:** a stamped array marks the current
  source's targets, so settling a node is one array lookup instead of a
  dict lookup per heap pop; answers are written the moment a target is
  settled, and the search stops the instant the last target is settled.
- **Exact integers throughout:** no floats anywhere, so answers past
  2^53 stay exact; zero-weight edges and zero-weight cycles work.

## How to run

```sh
python3 main.py
```

Reads `/input/<id>.in`, writes `/output/<id>.out`. For local testing,
`python3 main.py <input.in> <output.out>` runs one case directly.

## License

MIT — see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=kt84fn4a&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
