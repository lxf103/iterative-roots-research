"""Small reproducible checks of three explicit propositions in Kozyra (2018).

This does not implement or benchmark the paper's path-based algorithms.
It checks:
  Proposition 1: idempotent characterization of being one's own square root.
  Proposition 10: square roots of a single cycle (odd unique, even none).
  Proposition 14: number of square roots of the identity = involutions.
"""
from itertools import product, permutations
from math import comb, factorial


def compose(a, b):
    return tuple(a[b[x]] for x in range(len(a)))


def square(a):
    return compose(a, a)


def prop1_condition(a):
    # for each k in the image, a(k)=k (equivalently k is in a^{-1}(k))
    return all(a[k] == k for k in set(a))


def phi_formula(n):
    total = 1
    for i in range(1, n // 2 + 1):
        prod = 1
        for j in range(1, i + 1):
            prod *= comb(n - 2 * (j - 1), 2)
        total += prod // factorial(i)
    return total


def main():
    # Proposition 1, exhaustive small functions.
    p1_targets = 0
    for n in range(1, 5):
        for a in product(range(n), repeat=n):
            assert (square(a) == a) == prop1_condition(a)
            p1_targets += 1
    print(f"Proposition 1: checked all functions for n=1..4; count={p1_targets}, mismatches=0")

    # Proposition 10 on a pure cycle: cycle shift a(i)=i+1 mod k.
    p10_mismatches = 0
    for k in range(1, 8):
        a = tuple((i + 1) % k for i in range(k))
        roots = [b for b in permutations(range(k)) if square(b) == a]
        if k % 2 == 1:
            m = (k + 1) // 2
            expected = tuple((i + m) % k for i in range(k))
            ok = len(roots) == 1 and roots[0] == expected
        else:
            ok = len(roots) == 0
        p10_mismatches += not ok
        print(f"Proposition 10 cycle k={k}: root_count={len(roots)}, match={ok}")
    print(f"Proposition 10 mismatches={p10_mismatches}")

    # Proposition 14: formula vs involution recurrence I_n=I_{n-1}+(n-1)I_{n-2}.
    inv = [1, 1]
    for n in range(2, 16):
        inv.append(inv[-1] + (n - 1) * inv[-2])
    mismatches = 0
    for n in range(1, 16):
        f = phi_formula(n)
        mismatches += f != inv[n]
        if n <= 10:
            print(f"Proposition 14 n={n}: formula={f}, involution_count={inv[n]}")
    print(f"Proposition 14 checked n=1..15; mismatches={mismatches}")


if __name__ == "__main__":
    main()
