"""cr2_m_verify_ref.py - verifier 1 (Python), built on the reference code of the brief.

Usage: cr2_m_verify_ref.py witness1.txt [witness2.txt ...]
Witness file: line 1 = n, then one tuple "row col sym1 sym2" per line (0-based).
Prints, per file: n, |C|, PASS/FAIL.  Exit code 0 iff all files pass.
"""
import sys
from itertools import combinations, product


def verify_maximal_opls(C, n):
    C = [tuple(t) for t in C]
    P = list(combinations(range(4), 2))
    used = {p: set() for p in P}
    for t in C:
        if len(t) != 4 or any(x < 0 or x >= n for x in t):
            return False
        for i, j in P:
            ab = (t[i], t[j])
            if ab in used[i, j]:
                return False
            used[i, j].add(ab)
    return all(any((t[i], t[j]) in used[i, j] for i, j in P)
               for t in product(range(n), repeat=4))


def read_witness(path):
    toks = open(path).read().split()
    n = int(toks[0])
    vals = [int(x) for x in toks[1:]]
    if len(vals) % 4:
        raise ValueError("token count not a multiple of 4")
    return n, [tuple(vals[k:k + 4]) for k in range(0, len(vals), 4)]


if __name__ == "__main__":
    ok_all = True
    for p in sys.argv[1:]:
        n, C = read_witness(p)
        ok = verify_maximal_opls(C, n)
        ok_all &= ok
        print("%s n=%d |C|=%d %s" % (p, n, len(C), "PASS" if ok else "FAIL"))
    sys.exit(0 if ok_all else 1)
