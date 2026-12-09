# TEST-LOG — Shortest Path Blitz solver

Entry: `main.py` (Python 3.13, stdlib only). Reads `/input/<id>.in`,
writes `/output/<id>.out`. Local testing used `python3 main.py <in> <out>`
and a mount-namespace run of bare `python3 main.py` with `/input` and
`/output` bound (see "No-argv mode" below).

Local machine: this VM, Python 3.12.3 (grader uses Python 3.13.17, so
absolute times are indicative only; all comparisons below were measured
side by side on this same machine). Timings are wall time including
interpreter startup (~0.03 s); each figure is the median of 5 runs.

## Public examples (kit `examples/`, byte-compared to `examples/reference/`)

| case | N / M / Q | result | time (median, best of 5) |
|---|---|---|---|
| ex1-brief | 4 / 4 / 2 | PASS | 0.031 s |
| ex2-edges | 93 / 83 / 43 | PASS | 0.038 s |
| ex3-single | 1 / 0 / 1 | PASS | 0.029 s |
| p1-practice | 13003 / 27207 / 10000 | PASS | 0.137 s (best 0.129 s) |

All four outputs are byte-identical to the reference outputs.

## Edit history and what each change did

### Edit 1 — correct implementation first
Straightforward Dijkstra (binary heap) once per distinct source, early
stop when that source's targets are settled; generation-stamped distance
arrays; answers filled in a post-pass from the distance array.
Result: ex1/ex2/ex3 PASS; **p1-practice FAIL** — 2+ lines wrong
(e.g. line 310: got `-1`, expected `94229117475849`).
Bug found by tracing query 310 (source 12149, target 5579): `remaining`
was initialised to the number of *distinct* targets but decremented by
each target's *query multiplicity*, so the search stopped early while
targets were still unsettled.

### Edit 2 — bug fix + settle-time answers
`remaining` now counts distinct targets (decremented by 1 per settled
target); answers are written the moment a target is settled (no post-pass);
dead code removed; `heappush`/`heappop` bound to locals.
Result: **all 4 examples PASS**. p1-practice median **0.144 s**
(min 0.141 s).

### Edit 3 — cheaper per-edge / per-pop work
Replaced the generation-stamped `seen` array with a single `dist` array
holding an `INF` sentinel (`1 << 62`), reset after each source via a
`touched` list (only nodes actually reached); targets are marked in a
stamped `tmark` array, so the per-pop target test is one array lookup
instead of a dict lookup. Stale heap entries are skipped with one
comparison (`d != dist[u]`).
Result: **all 4 examples PASS**. p1-practice median **0.137 s**
(min 0.129 s) — about 5% faster than edit 2.

## Variants benchmarked on p1-practice (median of 5, all PASS)

| variant | median |
|---|---|
| Edit 2 (generation stamps, dict target lookup) | 0.144 s |
| Edit 3 (INF sentinel + touched reset + stamped targets) — shipped | **0.137 s** |
| Reference-style (plain heapq Dijkstra, `[INF]*N` per source, early stop) | 0.143 s |
| CSR adjacency variant (flat `to`/`w` + offsets, same Dijkstra) | 0.147 s |

Breakdown of the 0.137 s: Python startup ~0.03 s, input parse
(`read` + `split` + `map(int, ...)`) ~0.02 s, Dijkstra work ~0.09 s.
CSR was not faster than tuple adjacency here, so tuples were kept.
A Dial's/bucket variant was considered for the low-weight hidden test
but not used: weights go up to 10^12 in general, and the heap version
already beats the reference-style implementation on the practice input.

## Randomised stress test

60 random graphs (N 1–40, M 0–120, Q 1–60) with zero weights, parallel
edges, self-loops, `s == t` queries and unreachable targets, compared
against an independent brute-force Dijkstra (dict-based, full search per
source). **60/60 match, 0 failures.**

## No-argv mode (graded invocation)

Ran bare `python3 main.py` in a mount namespace with `/input` bound to a
directory holding only `p1-practice.in` and `/output` bound to an empty
directory. Exit 0, wrote `/output/p1-practice.out`, byte-identical to
the reference. (The plain `python3 main.py <in> <out>` form was used for
all other runs above.)

### Edit 4 — honour the harness's mount variables
The first `grade-local` runs scored 0/4: under the process driver the
entry runs as uid 65534 with the case mounted at host directories named
by `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`, not at literal `/input`
and `/output`. `main()` now reads those variables, falling back to
`/input` and `/output` (the container mounts). Behaviour in a container
is unchanged.
Result: **grade-local 100/100 (see below)**.

## Local check

`node cli/makefun.mjs grade-local --kit <kit> --bot <repo> --driver process`
with Python 3.13.4 (standalone build) on PATH — the process driver needs
a `python3.13` binary and this machine ships only 3.12; Docker is not
installed. Two early runs scored 0/4 for purely environmental reasons:
(1) the first standalone-Python extraction was truncated by a full /tmp
(the stdlib's `encodings` files were 0 bytes, so the interpreter died
before running anything), (2) the entry hardcoded `/input`/`/output`
(edit 4 fixed that). Final run:

```
scores    {"passed":1,"score":100,"tests_passed":4,"tests_total":4}
checks    100 of 100 points over 4 checks
  ex1-brief  25 of 25, ex2-edges 25 of 25, ex3-single 25 of 25,
  p1-practice 25 of 25
L1 regrade reproduced byte for byte (deterministic)
eligible  ranked yes, prize no, efficiency no (no_transcripts,
          cost_unpriced) — transcripts are bundled at submission time
result_sha256 1d0ae43d5971b8e9516be009599f47d99a15fb2d1ca633fcbc2cb11f1ac40e87
```

Note printed by grade-local: this result_sha256 cannot equal the
server's because the local grader runs Node v24.22.1 vs the server's
v26.13.1; that difference is the grader's own Node, not the entry.
