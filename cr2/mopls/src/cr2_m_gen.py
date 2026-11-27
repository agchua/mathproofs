"""cr2_m_gen.py - DIMACS encoding of "maximal pair of orthogonal partial Latin squares of order n
with at most K filled cells" (mopls track of cr2).

Object: C subset of [n]^4 (tuples (row, col, sym1, sym2)), coordinates 0..3.
  packing : two distinct tuples of C agree in at most one coordinate;
  maximal : every t in [n]^4 agrees in >= 2 coordinates with some tuple of C;
  size    : |C| <= K.

Usage:
  cr2_m_gen.py n K [switches] -o out.cnf
  cr2_m_gen.py --batch specfile        (each non-empty line of specfile: "n K [switches] -o out.cnf")

Variables (fixed numbering, the decoder relies on it):
  z_t        t in [n]^4, var = 1 + ((t0*n+t1)*n+t2)*n+t3        "t is chosen"
  y[s][a][b] s = pair index in PAIRS, "some chosen t has t_i=a, t_j=b"
  w[T][a][b][c] T = triple index in TRIPLES, "some chosen t has (t_i,t_j,t_k)=(a,b,c)"
  then auxiliary variables of the counters.

Core clauses (always):
  z_t -> w[T](t_T)            for the 4 triples T
  w[T](abc) -> OR_d z(...)    (w is exactly the OR of its n z's)
  w[T](abc) -> y[s](proj)     for the 3 pairs s inside T
  y[s](ab) -> OR_c w[T](abc)  for one triple T containing s (both with --ydef both)
  saturation: for every t, OR over the 6 pairs s of y[s](t_s)
  at-most-one per (s,a,b): see --amo
  cardinality: see --card

Switches:
  --amo prod  (default) product encoding through the w variables: for every triple T, every pair s
              inside T and every value of s, pairwise AMO over the n w's along the third coordinate.
              Two distinct chosen tuples agreeing on pair (i,j) differ in k or in l, so they violate the
              AMO of triple (i,j,k) or of triple (i,j,l).
  --amo seq   Sinz sequential-counter AMO over the n^2 z's of every group (s,a,b).
  --amo both  both of the above.
  --card z    (default) Sinz sequential counter  sum_t z_t <= K.
  --card y    sum_{a,b} y[s][a][b] <= K for each of the 6 pairs s (exact: with the AMO, y[s] counts |C|).
  --card zy   both.   --card y01  only the pair (row, col).
  --s1        unit clause z(0,0,0,0).
  --s2        row 0 contains only tuples (0,c,c,c), and they form a prefix c = 0..f-1.
  --s3        rows r >= 1 having an entry in column 0 form a prefix 1..g-1.
  --s4        among those rows, the first symbol of the column-0 entry increases with r.
  --s5        (needs s2) columns c >= f (no row-0 entry): those with a row-1 entry form a prefix of
              them, ordered by increasing first symbol of the row-1 entry.
  --s6        (needs s2) second symbols v >= f that occur in column 0 are f, f+1, ... in order of
              first occurrence going down column 0 (rows 1, 2, ...).
  --s7        (needs s2) first symbols v >= f that occur in column 0 form the interval f..f+h-1.
  --rowf F    (needs s1,s2) fix the row-0 frequency f = F (case split).
  --maxline   (needs s1,s2) every line (row, column, first symbol, second symbol) has at most f entries,
              where f = frequency of row 0 (row 0 is a line of maximum frequency).
  --colprof c0,..,c_{f-1}  (needs --rowf f) cube: column j < f has exactly c_j entries; the profile is
              non-increasing (sound: the f row-0 tuples may be permuted simultaneously; STATUS.md).
  --aut P:s0;s1;s2;s3  impose the automorphism g(t) = (s0[t[P0]],..,s3[t[P3]]) (repeatable); never
              combined with s1..s7 / maxline. A failed symmetric search says nothing about the general case.
Soundness arguments for s1..s7 and maxline: STATUS.md.
"""
import sys
from itertools import combinations, product

PAIRS = list(combinations(range(4), 2))      # 6 pairs
TRIPLES = list(combinations(range(4), 3))    # 4 triples
PIDX = {p: k for k, p in enumerate(PAIRS)}


