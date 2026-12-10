# Shortest Path Blitz — build notes

## Design

`main.py` is a single Python 3.13 stdlib-only program (imports: `os`, `sys`,
`heapq`).

- **Contract:** reads the single case from `/input/<id>.in`, writes answers to
  `/output/<id>.out`. If `/input` does not exist or holds no `.in` file, falls
  back to stdin/stdout (local testing only — grading closes stdin).
  `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` env vars override the two
  directories for local file-contract testing; grading never sets them.
- **Algorithm:** Dijkstra with `heapq`, once per distinct query source,
  stopping as soon as every target asked from that source is settled.
  Queries are grouped by source, then by target, so a repeated `(s, t)` pair
  is computed once. `s == t` is answered 0 without searching. Unsettled
  targets after the heap empties are `-1`.
- **Exactness:** all arithmetic is exact Python ints; no floats anywhere.
  `INF = 1 << 62` (any real path is at most `25000 * 10**12 = 2.5e16`).
  Verified exact on totals up to `2.4999e16` (> 2**53).
- **Speed details:** input parsed with `map(int, data.split())` over the raw
  bytes; adjacency as a list of lists of `(neighbor, weight)`; `heappush` /
  `heappop` bound to locals in the hot loop; per-source distance list is a
  plain `[INF] * n` list (fast allocation, faster indexing than a dict).
- **Edge cases handled:** self-loops, parallel edges (all kept — the lightest
  wins naturally), zero weights and zero-weight cycles (Dijkstra is correct
  with non-negative weights; zero cycles settle once), unreachable targets,
  `M = 0`, single node, duplicate queries.

## Optimizations considered

- **Bidirectional Dijkstra / 0-1 BFS / Dial's algorithm:** not implemented.
  The reference approach (Dijkstra per source, early stop) already meets the
  caps with large margin on every benchmark below, and the task spec says
  not to add exotic structures unless a benchmark proves a clear win. None
  was needed. Rejected.
- **Dict-based distance (to avoid O(N) list alloc per source):** rejected —
  list allocation is ~microseconds for N ≤ 25,000 and list indexing is
  faster than dict lookups in the relaxation loop. The many-sources stress
  case (299 sources) confirms no problem.
- **Caching across sources:** unnecessary — grouping by source already
  computes each `(s, t)` once.

## Test results (`python3 test_solver.py`, all checks passed)

| Check | Result |
|---|---|
| ex1-brief, ex2-edges, ex3-single, p1-practice via stdin fallback | byte-for-byte match with reference outputs |
| ex2-edges, p1-practice via real file contract (env-hook temp dirs) | byte-for-byte match |
| 300 random small graphs (6,060 queries) vs independent Floyd-Warshall reference, incl. self-loops, parallel edges, zero weights, unreachable, s==t, duplicate pairs | all match |
| Huge weights: chain totals 8e12 and 2.4999e16 exact | exact, no float error |
| No-edges case (1,000 nodes, 603 queries) | correct (0 / -1) |

One test-expectation bug was found and fixed during development: the test
itself had expected `9e12` for a chain where a parallel zero edge shortens
it to `8e12`. The solver was right; the test expectation was corrected.

## Benchmarks (this VM, Python 3.12.3; grader is Python 3.13 on slower
## shared hardware — RULES.txt says the reference ran ~5–8x slower on the
## graders than on a fast laptop, and 0.38s on p1-practice there)

| Case | Wall time | Cap |
|---|---|---|
| p1-practice (13,003 nodes, 27,207 edges, 10,000 queries, 3 sources) | 0.122–0.137s (median 0.125s) | 1.6s |
| Long chain (20,000 nodes, 20,399 edges, 10,001 queries, 3 sources) | 0.098s | 1.65s |
| Wide fan-out hub (21,003 nodes, 52,120 edges, 10,001 queries, 2 sources) | 0.180s | 1.65s |
| Many sources (18,480 nodes, 27,565 edges, 1,050 queries, 299 sources) | 0.087s | 1.65s |
| Repeated pairs (7,500 nodes, 17,500 edges, 50,000 queries, 25 pairs) | 0.229s | 1.65s |
| No edges (1,000 nodes, 603 queries) | 0.031s | 0.6s |

Scaling the p1 number by the reference's grader/laptop ratio (~5–8x) gives
roughly 0.4–0.7s on the graders — comfortably inside the 1.65s cap, and in
line with the reference's own 0.28–0.40s on the hidden tests. Worst local
case (repeated pairs, 0.229s) is dominated by parsing 50,000 query lines and
emitting 50,000 answer lines, not by search.

## Files

- `main.py` — the solver (only file that goes in the repo).
- `test_solver.py` — tests + benchmarks above. Run: `python3 test_solver.py`.
- `NOTES.md` — this file.

Not written (coordinator's job): README.md, LICENSE, repo_about.json.
Nothing pushed, bundled, or submitted; git untouched.
