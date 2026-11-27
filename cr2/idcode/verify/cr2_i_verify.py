"""cr2_i_verify.py -- independent checker of periodic identifying codes (cr2 idcode track).

Written separately from src\\ (imports nothing from it).  Adjacency is rebuilt from scratch:
  4.6.12, 3.4.6.4 : points g.p of the wallpaper group p6m = Z^2 x| <rho, mu> acting on the plane
                    (hexagonal basis), p = in-centre of the fundamental triangle (4.6.12) or the point of
                    mirror A equidistant from mirrors B and C3 (3.4.6.4); two points are adjacent iff their
                    Euclidean distance is the edge length (found as the smallest positive distance).
  4.8.8           : truncated square tiling with regular octagons, adjacency by Euclidean distance.
  tri, kagome     : hexagonal-basis lattice points (kagome: those not in 2Z^2), adjacency = norm 1.
  square          : Z^2, adjacency = distance 1.
  snub            : Z^2 with the diagonal rule of the brief (predicate is_edge below).
The witness gives the period lattice by two vectors and one codeword per orbit.  The checker enumerates
one fundamental domain, and for every vertex u in it checks I(u) != {} and I(u) != I(v) for every v with
d(u,v) <= 2, all in the infinite graph (I(.) as sets of lifted vertices).  Prints the exact density.

usage: cr2_i_verify.py witness.txt [witness2.txt ...]
"""
import sys, math, itertools
from fractions import Fraction

S3 = math.sqrt(3.0)

def hexcart(i, j):
    return (i + 0.5*j, 0.5*S3*j)

def read(path):
    g, per, cws = None, None, []
    for line in open(path):
        line = line.split("#")[0].strip()
        if not line:
            continue
        f = line.split()
        if f[0] == "graph":
            g = f[1]
        elif f[0] == "period":
            per = ((int(f[1]), int(f[2])), (int(f[3]), int(f[4])))
        elif f[0] == "cw":
            cws.append(tuple(f[1:]))
    return g, per, cws

class Space:
    """vertex = hashable lifted id; pos(v) -> Cartesian; nb(v) -> lifted neighbours; red(v) -> orbit id."""
    pass

