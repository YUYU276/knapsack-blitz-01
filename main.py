"""Exact 0/1 knapsack for the make.fun program/v1 file interface."""
import os
import sys


def packed_capacity(items, capacity, total_profit, threshold=0):
    """Max profit for each budget, as lanes of one Python integer.

    If threshold > 0, return the least budget reaching it (or capacity + 1).
    Each lane has a spare high bit; no arithmetic carries between lanes.
    """
    low = total_profit.bit_length()
    width = low + 1
    mask = (1 << (width * (capacity + 1))) - 1
    ones = mask // ((1 << width) - 1)
    guards = ones << low
    dp = 0
    for cost, profit in items:
        if cost > capacity:
            continue
        take = ((dp + profit * ones) << (width * cost)) & mask
        difference = (take | guards) - dp
        winners = difference & guards
        dp += difference & (winners - (winners >> low))
    if not threshold:
        return dp >> (width * capacity)
    hits = ((dp | guards) - threshold * ones) & guards
    return ((hits & -hits).bit_length() - 1) // width if hits else capacity + 1


def meet(items, capacity):
    """Sorted half-subsets, joined by a monotone sweep (no per-subset search)."""
    from bisect import bisect_left

    bits = sum(v for w, v in items).bit_length()
    mask = (1 << bits) - 1
    limit = (capacity + 1) << bits
    middle = len(items) // 2

    def subsets(part):
        states = [0]
        for w, v in part:
            increment = (w << bits) + v
            old = states
            if old[-1] + increment >= limit:
                old = old[:bisect_left(old, limit - increment)]
            # Before sort() there are exactly two sorted runs to merge.
            states += [state + increment for state in old]
            states.sort()
        return states

    right = subsets(items[middle:])
    right.append(limit)  # sentinel above every feasible choice
    best = high = j = 0
    for state in reversed(subsets(items[:middle])):
        bound = limit - (state & ~mask)
        while right[j] < bound:
            v = right[j] & mask
            if v > high:
                high = v
            j += 1
        v = (state & mask) + high
        if v > best:
            best = v
    return best

class _Limit(Exception):
    pass


