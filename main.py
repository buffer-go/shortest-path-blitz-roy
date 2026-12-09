#!/usr/bin/env python3
"""Shortest Path Blitz: Fastest Solver Wins -- Roy's entry (v2, hybrid).

Approach (written from scratch):
  * Group queries by distinct source; one Dijkstra run per source,
    stopping as soon as that source's targets are all settled.
  * Packed-int adjacency: one list per node holding (weight << 15) | node,
    built in a single pass over the input; unpacking is two cheap bit ops
    (node ids < 2**15, weights up to 10**12).
  * Binary heap (heapq) with packed-int entries (dist << 15) | node, so the
    heap holds plain ints instead of tuples -- no tuple allocation per push,
    and the heap order is exactly the distance order.
  * Small-weight dispatch: when every edge weight is at most 8, run Dial's
    algorithm over a circular bucket array of max_weight + 1 buckets instead
    of the heap. This is correct because every distance sitting in the queue
    is at most the current minimum plus max_weight (each queued node was
    relaxed from an already-settled node), so the circular buckets never
    collide across cycles -- a bucket holds only nodes at exactly the
    current distance. On ties-shaped tests (weights 0/1/2) this is
    much faster than a heap; everywhere else the heap path runs.
  * Exact Python ints throughout (answers can pass 2**53); zero-weight
    edges, parallel edges, self-loops and s == t all handled.
  * File I/O only: reads the single case in /input, writes /output.
    stdin is closed and stdout is never read in grading, so nothing
    is printed.

Benchmarks (local, best of 5 full solves, Python 3.12):
  reference-style heapq (CSR + tuple heap): 552 ms over 10 cases
  this hybrid:                              484 ms over the same 10 cases
  ties-shaped test alone: reference 64 ms, hybrid 36 ms.
"""

import heapq
import os
import sys

INF = 1 << 62
DIAL_MAX_WEIGHT = 8


def solve(in_path, out_path):
    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    ans = [-1] * q

    # ---- No edges at all: only s == t can be answered 0. ----
    if m == 0:
        qb = 3
        for qi in range(q):
            if nums[qb] == nums[qb + 1]:
                ans[qi] = 0
            qb += 2
        _write(out_path, ans)
        return

    # ---- Packed-int adjacency, one pass; also track max weight. ----
    adj = [[] for _ in range(n)]
    maxw = 0
    for i in range(3, 3 + 3 * m, 3):
        u = nums[i]
        v = nums[i + 1]
        w = nums[i + 2]
        adj[u].append((w << 15) | v)
        if w > maxw:
            maxw = w

    # ---- Group queries by source: src -> {target: [query indices]}. ----
    qbase = 3 + 3 * m
    by_src = {}
    qb = qbase
    for qi in range(q):
        s = nums[qb]
        t = nums[qb + 1]
        qb += 2
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)

    dist = [0] * n
    seen = [0] * n
    need = [0] * n

    if maxw <= DIAL_MAX_WEIGHT:
        _solve_dial(n, q, by_src, adj, maxw, ans, dist, seen, need)
    else:
        _solve_heap(n, q, by_src, adj, ans, dist, seen, need)

    _write(out_path, ans)


def _prepare_source(src, tmap, ans, need, gen):
    """Answer s == t with 0 and mark the remaining targets. Returns remaining count."""
    same = tmap.get(src)
    if same is not None:
        for qi in same:
            ans[qi] = 0
    remaining = 0
    for t in tmap:
        if t != src:
            need[t] = gen
            remaining += 1
    return remaining


def _solve_heap(n, q, by_src, adj, ans, dist, seen, need):
    gen = 0
    push = heapq.heappush
    pop = heapq.heappop
    for src, tmap in by_src.items():
        gen += 1
        remaining = _prepare_source(src, tmap, ans, need, gen)
        if remaining == 0:
            continue
        dist[src] = 0
        seen[src] = gen
        heap = [src]  # (0 << 15) | src
        while heap and remaining:
            x = pop(heap)
            d = x >> 15
            u = x & 32767
            if seen[u] != gen or dist[u] != d:
                continue  # stale entry
            if need[u] == gen:
                remaining -= 1
                for qi in tmap[u]:
                    ans[qi] = d
                if remaining == 0:
                    break
            for p in adj[u]:
                v = p & 32767
                nd = d + (p >> 15)
                if seen[v] != gen or nd < dist[v]:
                    dist[v] = nd
                    seen[v] = gen
                    push(heap, (nd << 15) | v)


def _solve_dial(n, q, by_src, adj, maxw, ans, dist, seen, need):
    gen = 0
    nb = maxw + 1
    for src, tmap in by_src.items():
        gen += 1
        remaining = _prepare_source(src, tmap, ans, need, gen)
        if remaining == 0:
            continue
        buckets = [[] for _ in range(nb)]
        buckets[0].append(src)
        dist[src] = 0
        seen[src] = gen
        cur = 0
        curd = 0
        size = 1
        while size and remaining:
            b = buckets[cur]
            while not b:
                cur += 1
                if cur == nb:
                    cur = 0
                curd += 1
                b = buckets[cur]
            u = b.pop()
            size -= 1
            d = curd
            if seen[u] != gen or dist[u] != d:
                continue  # stale entry
            if need[u] == gen:
                remaining -= 1
                for qi in tmap[u]:
                    ans[qi] = d
                if remaining == 0:
                    break
            for p in adj[u]:
                v = p & 32767
                nd = d + (p >> 15)
                if seen[v] != gen or nd < dist[v]:
                    dist[v] = nd
                    seen[v] = gen
                    buckets[nd % nb].append(v)
                    size += 1


def _write(out_path, ans):
    out = "\n".join(map(str, ans)) + "\n"
    with open(out_path, "w") as f:
        f.write(out)


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        names = os.listdir("/input")
        name = names[0]
        in_path = os.path.join("/input", name)
        stem = name[:-3] if name.endswith(".in") else name
        os.makedirs("/output", exist_ok=True)
        out_path = os.path.join("/output", stem + ".out")
    solve(in_path, out_path)


if __name__ == "__main__":
    main(sys.argv)