def make_p6m(gname, per):
    rho = ((0, -1), (1, 1)); mu = ((1, 1), (0, -1))
    def mm(a, b):
        return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(2)) for j in range(2)) for i in range(2))
    D = [((1, 0), (0, 1))]
    changed = True
    while changed:
        changed = False
        for h in list(D):
            for g in (rho, mu):
                x = mm(h, g)
                if x not in D:
                    D.append(x); changed = True
    assert len(D) == 12
    if gname == "4.6.12":
        r = 1.0/(6.0 + 2.0*S3)                    # in-radius of the triangle (0,0),(1/2,0),(1/2,1/(2 sqrt3))
        pc = (0.5 - r, r)
        m = 12
    else:
        x1 = 0.5*S3/(S3 + 1.0)
        pc = (x1, x1/S3)
        m = 6
    pj = 2.0*pc[1]/S3
    pl = (pc[0] - 0.5*pj, pj)                     # the base point in lattice coordinates
    def pos(v):
        t1, t2, k = v
        h = D[k]
        return hexcart(t1 + h[0][0]*pl[0] + h[0][1]*pl[1], t2 + h[1][0]*pl[0] + h[1][1]*pl[1])
    B1 = hexcart(*per[0]); B2 = hexcart(*per[1])
    det = B1[0]*B2[1] - B1[1]*B2[0]
    def key(p):
        return (round(p[0], 6) + 0.0, round(p[1], 6) + 0.0)
    def redpt(p):
        a = (p[0]*B2[1] - p[1]*B2[0])/det
        b = (B1[0]*p[1] - B1[1]*p[0])/det
        fa = math.floor(a + 1e-7); fb = math.floor(b + 1e-7)
        return key((p[0] - fa*B1[0] - fb*B2[0], p[1] - fa*B1[1] - fb*B2[1]))
    cache = {}
    def cands(v):
        t1, t2, _ = v
        return [(t1 + d1, t2 + d2, k) for d1 in range(-2, 3) for d2 in range(-2, 3) for k in range(12)]
    # edge length = smallest positive distance from the base vertex
    base = (0, 0, 0)
    ds = sorted(set(round(math.dist(pos(base), pos(w)), 9) for w in cands(base)) - {0.0})
    elen = ds[0]
    def ident(v):                                  # lifted vertex id = rounded point
        return key(pos(v))
    def nb(v):
        kv = ident(v)
        if kv in cache:
            return cache[kv]
        p = pos(v)
        out = {}
        for w in cands(v):
            d = math.dist(p, pos(w))
            if abs(d - elen) < 1e-7:
                out[ident(w)] = w
        cache[kv] = list(out.values())
        return cache[kv]
    # fundamental domain
    lo1 = min(0, per[0][0], per[1][0], per[0][0] + per[1][0]) - 1
    hi1 = max(0, per[0][0], per[1][0], per[0][0] + per[1][0]) + 1
    lo2 = min(0, per[0][1], per[1][1], per[0][1] + per[1][1]) - 1
    hi2 = max(0, per[0][1], per[1][1], per[0][1] + per[1][1]) + 1
    fd = {}
    for t1 in range(lo1, hi1 + 1):
        for t2 in range(lo2, hi2 + 1):
            for k in range(12):
                v = (t1, t2, k)
                fd.setdefault(redpt(pos(v)), v)
    nper = abs(per[0][0]*per[1][1] - per[0][1]*per[1][0])*m
    S = Space()
    S.fd = list(fd.values()); S.nper = nper; S.elen = elen
    S.ident = ident; S.nb = nb; S.red = lambda v: redpt(pos(v))
    def cwvert(c):
        t1, t2, a, b, cc, d = map(int, c)
        return (t1, t2, D.index(((a, b), (cc, d))))
    S.cwvert = cwvert
    return S

