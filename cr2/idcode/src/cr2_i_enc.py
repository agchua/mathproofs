"""cr2_i_enc.py -- CNF encodings for the idcode track (cr2 session).

Variables: x_v = 1 iff vertex v is a codeword.  Every condition is computed in the infinite periodic graph
and then mapped to variables by a function var(vertex) (torus projection, or patch indexing).

(ID)  domination of u:            OR_{z in N[u]} x_z
      separation of u != w,      OR_{z in N[u] xor N[w]} x_z      for d(u,w) <= 2
(SH)  share tightness of c (Delta-regular graph, bound 2/(Delta+2)):
      x_c -> for every v in N[c]: at most one codeword in N[v] \\ {c}     (3-clauses)
      x_c -> OR_{v in N[c]} z_{c,v},   z_{c,v} -> x_c,  z_{c,v} -> -x_u for all u in N[v] \\ {c}
(DC)  discharge tightness (cubic graph, every vertex on exactly one 4-cycle; rules R1, R2 of Sampaio's
      Theorem 6): the final charge of every codeword is exactly 3.  Encoded by blocking clauses over the
      radius-2 ball B_2(c): every 0/1 pattern of B_2(c) with centre in C, valid for all identifying-code
      conditions lying inside B_2(c), and final charge != 3 is excluded (cubes generalised greedily; a cube
      is only enlarged while every pattern it covers is either such a pattern or violates an ID condition
      lying inside B_2(c), which the CNF contains as well).
"""
import itertools, subprocess, time, os
from fractions import Fraction
from cr2_i_graph import *

CADICAL = r"cadical"  # a CaDiCaL 3.0.1 binary on PATH (published copy; the working copy names a local path)

class CNF:
    def __init__(self, nv=0):
        self.nv = nv
        self.clauses = []
    def new(self):
        self.nv += 1
        return self.nv
    def add(self, lits):
        s = set(lits)
        for l in s:
            if -l in s:
                return
        self.clauses.append(tuple(sorted(s, key=lambda l: (abs(l), l))))
    def dedupe(self):
        self.clauses = list(dict.fromkeys(self.clauses))
    def write(self, path, comments=()):
        with open(path, "w") as f:
            for c in comments:
                f.write("c " + c + "\n")
            f.write("p cnf %d %d\n" % (self.nv, len(self.clauses)))
            for cl in self.clauses:
                f.write(" ".join(map(str, cl)) + " 0\n")

def solve(path, tlimit, lrat=None, conflicts=None):
    """CaDiCaL 3.0.1 here has no wall-clock option (-t is rejected), so every call is bounded by the
    subprocess timeout (the child is killed when it expires) and optionally by a conflict limit (-c)."""
    tl = max(1.0, float(tlimit))
    args = [CADICAL, "-q"]
    if conflicts:
        args += ["-c", str(int(conflicts))]
    if lrat:
        args += ["--lrat", "--no-binary", path, lrat]
    else:
        args += [path]
    t0 = time.time()
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=tl)
        rc, out = p.returncode, p.stdout
        if rc not in (0, 10, 20):
            print("cadical rc=%d stderr: %s" % (rc, p.stderr.strip()[:300]))
    except subprocess.TimeoutExpired:
        rc, out = -1, ""
    dt = time.time() - t0
    model = set()
    for line in out.splitlines():
        if line.startswith("v "):
            for x in line[2:].split():
                v = int(x)
                if v > 0:
                    model.add(v)
    return rc, dt, model

# ---------------------------------------------------------------- identifying-code conditions
def id_conditions_around(G, u):
    """Domination of u and separation of u from every w with 1 <= d(u,w) <= 2 (sets of vertices)."""
    Nu = set(G.closed(u))
    out = [frozenset(Nu)]
    for w in G.ball(u, 2):
        if w != u:
            out.append(frozenset(Nu ^ set(G.closed(w))))
    return out

