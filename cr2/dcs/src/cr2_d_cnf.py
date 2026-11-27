"""cr2_d_cnf.py - SAT route for covering schemes over Z_q (cr2 session, track dcs).

Question encoded: "does an N x k array A over Z_q exist such that for every pair of columns i < j the
differences A[r][i] - A[r][j] (r = 0..N-1) cover all of Z_q?"

Encoding (documented here and in STATUS.md; nothing else is added):
  x(r,j,v)   1 + (r*k + j)*q + v                 cell (r,j) holds value v        (r < N, j < k, v < q)
  y(p,r,g)   N*k*q + 1 + (p*N + r)*q + g          row r realises difference g for column pair p = (i,j), i < j,
                                                  pairs numbered lexicographically (0,1),(0,2),...,(k-2,k-1)
  cells:     at least one value (one clause), at most one value (all pairs of values)
  safe normalisation (always on): unit clauses x(0,j,0) for all j (row 0 zero) and x(r,0,0) for all r (column 0 zero)
  definition of y (both directions), for every p=(i,j), r, g, v:
             (-y(p,r,g) | -x(r,i,v) | x(r,j,v-g))      y -> A[r][i]-A[r][j] = g
             (-x(r,i,v) | -x(r,j,v-g) | y(p,r,g))      A[r][i]-A[r][j] = g -> y
  coverage:  for every p and g: (y(p,0,g) | ... | y(p,N-1,g))
  symmetry mode (file suffix _s<mode>):
    0  nothing more
    1  "sort": rows 1..N-1 non-decreasing in column 1: (-x(r,1,v) | -x(r+1,1,w)) for 1 <= r <= N-2, w < v
    2  "sort" + "colsort": columns 2..k-1 non-decreasing in row 1: (-x(1,j,v) | -x(1,j+1,w)), 2 <= j <= k-2, w < v
    3  "c1" + "colsort": unit clauses x(r,1,c1[r]), c1 = (0,0,1,...,q-1); only for N = q+1. This one relies on the
       normalisation lemma of the clique route (STATUS.md), so mode 3 is NOT independent of that lemma.
    4  "c1" + "lex": as 3, but columns 2..k-1 lexicographically non-decreasing over rows 1..N-1, with auxiliary
       e(j,r) = "columns j, j+1 agree on rows 1..r", variables N*k*q + P*N*q + 1 + (j-2)*(N-2) + (r-1):
         (-e(j,r-1) | -x(r,j,v) | -x(r,j+1,w)) for w < v           (e(j,0) = true: the literal is dropped)
         e(j,r) <-> e(j,r-1) & (A[r][j] = A[r][j+1])               (3 clause families, both directions)
    5  "sort" + "lex": mode 1 plus the lex order of mode 4 (independent of the normalisation lemma).
    6, 7  modes 4, 5 plus implied clauses, only for N = q+1 (q+1 rows covering q residues: each residue is realised by
       at most 2 rows and at most one residue by 2 rows, for every pair p): (-y(p,r1,g)|-y(p,r2,g)|-y(p,r3,g)) for all
       row triples; t(p,g) (variables after the e's: base + 1 + p*q + g) with (-y(p,r1,g)|-y(p,r2,g)|t(p,g)) for all
       row pairs, and (-t(p,g1)|-t(p,g2)) for g1 < g2. These follow from the coverage clauses by counting, so they
       remove no scheme; mode 7 is still independent of the normalisation lemma.

Why the normalisation and modes 1, 2 are safe (proof in STATUS.md): adding a constant to a row or a column and
permuting rows or columns preserve the property; subtracting column 0 from every row and then row 0 from every
column gives row 0 = column 0 = 0; a permutation of rows 1..N-1 keeps that, so they can be sorted by column 1;
then a permutation of columns 2..k-1 keeps all of that, so they can be sorted by their row-1 entry.

Usage:
  cr2_d_cnf.py gen <q> <N> <k> <out.cnf> [mode]
  cr2_d_cnf.py genmany <dir> q,N,k,mode ...
  cr2_d_cnf.py decode <q> <N> <k> <solver -w output> <witness.txt>     (decodes, checks, writes the witness)
"""
import sys
from itertools import combinations