def make_int(gname, per):
    """Integer-coordinate graphs: square, tri, kagome, snub, 4.8.8 (vertex = tuple, lattice exact)."""
    (a1, a2), (b1, b2) = per
    det = a1*b2 - a2*b1
    assert det != 0
    def redt(x, y):
        al = Fraction(x*b2 - y*b1, det); be = Fraction(a1*y - a2*x, det)
        fa, fb = math.floor(al), math.floor(be)
        return (x - fa*a1 - fb*b1, y - fa*a2 - fb*b2)
    S = Space()
    if gname == "square":
        def isv(x, y): return True
        def adj(p, q): return (p[0] - q[0])**2 + (p[1] - q[1])**2 == 1
        m = 1
    elif gname in ("tri", "kagome"):
        if gname == "tri":
            def isv(x, y): return True
            m = 1
        else:
            def isv(x, y): return not (x % 2 == 0 and y % 2 == 0)
            m = 3
        def adj(p, q):
            dx, dy = q[0] - p[0], q[1] - p[1]
            return dx*dx + dx*dy + dy*dy == 1
    elif gname == "snub":
        def isv(x, y): return True
        def adj(p, q):
            dx, dy = q[0] - p[0], q[1] - p[1]
            if abs(dx) + abs(dy) == 1:
                return True
            if abs(dx) == 1 and abs(dy) == 1:
                i, j = min(p[0], q[0]), min(p[1], q[1])
                if (i + j) % 2:
                    return False
                return dx == dy if j % 2 == 0 else dx == -dy
            return False
        m = None
    if gname != "4.8.8":
        def nb(v):
            return [(v[0] + dx, v[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                    if (dx, dy) != (0, 0) and isv(v[0] + dx, v[1] + dy) and adj(v, (v[0] + dx, v[1] + dy))]
        def red(v):
            return redt(v[0], v[1])
        lo1 = min(0, a1, b1, a1 + b1); hi1 = max(0, a1, b1, a1 + b1)
        lo2 = min(0, a2, b2, a2 + b2); hi2 = max(0, a2, b2, a2 + b2)
        fd = {}
        for x in range(lo1 - 1, hi1 + 2):
            for y in range(lo2 - 1, hi2 + 2):
                if isv(x, y):
                    fd.setdefault(red((x, y)), (x, y))
        S.cwvert = lambda c: (int(c[0]), int(c[1]))
        S.ident = lambda v: v
    else:
        eps = 1.0/(2.0 + math.sqrt(2.0))
        ang = {"E": 0.0, "N": 0.5*math.pi, "W": math.pi, "S": 1.5*math.pi}
        def pos(v):
            return (v[0] + eps*math.cos(ang[v[2]]), v[1] + eps*math.sin(ang[v[2]]))
        elen = eps*math.sqrt(2.0)
        def nb(v):
            p = pos(v)
            return [(v[0] + dx, v[1] + dy, d) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for d in "ENWS"
                    if abs(math.dist(p, pos((v[0] + dx, v[1] + dy, d))) - elen) < 1e-9]
        def red(v):
            return redt(v[0], v[1]) + (v[2],)
        lo1 = min(0, a1, b1, a1 + b1); hi1 = max(0, a1, b1, a1 + b1)
        lo2 = min(0, a2, b2, a2 + b2); hi2 = max(0, a2, b2, a2 + b2)
        fd = {}
        for x in range(lo1 - 1, hi1 + 2):
            for y in range(lo2 - 1, hi2 + 2):
                for d in "ENWS":
                    fd.setdefault(red((x, y, d)), (x, y, d))
        S.cwvert = lambda c: (int(c[0]), int(c[1]), c[2])
        S.ident = lambda v: v
        m = 4
    S.nb = nb; S.red = red; S.fd = list(fd.values())
    S.nper = len(S.fd)
    if m is not None:
        assert S.nper == abs(det)*(m if gname != "kagome" else 3)//(4 if gname == "kagome" else 1), (S.nper, det)
    return S

def check(path, drop=None):
    g, per, cws = read(path)
    if drop is not None:
        cws = cws[:drop] + cws[drop + 1:]
    S = make_p6m(g, per) if g in ("4.6.12", "3.4.6.4") else make_int(g, per)
    assert len(S.fd) == S.nper, ("fundamental domain size", len(S.fd), S.nper)
    deg = {len(S.nb(v)) for v in S.fd}
    code = set()
    for c in cws:
        r = S.red(S.cwvert(c))
        if r in code:
            return "FAIL %s: two codewords in one orbit" % path
        code.add(r)
    inC = lambda v: S.red(v) in code
    def I(v):
        return frozenset(S.ident(w) for w in [v] + S.nb(v) if inC(w))
    bad = 0
    npairs = 0
    for u in S.fd:
        Iu = I(u)
        if not Iu:
            bad += 1
            continue
        seen = {S.ident(u)}
        for w in S.nb(u):
            for v in [w] + S.nb(w):
                if S.ident(v) in seen:
                    continue
                seen.add(S.ident(v))
                npairs += 1
                if I(v) == Iu:
                    bad += 1
    dens = Fraction(len(code), S.nper)
    status = "VALID" if bad == 0 else "INVALID (%d violated conditions)" % bad
    return "%s %s: graph %s, period %s, degrees %s, %d vertex orbits, %d codeword orbits, %d pairs checked, density %s" % (
        status, path.split("\\")[-1], g, per, sorted(deg), S.nper, len(code), npairs, dens)

if __name__ == "__main__":
    args = sys.argv[1:]
    mutate = "--mutate" in args
    for p in [a for a in args if a != "--mutate"]:
        print(check(p))
        if mutate:                     # self-test: drop each codeword orbit in turn
            k = len(read(p)[2])
            inval = sum(1 for d in range(k) if check(p, d).startswith("INVALID"))
            print("  mutation test: %d of %d single-orbit deletions reported INVALID" % (inval, k))
