"""Seeded, original instances that exercise all four documented bounds."""
from random import Random


def suites(seed=730241):
    r = Random(seed)
    out = {}
    rand = r.randint
    e = [
        (0, []), (1, []), (0, [(3, 8)]), (1, [(2, 8)]),
        (4, [(4, 9)]), (2, [(1, 0), (2, 0)]),
        (3, [(1, 3)] * 4), (50, [(10, 60), (20, 100), (30, 120)]),
        (7, [(3, 7), (4, 5)]), (2, [(1, 9), (4, 8)]),
        (10**18, [(10**12, 10**9)] * 10),
        (10**12 + 1, [(10**12, 10**9), (10**12 - 5, 10**9 - 1), (6, 9)]),
        (10, [(2, 1), (3, 2), (5, 2), (7, 20)]),
        (97, [(i, i) for i in range(8, 36)]),
        (20, [(10, 11)] * 17 + [(11, 45), (2, 9)]),
        (2, [(1, 10**9), (2, 1), (1, 10**9)]),
    ]
    out['edges'] = e
    out['small-1500'] = [
        (rand(0, 60), [(rand(1, 40), rand(0, 100)) for _ in range(rand(1, 12))])
        for _ in range(1500)]
    a = [(rand(1, 10**10), rand(0, 10**9)) for _ in range(15000)]
    b = [(rand(1, 10**12), rand(0, 10**9)) for _ in range(15000)]
    c = [(rand(1, 10**7), rand(0, 10**9)) for _ in range(10000)]
    c += [(rand(9 * 10**11 + 1, 10**12), rand(0, 10**9)) for _ in range(5000)]
    r.shuffle(c)
    out['all-fit-45000'] = [(sum(w for w, v in a), a), (10**18, b), (9 * 10**11, c)]
    it = [(rand(1, 4000), rand(0, 10**9)) for _ in range(250)]
    it += [(rand(4001, 10**12), rand(0, 10**9)) for _ in range(19750)]
    r.shuffle(it)
    out['filtered-20000'] = [(4000, it)]
    mixed = []
    for _ in range(10):
        cap = rand(200, 500)
        x = [(rand(1, cap), rand(0, 10**6)) for _ in range(rand(40, 80))]
        y = [(rand(10**8, 10**12), rand(0, 10)) for _ in range(rand(40, 80))]
        z = [(rand(10**8, 10**12), rand(0, 10**9)) for _ in range(rand(12, 26))]
        f = [(rand(1, 10**12), rand(0, 10**9)) for _ in range(rand(50, 300))]
        mixed.extend([(cap, x), (sum(w for w, v in y) // 3, y),
                      (sum(w for w, v in z) // 3, z), (10**18, f)])
    out['mixed-40'] = mixed
    large = []
    for n in [26, 28, 30]:
        ws = [rand(10**11, 10**12) for _ in range(n)]
        vals = ([max(1, min(10**9, w // 1000 + rand(-9, 9))) for w in ws] if n == 30
                else [rand(10**8, 10**9) for _ in ws])
        large.append((sum(ws) * rand(40, 60) // 100, list(zip(ws, vals))))
    out['large-mitm'] = large
    ws = [rand(1, 4000) for _ in range(150)]
    out['correlated'] = [(8000, [(w, w + 800 + rand(-5, 5)) for w in ws])]
    out['small-cap-20000'] = [(60, [(rand(1, 60), rand(0, 10**9)) for _ in range(20000)])]
    twenty = []
    for _ in range(20):
        cap = rand(500, 800)
        twenty.append((cap, [(rand(1, cap // 2), rand(0, 10**6)) for _ in range(rand(80, 120))]))
    out['mixed-cap-20'] = twenty
    small_v = []
    for _ in range(2):
        it = [(rand(10**9, 10**12), rand(1, 4)) for _ in range(500)]
        small_v.append((sum(w for w, v in it) * 3 // 10, it))
    out['small-value'] = small_v
    return out
