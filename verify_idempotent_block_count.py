"""Verify exact counts for square roots of finite idempotent targets.

Labels in a swapped fixed-point block are:
    p = 0, q = 1,
    L_p = 2 .. a+1,
    L_q = a+2 .. a+b+1.
The target g fixes p and q and sends every leaf to its root.
"""
from itertools import product
from math import comb


def compose(a, b):
    return tuple(a[b[x]] for x in range(len(a)))


def target_for_block(a, b):
    n = a + b + 2
    g = [0] * n
    g[1] = 1
    for x in range(2, n):
        g[x] = 0 if x <= a + 1 else 1
    return tuple(g)


def brute_swapped_block(a, b):
    """All f with f^2 = g and f(p)=q, f(q)=p."""
    n = a + b + 2
    g = target_for_block(a, b)
    Lp = range(2, a + 2)
    Lq = range(a + 2, n)
    out = 0
    # f maps each Lp into {q} union Lq, and each Lq into {p} union Lp.
    for phi in product((1,) + tuple(Lq), repeat=a):
        for psi in product((0,) + tuple(Lp), repeat=b):
            f = [0] * n
            f[0], f[1] = 1, 0
            for x, y in zip(Lp, phi):
                f[x] = y
            for y, x in zip(Lq, psi):
                f[y] = x
            if compose(tuple(f), tuple(f)) == g:
                out += 1
    return out


def swapped_formula(a, b):
    """Choose R_p=phi^{-1}(q), R_q=psi^{-1}(p), then extend arbitrarily."""
    total = 0
    for r in range(a + 1):
        for s in range(b + 1):
            total += comb(a, r) * comb(b, s) * (s ** (a - r)) * (r ** (b - s))
    return total


def single_formula(m):
    if m == 0:
        return 1
    return sum(comb(m, k) * (k ** (m - k)) for k in range(1, m + 1))


def involutions(items):
    items = tuple(items)
    if not items:
        yield []
        return
    first = items[0]
    for rest in involutions(items[1:]):
        yield [(first, first)] + rest
    for i in range(1, len(items)):
        second = items[i]
        remaining = items[1:i] + items[i + 1:]
        for rest in involutions(remaining):
            yield [(first, second)] + rest


def count_by_theorem(g):
    n = len(g)
    P = [x for x in range(n) if g[x] == x]
    if set(g) != set(P):
        raise ValueError("target is not idempotent")
    sizes = {p: sum(1 for x in range(n) if x != p and g[x] == p) for p in P}
    total = 0
    for h in involutions(P):
        term = 1
        for a, b in h:
            term *= single_formula(sizes[a]) if a == b else swapped_formula(sizes[a], sizes[b])
        total += term
    return total


def power(a, n):
    out = tuple(range(len(a)))
    for _ in range(n):
        out = compose(a, out)
    return out


def main():
    print("Swapped block checks: brute force vs formula")
    block_mismatch = 0
    for a in range(7):
        for b in range(7 - a):
            brute = brute_swapped_block(a, b)
            formula = swapped_formula(a, b)
            block_mismatch += brute != formula
            print(f"a={a}, b={b}: brute={brute}, formula={formula}, match={brute == formula}")
    print(f"block_mismatches={block_mismatch}")

    print("\nAll labeled idempotent targets: total roots brute force vs theorem")
    for N in range(1, 6):
        targets = 0
        brute_total = theorem_total = mismatches = non_idempotent_image = 0
        for g in product(range(N), repeat=N):
            if power(g, 2) != g:
                continue
            targets += 1
            P = {x for x in range(N) if g[x] == x}
            non_idempotent_image += set(g) != P
            brute = sum(1 for f in product(range(N), repeat=N) if power(f, 2) == g)
            theorem = count_by_theorem(g)
            brute_total += brute
            theorem_total += theorem
            mismatches += brute != theorem
        print(f"N={N}: targets={targets}, roots_brute={brute_total}, roots_theorem={theorem_total}, "
              f"mismatches={mismatches}, bad_image={non_idempotent_image}")

    print("\nSwapped block values C(a,b) from formula")
    print("a\\b | " + " ".join(f"{b:>9}" for b in range(7)))
    for a in range(7):
        vals = [swapped_formula(a, b) for b in range(7)]
        print(f"{a:>3} | " + " ".join(f"{v:>9}" for v in vals))

    print("\nTwo fixed-point blocks: total roots A(a)A(b)+C(a,b)")
    print("a\\b | " + " ".join(f"{b:>7}" for b in range(7)))
    for a in range(7):
        vals = [single_formula(a) * single_formula(b) + swapped_formula(a, b) for b in range(7)]
        print(f"{a:>3} | " + " ".join(f"{v:>7}" for v in vals))


if __name__ == "__main__":
    main()
