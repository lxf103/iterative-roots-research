"""Find same coarse depth-profile targets with different square-root counts."""
from itertools import product
from collections import Counter, defaultdict
import argparse


def compose(a, b):
    return tuple(a[b[x]] for x in range(len(a)))


def square(a):
    return compose(a, a)


def roots_count(g):
    N = len(g)
    return sum(square(f) == g for f in product(range(N), repeat=N))


def profile(g):
    N = len(g)
    state = [0] * N
    cid_of = [-1] * N
    depth = [-1] * N
    cycles = []
    for start in range(N):
        if state[start]:
            continue
        path, pos = [], {}
        x = start
        while state[x] == 0 and x not in pos:
            pos[x] = len(path)
            path.append(x)
            state[x] = 1
            x = g[x]
        if x in pos:
            cyc = path[pos[x]:]
            cid = len(cycles)
            cycles.append(cyc)
            for y in cyc:
                cid_of[y] = cid
                depth[y] = 0
            prefix = path[:pos[x]]
        else:
            prefix = path
        for y in reversed(prefix):
            cid_of[y] = cid_of[g[y]]
            depth[y] = depth[g[y]] + 1
        for y in path:
            state[y] = 2
    parts = []
    for cid, cyc in enumerate(cycles):
        counts = Counter(depth[x] for x in range(N) if cid_of[x] == cid and depth[x] > 0)
        parts.append((len(cyc), tuple(sorted(counts.items()))))
    return tuple(sorted(parts))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--N', type=int, default=5)
    args = ap.parse_args()
    N = args.N
    seen = defaultdict(dict)
    total = N ** N
    for i, g in enumerate(product(range(N), repeat=N), 1):
        p = profile(g)
        r = roots_count(g)
        if r not in seen[p]:
            seen[p][r] = g
            if len(seen[p]) > 1:
                vals = sorted(seen[p])
                print(f'N={N}, checked={i}/{total}, profile={p}, root_counts={vals}')
                for v in vals:
                    print(f'  roots={v}, target={seen[p][v]}')
                return
    print(f'N={N}: no collision among {total} targets')


if __name__ == '__main__':
    main()
