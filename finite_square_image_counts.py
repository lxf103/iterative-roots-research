"""Exact finite observations for N<=6: image of the squaring map f -> f^2.

For every labelled self-map g on N points, count how many f satisfy f^2=g.
This is exhaustive computation, not a general theorem.
"""
from itertools import product
from collections import Counter


def compose(a, b):
    return tuple(a[b[x]] for x in range(len(a)))


def is_connected(g):
    n = len(g)
    adj = [[] for _ in range(n)]
    for x, y in enumerate(g):
        adj[x].append(y)
        adj[y].append(x)
    seen, stack = {0}, [0]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return len(seen) == n


def main():
    for n in range(1, 8):
        counts = Counter()
        for f in product(range(n), repeat=n):
            counts[compose(f, f)] += 1
        distribution = Counter(counts.values())
        connected_counts = [v for g, v in counts.items() if is_connected(g)]
        print(f"N={n}: total_maps={n**n}, targets_with_root={len(counts)}, "
              f"connected_targets_with_root={len(connected_counts)}, "
              f"max_roots_for_one_target={max(counts.values())}, "
              f"min_positive_roots={min(counts.values())}")
        if n <= 4:
            print("  root-count distribution (number of roots: number of targets):",
                  dict(sorted(distribution.items())))


if __name__ == "__main__":
    main()
