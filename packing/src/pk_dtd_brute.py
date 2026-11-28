"""Independent brute-force DTS counter for validating pk_dtd.exe count.
usage: python pk_dtd_brute.py n k M [M2 ...]
Enumerates every ruler {0 < a1 < ... < ak <= M} with distinct differences directly (itertools), keeps one
orientation per ruler (lexicographically <= its reflection), then counts unordered n-sets of distinct rulers
whose difference sets are pairwise disjoint. Prints 'brute n k M count'.
"""
import itertools, sys


def rulers(k, M):
    out = []
    for marks in itertools.combinations(range(1, M + 1), k):
        r = (0,) + marks
        diffs = [b - a for a, b in itertools.combinations(r, 2)]
        if len(set(diffs)) != len(diffs):
            continue
        Lr = r[-1]
        refl = tuple(sorted(Lr - x for x in r))
        if r > refl:
            continue
        out.append(sum(1 << d for d in diffs))
    return out


def count(n, k, M):
    masks = rulers(k, M)
    total = 0
    stack = [(0, 0, n)]
    def rec(start, used, left):
        nonlocal total
        if left == 0:
            total += 1
            return
        for j in range(start, len(masks)):
            if masks[j] & used == 0:
                rec(j + 1, used | masks[j], left - 1)
    rec(0, 0, n)
    return total


if __name__ == "__main__":
    n, k = int(sys.argv[1]), int(sys.argv[2])
    for M in map(int, sys.argv[3:]):
        print("brute", n, k, M, count(n, k, M), flush=True)
