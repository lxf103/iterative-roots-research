"""Exhaustive small check of Theorem 3.1 of Kozyra (2021):
Coils(G1,G2) nonempty iff G2 is a replica of G1.

Only rooted labelled trees with 2..4 vertices are tested.
Roots are 0 in each tree; vertices of the coil are tagged as
V1={0..n1-1}, V2={n1..n1+n2-1}.
"""
from itertools import product


def rooted_trees(n):
    """All parent maps on 0..n-1 rooted at 0 (parent[0]=None)."""
    out = []
    # choose parent of each nonroot from all vertices except itself
    choices = [[p for p in range(n) if p != x] for x in range(1, n)]
    for ps in product(*choices):
        parent = {0: None}
        parent.update({x: ps[x - 1] for x in range(1, n)})
        ok = True
        for start in range(n):
            seen = set()
            x = start
            while x != 0:
                if x in seen or x is None:
                    ok = False
                    break
                seen.add(x)
                x = parent[x]
            if not ok:
                break
        if ok:
            out.append(parent)
    return out


def is_replica(p1, p2):
    n1, n2 = len(p1), len(p2)
    dom = list(range(1, n1))
    for vals in product(range(n2), repeat=n1 - 1):
        phi = {a: vals[a - 1] for a in dom}
        # R1: preserve edges whose endpoints are both nonroots.
        ok = True
        for a in dom:
            b = p1[a]
            if b != 0 and p2[phi[a]] != phi[b]:
                ok = False
                break
        if not ok:
            continue
        # R2: children of root map to root.
        if any(p1[a] == 0 and phi[a] != 0 for a in dom):
            continue
        # R3: every target vertex outside the image has its parent in the image.
        image = set(phi.values())
        if any(v not in image and p2[v] not in image for v in range(n2)):
            continue
        # R4: vertices with different parents cannot be merged.
        if any(phi[a] == phi[b] for a in dom for b in dom
               if a < b and p1[a] != p1[b]):
            continue
        return True
    return False


def coil_count(p1, p2):
    n1, n2 = len(p1), len(p2)
    r1, r2 = 0, n1
    V1 = list(range(n1))
    V2 = list(range(n1, n1 + n2))
    count = 0
    for par1 in product(V2, repeat=n1 - 1):
        for par2 in product(V1, repeat=n2 - 1):
            cp = {0: None, r2: r1}
            for idx, x in enumerate(range(1, n1)):
                cp[x] = par1[idx]
            for idx, u in enumerate(range(n1 + 1, n1 + n2)):
                cp[u] = par2[idx]
            # C1: G is an in-tree rooted at r1.
            ok = True
            for start in cp:
                seen = set()
                x = start
                while x != r1:
                    if x in seen or x is None:
                        ok = False
                        break
                    seen.add(x)
                    x = cp[x]
                if not ok:
                    break
            if not ok:
                continue
            # C2: edges inside V1 are exactly length-2 paths via V2.
            for a in V1:
                for b in V1:
                    left = (a != r1 and p1[a] == b)
                    right = (a != r1 and any(cp[a] == v and cp[v] == b for v in V2))
                    if left != right:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                continue
            # C3: edges inside V2 are exactly length-2 paths via V1.
            for u in V2:
                for v in V2:
                    left = (u != r2 and p2[u - n1] == v - n1)
                    right = any(cp[u] == a and cp.get(a) == v for a in V1)
                    if left != right:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                count += 1
    return count


def main():
    total = mismatches = replica_true = coil_nonempty = 0
    for n1 in range(2, 5):
        T1 = rooted_trees(n1)
        for n2 in range(2, 5):
            T2 = rooted_trees(n2)
            for p1 in T1:
                for p2 in T2:
                    rep = is_replica(p1, p2)
                    coils = coil_count(p1, p2)
                    total += 1
                    replica_true += rep
                    coil_nonempty += coils > 0
                    mismatches += rep != (coils > 0)
            print(f"tested pairs with (n1,n2)=({n1},{n2}); trees={len(T1)}x{len(T2)}")
    print(f"total_pairs={total}, replica_true={replica_true}, coil_nonempty={coil_nonempty}, mismatches={mismatches}")


if __name__ == "__main__":
    main()
