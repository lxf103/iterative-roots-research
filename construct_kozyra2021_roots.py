"""Construct actual square roots from the proofs of Kozyra (2021).

Part 1 implements Theorem 4.1 for every rootable connected target N<=5.
Each returned function f is checked pointwise by f(f(x))=g(x).
"""
from itertools import product

from verify_kozyra2021_theorem41 import (
    compose, is_connected_functional, analyze, subtree_options
)


def replica_witness(g, rD, dmask, rC, cmask, n):
    """Return a map phi satisfying R1-R4, or None."""
    D = [v for v in range(n) if dmask >> v & 1]
    C = [v for v in range(n) if cmask >> v & 1]
    depth = {}
    for v in D:
        x, d = v, 0
        while x != rD:
            x = g[x]
            d += 1
        depth[v] = d
    domain = sorted((v for v in D if v != rD), key=lambda v: depth[v])
    Cnonroot = [v for v in C if v != rC]
    phi = {}

    def rec(pos):
        if pos == len(domain):
            image = set(phi.values())
            if all(v == rC or v in image or g[v] in image for v in C):
                return dict(phi)
            return None
        a = domain[pos]
        p = g[a]
        cand = [rC] if p == rD else [y for y in Cnonroot if g[y] == phi[p]]
        for y in cand:
            if any(phi[b] == y and g[b] != p for b in phi):
                continue
            phi[a] = y
            res = rec(pos + 1)
            if res is not None:
                return res
            del phi[a]
        return None

    return rec(0)


def coil_parents(g, rD, dmask, rC, cmask, phi, n):
    """Build the coil from a replica witness using Theorem 3.1's proof."""
    D = [v for v in range(n) if dmask >> v & 1]
    C = [v for v in range(n) if cmask >> v & 1]
    image = set(phi.values())
    cp = {}
    # (a, phi(a)) for nonroot a in D
    for a in D:
        if a != rD:
            cp[a] = phi[a]
    # (v, psi(v)) for uncovered v in C, chosen by R3
    for v in C:
        if v not in image:
            a = next(a for a in D if a != rD and g[v] == phi[a])
            cp[v] = a
    # (phi(a), b) for edges (a,b) in D
    for a in D:
        if a != rD:
            v = phi[a]
            b = g[a]
            if v in cp and cp[v] != b:
                raise AssertionError("inconsistent coil definition")
            cp[v] = b
    assert cp[rC] == rD
    return cp


def construct41(g):
    n = len(g)
    cyc, cycle_pos, depth, root_index = analyze(g)
    k = len(cyc)
    if k % 2 == 0:
        return None
    nontriv, strict = subtree_options(g, cyc, depth, root_index)
    indeg = [sum(1 for x in range(n) if g[x] == y) for y in range(n)]
    cycle_set = set(cyc)
    shift = (k - 1) // 2
    tau = [(i + shift) % k for i in range(k)]
    cache = {}

    def witness(i, dm, cm):
        key = (i, dm, tau[i], cm)
        if key not in cache:
            cache[key] = replica_witness(g, cyc[i], dm, cyc[tau[i]], cm, n)
        return cache[key]

    pair_opts = []
    for i in range(k):
        j = tau[i]
        pairs = []
        for dm in strict[i]:
            for cm in nontriv[j]:
                phi = witness(i, dm, cm)
                if phi is not None:
                    pairs.append((dm, cm, phi))
        pair_opts.append(pairs)

    def find_witness(I):
        roots = list(I)
        chosen_D, chosen_C, chosen_phi = {}, {}, {}

        def rec(t):
            if t == len(roots):
                for x in I:
                    if x in chosen_D and x in chosen_C:
                        if chosen_D[x] & chosen_C[x] & ~(1 << cyc[x]):
                            return None
                union = 0
                for i in I:
                    union |= chosen_D[i] | chosen_C[tau[i]]
                for v in range(n):
                    if union >> v & 1 or v in cycle_set:
                        continue
                    if depth[v] == 1 and indeg[v] == 0:
                        continue
                    return None
                return (dict(chosen_D), dict(chosen_C), dict(chosen_phi), union)
            i = roots[t]
            j = tau[i]
            for dm, cm, phi in pair_opts[i]:
                chosen_D[i], chosen_C[j], chosen_phi[i] = dm, cm, phi
                res = rec(t + 1)
                if res is not None:
                    return res
                del chosen_D[i], chosen_C[j], chosen_phi[i]
            return None

        return rec(0)

    selection = None
    I = None
    for imask in range(1 << k):
        cand_I = frozenset(i for i in range(k) if imask >> i & 1)
        selection = find_witness(cand_I)
        if selection is not None:
            I = cand_I
            break
    if selection is None:
        return None
    chosen_D, chosen_C, chosen_phi, union = selection

    f = [None] * n
    # Root cycle: a_{sigma(t)} -> a_{sigma(t+1)}.
    sigma = [(t * (k + 1) // 2) % k for t in range(k)]
    for t in range(k):
        f[cyc[sigma[t]]] = cyc[sigma[(t + 1) % k]]
    # Interleave each D/C pair as a coil.
    for i in I:
        j = tau[i]
        cp = coil_parents(g, cyc[i], chosen_D[i], cyc[j], chosen_C[j], chosen_phi[i], n)
        for x, y in cp.items():
            if x == cyc[i]:
                continue
            if f[x] is not None and f[x] != y:
                raise AssertionError("conflicting coil/cycle outgoing edge")
            f[x] = y
    # Uncovered points are trivial sources t in G_j; attach t -> a_{tau(j)}.
    for v in range(n):
        if union >> v & 1 or v in cycle_set:
            continue
        j = root_index[v]
        f[v] = cyc[tau[j]]
    if any(y is None for y in f):
        raise AssertionError("construction left an undefined image")
    return tuple(f)


def main():
    total_targets = total_roots = total_fail = 0
    for n in range(1, 6):
        connected = [g for g in product(range(n), repeat=n) if is_connected_functional(g)]
        brute = set()
        for f in product(range(n), repeat=n):
            g = compose(f, f)
            if is_connected_functional(g):
                brute.add(g)
        built = 0
        failures = 0
        for g in connected:
            if g in brute:
                f = construct41(g)
                if f is None or compose(f, f) != g:
                    failures += 1
                    if failures <= 3:
                        print("FAIL", g, f)
                else:
                    built += 1
        total_targets += len(connected)
        total_roots += built
        total_fail += failures
        print(f"N={n}: connected={len(connected)}, rootable={len(brute)}, "
              f"constructed_and_verified={built}, failures={failures}")
    print(f"TOTAL: targets={total_targets}, rootable={total_roots}, failures={total_fail}")


if __name__ == "__main__":
    main()