def var_x(q, N, k, r, j, v):
    return 1 + (r * k + j) * q + v


def var_y(q, N, k, p, r, g):
    return N * k * q + 1 + (p * N + r) * q + g


def generate(q, N, k, sort):
    pairs = list(combinations(range(k), 2))
    cls = []
    X = lambda r, j, v: var_x(q, N, k, r, j, v)
    Y = lambda p, r, g: var_y(q, N, k, p, r, g)
    for r in range(N):
        for j in range(k):
            cls.append([X(r, j, v) for v in range(q)])
            for v in range(q):
                for w in range(v + 1, q):
                    cls.append([-X(r, j, v), -X(r, j, w)])
    for j in range(k):
        cls.append([X(0, j, 0)])
    for r in range(1, N):
        cls.append([X(r, 0, 0)])
    for p, (i, j) in enumerate(pairs):
        for r in range(N):
            for g in range(q):
                y = Y(p, r, g)
                for v in range(q):
                    w = (v - g) % q
                    cls.append([-y, -X(r, i, v), X(r, j, w)])
                    cls.append([-X(r, i, v), -X(r, j, w), y])
        for g in range(q):
            cls.append([Y(p, r, g) for r in range(N)])
    mode = int(sort)
    nvars = N * k * q + len(pairs) * N * q
    implied = mode in (6, 7)
    if implied:
        if N != q + 1:
            raise ValueError("modes 6, 7 need N = q+1")
        mode = 4 if mode == 6 else 5
    if mode in (1, 2, 5):
        for r in range(1, N - 1):
            for v in range(q):
                for w in range(v):
                    cls.append([-X(r, 1, v), -X(r + 1, 1, w)])
    if mode in (3, 4):                 # column 1 = c1 = (0,0,1,...,q-1); needs N = q+1 (normalisation lemma, STATUS.md)
        if N != q + 1:
            raise ValueError("modes 3, 4 need N = q+1")
        c1 = [0, 0] + list(range(1, q))
        for r in range(N):
            cls.append([X(r, 1, c1[r])])
    if mode in (2, 3):                 # columns 2..k-1 non-decreasing in row 1: A[1][j] <= A[1][j+1]
        for j in range(2, k - 1):
            for v in range(q):
                for w in range(v):
                    cls.append([-X(1, j, v), -X(1, j + 1, w)])
    if mode in (4, 5):                 # columns 2..k-1 lexicographically non-decreasing (rows 1..N-1)
        E = lambda j, r: nvars + 1 + (j - 2) * (N - 2) + (r - 1)    # e(j,r): columns j, j+1 equal on rows 1..r
        ne = max(0, k - 3) * (N - 2)
        for j in range(2, k - 1):
            for r in range(1, N):
                prev = E(j, r - 1) if r >= 2 else None             # e(j,0) = true
                for v in range(q):                                   # e(j,r-1) -> A[r][j] <= A[r][j+1]
                    for w in range(v):
                        cls.append(([-prev] if prev else []) + [-X(r, j, v), -X(r, j + 1, w)])
                if r <= N - 2:                                       # e(j,r) <-> e(j,r-1) and A[r][j] = A[r][j+1]
                    e = E(j, r)
                    if prev:
                        cls.append([-e, prev])
                    for v in range(q):
                        cls.append([-e, -X(r, j, v), X(r, j + 1, v)])
                        cls.append(([-prev] if prev else []) + [-X(r, j, v), -X(r, j + 1, v), e])
        nvars += ne
    if implied:                        # consequences of coverage when N = q+1: per pair, every g is realised by at most
        T = lambda p, g: nvars + 1 + p * q + g    # 2 rows, and at most one g by 2 rows; t(p,g) <- two rows realise g
        for p in range(len(pairs)):
            for g in range(q):
                for r1, r2, r3 in combinations(range(N), 3):
                    cls.append([-Y(p, r1, g), -Y(p, r2, g), -Y(p, r3, g)])
                for r1, r2 in combinations(range(N), 2):
                    cls.append([-Y(p, r1, g), -Y(p, r2, g), T(p, g)])
            for g1, g2 in combinations(range(q), 2):
                cls.append([-T(p, g1), -T(p, g2)])
        nvars += len(pairs) * q
    return nvars, cls