def optimize(items, capacity, budget=640):
    """Solve a nonempty list of feasible positive-profit items not all fitting."""
    n = len(items)
    if n == 2:
        return max(items[0][1], items[1][1])
    if n == 3:
        (w1, a), (w2, b), (w3, c) = items
        return max(a, b, c, a + b if w1 + w2 <= capacity else 0,
                   b + c if w2 + w3 <= capacity else 0,
                   a + c if w1 + w3 <= capacity else 0)
    if n > 8 * capacity:
        # One can never take more than W//w copies of a given weight.
        buckets = [[] for _ in range(capacity + 1)]
        for w, v in items:
            buckets[w].append(v)
        items = []
        for w in range(1, capacity + 1):
            vals = buckets[w]
            if vals:
                k = capacity // w
                if k == 1:
                    items.append((w, max(vals)))
                else:
                    if len(vals) > k:
                        vals.sort(reverse=True)
                        vals = vals[:k]
                    items.extend((w, v) for v in vals)
        n = len(items)
        if sum(w for w, v in items) <= capacity:
            return sum(v for w, v in items)

    # Distinct rational densities differ by at least 1/(w_i*w_j). This
    # integer key separates them even when IEEE doubles would round to a tie.
    shift = 2 * min(capacity, 10**12).bit_length()
    items.sort(key=lambda pair: (pair[1] << shift) // pair[0], reverse=True)
    left = capacity
    prefix = 0
    for split, (bw, bv) in enumerate(items):
        if bw > left:
            break
        left -= bw
        prefix += bv
    if not left:
        return prefix
    upper = prefix + left * bv // bw
    if upper == prefix:
        return prefix

    # Both taking later items that fit and replacing the last prefix item
    # produce *feasible* lower bounds, never the final answer without proof.
    spare = left
    best = prefix
    for w, v in items[split + 1:]:
        if w <= spare:
            spare -= w
            best += v
            if not spare:
                break
    if best == upper:
        return best
    if split:
        last_w, last_v = items[split - 1]
        room = left + last_w
        base = prefix - last_v
        for w, v in items[split:]:
            if w <= room and base + v > best:
                best = base + v
    if best == upper:
        return best

    # Explore edits to the greedy prefix. When feasible an improving
    # completion must add a right item; when overweight it must remove a
    # left item. Each side's indices move in one direction.
    def visit(i, j, room, value, depth):
        nonlocal best, budget
        budget -= 1
        if budget < 0 or depth >= 64:
            raise _Limit
        if room >= 0:
            if value > best:
                best = value
                if best == upper:
                    raise _Limit
            while j < n:
                w, v = items[j]
                # Fractional bound for *all* edits still possible here.
                if room * v < (best + 1 - value) * w:
                    break
                j += 1
                visit(i, j, room - w, value + v, depth + 1)
        else:
            while i >= 0:
                w, v = items[i]
                if room * v < (best + 1 - value) * w:
                    break
                i -= 1
                visit(i, j, room + w, value - v, depth + 1)

    try:
        visit(split - 1, split, left, prefix, 0)
        return best
    except _Limit:
        if best == upper:
            return best

    # Lagrangian fixing: changing an item's preferred side costs its exact
    # reduced profit |v*bw - w*bv| from the fractional upper numerator.
    allowance = (prefix - best - 1) * bw + left * bv
    core = []
    fixed = 0
    for i, (w, v) in enumerate(items):
        if abs(v * bw - w * bv) <= allowance:
            core.append((w, v))
        elif i < split:
            capacity -= w
            fixed += v
    core = [(w, v) for w, v in core if w <= capacity]
    value_sum = sum(v for w, v in core)
    weight_sum = sum(w for w, v in core)
    if weight_sum <= capacity:
        return max(best, fixed + value_sum)

    # Complement by profit: omitting at most y profit must shed
    # weight_sum-capacity weight. A threshold hit gives the minimal such y.
    omitted = min(value_sum, value_sum - (best + 1 - fixed))
    if omitted < 0:
        return best
    count = len(core)
    if count <= 30 and (2 << ((count + 1) // 2)) < count * min(capacity, omitted + 1):
        exact = meet(core, capacity)
    elif capacity <= omitted:
        exact = packed_capacity(core, capacity, value_sum)
    else:
        lost = packed_capacity(((v, w) for w, v in core), omitted,
                               weight_sum, weight_sum - capacity)
        if lost > omitted:
            return best
        exact = value_sum - lost
    return max(best, fixed + exact)


def solve_batch(raw):
    a = raw.split()
    answers = []
    p = 1
    for _ in range(int(a[0])):
        n, capacity = int(a[p]), int(a[p + 1])
        end = p + 2 + 2 * n
        if capacity == 0 or n == 0:
            answer = 0
        elif capacity >= n * 10**12:  # even n maximum legal weights fit
            answer = sum(map(int, a[p + 3:end:2]))
        else:
            weights = list(map(int, a[p + 2:end:2]))
            values = a[p + 3:end:2]
            if sum(weights) <= capacity:
                answer = sum(map(int, values))
            else:
                items = [(w, int(v)) for w, v in zip(weights, values)
                         if w <= capacity and v != b'0']
                if len(items) < n and sum(w for w, v in items) <= capacity:
                    answer = sum(v for w, v in items)
                else:
                    answer = optimize(items, capacity)
        answers.append(str(answer))
        p = end
    return ('\n'.join(answers) + '\n').encode()


def run(input_dir='/input', output_dir='/output'):
    name = next(x for x in os.listdir(input_dir) if x.endswith('.in'))
    with open(os.path.join(input_dir, name), 'rb') as f:
        answers = solve_batch(f.read())
    with open(os.path.join(output_dir, name[:-3] + '.out'), 'wb') as f:
        f.write(answers)


if __name__ == '__main__':
    # Exactly the same file protocol for temporary local directories.
    if len(sys.argv) == 3:
        run(sys.argv[1], sys.argv[2])
    else:
        run()
