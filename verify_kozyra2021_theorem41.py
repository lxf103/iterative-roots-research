"""Independent brute-force check of Theorem 4.1 of Kozyra (2021).

For every connected functional graph g on N<=5 labelled vertices:
  brute: does there exist f with f^2=g?
  theorem: implement the D/C-subtree, replica, overlap and leftover-source
           conditions of Theorem 4.1.
The script does not implement the source characterization Theorem 3.2.
"""
from itertools import product
from functools import lru_cache


def compose(a, b):
    return tuple(a[b[x]] for x in range(len(a)))


def is_connected_functional(g):
    n = len(g)
    adj = [[] for _ in range(n)]
    for x, y in enumerate(g):
        adj[x].append(y)
        adj[y].append(x)
    seen = {0}
    stack = [0]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return len(seen) == n


def analyze(g):
    n = len(g)
    # Find the unique directed cycle and list it in the direction of g.
    for s in range(n):
        x = s
        for _ in range(n):
            x = g[x]
        # x is on a cycle; walk from x until return
        cyc = [x]
        y = g[x]
        while y != x:
            cyc.append(y)
            y = g[y]
        break
    cycle_pos = {v: i for i, v in enumerate(cyc)}
    k = len(cyc)
    depth = [None] * n
    root_index = [None] * n
    for v in range(n):
        if v in cycle_pos:
            depth[v] = 0
            root_index[v] = cycle_pos[v]
        else:
            x = v
            d = 0
            while x not in cycle_pos:
                x = g[x]
                d += 1
            depth[v] = d
            root_index[v] = cycle_pos[x]
    return cyc, cycle_pos, depth, root_index


def subtree_options(g, cyc, depth, root_index):
    """Ancestor-closed subgraphs of each generated in-tree.

    Each mask includes its root cycle vertex. Return (all nontrivial masks,
    strictly nontrivial masks) for each root index.
    """
    n = len(g)
    nontrivial = []
    strict = []
    for i, root in enumerate(cyc):
        nonroots = [v for v in range(n) if root_index[v] == i and v != root]
        all_opts = []
        strict_opts = []
        for mask in range(1 << len(nonroots)):
            selected = {nonroots[j] for j in range(len(nonroots)) if mask >> j & 1}
            # ancestor closure: every selected nonroot must have its g-parent
            # selected unless the parent is the root.
            if any(g[x] != root and g[x] not in selected for x in selected):
                continue
            if not selected:
                continue
            global_mask = 1 << root
            for x in selected:
                global_mask |= 1 << x
            all_opts.append(global_mask)
            if any(depth[x] >= 2 for x in selected):
                strict_opts.append(global_mask)
        nontrivial.append(all_opts)
        strict.append(strict_opts)
    return nontrivial, strict


def main():
    cases = {}
    for n in range(1, 6):
        connected = [g for g in product(range(n), repeat=n) if is_connected_functional(g)]
        brute_rooted = set()
        for f in product(range(n), repeat=n):
            g = compose(f, f)
            if is_connected_functional(g):
                brute_rooted.add(g)
        cases[n] = (connected, brute_rooted)
        print(f"N={n}: connected targets={len(connected)}, brute with root={len(brute_rooted)}")

    for n in range(1, 6):
        connected, brute_rooted = cases[n]
        mismatches = false_pos = false_neg = odd_cases = 0

        for g in connected:
            cyc, cycle_pos, depth, root_index = analyze(g)
            k = len(cyc)
            nontriv, strict = subtree_options(g, cyc, depth, root_index)
            indeg = [sum(1 for x in range(n) if g[x] == y) for y in range(n)]
            cycle_set = set(cyc)

            @lru_cache(None)
            def is_replica(i, dmask, j, cmask):
                """G_j[C] is a replica of G_i[D]."""
                rD, rC = cyc[i], cyc[j]
                D = [v for v in range(n) if dmask >> v & 1]
                C = [v for v in range(n) if cmask >> v & 1]
                domain = [v for v in D if v != rD]
                domain.sort(key=lambda v: depth[v])
                Cnonroot = [v for v in C if v != rC]
                phi = {}

                def rec(pos):
                    if pos == len(domain):
                        image = set(phi.values())
                        # R3: every target vertex outside image has parent in image.
                        for v in C:
                            if v == rC:
                                continue
                            if v not in image and g[v] not in image:
                                return False
                        return True
                    a = domain[pos]
                    p = g[a]
                    if p == rD:
                        candidates = [rC]
                    else:
                        pv = phi[p]
                        candidates = [y for y in Cnonroot if g[y] == pv]
                    for y in candidates:
                        # R4: different parents in D cannot merge.
                        if any(phi[b] == y and g[b] != p for b in phi):
                            continue
                        phi[a] = y
                        if rec(pos + 1):
                            return True
                        del phi[a]
                    return False

                return rec(0)

            # tau is a permutation for odd k.
            if k % 2 == 1:
                odd_cases += 1
                shift = (k - 1) // 2
                tau = [(i + shift) % k for i in range(k)]
                # Precompute valid (D_i, C_tau(i)) pairs.
                pair_opts = []
                for i in range(k):
                    j = tau[i]
                    pairs = []
                    for dm in strict[i]:
                        for cm in nontriv[j]:
                            if is_replica(i, dm, j, cm):
                                pairs.append((dm, cm))
                    pair_opts.append(pairs)

                def check_I(I):
                    chosen_D = {}
                    chosen_C = {}
                    # choose pairs for roots in I
                    roots = list(I)

                    def rec(t):
                        if t == len(roots):
                            # overlap condition
                            for x in I:
                                if x in chosen_D and x in chosen_C:
                                    bad = chosen_D[x] & chosen_C[x] & ~(1 << cyc[x])
                                    if bad:
                                        return False
                            union = 0
                            for i in I:
                                union |= chosen_D[i]
                                union |= chosen_C[tau[i]]
                            # leftover vertices
                            for v in range(n):
                                if union >> v & 1:
                                    continue
                                if v in cycle_set:
                                    continue
                                if depth[v] == 1 and indeg[v] == 0:
                                    continue
                                return False
                            return True
                        i = roots[t]
                        j = tau[i]
                        for dm, cm in pair_opts[i]:
                            chosen_D[i] = dm
                            chosen_C[j] = cm
                            if rec(t + 1):
                                return True
                            del chosen_D[i]
                            del chosen_C[j]
                        return False

                    return rec(0)

                theorem_has_root = False
                for imask in range(1 << k):
                    I = frozenset(i for i in range(k) if imask >> i & 1)
                    if check_I(I):
                        theorem_has_root = True
                        break
            else:
                theorem_has_root = False

            brute_has_root = g in brute_rooted
            if theorem_has_root != brute_has_root:
                mismatches += 1
                false_pos += theorem_has_root and not brute_has_root
                false_neg += brute_has_root and not theorem_has_root
                if mismatches <= 5:
                    print("MISMATCH", g, "theorem", theorem_has_root, "brute", brute_has_root)

        print(f"N={n}: odd-cycle cases={odd_cases}, mismatches={mismatches}, "
              f"false_positive={false_pos}, false_negative={false_neg}")


if __name__ == "__main__":
    main()
