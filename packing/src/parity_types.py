"""Parity (and 2-adic) admissibility of perfect-type cyclic packings v = k(k-1)p/... with no unused distance.

usage: python parity_types.py v,k [v,k ...]

For even v and s = 0 (every distance 1..q covered exactly once, only v/2 uncovered):
* Parity: a block with a even points has a(k-a) odd distances; the p blocks must cover exactly the odd distances in
  1..q. Lists every admissible multiset of block types (type = number of odd distances).
* 2-adic refinement (only stronger when 4 | v): for v = 2^t m (m odd) and j < t, a distance's 2-adic valuation is
  well defined (val(v-d) = val(d)), so for each j < t the blocks must cover exactly the c_j distances in 1..q of
  valuation j, and the c_t distances with valuation >= t. A block's contribution e_j depends only on how its points
  split by residues mod 2^(j+1) (binary tree of residues); for v = 2^t the points are the residues and must be
  distinct. All block vectors are enumerated and a DP over p blocks decides feasibility. For t = 1 this is exactly
  the parity condition.
"""
import sys
from functools import lru_cache
from itertools import combinations_with_replacement


def val2(x):
    j = 0
    while x % 2 == 0:
        x //= 2
        j += 1
    return j


def analyze(v, k):
    q = (v - 1) // 2
    C = k * (k - 1) // 2
    p, s = q // C, q % C
    out = {"v": v, "k": k, "q": q, "p": p, "s": s}
    if v % 2 or s:
        out["note"] = "odd v or s > 0: no parity condition applied"
        return out
    n_odd = sum(1 for d in range(1, q + 1) if d % 2)
    types = sorted({a * (k - a) for a in range(k + 1)})
    ms = [c for c in combinations_with_replacement(types, p) if sum(c) == n_odd]
    out.update(n_odd=n_odd, types=types, parity_multisets=ms)
    t = val2(v)
    m = v >> t
    cls = [sum(1 for d in range(1, q + 1) if val2(d) == j) for j in range(t)] + [sum(1 for d in range(1, q + 1) if val2(d) >= t)]

    @lru_cache(maxsize=None)
    def vecs(n, depth):
        if depth == t:
            if m == 1 and n > 1:
                return frozenset()
            return frozenset({(n * (n - 1) // 2,)})
        res = set()
        for n0 in range(n + 1):
            for a in vecs(n0, depth + 1):
                for b in vecs(n - n0, depth + 1):
                    res.add((n0 * (n - n0),) + tuple(x + y for x, y in zip(a, b)))
        return frozenset(res)

    # splits n0 / n-n0 and n-n0 / n0 give the same vectors, so the set above is complete
    bv = sorted(x for x in vecs(k, 0) if all(xi <= ci for xi, ci in zip(x, cls)))
    target = tuple(cls)
    # DP over multisets of p block vectors (non-decreasing index), tracking reachable (sum, last index) states
    states = {(tuple([0] * len(target)), 0): None}
    for _ in range(p):
        nxt = {}
        for (sm, lo) in states:
            for i in range(lo, len(bv)):
                ns = tuple(a + b for a, b in zip(sm, bv[i]))
                if all(a <= c for a, c in zip(ns, target)):
                    nxt.setdefault((ns, i), (sm, lo))
        states = nxt
    feasible = any(sm == target for (sm, _) in states)
    out.update(t=t, classes=cls, n_block_vectors=len(bv), refined_feasible=feasible)
    return out


def main():
    for a in sys.argv[1:]:
        v, k = map(int, a.split(","))
        r = analyze(v, k)
        if "note" in r:
            print(f"({v},{k}): q={r['q']} p={r['p']} s={r['s']}: {r['note']}")
            continue
        ms = r["parity_multisets"]
        verdict = "RULED OUT by parity" if not ms else ("RULED OUT by 2-adic refinement" if not r["refined_feasible"] else "admissible")
        print(f"({v},{k}): q={r['q']} p={r['p']} odd distances={r['n_odd']} types={r['types']} "
              f"parity multisets={ms if ms else 'none'}; v=2^{r['t']}*{v >> r['t']}, valuation classes={r['classes']}, "
              f"refinement {'feasible' if r['refined_feasible'] else 'INFEASIBLE'} -> {verdict}")


if __name__ == "__main__":
    main()
