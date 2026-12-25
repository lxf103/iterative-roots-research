"""Bidirectional finite checks for roots of idempotent targets."""
from itertools import product


def compose(a, b):
    return tuple(a[b[x]] for x in range(len(a)))


def power(a, n):
    out = tuple(range(len(a)))
    for _ in range(n):
        out = compose(a, out)
    return out


def is_idempotent(g):
    return power(g, 2) == g


def fixed_points(g):
    return {x for x, y in enumerate(g) if x == y}


def check_structure(g, f, n):
    P = fixed_points(g)
    if set(g) != P:
        return False
    if any(f[p] not in P for p in P):
        return False
    if any(power(f, n)[p] != p for p in P):
        return False
    return all(power(f, n)[x] == g[x] for x in range(len(g)))


def roots_from_structure(g, n):
    """Generate roots by the theorem's h and fiber-map parameterization."""
    N = len(g)
    P = sorted(fixed_points(g))
    Pset = set(P)
    fibers = {p: [x for x in range(N) if x != p and g[x] == p] for p in P}
    generated = set()

    for image in product(P, repeat=len(P)):
        h = dict(zip(P, image))
        hp = dict(zip(P, P))
        for _ in range(n):
            hp = {p: h[hp[p]] for p in P}
        if any(hp[p] != p for p in P):
            continue

        nonfixed = [x for x in range(N) if x not in Pset]
        allowed = {}
        for x in nonfixed:
            q = h[g[x]]
            allowed[x] = [q] + fibers[q]

        for values in product(*(allowed[x] for x in nonfixed)):
            f = [None] * N
            for p in P:
                f[p] = h[p]
            for x, y in zip(nonfixed, values):
                f[x] = y
            ft = tuple(f)
            if power(ft, n) == g:
                generated.add(ft)
    return generated


def main():
    for N in range(1, 5):
        for n in (2, 3, 4):
            targets = roots = violations = mismatches = 0
            for g in product(range(N), repeat=N):
                if not is_idempotent(g):
                    continue
                targets += 1
                brute = {f for f in product(range(N), repeat=N)
                         if power(f, n) == g}
                roots += len(brute)
                violations += sum(not check_structure(g, f, n) for f in brute)
                theorem = roots_from_structure(g, n)
                mismatches += theorem != brute
            print(f"N={N}, n={n}: idempotent_targets={targets}, roots={roots}, "
                  f"structural_violations={violations}, "
                  f"theorem/brute_mismatches={mismatches}")


if __name__ == "__main__":
    main()
