# Shortest Path Blitz — Roy's entry

Entry for the make.fun bounty
[Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
($2, fee $0, Python 3.13, stdlib only).

## Approach

- **Group queries by distinct source** — one Dijkstra run per source,
  never one run per query.
- **Radix-heap Dijkstra** — integer weights, monotone queue: bucket index
  is `(key ^ last_min).bit_length()`, so pushes are O(1) and pops are
  amortized O(1) with no log factor and no float math (answers are exact
  Python ints; some pass 2^53).
- **Early stop** — a source's run ends as soon as all of its distinct
  targets are settled.
- **Flat CSR adjacency** (`head` / `to` / `weight` arrays) and one fast
  buffered integer parse of the whole case.
- Handles zero-weight edges and cycles, parallel edges, self-loops,
  unreachable targets (`-1`), and `s == t` (`0`).

## Run

File I/O only (stdin is closed and stdout is not read in grading):

```
python3 main.py            # reads /input/<id>.in, writes /output/<id>.out
python3 main.py in out     # local testing with explicit paths
```

## Files

- `main.py` — the whole entry (stdlib only, no network).
