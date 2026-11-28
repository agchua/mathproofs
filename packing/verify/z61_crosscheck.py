#!/usr/bin/env python3
"""z61_crosscheck.py -- independent Python cross-check of pk_z61 'generic' counts, working
directly in Z_v with circular-distance bitmasks (no Z_2 x Z_m representation).

    python z61_crosscheck.py V K        e.g. 26 4 | 42 5 | 50 4

Prints: number of valid blocks containing 0, number of distinct distance masks, and the number
of perfect families (sets of distinct masks partitioning distances 1..q), via an exact-cover DFS
on the lowest uncovered distance.  The first families found are checked with pk_verify.py.
"""
import sys
from itertools import combinations
from math import comb

import pk_verify as pv


def main():
    v, k = int(sys.argv[1]), int(sys.argv[2])
    q = (v - 1) // 2
    pairs = comb(k, 2)
    if q % pairs:
        print("no perfect family possible (q not divisible by C(k,2))")
        return
    p = q // pairs
    nblocks = 0
    rep = {}
    for rest in combinations(range(1, v), k - 1):
        B = (0,) + rest
        mk = 0
        ok = True
        for a, b in combinations(B, 2):
            d = min((a - b) % v, (b - a) % v)
            if 2 * d == v or (mk >> (d - 1)) & 1:
                ok = False
                break
            mk |= 1 << (d - 1)
        if ok:
            nblocks += 1
            rep.setdefault(mk, B)
    full = (1 << q) - 1
    bylow = {}
    for mk in rep:
        low = (mk & -mk).bit_length() - 1
        bylow.setdefault(low, []).append(mk)
    sols = []
    count = 0

    def dfs(cov, chosen):
        nonlocal count
        if cov == full:
            count += 1
            if len(sols) < 3:
                sols.append(list(chosen))
            return
        if len(chosen) == p:
            return
        free = ~cov & full
        low = (free & -free).bit_length() - 1
        for mk in bylow.get(low, []):
            if not mk & cov:
                chosen.append(mk)
                dfs(cov | mk, chosen)
                chosen.pop()

    dfs(0, [])
    print(f"v={v} k={k}: {nblocks} valid blocks containing 0, {len(rep)} distinct masks, "
          f"{count} perfect families")
    for s in sols:
        blocks = [list(rep[mk]) for mk in s]
        print("  verified:", pv.verify_cyclic(blocks, v, k), blocks)


if __name__ == "__main__":
    main()
