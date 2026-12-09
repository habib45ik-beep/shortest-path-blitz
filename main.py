#!/usr/bin/env python3
"""Shortest Path Blitz — single-source shortest path solver.

Reads one case from /input/<id>.in (the only file in /input) and writes the
answers to /output/<id>.out. Local testing: `python3 main.py <in> <out>`.

Approach: Dijkstra (binary heap) once per distinct query source, stopping
as soon as every target of that source is settled. Answers are exact
integers; unreachable targets get -1, s == t gets 0.
"""

import os
import sys
from heapq import heappop, heappush

INF = 1 << 62


def solve(in_path, out_path):
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    if not nums:
        with open(out_path, "w") as f:
            f.write("")
        return
    it = iter(nums)
    n = next(it)
    m = next(it)
    q = next(it)

    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        adj[u].append((v, w))

    queries = [(next(it), next(it)) for _ in range(q)]

    answers = [-1] * q

    # Group query indices by source.
    by_source = {}
    for idx, (s, t) in enumerate(queries):
        if s == t:
            answers[idx] = 0
        else:
            by_source.setdefault(s, []).append((idx, t))

    if not by_source:
        _write(out_path, answers)
        return

    # Distance array with a big-int INF sentinel, reset per source via the
    # touched list (no O(N) re-init, no generation-stamp lookups per edge).
    # tmark stamps which nodes are targets of the current source.
    dist = [INF] * n
    tmark = [0] * n
    gen = 0
    pop = heappop
    push = heappush

    for s, qlist in by_source.items():
        gen += 1
        # Targets of this source -> query indices asking for them.
        tgt = {}
        for idx, t in qlist:
            if t in tgt:
                tgt[t].append(idx)
            else:
                tgt[t] = [idx]
                tmark[t] = gen
        remaining = len(tgt)

        touched = [s]
        dist[s] = 0
        heap = [(0, s)]
        while heap and remaining:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            if tmark[u] == gen:
                for idx in tgt[u]:
                    answers[idx] = d
                remaining -= 1
                if remaining == 0:
                    break
            au = adj[u]
            for v, w in au:
                nd = d + w
                dv = dist[v]
                if nd < dv:
                    if dv == INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd, v))
        for v in touched:
            dist[v] = INF

    _write(out_path, answers)


def _write(out_path, answers):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as f:
        f.write("\n".join(map(str, answers)))
        if answers:
            f.write("\n")


def main():
    if len(sys.argv) >= 3:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        # The harness mounts the case at /input and /output in a container,
        # and names the same mounts through MAKEFUN_INPUT_DIR /
        # MAKEFUN_OUTPUT_DIR on the process driver (host directories).
        in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        names = [x for x in os.listdir(in_dir) if x.endswith(".in")]
        names.sort()
        in_path = os.path.join(in_dir, names[0])
        case_id = names[0][:-3]
        out_path = os.path.join(out_dir, case_id + ".out")
    solve(in_path, out_path)


if __name__ == "__main__":
    main()
