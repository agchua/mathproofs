"""cr2_i_graph.py -- periodic graphs for the idcode track of the cr2 session.

A periodic graph has vertices (t1, t2, k): (t1, t2) in Z^2 is a translation cell, k in range(m) a vertex type.
adj[k] lists (d1, d2, k2): vertex (t1, t2, k) is adjacent to (t1+d1, t2+d2, k2).  Every translation
(t1, t2) -> (t1+s1, t2+s2) is an automorphism.  Balls, closed neighbourhoods and symmetric differences are
always computed in this INFINITE graph; a torus (quotient by a sublattice L of Z^2 in Hermite normal form
L = <(a,0),(b,c)>, 0 <= b < a) only projects vertices afterwards (Torus.red).

Graphs: 4.6.12 and 3.4.6.4 from the group G = Z^2 x| D6 of the brief; snub square 3^2.4.3.4 on Z^2;
validation graphs triangular 3^6, kagome 3.6.3.6, truncated square 4.8.8, square 4^4.
"""
import math, itertools
from collections import deque

# ---------------------------------------------------------------- the group G = Z^2 x| D6
def mm(a, b):
    return ((a[0][0]*b[0][0] + a[0][1]*b[1][0], a[0][0]*b[0][1] + a[0][1]*b[1][1]),
            (a[1][0]*b[0][0] + a[1][1]*b[1][0], a[1][0]*b[0][1] + a[1][1]*b[1][1]))

def mv(a, t):
    return (a[0][0]*t[0] + a[0][1]*t[1], a[1][0]*t[0] + a[1][1]*t[1])

I2 = ((1, 0), (0, 1))
RHO = ((0, -1), (1, 1))      # rho(i,j) = (-j, i+j)
MU = ((1, 1), (0, -1))       # mu(i,j)  = (i+j, -j)

def d6_elements():
    els = [I2]
    frontier = [I2]
    while frontier:
        new = []
        for h in frontier:
            for g in (RHO, MU):
                x = mm(h, g)
                if x not in els:
                    els.append(x); new.append(x)
        frontier = new
    return els

D6 = d6_elements()
D6IDX = {h: i for i, h in enumerate(D6)}

def gmul(x, y):
    (t, h), (s, k) = x, y
    u = mv(h, s)
    return ((t[0] + u[0], t[1] + u[1]), mm(h, k))

GE = ((0, 0), I2)
RHO3 = mm(RHO, mm(RHO, RHO))
GA = ((0, 0), mm(RHO, MU))
GB = ((0, 0), MU)
GC = ((1, 0), mm(RHO3, MU))

SQ3 = math.sqrt(3.0)
def lat2cart(p):           # hexagonal basis e1 = (1,0), e2 = (1/2, sqrt3/2)
    return (p[0] + 0.5*p[1], 0.5*SQ3*p[1])
def cart2lat(q):
    j = 2.0*q[1]/SQ3
    return (q[0] - 0.5*j, j)

def gact(g, p):            # (t,h).p = t + h p, p in lattice coordinates (reals)
    (t, h) = g
    return (t[0] + h[0][0]*p[0] + h[0][1]*p[1], t[1] + h[1][0]*p[0] + h[1][1]*p[1])

def incenter_p0():
    O, P, Q = (0.0, 0.0), (0.5, 0.0), (0.5, 0.5/SQ3)   # fundamental triangle of p6m (mirrors B, C3, A)
    a = math.dist(P, Q); b = math.dist(O, Q); c = math.dist(O, P)
    s = a + b + c
    return ((a*O[0] + b*P[0] + c*Q[0])/s, (a*O[1] + b*P[1] + c*Q[1])/s)

# ---------------------------------------------------------------- periodic graph
class PGraph:
    def __init__(self, name, m, adj, coord=None, info=None):
        self.name, self.m, self.adj = name, m, adj
        self._coord = coord          # (t1,t2,k) -> Cartesian point, for face checks
        self.info = info or {}
    def nbrs(self, v):
        t1, t2, k = v
        return [(t1 + d1, t2 + d2, k2) for (d1, d2, k2) in self.adj[k]]
    def closed(self, v):
        return [v] + self.nbrs(v)
    def ball(self, v, R):
        dist = {v: 0}
        q = deque([v])
        while q:
            x = q.popleft()
            if dist[x] == R:
                continue
            for y in self.nbrs(x):
                if y not in dist:
                    dist[y] = dist[x] + 1
                    q.append(y)
        return dist
    def coord(self, v):
        return self._coord(v)
    def degree(self):
        return max(len(a) for a in self.adj)