def local_conditions(G, P):
    """ID conditions whose vertex sets lie inside the finite vertex set P (P a set)."""
    out = set()
    for u in P:
        for D in id_conditions_around(G, u):
            if D <= P:
                out.add(D)
    return out

def local_conditions_patch(G, P, R_center=None):
    """All ID conditions with support inside P, also those of pairs u,w with u just outside P."""
    cand = set(P)
    for u in P:
        cand.update(G.nbrs(u))
    out = set()
    for u in cand:
        for D in id_conditions_around(G, u):
            if D <= P:
                out.add(D)
    return out

# ---------------------------------------------------------------- discharging of Theorem 6
def square_struct(G):
    """sq[k] = (s1, s2, w, b) for the vertex (0,0,k): square neighbours, opposite vertex, bridge neighbour."""
    res = []
    for k in range(G.m):
        v = (0, 0, k)
        nb = G.nbrs(v)
        assert len(nb) == 3 and len(set(nb)) == 3, "not cubic"
        cyc = []
        for x, y in itertools.combinations(nb, 2):
            for w in set(G.nbrs(x)) & set(G.nbrs(y)):
                if w != v:
                    cyc.append((x, y, w))
        assert len(cyc) == 1, "vertex type %d lies on %d 4-cycles" % (k, len(cyc))
        x, y, w = cyc[0]
        b = [z for z in nb if z not in (x, y)][0]
        res.append((x, y, w, b))
    return res

def sqinfo(SQ, v):
    t1, t2, k = v
    return tuple((z[0] + t1, z[1] + t2, z[2]) for z in SQ[k])

def dc_send(SQ, inC, u, x):
    """Charge sent by the codeword u to its neighbour x (rules R1, R2)."""
    s1, s2, w, b = sqinfo(SQ, u)
    if x == b:                                             # (R1)
        if inC(x):
            return Fraction(0)
        xs1, xs2, _, _ = sqinfo(SQ, x)
        return Fraction(3) if (not inC(xs1) and not inC(xs2)) else Fraction(2)
    assert x == s1 or x == s2
    xs1, xs2, _, xb = sqinfo(SQ, x)                        # square neighbours of x are u and w
    l = int(inC(xs1)) + int(inC(xs2))
    assert l >= 1
    if not inC(x):                                         # (R2), s not in C
        return Fraction(1, l) if inC(xb) else Fraction(3, l)
    return Fraction(1, l) if not inC(xb) else Fraction(0)  # (R2), s in C

def dc_final(G, SQ, inC, v):
    ch = Fraction(7) if inC(v) else Fraction(0)
    for x in G.nbrs(v):
        if inC(v):
            ch -= dc_send(SQ, inC, v, x)
        if inC(x):
            ch += dc_send(SQ, inC, x, v)
    return ch

def ball_masks(G, k, r=2):
    """Positions of B_r((0,0,k)) and the ID conditions inside it as bit masks."""
    B = G.ball((0, 0, k), r)
    pos = sorted(B, key=lambda z: (B[z], z))
    idx = {z: i for i, z in enumerate(pos)}
    conds = local_conditions(G, set(pos))
    masks = [sum(1 << idx[z] for z in D) for D in conds]
    return pos, idx, masks

def dc_local_table(G, SQ, k):
    """For every pattern of B_2((0,0,k)): (locally valid?, final charge of the centre)."""
    pos, idx, masks = ball_masks(G, k, 2)
    n = len(pos)
    table = []
    for a in range(1 << n):
        valid = all(a & m for m in masks)
        def inC(z, a=a):
            return (a >> idx[z]) & 1 == 1        # KeyError would mean the rules look beyond radius 2
        table.append((valid, dc_final(G, SQ, inC, (0, 0, k))))
    return pos, idx, table

