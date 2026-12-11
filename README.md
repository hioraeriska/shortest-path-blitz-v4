# Shortest Path Blitz v4: Fastest Solver Wins

[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/hioraeriska/shortest-path-blitz-v4/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/hioraeriska/shortest-path-blitz-v4/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Entry for the [Shortest Path Blitz](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) bounty on make.fun — a Python 3.13 program answering shortest-path queries on large sparse directed graphs with non-negative integer edge weights. v4 is a fresh rewrite: same exact answers, less CPU time, and a search strategy chosen from the input's own weight scale.

## How it works

`main.py` reads one case from `/input/<id>.in` (`MAKEFUN_INPUT_DIR`, default `/input`) and writes one answer line per query to `/output/<id>.out` (`MAKEFUN_OUTPUT_DIR`, default `/output`). Unreachable targets answer `-1`; a query to its own node answers `0`. All arithmetic is exact integer arithmetic — answers can pass 2^53 and no float ever appears.

- **Teardown and GC**: the cyclic garbage collector is disabled up front (the solver builds no reference cycles), and once the output file is written and closed the program exits via `os._exit(0)`, skipping interpreter shutdown.
- **Parsing**: for large inputs the separators are translated to commas and the C scanner behind the `json` module (`_json`, imported directly so the `json` package never loads) reads the case as one integer array. Small inputs keep the split path.
- **Adjacency** is flat — `adj[u]` is `[w0, v0, w1, v1, ...]` — built with one `zip` over strided slices, allocating no per-edge tuple.
- **Grouping**: queries group by source once; repeated pairs and shared sources reuse one search.
- **Search choice**: a sampled median edge weight picks the queue. Ordinary weight scales run delta-stepping — coarse distance buckets (`distance >> S`, with `S` from the median weight's bit length) whose relaxations are list appends instead of heap operations; tiny weights degenerate to a Dial bucket queue. Astronomical weights (median past 2^30, e.g. the long-chain shape) run a packed-integer binary heap (`(distance << 15) | node`) with single-out-edge chain hops followed inline when the hop is provably next. Many-source cases reuse one distance array with touched-node reset and early exit once a source's targets are settled; few-target sources early-exit the same way, with delta-mode targets counted settled only when their bucket finishes.
- **Distances** are exact ints in one list, `2^62` as infinity.

## Verification

- All 4 public examples match the reference output byte for byte.
- 1,000 randomized fuzz cases (zero weights, weights to 10^12, repeats, s == t, unreachable) plus large cases on the `_json` parse path and synthetic versions of every hidden-test shape, all against the v3 solver: **0 mismatches**.
- Paired subprocess benchmarks against v3 are recorded in the builder handoff.
