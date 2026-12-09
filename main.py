#!/usr/bin/env python3
"""Shortest Path Blitz: Fastest Solver Wins -- Roy's entry.

Approach (written from scratch):
  * Group queries by distinct source; one Dijkstra run per source.
  * Dijkstra over a radix heap (integer weights, monotone queue):
    bucket index is (key ^ last_min).bit_length(), so pushes are O(1)
    and pops are amortized O(1) with no log factor and no float math.
  * Early stop: a source's run ends as soon as all of its distinct
    targets are settled.
  * Flat CSR adjacency (head / to / weight arrays) and one fast
    buffered integer parse of the whole case.
  * Exact Python ints throughout (answers can pass 2**53); zero-weight
    edges, parallel edges, self-loops and s == t all handled.
  * File I/O only: reads the single case in /input, writes /output.
    stdin is closed and stdout is never read in grading, so nothing
    is printed.
"""

import os
import sys

INF = 1 << 62
NBUCKETS = 65


def solve(in_path, out_path):
    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    # ---- Build flat CSR adjacency: head / to_arr / w_arr. ----
    deg = [0] * n
    idx = 3
    for _ in range(m):
        deg[nums[idx]] += 1
        idx += 3
    head = [0] * (n + 1)
    acc = 0
    for i in range(n):
        acc += deg[i]
        head[i + 1] = acc
    to_arr = [0] * m
    w_arr = [0] * m
    cur = head[:-1]
    idx = 3
    for _ in range(m):
        u = nums[idx]
        p = cur[u]
        cur[u] = p + 1
        to_arr[p] = nums[idx + 1]
        w_arr[p] = nums[idx + 2]
        idx += 3

    # ---- Group queries by source: src -> {target: [query indices]}. ----
    qbase = 3 + 3 * m
    by_src = {}
    for qi in range(q):
        s = nums[qbase + 2 * qi]
        t = nums[qbase + 2 * qi + 1]
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)

    ans = [-1] * q
    dist = [INF] * n
    need = [0] * n
    done = [0] * n
    gen = 0

    for src, tmap in by_src.items():
        gen += 1
        # s == t answers are 0 without any search.
        same = tmap.get(src)
        if same is not None:
            for qi in same:
                ans[qi] = 0
        remaining = 0
        for t in tmap:
            if t != src:
                need[t] = gen
                remaining += 1
        if remaining == 0:
            continue

        # ---- Radix-heap Dijkstra from src, early stop. ----
        # dist holds INF for untouched nodes; `touched` lists every node
        # whose dist was set, so it can be reset to INF after the run.
        # This keeps the relax loop to a single dist comparison.
        touched = [src]
        dist[src] = 0
        buckets = [[] for _ in range(NBUCKETS)]
        buckets[0].append((0, src))
        size = 1
        last = 0
        while size and remaining:
            b0 = buckets[0]
            if b0:
                d, u = b0.pop()
                size -= 1
            else:
                i = 1
                while not buckets[i]:
                    i += 1
                items = buckets[i]
                buckets[i] = []
                if len(items) == 1:
                    d, u = items[0]
                    last = d
                    size -= 1
                else:
                    mk = min(items)[0]
                    last = mk
                    for k, v in items:
                        buckets[(k ^ mk).bit_length()].append((k, v))
                    d, u = buckets[0].pop()
                    size -= 1
            if dist[u] != d:
                continue  # stale entry
            if done[u] == gen:
                continue  # settled already via an equal-distance entry
            done[u] = gen
            if need[u] == gen:
                remaining -= 1
                for qi in tmap[u]:
                    ans[qi] = d
                if remaining == 0:
                    break
            hu = head[u]
            for ei in range(hu, head[u + 1]):
                v = to_arr[ei]
                nd = d + w_arr[ei]
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    buckets[(nd ^ last).bit_length()].append((nd, v))
                    size += 1
        for v in touched:
            dist[v] = INF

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