def generalize(n, bad, excl, order):
    """Cover the set `bad` of n-bit patterns by cubes containing only `excl` patterns. Cube = dict pos->bit."""
    cubes = []
    def covered(a):
        return any(all(((a >> i) & 1) == b for i, b in c.items()) for c in cubes)
    for a in sorted(bad):
        if covered(a):
            continue
        cube = {i: (a >> i) & 1 for i in range(n)}
        for i in order:
            trial = dict(cube); del trial[i]
            free = [j for j in range(n) if j not in trial]
            base = sum(b << j for j, b in trial.items())
            ok = True
            for bits in range(1 << len(free)):
                p = base
                for t, j in enumerate(free):
                    if (bits >> t) & 1:
                        p |= 1 << j
                if not excl[p]:
                    ok = False; break
            if ok:
                cube = trial
        cubes.append(cube)
    return cubes

def dc_patterns(G):
    """Blocking cubes per vertex type: list of [(relative vertex, bit), ...]."""
    SQ = square_struct(G)
    out, stats = [], []
    for k in range(G.m):
        pos, idx, table = dc_local_table(G, SQ, k)
        n = len(pos)
        bad = [a for a in range(1 << n) if (a & 1) and table[a][0] and table[a][1] != 3]
        excl = [(not table[a][0]) or ((a & 1) and table[a][1] != 3) for a in range(1 << n)]
        order = list(range(n - 1, 0, -1)) + [0]
        cubes = generalize(n, bad, excl, order)
        out.append([[(pos[i], b) for i, b in sorted(c.items())] for c in cubes])
        stats.append((len(bad), len(cubes)))
    return SQ, out, stats

def dc_excess_cubes(G):
    """XC[k][j-1]: cubes over B_2((0,0,k)) implying 'excess of the centre >= j/2' (j = 1..8; the final charge
    is at most 7, so the excess 'charge - 3' is at most 4).  A cube only covers patterns with that excess or
    patterns violating an ID condition inside B_2."""
    SQ = square_struct(G)
    out = []
    for k in range(G.m):
        pos, idx, table = dc_local_table(G, SQ, k)
        n = len(pos)
        order = list(range(n - 1, 0, -1)) + [0]
        per_j = []
        for j in range(1, 9):
            thr = Fraction(j, 2)
            need = [a for a in range(1 << n) if (a & 1) and table[a][0] and table[a][1] - 3 >= thr]
            excl = [(not table[a][0]) or ((a & 1) == 1 and table[a][1] - 3 >= thr) for a in range(1 << n)]
            cubes = generalize(n, need, excl, order)
            per_j.append([[(pos[i], b) for i, b in sorted(c.items())] for c in cubes])
        out.append(per_j)
    return out

def add_dc_excess(G, cnf, var, centres, XC):
    """Unary excess indicators e_{c,j} ('excess(c) >= j/2') forced by the cubes; returns all e literals."""
    ev = []
    for c in centres:
        t1, t2, k = c
        es = [cnf.new() for j in range(8)]
        for j in range(8):
            for cube in XC[k][j]:
                cl = [es[j]]
                for (z, b) in cube:
                    zz = (z[0] + t1, z[1] + t2, z[2])
                    cl.append(-var(zz) if b else var(zz))
                cnf.add(cl)
            if j > 0:
                cnf.add([-es[j], es[j - 1]])
        ev.extend(es)
    return ev

# ---------------------------------------------------------------- CNF builders
def add_id(G, cnf, var, conds):
    for D in conds:
        cnf.add([var(z) for z in D])

def add_share_tight(G, cnf, var, centres):
    for c in centres:
        xc = var(c)
        zs = []
        for v in G.closed(c):
            others = [u for u in G.closed(v) if u != c]
            for a, b in itertools.combinations(others, 2):
                cnf.add([-xc, -var(a), -var(b)])
            z = cnf.new()
            zs.append(z)
            cnf.add([-z, xc])
            for u in others:
                cnf.add([-z, -var(u)])
        cnf.add([-xc] + zs)

def add_dc_tight(G, cnf, var, centres, PAT):
    for c in centres:
        t1, t2, k = c
        for cube in PAT[k]:
            cl = []
            for (z, b) in cube:
                zz = (z[0] + t1, z[1] + t2, z[2])
                cl.append(-var(zz) if b else var(zz))
            cnf.add(cl)                      # blocking clause = negation of the cube