class Enc:
    def __init__(self, n):
        self.n = n
        self.nv = 0
        self.cl = []
        n4 = n ** 4
        self.z0 = 1
        self.nv = n4
        self.y0 = self.nv + 1
        self.nv += 6 * n * n
        self.w0 = self.nv + 1
        self.nv += 4 * n ** 3

    def z(self, t):
        n = self.n
        return self.z0 + ((t[0] * n + t[1]) * n + t[2]) * n + t[3]

    def y(self, s, a, b):
        n = self.n
        return self.y0 + (s * n + a) * n + b

    def w(self, T, a, b, c):
        n = self.n
        return self.w0 + ((T * n + a) * n + b) * n + c

    def new(self):
        self.nv += 1
        return self.nv

    def add(self, c):
        self.cl.append(c)

    # Sinz sequential counter: sum(xs) <= k
    def atmost(self, xs, k):
        N = len(xs)
        if k >= N:
            return
        if k == 0:
            for x in xs:
                self.add([-x])
            return
        if k == 1 and N <= 6:
            for a, b in combinations(xs, 2):
                self.add([-a, -b])
            return
        s = [[self.new() for _ in range(k)] for _ in range(N - 1)]
        self.add([-xs[0], s[0][0]])
        for j in range(1, k):
            self.add([-s[0][j]])
        for i in range(1, N - 1):
            x = xs[i]
            self.add([-x, s[i][0]])
            self.add([-s[i - 1][0], s[i][0]])
            for j in range(1, k):
                self.add([-x, -s[i - 1][j - 1], s[i][j]])
                self.add([-s[i - 1][j], s[i][j]])
            self.add([-x, -s[i - 1][k - 1]])
        self.add([-xs[N - 1], -s[N - 2][k - 1]])

    # unary "at least j" indicators o[j-1] for j = 1..len(xs), implied by xs (one direction only)
    def count_lower(self, xs):
        N = len(xs)
        prev = []
        for i, x in enumerate(xs):
            cur = [self.new() for _ in range(i + 1)]
            self.add([-x, cur[0]])
            for j in range(len(prev)):
                self.add([-prev[j], cur[j]])
                self.add([-x, -prev[j], cur[j + 1]])
            prev = cur
        return prev


def parse(argv):
    o = dict(n=None, K=None, amo="prod", card="z", ydef="one", out=None, rowf=None,
             s1=False, s2=False, s3=False, s4=False, s5=False, s6=False, s7=False, maxline=False,
             aut=[], colprof=None)
    pos = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "-o":
            o["out"] = argv[i + 1]; i += 2; continue
        if a == "--amo":
            o["amo"] = argv[i + 1]; i += 2; continue
        if a == "--card":
            o["card"] = argv[i + 1]; i += 2; continue
        if a == "--ydef":
            o["ydef"] = argv[i + 1]; i += 2; continue
        if a == "--rowf":
            o["rowf"] = int(argv[i + 1]); i += 2; continue
        if a == "--aut":
            o["aut"].append(argv[i + 1]); i += 2; continue
        if a == "--colprof":
            o["colprof"] = [int(x) for x in argv[i + 1].split(",")]; i += 2; continue
        if a.startswith("--") and a[2:] in ("s1", "s2", "s3", "s4", "s5", "s6", "s7", "maxline"):
            o[a[2:]] = True; i += 1; continue
        if a.startswith("-"):
            raise SystemExit("unknown switch " + a)
        pos.append(a); i += 1
    o["n"], o["K"] = int(pos[0]), int(pos[1])
    assert o["amo"] in ("prod", "seq", "both")
    assert o["card"] in ("z", "y", "zy", "y01")
    if o["s5"] or o["s6"] or o["s7"] or o["rowf"] is not None or o["maxline"]:
        assert o["s2"] and o["s1"], "s5/s6/s7/rowf/maxline need s1 and s2"
    if o["colprof"] is not None:
        assert o["rowf"] == len(o["colprof"]), "--colprof needs --rowf f and exactly f frequencies"
        assert all(o["colprof"][i] >= o["colprof"][i + 1] for i in range(len(o["colprof"]) - 1)), "profile must be non-increasing"
    if o["aut"]:
        assert not any(o[k] for k in ("s1", "s2", "s3", "s4", "s5", "s6", "s7", "maxline")), \
            "--aut (an imposed automorphism) is not combined with symmetry breaking"
    return o


