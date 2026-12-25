"""Verify the single-chain obstruction on all small finite maps."""
from itertools import product


def compose(a, b):
    return tuple(a[b[x]] for x in range(len(a)))


def square(a):
    return compose(a, a)


def roots(g):
    N = len(g)
    return sum(square(f) == g for f in product(range(N), repeat=N))


def unique_periodic(g):
    N = len(g)
    periodic = set()
    for x in range(N):
        y = x
        seen = {}
        while y not in seen and y not in periodic:
            seen[y] = True
            y = g[y]
        if y in seen:
            z = y
            while z not in periodic:
                periodic.add(z)
                z = g[z]
    return len(periodic) == 1 and next(iter(periodic)) == g[next(iter(periodic))]


def satisfies(g):
    N = len(g)
    if not unique_periodic(g):
        return False
    c = next(x for x in range(N) if g[x] == x)
    pre = [x for x in range(N) if g[x] == c]
    if len(pre) != 2 or c not in pre:
        return False
    u = next(x for x in pre if x != c)
    return any(g[v] == u for v in range(N) if v not in (c, u))


def main():
    for N in range(3, 6):
        checked = examples = nonzero = 0
        for g in product(range(N), repeat=N):
            if not satisfies(g):
                continue
            checked += 1
            r = roots(g)
            examples += 1
            nonzero += r != 0
        print(f"N={N}: obstruction_targets={checked}, nonzero_root_cases={nonzero}")


if __name__ == '__main__':
    main()
