"""cr2_d_verify.py - independent verifier of covering-scheme witness files (cr2 session, track dcs).

Witness file format: lines; '#' starts a comment; the first data line is "q N k", then N rows of k integers.
Usage:  cr2_d_verify.py <file or directory> [...]      (a directory means every *.txt file in it)
Exit code 0 iff every file passes.  The check is the definition, as given in the task brief.
"""
import sys
import os
from itertools import combinations


def verify_scheme(A, q, k=5):
    A = [tuple(r) for r in A]
    if not A or any(len(r) != k or any(x < 0 or x >= q for x in r) for r in A):
        return False
    return all({(r[i] - r[j]) % q for r in A} == set(range(q))
               for i, j in combinations(range(k), 2))


def read_witness(path):
    header, rows = None, []
    with open(path, encoding="ascii") as f:
        for line in f:
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            nums = [int(t) for t in line.split()]
            if header is None:
                header = nums
            else:
                rows.append(nums)
    if header is None or len(header) != 3:
        raise ValueError("bad header")
    q, N, k = header
    return q, N, k, rows


def main(args):
    paths = []
    for a in args:
        if os.path.isdir(a):
            paths += sorted(os.path.join(a, f) for f in os.listdir(a) if f.endswith(".txt"))
        else:
            paths.append(a)
    if not paths:
        print("no witness files given")
        return 2
    bad = 0
    for p in paths:
        try:
            q, N, k, A = read_witness(p)
            ok = len(A) == N and verify_scheme(A, q, k)
        except Exception as e:  # malformed file
            q = N = k = "?"
            ok = False
            print("error reading", p, e)
        print("PASS" if ok else "FAIL", p, "q=%s N=%s k=%s" % (q, N, k))
        bad += not ok
    print("verified %d files, %d failed" % (len(paths), bad))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