def hnf_list(h):
    return [(a, b, h // a) for a in range(1, h + 1) if h % a == 0 for b in range(a)]

def hnf_of(u, v):
    """HNF (a,b,c) of the lattice {m u + n v} (u, v integer vectors, linearly independent)."""
    (x1, y1), (x2, y2) = u, v
    while y2 != 0:
        q = y1 // y2
        x1, y1, x2, y2 = x2, y2, x1 - q*x2, y1 - q*y2
    if y1 < 0:
        x1, y1 = -x1, -y1
    a = abs(x2)
    return (a, x1 % a, y1)

def hnf_classes(h):
    """HNF lattices of index h up to the point group D6 (for 4.6.12 and 3.4.6.4 the left multiplication by
    (0,g) maps an L-periodic code to a gL-periodic one).  Returns {representative: class size}."""
    cls = {}
    for (a, b, c) in hnf_list(h):
        can = min(hnf_of(mv(g, (a, 0)), mv(g, (b, c))) for g in D6)
        cls[can] = cls.get(can, 0) + 1
    return cls

class Torus:
    """Quotient of a periodic graph by L = <(a,0),(b,c)> (translation coordinates). Vertices 0..n-1."""
    def __init__(self, G, a, b, c):
        assert a >= 1 and c >= 1 and 0 <= b < a
        self.G, self.a, self.b, self.c = G, a, b, c
        self.n = a*c*G.m
    def red(self, v):
        t1, t2, k = v
        q = t2 // self.c
        t2r = t2 - q*self.c
        t1r = (t1 - q*self.b) % self.a
        return (t2r*self.a + t1r)*self.G.m + k
    def rep(self, i):
        m = self.G.m
        k = i % m; r = i // m
        return (r % self.a, r // self.a, k)
    def label(self):
        return "L=<(%d,0),(%d,%d)>" % (self.a, self.b, self.c)

# ---------------------------------------------------------------- the graphs
def g4612():
    adj = []
    for h in D6:
        g = ((0, 0), h)
        row = []
        for X in (GA, GB, GC):            # neighbour order: A (bridge), B, C3
            y = gmul(g, X)
            row.append((y[0][0], y[0][1], D6IDX[y[1]]))
        adj.append(row)
    p0 = cart2lat(incenter_p0())
    def coord(v):
        return lat2cart(gact(((v[0], v[1]), D6[v[2]]), p0))
    def elem(v):
        return ((v[0], v[1]), D6[v[2]])
    return PGraph("4.6.12", 12, adj, coord, {"elem": elem, "config": (4, 6, 12)})

def _cosets_A():
    RM = mm(RHO, MU)
    reps, cos = [], {}
    for h in D6:
        key = frozenset((h, mm(h, RM)))
        if key not in cos:
            cos[key] = len(reps); reps.append(h)
    return reps, cos, RM

def g3464():
    reps, cos, RM = _cosets_A()
    def ctype(h):
        return cos[frozenset((h, mm(h, RM)))]
    X4 = (GB, gmul(GA, GB), GC, gmul(GA, GC))
    adj = []
    for h in reps:
        g = ((0, 0), h)
        row = []
        for X in X4:
            y = gmul(g, X)
            row.append((y[0][0], y[0][1], ctype(y[1])))
        adj.append(row)
    x1 = 0.5*SQ3/(SQ3 + 1.0)
    p1 = cart2lat((x1, x1/SQ3))           # on mirror A, equidistant from mirrors B and C3
    def coord(v):
        return lat2cart(gact(((v[0], v[1]), reps[v[2]]), p1))
    def elem(v):
        return ((v[0], v[1]), reps[v[2]])
    return PGraph("3.4.6.4", 6, adj, coord, {"elem": elem, "reps": reps, "ctype": ctype, "X4": X4,
                                              "config": (3, 4, 6, 4)})

def snub_diag(x, y):
    """Diagonal neighbours of (x,y) in the brief's snub square graph."""
    res = []
    for (i, j) in ((x, y), (x - 1, y), (x, y - 1), (x - 1, y - 1)):
        if (i + j) % 2 == 0:
            e = ((i, j), (i + 1, j + 1)) if j % 2 == 0 else ((i + 1, j), (i, j + 1))
            if e[0] == (x, y): res.append(e[1])
            elif e[1] == (x, y): res.append(e[0])
    return res

def gsnub():
    adj = []
    for k in range(4):
        px, py = k % 2, k // 2
        pts = [(px + 1, py), (px - 1, py), (px, py + 1), (px, py - 1)] + snub_diag(px, py)
        adj.append([(X // 2, Y // 2, (X % 2) + 2*(Y % 2)) for (X, Y) in pts])
    def coord(v):
        return (2*v[0] + v[2] % 2, 2*v[1] + v[2] // 2)
    def pt(v):
        return (2*v[0] + v[2] % 2, 2*v[1] + v[2] // 2)
    return PGraph("snub", 4, adj, coord, {"pt": pt, "config": (3, 3, 4, 3, 4)})

TRI_DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (-1, 1), (1, -1)]

def gtri():
    adj = [[(d[0], d[1], 0) for d in TRI_DIRS]]
    return PGraph("tri", 1, adj, lambda v: lat2cart((v[0], v[1])), {"config": (3,)*6})

KAG_OFF = [(1, 0), (0, 1), (1, 1)]
def gkagome():
    adj = []
    for (ox, oy) in KAG_OFF:
        row = []
        for (dx, dy) in TRI_DIRS:
            X, Y = ox + dx, oy + dy
            if X % 2 == 0 and Y % 2 == 0:
                continue
            row.append((X // 2, Y // 2, KAG_OFF.index((X % 2, Y % 2))))
        adj.append(row)
    def coord(v):
        o = KAG_OFF[v[2]]
        return lat2cart((2*v[0] + o[0], 2*v[1] + o[1]))
    return PGraph("kagome", 3, adj, coord, {"config": (3, 6, 3, 6)})

def g488():
    # types 0=E,1=N,2=W,3=S around a square-grid vertex; bridges E(x,y)-W(x+1,y), N(x,y)-S(x,y+1)
    bridge = {0: (1, 0, 2), 1: (0, 1, 3), 2: (-1, 0, 0), 3: (0, -1, 1)}
    adj = [[bridge[d], (0, 0, (d + 1) % 4), (0, 0, (d - 1) % 4)] for d in range(4)]
    off = {0: (0.25, 0.0), 1: (0.0, 0.25), 2: (-0.25, 0.0), 3: (0.0, -0.25)}
    def coord(v):
        o = off[v[2]]
        return (v[0] + o[0], v[1] + o[1])
    return PGraph("4.8.8", 4, adj, coord, {"config": (4, 8, 8)})

def gsquare():
    adj = [[(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)]]
    return PGraph("square", 1, adj, lambda v: (float(v[0]), float(v[1])), {"config": (4, 4, 4, 4)})

GRAPHS = {"4.6.12": g4612, "3.4.6.4": g3464, "snub": gsnub, "tri": gtri, "kagome": gkagome,
          "4.8.8": g488, "square": gsquare}

# ---------------------------------------------------------------- embedding helpers
def rotation(G, v):
    """Neighbours of v sorted counter-clockwise by angle in the geometric drawing."""
    p = G.coord(v)
    nb = G.nbrs(v)
    return sorted(nb, key=lambda w: math.atan2(G.coord(w)[1] - p[1], G.coord(w)[0] - p[0]))

def face_of(G, u, v, cap=40):
    """Face traced counter-clockwise starting with dart u->v (rule: next = predecessor of u at v)."""
    start = (u, v)
    size = 0
    while True:
        size += 1
        rot = rotation(G, v)
        i = rot.index(u)
        u, v = v, rot[(i - 1) % len(rot)]
        if (u, v) == start:
            return size
        if size > cap:
            return None

def vertex_config(G, v):
    rot = rotation(G, v)
    return tuple(face_of(G, v, w) for w in rot)

def canon_cyclic(seq):
    seq = list(seq)
    cands = []
    for s in (seq, seq[::-1]):
        for i in range(len(s)):
            cands.append(tuple(s[i:] + s[:i]))
    return min(cands)

def torus_euler(G, T):
    """V - E + F of the rotation system (geometric, per type) on the torus T."""
    rot = [rotation(G, (0, 0, k)) for k in range(G.m)]
    deg = [len(r) for r in rot]
    def rot_at(i):
        r = T.rep(i)
        return [(w[0] + r[0], w[1] + r[1], w[2]) for w in rot[r[2]]], r
    seen = set()
    F = 0
    sizes = []
    for i in range(T.n):
        for j in range(deg[i % G.m]):
            if (i, j) in seen:
                continue
            F += 1
            size = 0
            cur = (i, j)
            while cur not in seen:
                seen.add(cur)
                size += 1
                ui, uj = cur
                lst, ur = rot_at(ui)
                vl = lst[uj]                      # lifted neighbour
                vi = T.red(vl)
                vlst, vr = rot_at(vi)
                tau = (vl[0] - vr[0], vl[1] - vr[1])
                ushift = (ur[0] - tau[0], ur[1] - tau[1], ur[2])
                pos = vlst.index(ushift)
                cur = (vi, (pos - 1) % len(vlst))
            sizes.append(size)
    V = T.n
    E = sum(deg[i % G.m] for i in range(T.n)) // 2
    return V, E, F, sorted(set(sizes))
