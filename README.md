[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/buffer-go/shortest-path-blitz-roy/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/buffer-go/shortest-path-blitz-roy/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz — Roy's entry (v2, hybrid)

Entry for the make.fun bounty
[Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
($2, fee $0, Python 3.13, stdlib only).

## Approach

- **Group queries by distinct source** — one Dijkstra run per source,
  never one run per query; stop as soon as that source's targets are all
  settled.
- **Packed-int binary heap (heapq) as the default engine** — adjacency is
  one list per node holding `(weight << 15) | node`, built in a single
  pass; heap entries are packed ints `(dist << 15) | node`, so the heap
  holds plain ints instead of tuples (no tuple allocation per push) and
  the heap order is exactly the distance order. Generation stamps avoid
  clearing `dist`/`seen` between sources.
- **Dial's algorithm only when every edge weight is at most 8** —
  circular bucket array of `max_weight + 1` buckets. Correct because
  every distance sitting in the queue is at most the current minimum plus
  max weight, so buckets never collide across cycles. On ties-shaped
  tests (weights 0/1/2) this is much faster than a heap; everywhere else
  the heap path runs.
- **Fast path for M = 0** — only `s == t` can be answered 0.
- **Exact Python ints throughout** (answers can pass 2^53); zero-weight
  edges, parallel edges, self-loops and `s == t` all handled.

Note: v1 used a radix heap. It was measured ~30% slower than heapq on
hidden-test-shaped synthetics and was rejected by peer review (3 YA /
1 TIDAK on Q4). Radix is superseded — v2 keeps only the paths that
win on benchmark.

## Benchmarks (local, best of 5 full solves, Python 3.12, 10 cases)

| case | reference heapq | v2 hybrid |
|---|---:|---:|
| total, 10 cases | 552 ms | 484 ms (−12.4%) |
| ties-shaped | 64 ms | 36 ms (−44%) |
| random | | −15% |
| fan-out | | −15% |
| repeat queries | | −11% |
| grid | | −9% |
| many sources | | −10% |
| practice | | −9% |
| chain / mixed | | ≈ same |

Subprocess wall (best of 3, incl. ~30 ms startup, 9 synthetic cases):
hybrid 0.897 s vs heapq 0.939 s vs radix v1 1.290 s. Practice test:
hybrid 0.120 s wall vs heapq 0.144 s. The hybrid never loses to the
reference on any measured case.

## Validation

- 4 public examples byte-identical (ex1/ex2/ex3 + practice).
- Cross-check vs an independent heapq Dijkstra oracle: 12 hand edge
  cases OK (including answers > 2^53: 3e13, 2e13), 60 random trials
  0 fails, big-chain case OK. Total fails: 0.

## Run

File I/O only (stdin is closed and stdout is not read in grading):

```
python3 main.py            # reads /input/<id>.in, writes /output/<id>.out
python3 main.py in out     # local testing with explicit paths
```