def parse_aut(spec, n):
    """spec 'P:s0;s1;s2;s3' : P = 4 digits pi(0..3), s_k = n digits (images of 0..n-1).
    g(t) = (s0[t[P0]], s1[t[P1]], s2[t[P2]], s3[t[P3]]). Example (n=6, a 3-cycle pair in every coordinate):
    0123:120453;120453;120453;120453"""
    P, S = spec.split(":")
    pi = [int(c) for c in P]
    sig = [[int(c) for c in s] for s in S.split(";")]
    assert sorted(pi) == [0, 1, 2, 3] and len(sig) == 4 and all(sorted(s) == list(range(n)) for s in sig), spec
    return pi, sig


def build(o):
    n, K = o["n"], o["K"]
    E = Enc(n)
    R = range(n)
    ALL = list(product(R, repeat=4))
    # z -> w, w -> OR z
    for t in ALL:
        zt = E.z(t)
        for Ti, T in enumerate(TRIPLES):
            E.add([-zt, E.w(Ti, t[T[0]], t[T[1]], t[T[2]])])
    for Ti, T in enumerate(TRIPLES):
        free = [k for k in range(4) if k not in T][0]
        for a, b, c in product(R, repeat=3):
            cl = [-E.w(Ti, a, b, c)]
            for d in R:
                t = [0] * 4
                t[T[0]], t[T[1]], t[T[2]], t[free] = a, b, c, d
                cl.append(E.z(t))
            E.add(cl)
            # w -> y for the 3 pairs inside T
            vals = {T[0]: a, T[1]: b, T[2]: c}
            for (i, j) in combinations(T, 2):
                E.add([-E.w(Ti, a, b, c), E.y(PIDX[(i, j)], vals[i], vals[j])])
    # y -> OR_c w[T](...) for triple(s) containing the pair
    for s, (i, j) in enumerate(PAIRS):
        Ts = [Ti for Ti, T in enumerate(TRIPLES) if i in T and j in T]
        if o["ydef"] == "one":
            Ts = Ts[:1]
        for Ti in Ts:
            T = TRIPLES[Ti]
            k = [x for x in T if x not in (i, j)][0]
            for a, b in product(R, repeat=2):
                cl = [-E.y(s, a, b)]
                for c in R:
                    vals = {i: a, j: b, k: c}
                    cl.append(E.w(Ti, vals[T[0]], vals[T[1]], vals[T[2]]))
                E.add(cl)
    # AMO
    if o["amo"] in ("prod", "both"):
        for Ti, T in enumerate(TRIPLES):
            for (i, j) in combinations(T, 2):
                k = [x for x in T if x not in (i, j)][0]
                for a, b in product(R, repeat=2):
                    xs = []
                    for c in R:
                        vals = {i: a, j: b, k: c}
                        xs.append(E.w(Ti, vals[T[0]], vals[T[1]], vals[T[2]]))
                    for p, q in combinations(xs, 2):
                        E.add([-p, -q])
    if o["amo"] in ("seq", "both"):
        for s, (i, j) in enumerate(PAIRS):
            k, l = [x for x in range(4) if x not in (i, j)]
            for a, b in product(R, repeat=2):
                xs = []
                for c, d in product(R, repeat=2):
                    t = [0] * 4
                    t[i], t[j], t[k], t[l] = a, b, c, d
                    xs.append(E.z(t))
                E.atmost(xs, 1)
    # saturation
    for t in ALL:
        E.add([E.y(s, t[i], t[j]) for s, (i, j) in enumerate(PAIRS)])
    # cardinality
    if o["card"] in ("z", "zy"):
        E.atmost([E.z(t) for t in ALL], K)
    if o["card"] in ("y", "zy"):
        for s in range(6):
            E.atmost([E.y(s, a, b) for a, b in product(R, repeat=2)], K)
    if o["card"] == "y01":
        E.atmost([E.y(0, a, b) for a, b in product(R, repeat=2)], K)
    # symmetry breaking
    u = [E.z((0, c, c, c)) for c in R]        # row-0 diagonal tuples
    if o["s1"]:
        E.add([E.z((0, 0, 0, 0))])
    if o["s2"]:
        for t in ALL:
            if t[0] == 0 and not (t[1] == t[2] == t[3]):
                E.add([-E.z(t)])
        for c in range(1, n):
            E.add([-u[c], u[c - 1]])
    Y01 = PIDX[(0, 1)]; Y12 = PIDX[(1, 2)]
    W012 = TRIPLES.index((0, 1, 2)); W013 = TRIPLES.index((0, 1, 3))
    if o["s3"]:
        for r in range(1, n - 1):
            E.add([-E.y(Y01, r + 1, 0), E.y(Y01, r, 0)])
    if o["s4"]:
        for r in range(1, n - 1):
            for v in R:
                for v2 in range(v + 1):
                    E.add([-E.w(W012, r, 0, v), -E.w(W012, r + 1, 0, v2)])
    if o["s5"]:
        for c in range(1, n - 1):
            E.add([u[c], -E.y(Y01, 1, c + 1), E.y(Y01, 1, c)])
            for v in R:
                for v2 in range(v + 1):
                    E.add([u[c], -E.w(W012, 1, c, v), -E.w(W012, 1, c + 1, v2)])
    if o["s6"]:
        # w013(r,0,v): row r, column 0, second symbol v
        for r in range(1, n):
            for v in range(1, n):
                cl = [-E.w(W013, r, 0, v), u[v - 1]]
                for r2 in range(1, r):
                    cl.append(E.w(W013, r2, 0, v - 1))
                E.add(cl)
    if o["s7"]:
        # y12(0,v): column 0 contains first symbol v
        for v in range(1, n):
            E.add([-E.y(Y12, 0, v), u[v - 1], E.y(Y12, 0, v - 1)])
    if o["rowf"] is not None:
        f = o["rowf"]
        for c in R:
            E.add([u[c]] if c < f else [-u[c]])
    if o["maxline"]:
        # lines: rows, columns, first symbols, second symbols; frequency via pair (0,1),(0,1),(0,2),(0,3)
        lines = []
        for r in R:
            lines.append([E.y(Y01, r, c) for c in R])            # row r
            lines.append([E.y(Y01, c, r) for c in R])            # column r
            lines.append([E.y(PIDX[(0, 2)], c, r) for c in R])   # first symbol r
            lines.append([E.y(PIDX[(0, 3)], c, r) for c in R])   # second symbol r
        for L in lines:
            o_ = E.count_lower(L)       # o_[j-1]: at least j of L true
            for k in range(1, n):       # at least k+1 entries -> f >= k+1 -> u[k]
                E.add([-o_[k], u[k]])
    if o["colprof"] is not None:
        # cube: column j (j < f) has exactly colprof[j] entries (profile non-increasing; see STATUS.md)
        for j, c in enumerate(o["colprof"]):
            xs = [E.y(Y01, r, j) for r in R]
            E.atmost(xs, c)
            E.atmost([-x for x in xs], n - c)
    for spec in o["aut"]:
        # imposed automorphism g: z_t -> z_{g(t)} for all t (g has finite order, so g(C) = C)
        pi, sig = parse_aut(spec, n)
        for t in ALL:
            gt = tuple(sig[k][t[pi[k]]] for k in range(4))
            if gt != t:
                E.add([-E.z(t), E.z(gt)])
    return E


def write(E, path, o):
    with open(path, "w", newline="\n") as f:
        f.write("c cr2_m_gen n=%d K=%d amo=%s card=%s ydef=%s s1=%d s2=%d s3=%d s4=%d s5=%d s6=%d s7=%d rowf=%s maxline=%d\n"
                % (o["n"], o["K"], o["amo"], o["card"], o["ydef"], o["s1"], o["s2"], o["s3"], o["s4"],
                   o["s5"], o["s6"], o["s7"], o["rowf"], o["maxline"]))
        f.write("p cnf %d %d\n" % (E.nv, len(E.cl)))
        f.write("".join(" ".join(map(str, c)) + " 0\n" for c in E.cl))


def run(argv):
    o = parse(argv)
    E = build(o)
    out = o["out"] or ("m_n%d_K%d.cnf" % (o["n"], o["K"]))
    write(E, out, o)
    print("wrote %s vars=%d clauses=%d" % (out, E.nv, len(E.cl)))


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--batch":
        for line in open(sys.argv[2]):
            line = line.split("#")[0].strip()
            if line:
                run(line.split())
    else:
        run(sys.argv[1:])
