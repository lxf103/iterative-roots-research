"""Exact counts for n-th iterative roots of finite idempotent targets.

The formula uses the first-hit rank d(x)=min{t>=1: f^t(x) in P}.
All ranks lie in {1,...,n}.  We compare it with brute force.
"""
from itertools import product, permutations
from math import factorial, comb


def compose(a, b):
    return tuple(a[b[x]] for x in range(len(a)))


def power(a, n):
    out = tuple(range(len(a)))
    for _ in range(n):
        out = compose(a, out)
    return out


def weak_compositions(total, parts):
    """All ordered tuples of `parts` nonnegative ints summing to total."""
    if parts == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for rest in weak_compositions(total - first, parts - 1):
            yield (first,) + rest


def multinomial_partial(counts):
    total = sum(counts)
    den = 1
    for c in counts:
        den *= factorial(c)
    return factorial(total) // den


def block_formula(m_sizes, n):
    """One h-cycle with fiber sizes m_sizes (order fixed by h).

    Requires the cycle length r to divide n.  Entries of each counts tuple
    correspond to ranks 1,...,n.
    """
    r = len(m_sizes)
    if n % r:
        raise ValueError("cycle length must divide n")
    choices = [list(weak_compositions(m, n)) for m in m_sizes]
    total = 0
    for counts_by_fiber in product(*choices):
        term = 1
        for counts in counts_by_fiber:
            term *= multinomial_partial(counts)
        for i in range(r):
            counts = counts_by_fiber[i]
            nxt = counts_by_fiber[(i + 1) % r]
            for t in range(2, n + 1):  # rank t maps to rank t-1
                term *= nxt[t - 2] ** counts[t - 1]
        total += term
    return total


def theorem_count(g, n):
    N = len(g)
    P = [x for x in range(N) if g[x] == x]
    if set(g) != set(P):
        raise ValueError("target is not idempotent")
    sizes = {p: sum(1 for x in range(N) if x != p and g[x] == p) for p in P}
    total = 0
    for image in permutations(P):
        h = dict(zip(P, image))
        # Check h^n = id on P directly (labels need not be 0..|P|-1).
        valid = True
        for p in P:
            x = p
            for _ in range(n):
                x = h[x]
            if x != p:
                valid = False
                break
        if not valid:
            continue
        seen = set()
        term = 1
        for start in P:
            if start in seen:
                continue
            cyc = []
            x = start
            while x not in seen:
                seen.add(x)
                cyc.append(x)
                x = h[x]
            m_sizes = [sizes[p] for p in cyc]
            term *= block_formula(m_sizes, n)
        total += term
    return total


def brute_block(m_sizes, n):
    """Brute force one h-cycle of length r=len(m_sizes), with r|n.

    Vertices:
      p_i = i (0<=i<r)
      leaves of fiber i:
        offset = r + i*max(m_sizes)? Use explicit ranges.
    """
    r = len(m_sizes)
    if n % r:
        raise ValueError("cycle length must divide n")
    # Build labels.
    p = list(range(r))
    fibers = []
    next_label = r
    for m in m_sizes:
        fibers.append(list(range(next_label, next_label + m)))
        next_label += m
    N = next_label
    # Target g fixes every p_i and sends leaves to their root p_i.
    g = list(range(N))
    for i, L in enumerate(fibers):
        for x in L:
            g[x] = p[i]
    g = tuple(g)
    # f is fixed on P by h: p_i -> p_{i+1 mod r}.
    # Each leaf in fiber i may map to p_{i+1} or any leaf in fiber i+1.
    allowed = {}
    for i, L in enumerate(fibers):
        targets_i = [p[(i + 1) % r]] + fibers[(i + 1) % r]
        for x in L:
            allowed[x] = targets_i
    leaf_domains = [x for L in fibers for x in L]
    count = 0
    for values in product(*(allowed[x] for x in leaf_domains)):
        f = list(range(N))
        for i in range(r):
            f[p[i]] = p[(i + 1) % r]
        for x, y in zip(leaf_domains, values):
            f[x] = y
        if power(tuple(f), n) == g:
            count += 1
    return count


def single_block_brute(m, n):
    """One fixed point p=0 and m leaves."""
    return brute_block([m], n)


def main():
    print("Single h-cycle block checks: brute force vs rank formula")
    block_mismatch = 0
    # n=2: single block up to m=5; swapped block up to total leaves 4.
    for m in range(6):
        brute = single_block_brute(m, 2)
        formula = block_formula([m], 2)
        block_mismatch += brute != formula
        print(f"n=2 r=1 m={m}: brute={brute}, formula={formula}, match={brute == formula}")
    for a in range(5):
        for b in range(5 - a):
            brute = brute_block([a, b], 2)
            formula = block_formula([a, b], 2)
            block_mismatch += brute != formula
            print(f"n=2 r=2 sizes=({a},{b}): brute={brute}, formula={formula}, match={brute == formula}")
    # n=3: single block up to m=4; 3-cycle blocks with total leaves <= 4.
    for m in range(5):
        brute = single_block_brute(m, 3)
        formula = block_formula([m], 3)
        block_mismatch += brute != formula
        print(f"n=3 r=1 m={m}: brute={brute}, formula={formula}, match={brute == formula}")
    for a in range(5):
        for b in range(5 - a):
            for c in range(5 - a - b):
                brute = brute_block([a, b, c], 3)
                formula = block_formula([a, b, c], 3)
                block_mismatch += brute != formula
                print(f"n=3 r=3 sizes=({a},{b},{c}): brute={brute}, formula={formula}, match={brute == formula}")
    print(f"block_mismatches={block_mismatch}")

    print("\nAll labeled idempotent targets: brute force vs block theorem")
    for n in (2, 3, 4):
        for N in range(1, 6):
            targets = mismatches = brute_total = theorem_total = 0
            for g in product(range(N), repeat=N):
                if power(g, 2) != g:
                    continue
                targets += 1
                brute = sum(1 for f in product(range(N), repeat=N) if power(f, n) == g)
                theorem = theorem_count(g, n)
                brute_total += brute
                theorem_total += theorem
                mismatches += brute != theorem
            print(f"n={n} N={N}: targets={targets}, roots_brute={brute_total}, "
                  f"roots_theorem={theorem_total}, mismatches={mismatches}")


if __name__ == "__main__":
    main()
