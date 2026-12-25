"""Square roots of finite targets with one fixed point and height at most 2.

The target g satisfies:
  - exactly one fixed point c;
  - g(g(x)) = c for every x.
Thus every non-root vertex has depth 1 or 2.

We compare the depth-2 synchronization formula with brute force.
"""
from itertools import product
from math import factorial


def compose(a, b):
    return tuple(a[b[x]] for x in range(len(a)))


def power2(a):
    return compose(a, a)


def weak_compositions(total, parts):
    if parts == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for rest in weak_compositions(total - first, parts - 1):
            yield (first,) + rest


def D(b, child_counts):
    """For fixed s in S, count choices on V_s and on V_x (x in T_s).

    b = |V_s|; child_counts[i] = |V_{x_i}| for x_i in T_s=phi^{-1}(s).
    Each w in V_s chooses some x_i.  If n_i choices land on x_i,
    each of the |V_{x_i}| children of x_i chooses one of those n_i vertices.
    """
    k = len(child_counts)
    if k == 0:
        return 1 if b == 0 else 0
    total = 0
    for ns in weak_compositions(b, k):
        term = factorial(b)
        for n in ns:
            term //= factorial(n)
        for n, count in zip(ns, child_counts):
            term *= n ** count  # Python convention 0**0 == 1
        total += term
    return total


def data_of(g):
    N = len(g)
    fixed = [x for x in range(N) if g[x] == x]
    if len(fixed) != 1:
        return None
    c = fixed[0]
    if any(g[g[x]] != c for x in range(N)):
        return None
    U = [x for x in range(N) if x != c and g[x] == c]
    V = [x for x in range(N) if x != c and g[x] != c]
    b = {u: sum(1 for v in V if g[v] == u) for u in U}
    return c, U, V, b


def count_theorem(g):
    data = data_of(g)
    if data is None:
        raise ValueError("not a unique-fixed-point height<=2 target")
    c, U, V, b = data
    if not U:
        return 1
    total = 0
    a = len(U)
    for mask in range(1, 1 << a):
        S = [U[i] for i in range(a) if mask >> i & 1]
        T = [U[i] for i in range(a) if not (mask >> i & 1)]
        for images in product(S, repeat=len(T)):
            groups = {s: [] for s in S}
            for x, s in zip(T, images):
                groups[s].append(x)
            term = 1
            for s in S:
                term *= D(b[s], [b[x] for x in groups[s]])
            total += term
    return total


def exists_criterion(g):
    """Check the explicit existence criterion from the report."""
    data = data_of(g)
    if data is None:
        raise ValueError("not a unique-fixed-point height<=2 target")
    c, U, V, b = data
    if not U:
        return True
    a = len(U)
    for mask in range(1, 1 << a):
        S = [U[i] for i in range(a) if mask >> i & 1]
        T = [U[i] for i in range(a) if not (mask >> i & 1)]
        for images in product(S, repeat=len(T)):
            groups = {s: [] for s in S}
            for x, s in zip(T, images):
                groups[s].append(x)
            ok = True
            for s in S:
                group = groups[s]
                if not group:
                    if b[s] != 0:
                        ok = False
                        break
                elif b[s] < sum(1 for x in group if b[x] > 0):
                    ok = False
                    break
            if ok:
                return True
    return False


def brute_count(g):
    N = len(g)
    return sum(1 for f in product(range(N), repeat=N) if power2(f) == g)


def main():
    print("All labeled targets with one fixed point and height <= 2")
    for N in range(1, 6):
        targets = brute_total = theorem_total = 0
        count_mismatches = existence_mismatches = 0
        for g in product(range(N), repeat=N):
            data = data_of(g)
            if data is None:
                continue
            targets += 1
            brute = brute_count(g)
            theorem = count_theorem(g)
            criterion = exists_criterion(g)
            brute_total += brute
            theorem_total += theorem
            count_mismatches += brute != theorem
            if (brute > 0) != criterion or (theorem > 0) != criterion:
                existence_mismatches += 1
        print(f"N={N}: targets={targets}, roots_brute={brute_total}, "
              f"roots_theorem={theorem_total}, count_mismatches={count_mismatches}, "
              f"existence_mismatches={existence_mismatches}")

    print("\nSelected examples")
    examples = [
        ("chain length 2: 0 fixed, 1->0, 2->1", (0, 0, 1)),
        ("two depth1 vertices, one depth2 child", (0, 0, 0, 1)),
        ("one depth1 vertex with two depth2 children", (0, 0, 1, 1)),
    ]
    for label, g in examples:
        print(label, "g=", g, "brute=", brute_count(g),
              "theorem=", count_theorem(g), "criterion=", exists_criterion(g))


if __name__ == "__main__":
    main()
