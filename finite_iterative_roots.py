"""Exhaustive baseline for iterative roots of finite endofunctions.

A function on {0,...,N-1} is encoded by a tuple g with g[x] in range(N).
The script enumerates roots f for small N and n, then summarizes counts.
This is a research baseline, not a proof of the general finite theorem.
"""
from itertools import product
from collections import Counter, defaultdict, deque
import argparse


def compose(a, b):
    """Return a o b."""
    return tuple(a[b[x]] for x in range(len(a)))


def power(f, n):
    out = tuple(range(len(f)))
    for _ in range(n):
        out = compose(f, out)
    return out


def roots_of(g, n):
    N = len(g)
    return [f for f in product(range(N), repeat=N) if power(f, n) == g]


def functional_graph_profile(g):
    """Return cycle lengths and tree-depth profiles attached to cycles.

    Each cycle component is summarized by its cycle length and the number of
    non-cycle vertices at each distance from that cycle. This is not a full
    isomorphism invariant of the attached rooted trees, but unlike the former
    path-length statistic it measures the actual distance-to-cycle correctly.
    """
    N = len(g)
    state = [0] * N  # 0 unseen, 1 on current path, 2 fully processed
    cycle_id = [-1] * N
    depth = [-1] * N
    components = []
    for start in range(N):
        if state[start] != 0:
            continue
        path = []
        pos = {}
        x = start
        while state[x] == 0 and x not in pos:
            pos[x] = len(path)
            path.append(x)
            state[x] = 1
            x = g[x]
        if x in pos:
            cyc = path[pos[x]:]
            cid = len(components)
            components.append(cyc)
            for y in cyc:
                cycle_id[y] = cid
                depth[y] = 0
            prefix = path[:pos[x]]
        else:
            prefix = path
        for y in reversed(prefix):
            cycle_id[y] = cycle_id[g[y]]
            depth[y] = depth[g[y]] + 1
        for y in path:
            state[y] = 2

    profiles = []
    for cid, cyc in enumerate(components):
        by_depth = Counter(depth[x] for x in range(N)
                           if cycle_id[x] == cid and depth[x] > 0)
        profiles.append((len(cyc), tuple(sorted(by_depth.items()))))
    return tuple(sorted(profiles))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--N", type=int, default=4)
    ap.add_argument("--n", type=int, default=2)
    args = ap.parse_args()
    N, n = args.N, args.n
    histogram = Counter()
    examples = defaultdict(list)
    profile_root_counts = defaultdict(set)
    total = N ** N
    for g in product(range(N), repeat=N):
        rs = roots_of(g, n)
        profile = functional_graph_profile(g)
        key = (profile, len(rs))
        histogram[key] += 1
        profile_root_counts[profile].add(len(rs))
        if rs and len(examples[key]) < 2:
            examples[key].append((g, rs[0]))
    print(f"N={N}, n={n}, target maps={total}")
    solvable = sum(v for (cycles, count), v in histogram.items() if count)
    print(f"targets with at least one root={solvable}")
    print("component-profiles | root-count | number-of-targets")
    for (profile, count), amount in sorted(histogram.items()):
        print(f"{profile!s:30} | {count:10} | {amount:16}")
    print("examples")
    for key, vals in sorted(examples.items()):
        print(key, vals)
    collisions = [(profile, sorted(counts))
                  for profile, counts in profile_root_counts.items()
                  if len(counts) > 1]
    print("depth-profile collisions (same cycle lengths/layer sizes, different root counts)")
    for profile, counts in sorted(collisions):
        print(profile, counts)


if __name__ == "__main__":
    main()