def add_atmost(cnf, xs, K):
    """Sequential counter (Sinz 2005): sum xs <= K."""
    n = len(xs)
    if K >= n:
        return
    if K == 0:
        for x in xs:
            cnf.add([-x])
        return
    s = [[cnf.new() for j in range(K)] for i in range(n - 1)]
    cnf.add([-xs[0], s[0][0]])
    for j in range(1, K):
        cnf.add([-s[0][j]])
    for i in range(1, n - 1):
        cnf.add([-xs[i], s[i][0]])
        cnf.add([-s[i - 1][0], s[i][0]])
        for j in range(1, K):
            cnf.add([-xs[i], -s[i - 1][j - 1], s[i][j]])
            cnf.add([-s[i - 1][j], s[i][j]])
        cnf.add([-xs[i], -s[i - 1][K - 1]])
    cnf.add([-xs[n - 1], -s[n - 2][K - 1]])

def torus_cnf(T, mode=None, PAT=None, K=None):
    """mode: None (plain ID), 'share', 'dc'.  K: optional cardinality bound (at most K codewords)."""
    G = T.G
    cnf = CNF(T.n)
    var = lambda z: T.red(z) + 1
    conds = []
    for i in range(T.n):
        conds.extend(id_conditions_around(G, T.rep(i)))
    add_id(G, cnf, var, conds)
    reps = [T.rep(i) for i in range(T.n)]
    if mode == "share":
        add_share_tight(G, cnf, var, reps)
    elif mode == "dc":
        add_dc_tight(G, cnf, var, reps, PAT)
    if mode == "dcx":
        # |C| <= K  <=>  sum of excesses <= 7K - 3n  (charge conservation; non-codewords end with exactly 3)
        E = 2*(7*K - 3*T.n)
        ev = add_dc_excess(G, cnf, var, reps, PAT)
        if E < 0:
            cnf.clauses.append(())
        else:
            add_atmost(cnf, ev, E)
    elif K is not None:
        add_atmost(cnf, list(range(1, T.n + 1)), K)
    cnf.dedupe()
    return cnf

def patch_cnf(G, R, mode, PAT=None, centre=(0, 0, 0)):
    """Free patch P = B_R(centre).  Returns cnf, ordered vertex list, number of tightness centres."""
    B = G.ball(centre, R)
    order = sorted(B, key=lambda z: (B[z], z))
    idx = {z: i + 1 for i, z in enumerate(order)}
    P = set(order)
    cnf = CNF(len(order))
    var = lambda z: idx[z]
    add_id(G, cnf, var, local_conditions_patch(G, P))
    cents = [c for c in order if all(z in P for z in G.ball(c, 2))]
    if mode == "share":
        add_share_tight(G, cnf, var, cents)
    elif mode == "dc":
        add_dc_tight(G, cnf, var, cents, PAT)
    cnf.dedupe()
    return cnf, order, len(cents)

# ---------------------------------------------------------------- checks of a torus code (internal)
def torus_code_check(T, code):
    """code: set of torus indices.  Returns (is_idcode, density)."""
    G = T.G
    inC = lambda z: T.red(z) in code
    for i in range(T.n):
        for D in id_conditions_around(G, T.rep(i)):
            if not any(inC(z) for z in D):
                return False, Fraction(len(code), T.n)
    return True, Fraction(len(code), T.n)

def torus_shares(T, code):
    G = T.G
    inC = lambda z: T.red(z) in code
    sh = {}
    for i in code:
        c = T.rep(i)
        sh[i] = sum(Fraction(1, sum(1 for u in G.closed(v) if inC(u))) for v in G.closed(c))
    return sh

def torus_charges(T, SQ, code):
    G = T.G
    inC = lambda z: T.red(z) in code
    return [dc_final(G, SQ, inC, T.rep(i)) for i in range(T.n)]
