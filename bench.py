"""Local Unix CPU comparison; each measured file gets a fresh Python process."""
import argparse
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tests'))
from fixtures import suites
from oracle import encode, solve_batch as expected_output


def timed(cmd):
    p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=None)
    _, status, usage = os.wait4(p.pid, 0)
    p.returncode = os.waitstatus_to_exitcode(status)
    if p.returncode:
        raise RuntimeError(f'{cmd[1]} exited {p.returncode}')
    return (usage.ru_utime + usage.ru_stime) * 1000


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--public', type=Path, help='path to the official kit examples/ directory')
    p.add_argument('--rounds', type=int, default=5,
                   help='odd number of timed repetitions after one warmup (default: 5)')
    p.add_argument('--seed', type=int, default=730241)
    args = p.parse_args()
    if args.rounds < 1 or not args.rounds % 2:
        p.error('--rounds must be a positive odd number')
    if not __debug__:
        p.error('run without -O so that output checks remain active')
    batches = []
    if args.public:
        for name in ('ex1-brief', 'ex2-brief', 'ex3-edges', 'p1-practice'):
            raw = (args.public/'input'/f'{name}.in').read_bytes()
            exp = (args.public/'reference'/f'{name}.out').read_bytes()
            batches.append(('kit/'+name, raw, exp))
    for name, cases in suites(args.seed).items():
        raw = encode(cases)
        batches.append((name, raw, expected_output(raw)))

    print(f'Python {sys.version.split()[0]}, {args.rounds} timed + 1 warmup, seed={args.seed}')
    null = [timed([sys.executable, '-c', 'pass']) for _ in range(args.rounds + 1)]
    print(f'null interpreter median: {statistics.median(null[1:]):.3f} ms (not subtracted)')
    print('file                         cases    solver ms    scalar ms   baseline/solver')
    with tempfile.TemporaryDirectory() as d:
        idir, odir = Path(d)/'input', Path(d)/'output'
        idir.mkdir()
        odir.mkdir()
        inp, out = idir/'batch.in', odir/'batch.out'
        cmds = [[sys.executable, str(path), str(idir), str(odir)] for path in
                (ROOT/'main.py', ROOT/'tests'/'oracle.py')]
        totals = [[0.0, 0.0], [0.0, 0.0]]
        for j, (label, raw, exp) in enumerate(batches):
            inp.write_bytes(raw)
            times = [[], []]
            for r in range(args.rounds + 1):
                # Rotate which implementation runs first; validate every pass.
                for k in ((0, 1) if (j + r) % 2 == 0 else (1, 0)):
                    out.unlink(missing_ok=True)
                    cpu = timed(cmds[k])
                    assert out.read_bytes() == exp, label
                    if r:
                        times[k].append(cpu)
            s, b = (statistics.median(x) for x in times)
            grp = int(not label.startswith('kit/'))
            totals[grp][0] += s
            totals[grp][1] += b
            t = int(raw.splitlines()[0])
            print(f'{label:26} {t:7d} {s:12.3f} {b:12.3f} {b/s:9.2f}x', flush=True)
        for label, (s, b) in zip(('PUBLIC', 'SYNTHETIC'), totals):
            if s:
                print(f'{label+" sum of medians":34} {s:12.3f} {b:12.3f} {b/s:9.2f}x')


if __name__ == '__main__':
    main()
