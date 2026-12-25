"""Construct connected square roots from Theorem 4.2 and verify f^2=g."""
from itertools import product

from verify_kozyra2021_theorem41 import compose, is_connected_functional
from verify_kozyra2021_theorem42 import (
    components, analyze_component, subtree_options_component
)
from construct_kozyra2021_roots import replica_witness, coil_parents


def construct42(g, comps):
    n = len(g)
    ca, da, ra = analyze_component(g, comps[0])
    cb, db, rb = analyze_component(g, comps[1])
    k = len(ca)
    if len(cb) != k:
        return None
    depth_all = {**da, **db}
    opA_non, opA_strict = subtree_options_component(g, ca, comps[0], da)
    opB_non, opB_strict = subtree_options_component(g, cb, comps[1], db)
    indeg = [sum(1 for x in range(n) if g[x] == y) for y in range(n)]
    cycle_set = set(ca) | set(cb)

    for s in range(k):
        tau1 = [(j - 1 - s) % k for j in range(k)]
        tau2 = [(j + s) % k for j in range(k)]
        pairA, pairB = [], []
        for j in range(k):
            t = tau2[j]
            pairs = []
            for dm in opA_strict[j]:
                for cm in opB_non[t]:
                    phi = replica_witness(g, ca[j], dm, cb[t], cm, n)
                    if phi is not None:
                        pairs.append((dm, cm, phi))
            pairA.append(pairs)
            t = tau1[j]
            pairs = []
            for dm in opB_strict[j]:
                for cm in opA_non[t]:
                    phi = replica_witness(g, cb[j], dm, ca[t], cm, n)
                    if phi is not None:
                        pairs.append((dm, cm, phi))
            pairB.append(pairs)

        for m1 in range(1 << k):
            I1 = [j for j in range(k) if m1 >> j & 1]
            for m2 in range(1 << k):
                I2 = [j for j in range(k) if m2 >> j & 1]
                DA = [None] * k
                DB = [None] * k
                CA = [None] * k
                CB = [None] * k
                PA = [None] * k  # witness D_A -> C_B at j
                PB = [None] * k  # witness D_B -> C_A at j

                def finish():
                    for j in range(k):
                        if DA[j] is not None and CA[j] is not None:
                            if DA[j][0] & CA[j][0] & ~(1 << ca[j]):
                                return None
                        if DB[j] is not None and CB[j] is not None:
                            if DB[j][0] & CB[j][0] & ~(1 << cb[j]):
                                return None
                    union = 0
                    for j in I1:
                        union |= DA[j][0] | CB[tau2[j]][0]
                    for j in I2:
                        union |= DB[j][0] | CA[tau1[j]][0]
                    for v in range(n):
                        if union >> v & 1 or v in cycle_set:
                            continue
                        if depth_all[v] == 1 and indeg[v] == 0:
                            continue
                        return None
                    return union

                def rec2(t, I1, I2):
                    if t == len(I2):
                        return finish()
                    j = I2[t]
                    for dm, cm, phi in pairB[j]:
                        DB[j] = (dm, phi)
                        CA[tau1[j]] = (cm, phi)
                        res = rec2(t + 1, I1, I2)
                        if res is not None:
                            return res
                        DB[j] = None
                        CA[tau1[j]] = None
                    return None

                def rec1(t, I1, I2):
                    if t == len(I1):
                        return rec2(0, I1, I2)
                    j = I1[t]
                    for dm, cm, phi in pairA[j]:
                        DA[j] = (dm, phi)
                        CB[tau2[j]] = (cm, phi)
                        res = rec1(t + 1, I1, I2)
                        if res is not None:
                            return res
                        DA[j] = None
                        CB[tau2[j]] = None
                    return None

                union = rec1(0, I1, I2)
                if union is None:
                    continue
                f = [None] * n
                # root-cycle alternating edges
                for j in range(k):
                    f[ca[tau1[j]]] = cb[j]
                    f[cb[tau2[j]]] = ca[j]
                # coils for component A roots
                for j in I1:
                    dm, phi = DA[j]
                    cm, _ = CB[tau2[j]]
                    cp = coil_parents(g, ca[j], dm, cb[tau2[j]], cm, phi, n)
                    for x, y in cp.items():
                        if x == ca[j]:
                            continue
                        if f[x] is not None and f[x] != y:
                            raise AssertionError("conflict in coil A")
                        f[x] = y
                # coils for component B roots
                for j in I2:
                    dm, phi = DB[j]
                    cm, _ = CA[tau1[j]]
                    cp = coil_parents(g, cb[j], dm, ca[tau1[j]], cm, phi, n)
                    for x, y in cp.items():
                        if x == cb[j]:
                            continue
                        if f[x] is not None and f[x] != y:
                            raise AssertionError("conflict in coil B")
                        f[x] = y
                # leftovers: trivial sources in component A/B
                for v in range(n):
                    if union >> v & 1 or v in cycle_set:
                        continue
                    if v in ra:
                        j = ra[v]
                        f[v] = cb[tau2[j]]
                    else:
                        j = rb[v]
                        f[v] = ca[tau1[j]]
                if any(y is None for y in f):
                    raise AssertionError("undefined image")
                return tuple(f)
    return None


def main():
    total_targets = total_built = total_fail = 0
    for n in range(1, 6):
        brute = set()
        for f in product(range(n), repeat=n):
            if not is_connected_functional(f):
                continue
            g = compose(f, f)
            if not is_connected_functional(g):
                cs = components(g)
                if len(cs) == 2:
                    c1, *_ = analyze_component(g, cs[0])
                    c2, *_ = analyze_component(g, cs[1])
                    if len(c1) == len(c2):
                        brute.add(g)
        targets = []
        for g in product(range(n), repeat=n):
            cs = components(g)
            if len(cs) == 2:
                c1, *_ = analyze_component(g, cs[0])
                c2, *_ = analyze_component(g, cs[1])
                if len(c1) == len(c2):
                    targets.append((g, cs))
        built = fail = 0
        for g, cs in targets:
            if g in brute:
                f = construct42(g, cs)
                if f is None or compose(f, f) != g or not is_connected_functional(f):
                    fail += 1
                    if fail <= 3:
                        print("FAIL", g, f)
                else:
                    built += 1
        total_targets += len(targets)
        total_built += built
        total_fail += fail
        print(f"N={n}: targets={len(targets)}, brute_with_connected_root={len(brute)}, "
              f"constructed_and_verified={built}, failures={fail}")
    print(f"TOTAL: targets={total_targets}, rootable={total_built}, failures={total_fail}")


if __name__ == "__main__":
    main()
