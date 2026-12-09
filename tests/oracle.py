"""Plain independent algorithms for correctness and timing comparisons."""
from bisect import bisect_right


def brute(cap, items):
    def walk(i, room):
        if not i:
            return 0
        w, v = items[i - 1]
        skip = walk(i - 1, room)
        return max(skip, v + walk(i - 1, room - w)) if w <= room else skip
    return walk(len(items), cap)


def capacity_dp(cap, items):
    best = [0] * (cap + 1)
    for weight, value in items:
        for k in range(cap, weight - 1, -1):
            cand = best[k - weight] + value
            if cand > best[k]:
                best[k] = cand
    return best[-1]


def value_dp(cap, items):
    sv = sum(v for w, v in items)
    mw = [cap + 1] * (sv + 1)
    mw[0] = 0
    top = 0
    for w, v in items:
        top += v
        for i in range(top, v - 1, -1):
            take = mw[i - v] + w
            if take < mw[i]:
                mw[i] = take
    return next(i for i in range(sv, -1, -1) if mw[i] <= cap)


def half_oracle(cap, items):
    # Independent meet-in-the-middle oracle: generate tuple pairs by
    # recursive enumeration, then find the best compatible prefix.
    def generate(side):
        def rec(i, w, v):
            if i == len(side):
                yield w, v
            else:
                yield from rec(i + 1, w, v)
                wi, vi = side[i]
                if w + wi <= cap:
                    yield from rec(i + 1, w + wi, v + vi)
        return rec(0, 0, 0)
    k = len(items) // 2
    right = sorted(generate(items[:k]))
    weights, prefix = [], []
    best = 0
    for w, v in right:
        weights.append(w)
        best = max(v, best)
        prefix.append(best)
    return max(v + prefix[bisect_right(weights, cap - w) - 1]
               for w, v in generate(items[k:]))


def solve(cap, items):
    clean = [(w, v) for w, v in items if w <= cap and v > 0]
    if sum(w for w, v in clean) <= cap:
        return sum(v for w, v in clean)
    n = len(clean)
    total_v = sum(v for w, v in clean)
    if n <= 30 and (1 << ((n + 1) // 2)) < n * min(cap, total_v):
        return half_oracle(cap, clean)
    if cap <= total_v:
        return capacity_dp(cap, clean)
    return value_dp(cap, clean)


def parse(raw):
    tokens = iter(map(int, raw.split()))
    cases = []
    for _ in range(next(tokens)):
        n, cap = next(tokens), next(tokens)
        cases.append((cap, [(next(tokens), next(tokens)) for _ in range(n)]))
    assert next(tokens, None) is None
    return cases


def encode(cases):
    out = [str(len(cases))]
    for cap, pairs in cases:
        out.append(f'{len(pairs)} {cap}')
        out.extend(f'{w} {v}' for w, v in pairs)
    return ('\n'.join(out) + '\n').encode()


def solve_batch(raw):
    values = [str(solve(cap, it)) for cap, it in parse(raw)]
    return ('\n'.join(values) + '\n').encode()


if __name__ == '__main__':
    import os
    import sys
    idir, odir = sys.argv[1:]
    name = next(f for f in os.listdir(idir) if f.endswith('.in'))
    with open(os.path.join(idir, name), 'rb') as f:
        result = solve_batch(f.read())
    with open(os.path.join(odir, name[:-3] + '.out'), 'wb') as f:
        f.write(result)
