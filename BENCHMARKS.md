# Local validation

These are measurements of this implementation, **not** a make.fun score, rank, time guarantee, or hidden-test result. The sealed final tests were not available. No scorer, third-party executable, submission, or wallet was required for these checks.

## Correctness

CPython 3.13.5, Linux, deterministic seed `730241` (oracle fuzz seed +1; forced-path seed +2). The no-argument entry was run under bubblewrap with the single input file mounted in `/input` and an empty writable `/output`. Stdin was closed and the verifier required empty stdout/stderr. Each end-to-end file was run twice under a fresh interpreter, deleting the old output first. Results were compared byte-for-byte.

| Check | Result |
|---|---|
| Public kit | All 4 files, all 32 answers, twice; independently confirmed by the scalar oracle |
| Small generated inputs | All 1,500 answers against an exhaustive subset oracle, twice |
| Distribution-shaped generated inputs | All 1,587 answers across 10 files against an independent adaptive scalar oracle, twice |
| Kernel and forced-cutoff checks | 1,088 additional comparisons, including large weights, guard lanes, threshold decisions and rational-density ties |
| Authored sample | 4 answers, twice |

The public kit's 8 `.in`/`.out` files matched their SHA-256 values in its [published manifest](https://make.fun/api/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/kit). In particular, the public practice input was `ff6cbaf7ea969a24efc30272a45b5eb15233548e935820ed088e16ea5bf24267`.

## CPU timing

Seven alternating measured runs per program/file plus one discarded warmup. Each invocation uses a fresh CPython 3.13.5 process and the same real file protocol with temporary directory arguments. CPU is child user+system time (`wait4`); setup of fixtures and checking the answer are outside the measurement. Every timed output was checked. The scalar baseline chooses ordinary capacity DP, minimum-weight-by-value DP, tuple-based half enumeration, or the all-fit shortcut. The null interpreter's median was 14.101 ms; it was **not subtracted**. Startup and timing variation dominate the tiniest examples.

| File | Cases | Solver median (ms) | Scalar median (ms) |
|---|---:|---:|---:|
| Public: brief 1 | 1 | 15.321 | 13.659 |
| Public: brief 2 | 2 | 13.680 | 13.796 |
| Public: edges | 9 | 15.240 | 14.539 |
| Public: practice | 20 | 16.429 | 79.475 |
| **Public: sum of medians** | **32** | **60.670** | **121.469** |
| Edges | 16 | 13.561 | 13.100 |
| Small random | 1,500 | 22.536 | 29.480 |
| All-fit batches (45,000 items total) | 3 | 26.134 | 46.890 |
| Overweight filter (20,000 items) | 1 | 18.674 | 63.469 |
| Mixed regimes | 40 | 17.625 | 70.484 |
| Large-integer half-enumeration family | 3 | 37.790 | 127.180 |
| Correlated value/weight | 1 | 15.877 | 78.494 |
| Small capacity (20,000 items) | 1 | 22.150 | 59.669 |
| Medium-capacity batch | 20 | 15.689 | 72.291 |
| Small values, large weights | 2 | 15.091 | 57.583 |
| **Synthetic: sum of medians** | **1,587** | **205.127** | **618.640** |

This is **4.84×** baseline/solver on the public practice file, **2.00×** across the four public files and **3.02×** across the ten synthetic files (ratios of sums of per-file medians). Judges use a different machine, null-entry calibration and ranking method.

Reproduce with `python3.13 tests/verify.py --sandbox --public /path/to/kit/examples` and `python3.13 bench.py --public /path/to/kit/examples --rounds 7`.
