"""cr2_m_n7units.py - append the normalisation unit clauses of PROOF_N7.md to a CNF written by cr2_m_gen.py
(cr2 mopls track, main session, 2026-11-27).

The base CNF must be the PLAIN encoding (no --s1..--s7, --maxline, --rowf, --colprof, --aut): these units are a
different normalisation and must not be combined with the track's symmetry breaking.
z variables of cr2_m_gen.py: tuple (row r, col c, sym1 a, sym2 b), 0-based, var = 1 + ((r*n+c)*n+a)*n+b.

Usage:  cr2_m_n7units.py mode in.cnf out.cnf
  n7   n = 7. PROOF_N7.md S2-S4 (valid for |M| = 18), relabelled y1 -> first symbol 0, u1 -> 1, u2 -> 2 and
       z1 -> second symbol 0, z2 -> 1, z' -> 2, rows and columns 0-based (the proof's (i,j) is (i-1,j-1) here):
         true : (0,0,0,0) = y1z1 at (1,1); (1,1,0,1) = y1z2 at (2,2); (2,4,1,2) = u1z' at (3,5); (3,5,2,2) = u2z' at (4,6)
         false: every other tuple with sym1 = 0 (f(y1) = 2) or with sym2 = 2 (f(z') = 2)
  n7t  as n7, and also false every tuple in the four T cells (2,2), (3,3), (4,4), (5,5) (T is a set of EMPTY cells)
  n8   n = 8. PROOF_N7.md section 7 (b) (valid for |M| = 23): true (0,0,0,0), (1,1,0,1); false every other tuple
       with sym1 = 0 (f(y1) = 2)
Prints the numbers of true and false units so that they can be checked by hand:
  n7: 4 true, 341 + 341 - 49 = 633 false.  n7t: 4 true, 633 + 4*(49 - 13) = 777 false.  n8: 2 true, 512 - 2 = 510 false.
"""
import sys
from itertools import product


def var(n, t):
    r, c, a, b = t
    return 1 + ((r * n + c) * n + a) * n + b


def units(mode):
    if mode in ("n7", "n7t"):
        n = 7
        true = [(0, 0, 0, 0), (1, 1, 0, 1), (2, 4, 1, 2), (3, 5, 2, 2)]
        false = []
        for t in product(range(n), repeat=4):
            if t in true:
                continue
            r, c, a, b = t
            if a == 0 or b == 2 or (mode == "n7t" and r == c and 2 <= r <= 5):
                false.append(t)
    elif mode == "n8":
        n = 8
        true = [(0, 0, 0, 0), (1, 1, 0, 1)]
        false = [t for t in product(range(n), repeat=4) if t[2] == 0 and t not in true]
    else:
        raise SystemExit("unknown mode " + mode)
    return n, true, false


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    mode, src, dst = sys.argv[1:4]
    n, true, false = units(mode)
    lits = [var(n, t) for t in true] + [-var(n, t) for t in false]
    head = None
    body = []
    with open(src) as f:
        for line in f:
            if line.startswith("p cnf"):
                head = line.split()
            else:
                body.append(line)
    if head is None:
        raise SystemExit("no p cnf header in " + src)
    nv, nc = int(head[2]), int(head[3])
    if nv < n ** 4:
        raise SystemExit("header has %d variables < n^4 = %d: wrong n?" % (nv, n ** 4))
    with open(dst, "w", newline="\n") as g:
        g.write("c %s units from cr2_m_n7units.py appended to %s\n" % (mode, src))
        g.write("p cnf %d %d\n" % (nv, nc + len(lits)))
        for line in body:
            g.write(line if line.endswith("\n") else line + "\n")
        for x in lits:
            g.write("%d 0\n" % x)
    print("%s: n=%d, %d true units, %d false units, %d -> %d clauses, wrote %s" % (mode, n, len(true), len(false), nc, nc + len(lits), dst))


if __name__ == "__main__":
    main()
