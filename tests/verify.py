"""Run independent differential tests and optional unmodified public fixtures."""
import argparse
from pathlib import Path
import random
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import main
from fixtures import suites
from oracle import brute, capacity_dp, encode, solve, solve_batch as reference


def entry(raw, expected, label, sandbox=False):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        idir, odir = root / 'input', root / 'output'
        idir.mkdir()
        odir.mkdir()
        # An arbitrary file stem ensures the entry does not rely on fixture IDs.
        (idir / 'unseen-case-id.in').write_bytes(raw)
        if sandbox:
            # For Debian-like hosts with bwrap and system CPython 3.13.
            cmd = ['bwrap', '--ro-bind', '/usr', '/usr',
                   '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
                   '--symlink', 'usr/bin', '/bin',
                   '--ro-bind', str(ROOT / 'main.py'), '/entry/main.py',
                   '--ro-bind', str(idir), '/input', '--bind', str(odir), '/output',
                   '--chdir', '/entry', '--', '/usr/bin/python3.13', '/entry/main.py']
        else:
            cmd = [sys.executable, str(ROOT / 'main.py'), str(idir), str(odir)]
        results = []
        for _ in range(2):
            # Removing the first result makes a silent no-op fail on rerun.
            path = odir / 'unseen-case-id.out'
            path.unlink(missing_ok=True)
            p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True,
                               check=True, timeout=30)
            assert not p.stdout and not p.stderr, (label, p.stdout, p.stderr)
            assert list(odir.iterdir()) == [path], label
            results.append(path.read_bytes())
        assert results[0] == results[1] == expected, (label, results[0][:160], expected[:160])


def fuzz_cases(seed, num):
    rng = random.Random(seed)
    cases, truth = [], []
    for i in range(num):
        n = rng.randrange(0, 13)
        scale = (1, 1, 10**9, 10**10)[i % 4]
        cap = rng.randrange(0, 55) * scale + rng.randrange(scale)
        items = []
        for j in range(n):
            w = rng.randrange(1, 55) * scale + rng.randrange(scale)
            if i % 7 == 0:
                v = w // scale
            elif i % 7 == 1:
                v = 4
            else:
                v = rng.choice([0, 10**9, rng.randrange(1, 90)])
            items.append((w, v))
        truth.append(str(brute(cap, items)))
        cases.append((cap, items))
    return cases, ('\n'.join(truth) + '\n').encode()


def internals(seed):
    """Exercise fallback kernels even when a fractional bound proves the optimum."""
    rng = random.Random(seed)
    cnt = 0
    for i in range(600):
        n = rng.randrange(2, 14)
        ws = [rng.randrange(1, 44) for _ in range(n)]
        vs = [rng.choice([1, 3, 30, rng.randrange(1, 10**9)]) for _ in range(n)]
        cap = rng.randrange(max(ws), sum(ws))
        items = list(zip(ws, vs))
        v = brute(cap, items)
        assert main.meet(items, cap) == v
        assert main.packed_capacity(items, cap, sum(vs)) == v
        assert main.optimize(items[:], cap, budget=0) == v
        assert main.optimize(items[:], cap) == v
        cnt += 1
    for i in range(150):
        n = rng.randrange(32, 100)
        items = [(rng.randrange(1, 150), rng.randrange(1, 10**9)) for _ in range(n)]
        cap = rng.randrange(150, 700)
        assert main.optimize(items[:], cap, budget=0) == capacity_dp(cap, items)
        # Value-bound cases with very large weights and tiny profits.
        items = [(rng.randrange(10**9, 10**12), rng.randrange(1, 6)) for _ in range(n)]
        cap = sum(w for w, v in items) // 3
        assert main.optimize(items[:], cap, budget=0) == solve(cap, items)
        cnt += 2
    for i in range(180):
        items = [(rng.randrange(1, 8), rng.randrange(1, 10**12)) for _ in range(rng.randrange(1, 12))]
        limit = rng.randrange(0, 26)
        total = sum(w for v, w in items)
        target = rng.randrange(1, total + 1)
        got = main.packed_capacity(items, limit, total, target)
        expected = next((k for k in range(limit + 1) if brute(k, items) >= target), limit + 1)
        assert got == expected, (items, limit, target, got, expected)
        cnt += 1
    # Fibonacci neighbors have cross-product difference one; their density
    # can be indistinguishable to binary64. Reordering cannot change truth.
    a, b = 267914296, 433494437
    items = [(b + a, b), (b, a), (a, b - a), (a + 1, b - a + 3)] * 3
    cap = 3 * b + a
    val = brute(cap, items)
    for _ in range(8):
        rng.shuffle(items)
        assert main.optimize(items[:], cap) == val
        cnt += 1
    return cnt


def run():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--public', type=Path, help='path to the official kit examples/ directory')
    p.add_argument('--sandbox', action='store_true',
                   help='use real /input and /output with bwrap and system CPython 3.13')
    p.add_argument('--seed', type=int, default=730241)
    args = p.parse_args()
    if not __debug__:
        raise SystemExit('Run verification without -O.')
    sample = ROOT / 'sample'
    entry((sample/'input/demo.in').read_bytes(),
          (sample/'reference/demo.out').read_bytes(), 'sample', args.sandbox)
    if args.public:
        public_count = 0
        names = ('ex1-brief', 'ex2-brief', 'ex3-edges', 'p1-practice')
        for name in names:
            raw = (args.public / 'input' / f'{name}.in').read_bytes()
            expected = (args.public / 'reference' / f'{name}.out').read_bytes()
            entry(raw, expected, name, args.sandbox)
            assert reference(raw) == expected, name
            public_count += int(raw.splitlines()[0])
        print(f'official: {len(names)} files / {public_count} cases, byte-for-byte; each run twice')
    cases, truth = fuzz_cases(args.seed + 1, 1500)
    entry(encode(cases), truth, 'exhaustive subset oracle', args.sandbox)
    print(f'exhaustive subset oracle: {len(cases)} seeded cases, each run twice')
    generated = suites(args.seed)
    for label, batch in generated.items():
        raw = encode(batch)
        entry(raw, reference(raw), label, args.sandbox)
    print(f'bounds-shaped differential: {len(generated)} files / '
          f'{sum(len(x) for x in generated.values())} cases, each run twice')
    print(f'additional kernel and forced-cutoff comparisons: {internals(args.seed + 2)}')
    print(f'{sys.version.split()[0]}; file interface: ' +
          ('/input → /output, default entry' if args.sandbox else 'temporary directory arguments'))


if __name__ == '__main__':
    run()
