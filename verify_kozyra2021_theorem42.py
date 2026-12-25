"""Independent brute-force check of Theorem 4.2 of Kozyra (2021).

For unions of two components with equal cycle length on N<=5 labelled vertices:
  brute: is there a CONNECTED functional f with f^2=g?
  theorem: implement all s, I1/I2, cross-component D/C replicas,
           overlap and leftover-source conditions of Theorem 4.2.
"""
from itertools import product

from verify_kozyra2021_theorem41 import compose, is_connected_functional, analyze


def components(g):
    n = len(g)
    adj = [[] for _ in range(n)]
    for x, y in enumerate(g):
        adj[x].append(y)
        adj[y].append(x)
    seen = set()
    out = []
    for start in range(n):
        if start in seen:
            continue
        stack = [start]
        seen.add(start)
        comp = []
        while stack:
            x = stack.pop()
            comp.append(x)
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        out.append(sorted(comp))
    return out


def analyze_component(g, verts):
    idx = {v: i for i, v in enumerate(verts)}
    gl = tuple(idx[g[v]] for v in verts)
    cyc_l, _, depth_l, root_l = analyze(gl)
    cyc = [verts[i] for i in cyc_l]
    depth = {verts[i]: d for i, d in enumerate(depth_l)}
    root_idx = {verts[i]: r for i, r in enumerate(root_l)}
    return cyc, depth, root_idx


def subtree_options_component(g, cyc, verts, depth):
    nontriv, strict = [], []
    for i, root in enumerate(cyc):
        nonroots = [v for v in verts if v != root and depth[v] > 0 and
                    _root_in(v, g, cyc) == i]
        all_opts, strict_opts = [], []
        for mask in range(1 << len(nonroots)):
            selected = {nonroots[j] for j in range(len(nonroots)) if mask >> j & 1}
            if any(g[x] != root and g[x] not in selected for x in selected):
                continue
            if not selected:
                continue
            gm = (1 << root)
            for x in selected:
                gm |= 1 << x
            all_opts.append(gm)
            if any(depth[x] >= 2 for x in selected):
                strict_opts.append(gm)
        nontriv.append(all_opts)
        strict.append(strict_opts)
    return nontriv, strict


def _root_in(v, g, cyc):
    x = v
    while x not in cyc:
        x = g[x]
    return cyc.index(x)


def is_replica(g, n, iD, rD, dmask, iC, rC, cmask):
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
            return all(v == rC or v in image or g[v] in image for v in C)
        a = domain[pos]
        p = g[a]
        if p == rD:
            cand = [rC]
        else:
            cand = [y for y in Cnonroot if g[y] == phi[p]]
        for y in cand:
            if any(phi[b] == y and g[b] != p for b in phi):
                continue
            phi[a] = y
            if rec(pos + 1):
                return True
            del phi[a]
        return False

    return rec(0)


def theorem42(g, comps):
    n = len(g)
    ca, da, _ = analyze_component(g, comps[0])
    cb, db, _ = analyze_component(g, comps[1])
    k = len(ca)
    if len(cb) != k:
        return False
    depth_all = {**da, **db}
    opA_non, opA_strict = subtree_options_component(g, ca, comps[0], da)
    opB_non, opB_strict = subtree_options_component(g, cb, comps[1], db)
    indeg = [sum(1 for x in range(n) if g[x] == y) for y in range(n)]
    cycle_set = set(ca) | set(cb)

    for s in range(k):
        tau1 = [(j - 1 - s) % k for j in range(k)]
        tau2 = [(j + s) % k for j in range(k)]
        # pairA[j]: D from component A index j; C from B at tau2[j].
        pairA = []
        for j in range(k):
            t = tau2[j]
            pairs = []
            for dm in opA_strict[j]:
                for cm in opB_non[t]:
                    if is_replica(g, n, 0, ca[j], dm, 1, cb[t], cm):
                        pairs.append((dm, cm))
            pairA.append(pairs)
        # pairB[j]: D from component B index j; C from A at tau1[j].
        pairB = []
        for j in range(k):
            t = tau1[j]
            pairs = []
            for dm in opB_strict[j]:
                for cm in opA_non[t]:
                    if is_replica(g, n, 1, cb[j], dm, 0, ca[t], cm):
                        pairs.append((dm, cm))
            pairB.append(pairs)

        def check(I1, I2):
            DA, CB, DB, CA = {}, {}, {}, {}
            roots1, roots2 = list(I1), list(I2)

            def finish():
                # overlap in component A
                for j in range(k):
                    if j in DA and j in CA and (DA[j] & CA[j] & ~(1 << ca[j])):
                        return False
                    if j in DB and j in CB and (DB[j] & CB[j] & ~(1 << cb[j])):
                        return False
                union = 0
                for j in I1:
                    union |= DA[j] | CB[tau2[j]]
                for j in I2:
                    union |= DB[j] | CA[tau1[j]]
                for v in range(n):
                    if union >> v & 1 or v in cycle_set:
                        continue
                    if depth_all[v] == 1 and indeg[v] == 0:
                        continue
                    return False
                return True

            def rec1(t):
                if t == len(roots1):
                    return rec2(0)
                j = roots1[t]
                for dm, cm in pairA[j]:
                    DA[j], CB[tau2[j]] = dm, cm
                    if rec1(t + 1):
                        return True
                    del DA[j], CB[tau2[j]]
                return False

            def rec2(t):
                if t == len(roots2):
                    return finish()
                j = roots2[t]
                for dm, cm in pairB[j]:
                    DB[j], CA[tau1[j]] = dm, cm
                    if rec2(t + 1):
                        return True
                    del DB[j], CA[tau1[j]]
                return False

            return rec1(0)

        for m1 in range(1 << k):
            I1 = frozenset(j for j in range(k) if m1 >> j & 1)
            for m2 in range(1 << k):
                I2 = frozenset(j for j in range(k) if m2 >> j & 1)
                if check(I1, I2):
                    return True
    return False


def main():
    for n in range(1, 6):
        # Brute: connected f whose square splits into two components.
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
            if len(cs) != 2:
                continue
            c1, *_ = analyze_component(g, cs[0])
            c2, *_ = analyze_component(g, cs[1])
            if len(c1) == len(c2):
                targets.append((g, cs))
        mism = fp = fn = 0
        for g, cs in targets:
            th = theorem42(g, cs)
            br = g in brute
            if th != br:
                mism += 1
                fp += th and not br
                fn += br and not th
                if mism <= 5:
                    print("MISMATCH", g, "theorem", th, "brute", br)
        print(f"N={n}: two-equal-cycle targets={len(targets)}, brute_connected_roots={len(brute)}, "
              f"mismatches={mism}, false_positive={fp}, false_negative={fn}")


if __name__ == "__main__":
    main()