def write_cnf(path, q, N, k, sort):
    nvars, cls = generate(q, N, k, sort)
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write("c cr2_d_cnf.py: covering scheme N=%d k=%d over Z_%d, normalisation row0=col0=0, symmetry mode=%d\n" % (N, k, q, int(sort)))
        f.write("c x(r,j,v) = 1+(r*k+j)*q+v ; y(p,r,g) = N*k*q+1+(p*N+r)*q+g\n")
        f.write("p cnf %d %d\n" % (nvars, len(cls)))
        for c in cls:
            f.write(" ".join(map(str, c)) + " 0\n")
    print("wrote %s: %d variables, %d clauses (q=%d N=%d k=%d sort=%d)" % (path, nvars, len(cls), q, N, k, int(sort)))


def verify_scheme(A, q, k=5):
    A = [tuple(r) for r in A]
    if not A or any(len(r) != k or any(x < 0 or x >= q for x in r) for r in A):
        return False
    return all({(r[i] - r[j]) % q for r in A} == set(range(q))
               for i, j in combinations(range(k), 2))


def decode(q, N, k, solpath, outpath):
    status, lits = None, set()
    with open(solpath, encoding="ascii", errors="replace") as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            if t[0] == "s":
                status = " ".join(t[1:])
            elif t[0] == "v":
                lits.update(int(x) for x in t[1:])
    print("solver status:", status)
    if status != "SATISFIABLE":
        return 1
    A = []
    for r in range(N):
        row = []
        for j in range(k):
            vals = [v for v in range(q) if var_x(q, N, k, r, j, v) in lits]
            if len(vals) != 1:
                print("decode error at cell", r, j, vals)
                return 3
            row.append(vals[0])
        A.append(row)
    ok = verify_scheme(A, q, k)
    print("decoded %dx%d array over Z_%d, definition check: %s" % (N, k, q, "PASS" if ok else "FAIL"))
    for row in A:
        print("  " + " ".join(map(str, row)))
    if ok:
        with open(outpath, "w", encoding="ascii", newline="\n") as f:
            f.write("# covering scheme over Z_%d, %d rows, %d columns (SAT route, cr2_d_cnf.py + CaDiCaL)\n" % (q, N, k))
            f.write("%d %d %d\n" % (q, N, k))
            for row in A:
                f.write(" ".join(map(str, row)) + "\n")
        print("wrote", outpath)
    return 0 if ok else 4


def main(a):
    if len(a) >= 5 and a[0] == "gen":
        q, N, k = int(a[1]), int(a[2]), int(a[3])
        write_cnf(a[4], q, N, k, int(a[5]) if len(a) > 5 else 0)
        return 0
    if len(a) >= 3 and a[0] == "genmany":          # genmany <dir> q,N,k,sort ...  -> <dir>\dca_q<q>_N<N>_k<k>_s<sort>.cnf
        import os
        for spec in a[2:]:
            q, N, k, s = (int(t) for t in spec.split(","))
            write_cnf(os.path.join(a[1], "dca_q%d_N%d_k%d_s%d.cnf" % (q, N, k, s)), q, N, k, s)
        return 0
    if len(a) >= 4 and a[0] == "decodemany":       # decodemany <soldir> <outdir> q,N,k,sort ...
        import os
        worst = 0
        for spec in a[3:]:
            q, N, k, s = (int(t) for t in spec.split(","))
            sol = os.path.join(a[1], "dca_q%d_N%d_k%d_s%d.sol" % (q, N, k, s))
            out = os.path.join(a[2], "cr2_d_q%d_N%d_k%d_sat_s%d.txt" % (q, N, k, s))
            print("==", sol)
            worst = max(worst, decode(q, N, k, sol, out))
        return worst
    if len(a) == 6 and a[0] == "decode":
        return decode(int(a[1]), int(a[2]), int(a[3]), a[4], a[5])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
