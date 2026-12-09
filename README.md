# 0/1 Knapsack Blitz — exact batched solver

A Python 3.13 standard-library program that solves a batch of 0/1
knapsack cases exactly: for each case, the largest total value of a
set of items, each taken at most once, whose total weight fits the
capacity. No packages, no network, no lookup tables.

## How it picks a method

Every case meets at least one of the four bounds the rules promise,
so the program dispatches on the cheapest exact method:

- every usable item fits: take them all
- at most 30 usable items: meet in the middle
- `n * capacity` small: dynamic programming over capacities
- `n * total value` small: dynamic programming over values
- anything else: a Pareto frontier of nondominated (weight, value) pairs

## How it runs

The grader hands the program one test file at a time:

- it reads the batch from `/input/<id>.in`
- it writes one answer per case to `/output/<id>.out`

With no input file present it falls back to standard input and output,
so the public sample works as a pipe:

```
python3 main.py < sample.in
```

## How to check it locally

```
python3 check_local.py <path-to-the-competition-kit>
```

That runs the program over the kit's four public examples
(`ex1-brief`, `ex2-brief`, `ex3-edges`, `p1-practice`) through the
same file contract and compares each answer with the reference output.
