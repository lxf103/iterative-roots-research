"""Exhaustive verification of the height-one functional-graph theorem."""
from itertools import product, permutations


def compose(a, b):
    return tuple(a[b[x]] for x in range(len(a)))


def power(a, n):
    out = tuple(range(len(a)))
    for _ in range(n):
        out = compose(a, out)
    return out


def cycles(g):
    n = len(g)
    periodic = set()
    for x in range(n):
        y = x
        seen = {}
        while y not in seen and y not in periodic:
            seen[y] = len(seen)
            y = g[y]
        if y in seen:
            z = y
            while z not in periodic:
                periodic.add(z)
                z = g[z]
    return periodic


def height_one(g):
    C = cycles(g)
    return all(g[x] in C for x in range(len(g)))


def theorem_roots(g):
    N = len(g)
    C = sorted(cycles(g))
    Cset = set(C)
    s = {c: g[c] for c in C}
    pred = {c: next(d for d in C if s[d] == c) for c in C}
    T = {c: [x for x in range(N) if x not in Cset and g[x] == c] for c in C}
    A = {c: [pred[c]] + T[c] for c in C}
    generated = set()
    for image in product(C, repeat=len(C)):
        h = dict(zip(C, image))
        if any(h[h[c]] != s[c] for c in C):
            continue
        leaves = [x for c in C for x in T[c]]
        allowed = {x: A[h[g[x]]] for x in leaves}
        for values in product(*(allowed[x] for x in leaves)):
            f = [None] * N
            for c in C:
                f[c] = h[c]
            for x, y in zip(leaves, values):
                f[x] = y
            ft = tuple(f)
            if power(ft, 2) == g:
                generated.add(ft)
    return generated


def main():
    for N in range(1, 5):
        targets = roots = mismatches = 0
        for g in product(range(N), repeat=N):
            if not height_one(g):
                continue
            targets += 1
            brute = {f for f in product(range(N), repeat=N) if power(f, 2) == g}
            theorem = theorem_roots(g)
            roots += len(brute)
            mismatches += theorem != brute
        print(f"N={N}: height1_targets={targets}, roots={roots}, theorem/brute_mismatches={mismatches}")


if __name__ == '__main__':
    main()
