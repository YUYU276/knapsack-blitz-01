"""Exact batched 0/1 knapsack solver for 0/1 Knapsack Blitz.

Reads a batch of cases from a file under /input and writes one answer
per case to /output. Standard input/output are used only when no input
file is present, so the public sample check still works.
Pure Python 3.13 standard library, no network.

Each case picks the cheapest exact method the rules guarantee:

- every usable item fits: take them all
- few usable items (n <= 30): meet in the middle
- n * capacity small: dynamic programming over capacities
- n * total value small: dynamic programming over values
- anything else: a Pareto frontier of (weight, value) pairs
"""

import sys
from bisect import bisect_right
from os import listdir

CAPACITY_LIMIT = 2_000_000
VALUE_LIMIT = 2_000_000
MEET_LIMIT = 30


def parse_cases(data):
    """Split the raw input bytes into (items, capacity) per case."""
    numbers = list(map(int, data.split()))
    pos = 0
    total = numbers[pos]
    pos += 1
    cases = []
    for _ in range(total):
        count = numbers[pos]
        capacity = numbers[pos + 1]
        pos += 2
        items = []
        for _ in range(count):
            weight = numbers[pos]
            value = numbers[pos + 1]
            pos += 2
            if weight <= capacity:
                items.append((weight, value))
        cases.append((items, capacity))
    return cases


def all_fit(items, capacity):
    """True when every usable item fits at once."""
    return sum(w for w, _ in items) <= capacity


def meet_in_middle(items, capacity):
    """Exact answer by splitting the items into two halves."""
    half = len(items) // 2
    left = subsets(items[:half])
    right = subsets(items[half:])
    right.sort()
    best_weights = []
    best_values = []
    best = -1
    for weight, value in right:
        if value > best:
            best = value
            best_weights.append(weight)
            best_values.append(value)
    answer = 0
    for weight, value in left:
        if weight > capacity:
            continue
        room = capacity - weight
        slot = bisect_right(best_weights, room) - 1
        if slot >= 0:
            total = value + best_values[slot]
            if total > answer:
                answer = total
    return answer


def subsets(items):
    """Every (weight, value) of every subset, duplicates kept."""
    pairs = [(0, 0)]
    for weight, value in items:
        pairs += [(w + weight, v + value) for w, v in pairs]
    return pairs


def dp_capacity(items, capacity):
    """Classic DP: best value for each capacity up to the limit."""
    table = [0] * (capacity + 1)
    tab = table
    for weight, value in items:
        for room in range(capacity, weight - 1, -1):
            candidate = tab[room - weight] + value
            if candidate > tab[room]:
                tab[room] = candidate
    return tab[capacity]


def dp_value(items, capacity):
    """DP over values: least weight reaching each total value."""
    total_value = sum(v for _, v in items)
    infinity = capacity + 1
    table = [infinity] * (total_value + 1)
    table[0] = 0
    for weight, value in items:
        for reached in range(total_value, value - 1, -1):
            candidate = table[reached - value] + weight
            if candidate < table[reached]:
                table[reached] = candidate
    for reached in range(total_value, -1, -1):
        if table[reached] <= capacity:
            return reached
    return 0


def pareto(items, capacity):
    """Exact answer from the nondominated (weight, value) frontier."""
    frontier = [(0, 0)]
    for weight, value in items:
        grown = [(w + weight, v + value) for w, v in frontier
                 if w + weight <= capacity]
        merged = sorted(frontier + grown)
        frontier = []
        best = -1
        for w, v in merged:
            if v > best:
                best = v
                frontier.append((w, v))
    return frontier[-1][1] if frontier else 0


def solve_case(items, capacity):
    """Pick the cheapest exact method this case allows."""
    if not items or capacity == 0:
        return 0
    if all_fit(items, capacity):
        return sum(v for _, v in items)
    count = len(items)
    if count <= MEET_LIMIT:
        return meet_in_middle(items, capacity)
    if count * capacity <= CAPACITY_LIMIT:
        return dp_capacity(items, capacity)
    total_value = sum(v for _, v in items)
    if count * total_value <= VALUE_LIMIT:
        return dp_value(items, capacity)
    return pareto(items, capacity)


def solve_all(data):
    """Answer every case in the batch, one integer per line."""
    answers = []
    for items, capacity in parse_cases(data):
        answers.append(str(solve_case(items, capacity)))
    return ("\n".join(answers) + "\n").encode("ascii")


def run(indir="/input", outdir="/output"):
    """File contract first, stdin/stdout as a fallback."""
    try:
        names = listdir(indir)
    except FileNotFoundError:
        names = []
    for name in names:
        if name.endswith(".in"):
            with open(indir + "/" + name, "rb") as handle:
                blob = handle.read()
            with open(outdir + "/" + name[:-3] + ".out", "wb") as handle:
                handle.write(solve_all(blob))
            return
    sys.stdout.buffer.write(solve_all(sys.stdin.buffer.read()))


if __name__ == "__main__":
    run()
