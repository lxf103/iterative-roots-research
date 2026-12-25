"""Check the finite permutation root criterion and count formula."""
from itertools import permutations, product
from collections import Counter
from math import factorial
from fractions import Fraction
from math import gcd


def compose(a, b):
    return tuple(a[b[x]] for x in range(len(a)))


def power(a, n):
    out = tuple(range(len(a)))
    for _ in range(n):
        out = compose(a, out)
    return out


def cycle_counts(p):
    N = len(p)
    seen = [False] * N
    c = Counter()
    for x in range(N):
        if seen[x]:
            continue
        y = x
        length = 0
        while not seen[y]:
            seen[y] = True
            length += 1
            y = p[y]
        c[length] += 1
    return c


def allowed_k(l, n):
    return [k for k in range(1, n + 1) if n % k == 0 and gcd(l, n // k) == 1]


def count_partitions(total, ks, i=0):
    if i == len(ks):
        return [()] if total == 0 else []
    k = ks[i]
    out = []
    for a in range(total // k + 1):
        for tail in count_partitions(total - a * k, ks, i + 1):
            out.append((a,) + tail)
    return out


def formula_count(p, n):
    total = 1
    for l, m in cycle_counts(p).items():
        subtotal = 0
        ks = allowed_k(l, n)
        for aa in count_partitions(m, ks):
            term = Fraction(factorial(m), 1)
            for k, a in zip(ks, aa):
                term *= l ** ((k - 1) * a)
                term /= k ** a * factorial(a)
            subtotal += term
        assert subtotal.denominator == 1
        total *= int(subtotal)
    return total


def criterion(p, n):
    for l, m in cycle_counts(p).items():
        d = 1
        q = n
        prime = 2
        while prime * prime <= q:
            if q % prime == 0:
                e = 0
                while q % prime == 0:
                    q //= prime
                    e += 1
                if l % prime == 0:
                    d *= prime ** e
            prime += 1
        if q > 1 and l % q == 0:
            d *= q
        if m % d:
            return False
    return True


def main():
    for N in range(1, 7):
        for n in (2, 3, 4):
            checked = solvable = mismatch = count_mismatch = 0
            brute_counts = Counter()
            all_perms = list(permutations(range(N)))
            for r in all_perms:
                brute_counts[power(r, n)] += 1
            for p in permutations(range(N)):
                checked += 1
                brute = brute_counts[p]
                pred = criterion(p, n)
                if bool(brute) != pred:
                    mismatch += 1
                if pred:
                    solvable += 1
                if brute != formula_count(p, n):
                    count_mismatch += 1
            print(f"N={N}, n={n}: checked={checked}, solvable={solvable}, "
                  f"criterion_mismatch={mismatch}, count_mismatch={count_mismatch}")


if __name__ == '__main__':
    main()
