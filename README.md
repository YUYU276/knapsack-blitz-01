# Knapsack Blitz

[![make.fun competition](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/YUYU276/knapsack-blitz-01/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/YUYU276/knapsack-blitz-01/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in a single Python 3.13 file. It uses integer bounds to finish easy cases quickly, and switches to exact dynamic programming or meet-in-the-middle when the bounds are not decisive. No packages, native extensions, network, generated tables, or per-test answers.

## Run it

The [competition rules](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) specify **files, not stdin/stdout**:

~~~sh
python3.13 main.py
~~~

Put the one input file at `/input/<id>.in`; the result is written to `/output/<id>.out`. Both directories must exist. For the local sample, override only the two directory paths:

~~~sh
mkdir -p .local/out
python3.13 main.py sample/input .local/out
diff -u sample/reference/demo.out .local/out/demo.out
~~~

The first input line is the case count. Each case begins with `N W`, followed by `N` lines of `weight value`. Output is one optimum integer value per line. Items with weight above capacity or zero value can be discarded; an item cannot be reused.

## Why the result is exact

1. If everything fits, sum the values. With many items of the same weight `w`, at most `floor(W/w)` can be used, so retaining that many highest values at that weight is safe.
2. Sort by value/weight without floating point. A fixed-point key with more precision than the product of any two weights preserves the ordering of distinct rational densities. The density prefix supplies a feasible value; a fractional part of the first item that does not fit supplies an **upper** bound, never a returned fractional answer.
3. Try exchanges around that prefix. When a partial selection fits, any better completion must add an item; when it exceeds capacity, any feasible completion must remove one. Each side is traversed in one direction. The remaining additions are no denser than the remaining removals, so a fractional upper bound can safely cut a branch. If the exact search finishes, or a feasible result meets the upper bound, the answer is proved. A deterministic node/depth budget stops *only this search*, never the solve.
4. On cutoff, let the break item have weight `b` and value `p`. Disagreeing with an item's preferred side of the fractional prefix lowers its scaled upper bound by at least `abs(value*b - weight*p)`. Fix only items whose change cannot reach the incumbent **plus one**. The incumbent is kept independently in case none of the retained choices improves it.
5. Finish the unfixed items with one of three exact methods: a capacity DP, a value-budget DP on *omitted* items, or a meet-in-the-middle sweep. For the second, minimizing the value omitted while shedding at least `total_weight - W` is equivalent to the original problem. Both DPs run the ordinary take-or-skip maximum in parallel integer lanes, with one guard bit per lane so comparisons cannot carry into neighbors. For meet-in-the-middle, sorted subset lists are joined by a monotone sweep that includes exact fits.

The format promises at least one of four bounds per case: `n*W <= 2,000,000`, `n*usable_value_sum <= 2,000,000`, `n <= 30`, or every usable item fits. Here `n` counts usable items. The exact fallback picks its dimension after reduction; it does not allocate by a capacity of up to `10^18` simply because that number occurs in the input.

## Test and measure

~~~sh
python3.13 tests/verify.py
python3.13 bench.py --rounds 7
~~~

To include the official examples, download the [public kit](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/kit) and point the scripts at its `examples/` directory. Only `.in` and `.out` data are needed; the kit's code is not run.

~~~sh
python3.13 tests/verify.py --public /path/to/kit/examples
python3.13 bench.py --public /path/to/kit/examples --rounds 7
~~~

On a Debian-like Linux host with bubblewrap and `/usr/bin/python3.13`, add `--sandbox` to **verify.py** to run the no-argument entry against actual `/input` and `/output` mounts. Without it, verification uses the same file protocol in temporary directories. Every end-to-end test runs twice from a new output file, with stdin closed and no stdout answer path.

The independent oracle in `tests/oracle.py` uses scalar textbook DPs and separately written tuple-based half enumeration. A separate exhaustive subset oracle checks small cases, and seeded tests also force fallback paths by bypassing the initial search budget. See [the local measurements](BENCHMARKS.md) for the results and limitations.

Built for the [make.fun 0/1 Knapsack Blitz](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313). MIT licensed.
