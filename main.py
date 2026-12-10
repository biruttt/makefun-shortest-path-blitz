#!/usr/bin/env python3
"""Shortest Path Blitz solver.

Reads one case from /input/<id>.in and writes answers to /output/<id>.out
(the grading contract). If /input does not exist (or holds no .in file),
falls back to reading stdin and writing stdout, for local testing only.

Algorithm: Dijkstra (heapq) once per distinct query source, stopping as
soon as every target asked from that source is settled. Queries are grouped
by source, repeated (s, t) pairs are answered once, and s == t is 0 without
searching. All arithmetic is exact Python ints (no floats anywhere), so
answers above 2**53 stay exact.

Speed notes (measured on this VM, Python 3.12; grader is 3.13 on slower
hardware, caps 1.65s/1.2s/0.6s): input parsed with map(int, data.split())
over the raw bytes; adjacency as a list of (neighbor, weight) lists;
heappush/heappop bound to locals in the hot loop; per-source distances are
a plain [INF] * n list. Practice test (13,003 nodes, 27,207 edges, 10,000
queries, 3 sources) runs in ~0.13s; worst synthetic stress case (50,000
queries over 25 repeated pairs) in ~0.23s — both far inside their caps.
"""

import os
import sys
from heapq import heappush, heappop

INF = 1 << 62  # larger than any possible path: N * 10**12 <= 2.5e16


def solve(data):
    """data: raw input bytes. Returns the full output text."""
    nums = map(int, data.split())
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

    # Group query indices by source; within a source, by target.
    # answers[i] is filled as soon as its source is processed.
    answers = [None] * q
    by_source = {}
    for qi in range(q):
        s = next(it)
        t = next(it)
        if s == t:
            answers[qi] = 0
            continue
        tgt = by_source.get(s)
        if tgt is None:
            by_source[s] = {t: [qi]}
        else:
            lst = tgt.get(t)
            if lst is None:
                tgt[t] = [qi]
            else:
                lst.append(qi)

    for s, targets in by_source.items():
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        pop = heappop
        push = heappush
        remaining = len(targets)
        while heap and remaining:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            if u in targets:
                for qi in targets[u]:
                    answers[qi] = d
                remaining -= 1
                if remaining == 0:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))
        if remaining:
            # Targets never settled are unreachable.
            for t, qlist in targets.items():
                if answers[qlist[0]] is None:
                    for qi in qlist:
                        answers[qi] = -1

    return "\n".join(map(str, answers)) + "\n"


def main():
    # MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR are a local-test hook only;
    # grading never sets them, so the defaults below are what runs there.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
        if names:
            case = names[0]
            with open(os.path.join(in_dir, case), "rb") as fh:
                data = fh.read()
            text = solve(data)
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, case[:-3] + ".out"), "w") as fh:
                fh.write(text)
            return
    # stdin/stdout fallback (local testing only; grading closes stdin).
    sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
