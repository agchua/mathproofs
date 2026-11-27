#!/usr/bin/env python3
r"""cr2_i_indep4612.py -- independent checker for a periodic identifying code on the 4.6.12 tiling
(the truncated trihexagonal tiling: every vertex has degree 3 and lies on a square, a hexagon and a
12-gon).  Standard library only.  cr2 idcode track, verification step.

INDEPENDENCE
  Nothing is imported from cr2_i_verify.py or from src\.  Of cr2_i_verify.py only its header (lines 1-25)
  and the function make_p6m were read, to learn how the witness lines map to points of the plane:
    hexcart(i, j) = (i + j/2, j*sqrt3/2)       (the witness's "natural coordinates": unit triangular lattice)
    'period p1x p1y p2x p2y'  ->  period vectors hexcart(p1x, p1y) and hexcart(p2x, p2y)
    'cw t1 t2 a b c d'        ->  the point hexcart(t1 + a*pl0 + b*pl1, t2 + c*pl0 + d*pl1), where (pl0, pl1)
                                  are the lattice coordinates of pc = (1/2 - r, r), r = 1/(6 + 2 sqrt3), the
                                  in-centre of the triangle (0,0), (1/2,0), (1/2, 1/(2 sqrt3)).
                                  Exactly: pl = (1/3, (sqrt3 - 1)/6); the edge length is 2r = (3 - sqrt3)/6.
  Everything else is built here.  In particular the tiling is NOT built as an orbit of the group p6m: it
  is the vertex set of regular 12-gons of side 1 centred on a triangular lattice of spacing 3 + sqrt3, and
  it is then checked to be the 4.6.12 tiling (degree 3, corner angles 90/120/150 degrees, and the faces
  traced around every vertex: one square, one hexagon, one 12-gon, all with equal corner angles).

FRAME
  The natural coordinates multiplied by 3 + sqrt3, so that the edge length is 1:
    12-gon centres   m*A1 + n*A2,   A1 = (3 + sqrt3, 0),   A2 = ((3 + sqrt3)/2, (3 + 3 sqrt3)/2)
    12-gon vertices  centre + w_k,  w_0 = (1 + sqrt3/2, 1/2),  w_k = w_0 turned by 30k degrees.

ARITHMETIC
  Exact.  Numbers are a + b*sqrt3 with rational a, b (class Q3).  All vertex coordinates lie in
  (1/2)Z[sqrt3]; the hot loops use the integer pair (2a, 2b).  The sign of a + b*sqrt3 is decided exactly
  (compare a^2 with 3b^2).  Floats are used only (1) to sort points into a grid of 2 x 2 squares when looking
  for close pairs: a pair at distance <= 1.9 always lies in the same or neighbouring squares, rounding
  included, so nothing at the minimum distance (1) can be missed; and (2) as the first guess of exact
  floor computations, which are then corrected exactly.  No decision depends on a float.

WHAT IS CHECKED (any failure -> INVALID, with the first failure)
  (a,c) the window graph: vertices distinct; edges = the pairs at the minimum distance (exactly 1); every
        vertex at least one cell ring inside the window has degree 3 and corner angles {90,120,150}; at every
        vertex two rings inside, the faces traced in its three corners are a square, a hexagon, a 12-gon.
  (d)   the period vectors are translations of the tiling; every cw point is a vertex; the cw orbits under
        the period lattice L are distinct; the code is expanded over the window by explicit translations
        (and compared with the set obtained by reducing every window vertex modulo L).
  (e)   in the half-open parallelogram {O + s*B1 + t*B2 : 0 <= s, t < 1}, for two origins O: the number of
        vertices (must be 12 * index of L) and of codewords; the density must equal the claimed one.
  (f)   for every vertex v of the checked region (default: the 3 x 3 block of translates of that
        parallelogram = 9 fundamental domains), N[v] cap C != {} and N[u] cap C != N[v] cap C for every u at
        graph distance 1 or 2; every vertex within distance 2 of the region (in fact a margin of several
        edges, printed) has its whole neighbourhood inside the window.
  Closed neighbourhoods of vertices at distance >= 3 are disjoint, so with periodicity this proves that C
  is an identifying code of the whole infinite tiling.

NEGATIVE CONTROLS
  --drop K      drop the K-th cw orbit (1-based, file order)                  -> must print INVALID
  --move K      move the K-th cw orbit to a neighbouring non-codeword vertex  -> must print INVALID
  --scan-drops  drop each orbit in turn and report how many codes stay identifying

OUTPUT
  The unmodified check of a source witness that comes out VALID writes <witness>_cartesian.txt next to it
  (self-describing, exact Cartesian coordinates) and re-reads it.  --cartesian-in runs the whole check
  from such a Cartesian file instead.

usage:  cr2_i_indep4612.py WITNESS.txt [--drop K | --move K | --scan-drops] [--region block|domain]
        cr2_i_indep4612.py CARTESIAN.txt --cartesian-in
"""
import argparse
import math
import os
import re
import sys
import time
from decimal import Decimal, getcontext
from fractions import Fraction as F
from functools import cmp_to_key

getcontext().prec = 60
SQ3F = math.sqrt(3.0)
SQ3D = Decimal(3).sqrt()
HALF = F(1, 2)


class Fatal(Exception):
    pass


# ============================================================================== exact numbers a + b*sqrt3

def sgn3(a, b):
    """Exact sign of a + b*sqrt(3) for rational a, b (int or Fraction)."""
    if a >= 0 and b >= 0:
        return 0 if (a == 0 and b == 0) else 1
    if a <= 0 and b <= 0:
        return -1
    if a > 0:                                   # a > 0 > b: compare a with |b|*sqrt3 (never equal)
        return 1 if a * a > 3 * b * b else -1
    return 1 if 3 * b * b > a * a else -1      # a < 0 < b


def fstr(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


class Q3(object):
    """The number a + b*sqrt(3) with a, b Fractions."""
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = a if isinstance(a, F) else F(a)
        self.b = b if isinstance(b, F) else F(b)

    @staticmethod
    def of(x):
        return x if isinstance(x, Q3) else Q3(x)

    def __add__(self, o):
        o = Q3.of(o)
        return Q3(self.a + o.a, self.b + o.b)
    __radd__ = __add__

    def __sub__(self, o):
        o = Q3.of(o)
        return Q3(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return Q3.of(o) - self

    def __neg__(self):
        return Q3(-self.a, -self.b)

    def __mul__(self, o):
        o = Q3.of(o)
        return Q3(self.a * o.a + 3 * self.b * o.b, self.a * o.b + self.b * o.a)
    __rmul__ = __mul__

    def __truediv__(self, o):
        o = Q3.of(o)
        n = o.a * o.a - 3 * o.b * o.b              # nonzero unless o == 0, since sqrt3 is irrational
        if n == 0:
            raise ZeroDivisionError("Q3 division by zero")
        return self * Q3(o.a / n, -o.b / n)

    def sign(self):
        return sgn3(self.a, self.b)

    def __eq__(self, o):
        if not isinstance(o, (Q3, int, F)):
            return NotImplemented
        o = Q3.of(o)
        return self.a == o.a and self.b == o.b

    def __ne__(self, o):
        r = self.__eq__(o)
        return r if r is NotImplemented else not r

    def __hash__(self):
        return hash((self.a, self.b))

    def __lt__(self, o):
        return (self - o).sign() < 0

    def __le__(self, o):
        return (self - o).sign() <= 0

    def __gt__(self, o):
        return (self - o).sign() > 0

    def __ge__(self, o):
        return (self - o).sign() >= 0

    def __float__(self):
        return float(self.a) + float(self.b) * SQ3F

    def floor(self):
        n = math.floor(float(self))
        while Q3(n) > self:
            n -= 1
        while Q3(n + 1) <= self:
            n += 1
        return n

    def exact(self):
        return "%s%s%s*sqrt(3)" % (fstr(self.a), "+" if self.b >= 0 else "-", fstr(abs(self.b)))

    def dec(self, nd=12):
        v = (Decimal(self.a.numerator) / Decimal(self.a.denominator)
             + Decimal(self.b.numerator) / Decimal(self.b.denominator) * SQ3D)
        s = format(v, ".%df" % nd)
        return "0." + "0" * nd if s == "-0." + "0" * nd else s

    def __repr__(self):
        return self.exact()


Q3_RE = re.compile(r"^([+-]?\d+(?:/\d+)?)([+-])(\d+(?:/\d+)?)\*sqrt\(3\)$")


def q3_parse(s):
    m = Q3_RE.match(s)
    if not m:
        raise Fatal("input: %r is not of the form a+b*sqrt(3)" % s)
    b = F(m.group(3))
    return Q3(F(m.group(1)), b if m.group(2) == "+" else -b)


# points with Q3 coordinates
def qadd(p, q):
    return (p[0] + q[0], p[1] + q[1])


def qsub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def qmul(p, k):
    return (p[0] * k, p[1] * k)


def qcross(p, q):
    return p[0] * q[1] - p[1] * q[0]


def qdot(p, q):
    return p[0] * q[0] + p[1] * q[1]


def qstr(p):
    return "(%s, %s)" % (p[0].exact(), p[1].exact())


def qdec(p, nd=6):
    return "(%s, %s)" % (p[0].dec(nd), p[1].dec(nd))


# points with coordinates in (1/2)Z[sqrt3], stored as integers (2ax, 2bx, 2ay, 2by)
def to_int_pt(p):
    out = []
    for c in p:
        for r in (2 * c.a, 2 * c.b):
            if r.denominator != 1:
                return None
            out.append(r.numerator)
    return tuple(out)


def from_int_pt(P):
    return (Q3(F(P[0], 2), F(P[1], 2)), Q3(F(P[2], 2), F(P[3], 2)))


def iadd(P, Q):
    return (P[0] + Q[0], P[1] + Q[1], P[2] + Q[2], P[3] + Q[3])


def isub(P, Q):
    return (P[0] - Q[0], P[1] - Q[1], P[2] - Q[2], P[3] - Q[3])


def imul(P, k):
    return (P[0] * k, P[1] * k, P[2] * k, P[3] * k)


def icross(P, Q):
    """Px*Qy - Py*Qx as the integer pair (I, J) meaning (I + J*sqrt3)/4."""
    xp, xq, yp, yq = P
    Xp, Xq, Yp, Yq = Q
    return ((xp * Yp + 3 * xq * Yq) - (yp * Xp + 3 * yq * Xq),
            (xp * Yq + xq * Yp) - (yp * Xq + yq * Xp))


def idist2(P, Q):
    """|P - Q|^2 as the integer pair (A, B) meaning (A + B*sqrt3)/4."""
    a = Q[0] - P[0]
    b = Q[1] - P[1]
    c = Q[2] - P[2]
    d = Q[3] - P[3]
    return (a * a + 3 * b * b + c * c + 3 * d * d, 2 * (a * b + c * d))


def ifloat(P):
    return ((P[0] + P[1] * SQ3F) / 2.0, (P[2] + P[3] * SQ3F) / 2.0)


def d2str(AB):
    return Q3(F(AB[0], 4), F(AB[1], 4)).exact()


# ============================================================================== the tiling (own construction)

S3 = Q3(0, 1)
C30, S30 = Q3(0, HALF), Q3(HALF)                    # cos 30, sin 30


def rot30(p):
    x, y = p
    return (x * C30 - y * S30, x * S30 + y * C30)


A1 = (Q3(3, 1), Q3(0))                              # (3 + sqrt3, 0)
A2 = (Q3(F(3, 2), HALF), Q3(F(3, 2), F(3, 2)))      # (3 + sqrt3) * (1/2, sqrt3/2)
W = [(Q3(1, HALF), Q3(HALF))]                       # (1 + sqrt3/2, 1/2): the 12-gon vertex at 15 degrees
for _k in range(11):
    W.append(rot30(W[-1]))

UNIT = {}                                           # exact unit vector at 30k degrees -> k
_u = (Q3(1), Q3(0))
for _k in range(12):
    UNIT[to_int_pt(_u)] = _k
    _u = rot30(_u)


def construction_asserts():
    assert rot30(W[11]) == W[0]
    for k in range(12):
        assert qdot(W[k], W[k]) == Q3(2, 1)                 # circumradius^2 = 2 + sqrt3
        d = qsub(W[(k + 1) % 12], W[k])
        assert qdot(d, d) == Q3(1)                           # side 1
    assert rot30(rot30(A1)) == A2                            # A2 = A1 turned by 60 degrees
    apothem = (W[11][0] + W[0][0]) * HALF                    # centre -> midpoint of the edge facing A1
    assert apothem * 2 + 1 == A1[0]                          # neighbouring 12-gons are 1 apart (a unit square)


class Window(object):
    """The vertices of the 12-gons with centre m*A1 + n*A2, M0 <= m <= M1, N0 <= n <= N1."""

    def __init__(self, M0, M1, N0, N1):
        self.bounds = (M0, M1, N0, N1)
        self.pts, self.cell, self.index = [], [], {}
        for m in range(M0, M1 + 1):
            for n in range(N0, N1 + 1):
                c = qadd(qmul(A1, m), qmul(A2, n))
                for k in range(12):
                    P = to_int_pt(qadd(c, W[k]))
                    if P is None:
                        raise Fatal("tiling: a vertex is not in (1/2)Z[sqrt3]")
                    if P in self.index:
                        raise Fatal("tiling: two 12-gon vertices coincide at %s" % qstr(from_int_pt(P)))
                    self.index[P] = len(self.pts)
                    self.pts.append(P)
                    self.cell.append((m, n, k))
        # ring depth: how many rings of 12-gons lie between this vertex's 12-gon and the window edge.
        # A vertex of depth >= 1 has every vertex within distance 1.9 inside the window: such a vertex lies
        # on a 12-gon whose centre is within 2R + 1.9 < 5.8 of this one's (R = circumradius ~ 1.932), and
        # the only lattice points that close are the centre and its 6 neighbours (spacing 3 + sqrt3 ~ 4.73,
        # next shell sqrt3 (3 + sqrt3) ~ 8.2).  So depth >= 1 vertices have their full neighbourhood here.
        self.depth = [min(m - M0, M1 - m, n - N0, N1 - n) for (m, n, k) in self.cell]

    def desc(self, v):
        m, n, k = self.cell[v]
        p = from_int_pt(self.pts[v])
        return "%s ~ %s [12-gon (%d,%d) vertex %d]" % (qstr(p), qdec(p), m, n, k)


def find_edges(win):
    """Edges = the pairs of window vertices at the minimum distance."""
    H = 2.0
    grid = {}
    for i, P in enumerate(win.pts):
        x, y = ifloat(P)
        grid.setdefault((math.floor(x / H), math.floor(y / H)), []).append(i)
    dists = {}
    ncand = 0
    for (gx, gy), lst in grid.items():
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                other = grid.get((gx + dx, gy + dy))
                if not other:
                    continue
                for i in lst:
                    Pi = win.pts[i]
                    for j in other:
                        if j > i:
                            ncand += 1
                            dists.setdefault(idist2(Pi, win.pts[j]), []).append((i, j))
    vals = sorted(dists, key=cmp_to_key(lambda u, v: sgn3(u[0] - v[0], u[1] - v[1])))
    dmin, dnext = vals[0], vals[1]
    if sgn3(*dmin) <= 0:
        raise Fatal("tiling: coincident vertices")
    if sgn3(100 * dmin[0] - 1444, 100 * dmin[1]) >= 0:       # need min distance^2 < 1.9^2 = 3.61
        raise Fatal("tiling: smallest candidate distance is not below 1.9; the grid argument fails")
    adj = [[] for _ in win.pts]
    for (i, j) in dists[dmin]:
        adj[i].append(j)
        adj[j].append(i)
    return adj, dmin, dnext, ncand, len(dists[dmin])


def trace_face(order, v, w0, g):
    """Walk the face to the left of the directed edge v -> w0; every corner angle on the walk must be
    g (in units of 30 degrees).  Returns the number of vertices of the face, or None."""
    prev, x, size = v, w0, 0
    for _ in range(40):
        size += 1
        if x not in order:
            return None
        r = next(k for (k, w) in order[x] if w == prev)                    # direction x -> prev
        t, nxt = min(((r - k) % 12, w) for (k, w) in order[x] if w != prev)  # first edge clockwise
        if t != g:
            return None
        prev, x = x, nxt
        if prev == v and x == w0:
            return size
    return None


def check_tiling(win, adj):
    fig_fails, face_fails = [], []
    order = {}
    n_fig = n_face = 0
    for v in range(len(win.pts)):
        if win.depth[v] < 1:
            continue
        n_fig += 1
        if len(adj[v]) != 3:
            fig_fails.append("vertex %s has degree %d" % (win.desc(v), len(adj[v])))
            continue
        ds = []
        for w in adj[v]:
            k = UNIT.get(isub(win.pts[w], win.pts[v]))
            if k is None:
                break
            ds.append((k, w))
        if len(ds) < 3:
            fig_fails.append("an edge direction at %s is not a multiple of 30 degrees" % win.desc(v))
            continue
        ds.sort()
        gaps = sorted((ds[(i + 1) % 3][0] - ds[i][0]) % 12 for i in range(3))
        if gaps != [3, 4, 5]:
            fig_fails.append("corner angles at %s are %s degrees" % (win.desc(v), [30 * g for g in gaps]))
            continue
        order[v] = ds
    want = {3: 4, 4: 6, 5: 12}                  # corner angle (x 30 degrees) -> size of the regular polygon
    for v in range(len(win.pts)):
        if win.depth[v] < 2 or v not in order:
            continue
        n_face += 1
        ds = order[v]
        for i in range(3):
            g = (ds[(i + 1) % 3][0] - ds[i][0]) % 12
            size = trace_face(order, v, ds[i][1], g)
            if size != want[g]:
                face_fails.append("the face in the %d-degree corner at %s is not a regular %d-gon (got %s)"
                                  % (30 * g, win.desc(v), want[g], size))
    return fig_fails, face_fails, n_fig, n_face


# ============================================================================== witness convention (make_p6m)

SCALE = Q3(3, 1)                                    # natural coordinates * (3 + sqrt3) = this frame


def hexcart(i, j):
    i, j = Q3.of(i), Q3.of(j)
    return (i + j * HALF, j * Q3(0, HALF))


def natural_pl():
    r = Q3(1) / (Q3(6) + S3 * 2)                    # in-radius of (0,0), (1/2,0), (1/2, 1/(2 sqrt3))
    pc = (Q3(HALF) - r, r)                          # its in-centre, Cartesian natural coordinates
    pj = pc[1] * 2 / S3                             # Cartesian -> lattice coordinates
    pl = (pc[0] - pj * HALF, pj)
    assert pl == (Q3(F(1, 3)), Q3(F(-1, 6), F(1, 6)))       # (1/3, (sqrt3 - 1)/6)
    assert r * 2 * SCALE == Q3(1)                   # the edge length 2r becomes 1 in this frame
    return pl


def cw_point(cw, pl):
    t1, t2, a, b, c, d = cw
    L0 = Q3(t1) + pl[0] * a + pl[1] * b
    L1 = Q3(t2) + pl[0] * c + pl[1] * d
    return qmul(hexcart(L0, L1), SCALE)


def parse_witness(path):
    graph, period, cws, claim = None, None, [], None
    with open(path, encoding="utf-8") as f:
        for ln, line in enumerate(f, 1):
            s = line.strip()
            if not s:
                continue
            if s.startswith("#"):
                m = re.search(r"density claimed\s+(\d+)\s*/\s*(\d+)", s)
                if m:
                    claim = F(int(m.group(1)), int(m.group(2)))
                continue
            tok = s.split()
            if tok[0] == "graph" and len(tok) == 2:
                graph = tok[1]
            elif tok[0] == "period" and len(tok) == 5:
                period = tuple(int(t) for t in tok[1:])
            elif tok[0] == "cw" and len(tok) == 7:
                cws.append((ln, tuple(int(t) for t in tok[1:])))
            else:
                raise Fatal("input: cannot read line %d: %r" % (ln, s))
    if graph is None or period is None or not cws:
        raise Fatal("input: missing graph, period or cw lines")
    return graph, period, cws, claim


# ============================================================================== the period lattice

def lattice_coords(B):
    """(u, v) with B = u*A1 + v*A2, exact."""
    v = B[1] / A2[1]
    u = (B[0] - A2[0] * v) / A1[0]
    return u, v


def as_int(q):
    return q.a.numerator if (q.b == 0 and q.a.denominator == 1) else None


def reduce_q3(p, B1q, B2q):
    """The representative of p + L in the half-open parallelogram {s*B1 + t*B2 : 0 <= s, t < 1}."""
    det = qcross(B1q, B2q)
    fs = (qcross(p, B2q) / det).floor()
    ft = (qcross(B1q, p) / det).floor()
    return qsub(qsub(p, qmul(B1q, fs)), qmul(B2q, ft))


class IntLattice(object):
    """Exact floor coordinates with respect to L for integer-pair points."""

    def __init__(self, B1i, B2i):
        self.B1, self.B2 = B1i, B2i
        self.det = icross(B1i, B2i)
        self.sd = sgn3(*self.det)
        if self.sd == 0:
            raise Fatal("period: degenerate lattice")
        self.detf = self.det[0] + self.det[1] * SQ3F

    def _floor(self, c):
        I, J = c
        I0, J0 = self.det
        n = math.floor((I + J * SQ3F) / self.detf)
        while sgn3(I - n * I0, J - n * J0) * self.sd < 0:               # c/det < n
            n -= 1
        while sgn3(I - (n + 1) * I0, J - (n + 1) * J0) * self.sd >= 0:  # c/det >= n + 1
            n += 1
        return n

    def floors(self, P, O):
        """(floor s, floor t) for P - O = s*B1 + t*B2."""
        d = isub(P, O)
        return self._floor(icross(d, self.B2)), self._floor(icross(self.B1, d))

    def reduce(self, P, O):
        fs, ft = self.floors(P, O)
        return isub(isub(P, imul(self.B1, fs)), imul(self.B2, ft)), (fs, ft)


# ============================================================================== the check

class Ctx(object):
    pass


def margin_bfs(adj, depth, region, cap=30):
    """Largest d such that every vertex within graph distance d of the region has depth >= 1."""
    seen = set(region)
    frontier = list(region)
    for d in range(cap + 1):
        if any(depth[v] < 1 for v in frontier):
            return d - 1
        nxt = []
        for v in frontier:
            for w in adj[v]:
                if w not in seen:
                    seen.add(w)
                    nxt.append(w)
        frontier = nxt
    return cap


def setup(B1q, B2q, region_kind, say):
    """Everything that does not depend on the code."""
    ctx = Ctx()
    ctx.fails = []
    construction_asserts()
    ctx.B1q, ctx.B2q = B1q, B2q
    co = []
    for B in (B1q, B2q):
        u, v = lattice_coords(B)
        co.append((as_int(u), as_int(v)))
    if any(c is None for pair in co for c in pair):
        raise Fatal("period: the period vectors %s, %s are not translations of the tiling"
                    % (qstr(B1q), qstr(B2q)))
    (u1, v1), (u2, v2) = co
    index = abs(u1 * v2 - v1 * u2)
    if index == 0:
        raise Fatal("period: the period vectors are linearly dependent")
    ctx.co, ctx.index, ctx.nper = co, index, 12 * index
    ratio = qcross(B1q, B2q) / qcross(A1, A2)
    if ratio != Q3(index) and ratio != Q3(-index):
        raise Fatal("period: area ratio %s differs from the index %d" % (ratio.exact(), index))
    say("[period] B1 = %s ~ %s = %d*A1 + %d*A2" % (qstr(B1q), qdec(B1q), u1, v1))
    say("[period] B2 = %s ~ %s = %d*A1 + %d*A2" % (qstr(B2q), qdec(B2q), u2, v2))
    say("[period] L = Z*B1 + Z*B2 has index %d in Z*A1 + Z*A2 (exact area ratio %d), so a fundamental domain"
        " holds %d*12 = %d vertices" % (index, index, index, ctx.nper))

    # window: the cells met by the block {s*B1 + t*B2 : -1 <= s, t <= 2}, plus 4 rings of 12-gons
    cs = [(s * u1 + t * u2, s * v1 + t * v2) for s in (-1, 2) for t in (-1, 2)]
    M0, M1 = min(c[0] for c in cs) - 4, max(c[0] for c in cs) + 4
    N0, N1 = min(c[1] for c in cs) - 4, max(c[1] for c in cs) + 4
    t0 = time.time()
    win = Window(M0, M1, N0, N1)
    ctx.win = win
    nv = len(win.pts)
    say("[tiling] window: 12-gons m*A1 + n*A2, %d <= m <= %d, %d <= n <= %d: %d 12-gons, %d vertices, all distinct"
        % (M0, M1, N0, N1, (M1 - M0 + 1) * (N1 - N0 + 1), nv))
    adj, dmin, dnext, ncand, nedges = find_edges(win)
    ctx.adj = adj
    say("[tiling] %d candidate pairs; smallest distance^2 = %s (edge length 1), next distance^2 = %s; %d edges"
        % (ncand, d2str(dmin), d2str(dnext), nedges))
    if dmin != (4, 0):
        ctx.fails.append(("tiling", "the smallest distance^2 is %s, not 1" % d2str(dmin)))
    fig_fails, face_fails, n_fig, n_face = check_tiling(win, adj)
    ctx.fails.extend(("tiling", m) for m in fig_fails + face_fails)
    say("[tiling] %d vertices >= 1 ring inside the window: degree 3, corner angles 90/120/150: %s"
        % (n_fig, "all OK" if not fig_fails else "%d FAILURES" % len(fig_fails)))
    say("[tiling] %d vertices >= 2 rings inside: faces traced in the 90/120/150 corners are a regular square,"
        " hexagon, 12-gon: %s" % (n_face, "all OK" if not face_fails else "%d FAILURES" % len(face_fails)))
    say("[tiling] built and checked in %.1f s" % (time.time() - t0))

    B1i, B2i = to_int_pt(B1q), to_int_pt(B2q)
    lat = IntLattice(B1i, B2i)
    ctx.B1i, ctx.B2i, ctx.lat = B1i, B2i, lat
    O1 = (0, 0, 0, 0)
    O2 = (3, 1, 1, 2)                     # ((3 + sqrt3)/2, (1 + 2 sqrt3)/2): an arbitrary second origin
    ctx.O2 = from_int_pt(O2)
    ctx.key, ctx.fl1, ctx.fl2 = [], [], []
    for P in win.pts:
        R, fl = lat.reduce(P, O1)
        ctx.key.append(R)
        ctx.fl1.append(fl)
        ctx.fl2.append(lat.floors(P, O2))
    ctx.dom1 = [v for v in range(nv) if ctx.fl1[v] == (0, 0)]
    ctx.dom2 = [v for v in range(nv) if ctx.fl2[v] == (0, 0)]
    keys = set(ctx.key)
    bad = [K for K in keys if K not in win.index or ctx.fl1[win.index[K]] != (0, 0)]
    if bad or len(keys) != ctx.nper or len(ctx.dom1) != ctx.nper or len(ctx.dom2) != ctx.nper:
        raise Fatal("domain: the window does not contain a full fundamental domain (orbits %d, |D(O1)| = %d,"
                    " |D(O2)| = %d, expected %d)" % (len(keys), len(ctx.dom1), len(ctx.dom2), ctx.nper))
    say("[domain] D(O) = {O + s*B1 + t*B2 : 0 <= s,t < 1}: %d vertices for O1 = (0,0), %d for O2 = %s;"
        " the %d window vertices fall into %d orbits of L" % (len(ctx.dom1), len(ctx.dom2), qdec(ctx.O2, 4),
                                                             nv, len(keys)))

    if region_kind == "block":
        ctx.region = [v for v in range(nv) if -1 <= ctx.fl1[v][0] <= 1 and -1 <= ctx.fl1[v][1] <= 1]
        expect, ctx.rdesc = 9 * ctx.nper, "the 3x3 block {s*B1 + t*B2 : -1 <= s,t < 2} (9 fundamental domains)"
    else:
        ctx.region = list(ctx.dom1)
        expect, ctx.rdesc = ctx.nper, "D(O1) (one fundamental domain)"
    if len(ctx.region) != expect:
        raise Fatal("region: %d vertices, expected %d" % (len(ctx.region), expect))
    ctx.margin = margin_bfs(adj, win.depth, ctx.region)
    if ctx.margin < 3:
        raise Fatal("window too small: margin %d" % ctx.margin)
    say("[region] checked region = %s: %d vertices; all vertices within graph distance %d of it have their"
        " whole neighbourhood in the window" % (ctx.rdesc, len(ctx.region), ctx.margin))
    return ctx


def code_keys(ctx, reps, fails):
    """Map each orbit representative to its reduced vertex (the key of its orbit)."""
    keys = {}
    for rep in reps:
        label, p = rep[0], rep[1]
        R = to_int_pt(reduce_q3(p, ctx.B1q, ctx.B2q))
        if R is None or R not in ctx.win.index:
            fails.append(("code", "%s = %s ~ %s is not a vertex of the tiling" % (label, qstr(p), qdec(p))))
            continue
        if R in keys:
            fails.append(("code", "%s and %s lie in the same orbit of L" % (keys[R][0], label)))
            continue
        keys[R] = rep
    return keys


def expand_by_translation(ctx, keys):
    fs = [f[0] for f in ctx.fl1]
    ft = [f[1] for f in ctx.fl1]
    out = [False] * len(ctx.win.pts)
    for K in keys:
        for i in range(min(fs) - 1, max(fs) + 2):
            Pi = iadd(K, imul(ctx.B1i, i))
            for j in range(min(ft) - 1, max(ft) + 2):
                v = ctx.win.index.get(iadd(Pi, imul(ctx.B2i, j)))
                if v is not None:
                    out[v] = True
    return out


def identifying(ctx, is_code, region, stop_first=False):
    adj, depth = ctx.adj, ctx.win.depth
    memo = {}

    def I(x):
        r = memo.get(x)
        if r is None:
            if depth[x] < 1 or len(adj[x]) != 3:
                raise Fatal("window too small at %s" % ctx.win.desc(x))
            r = frozenset(y for y in [x] + adj[x] if is_code[y])
            memo[x] = r
        return r

    fails = []
    n1 = n2 = 0
    hist = {}
    for v in region:
        Iv = I(v)
        if not Iv:
            fails.append(("empty", v, None, 0))
            if stop_first:
                break
        N1 = adj[v]
        N2 = set()
        for w in N1:
            I(w)
            for z in adj[w]:
                if z != v and z not in N1:
                    N2.add(z)
        hist[len(N2)] = hist.get(len(N2), 0) + 1
        for d, us in ((1, list(N1)), (2, sorted(N2))):
            for u in us:
                if d == 1:
                    n1 += 1
                else:
                    n2 += 1
                if I(u) == Iv:
                    fails.append(("equal", v, u, d))
        if stop_first and fails:
            break
    return fails, n1, n2, hist, memo


def describe_id_fail(ctx, f, memo):
    kind, v, u, d = f
    win = ctx.win
    if kind == "empty":
        return "N[v] cap C is empty for v = %s" % win.desc(v)
    s = memo[v]
    cells = " ".join("(%d,%d,%d)" % win.cell[y] for y in sorted(s)) or "{}"
    return ("N[u] cap C = N[v] cap C = {%s} for v = %s and u = %s at distance %d"
            % (cells, win.desc(v), win.desc(u), d))


# ============================================================================== Cartesian witness

def write_cartesian(path, src, ctx, keys, ncode, stamp):
    (u1, v1), (u2, v2) = ctx.co
    nper = ctx.nper
    dens = F(ncode, nper)
    L = []
    add = L.append
    add("# %s -- Cartesian form of the identifying-code witness %s (cr2 idcode track)."
        % (os.path.basename(path), os.path.basename(src)))
    add("# Written on %s by verify\\cr2_i_indep4612.py, an independent checker; its verdict on the source: VALID."
        % stamp)
    add("#")
    add("# CLAIM")
    add("#   C (defined below) is an identifying code of the 4.6.12 tiling T (truncated trihexagonal tiling): for")
    add("#   every vertex v, N[v] cap C is nonempty, and N[u] cap C != N[v] cap C for all vertices u != v, where N[.]")
    add("#   is the closed neighbourhood.  C is periodic under the lattice L; the fundamental domain D below holds")
    add("#   %d vertices and %d codewords, so the density of C is %d/%d = %s."
        % (nper, ncode, ncode, nper, Q3(dens).dec(12)))
    add("#")
    add("# CONVENTIONS")
    add("#   Numbers are exact, written a+b*sqrt(3) with rational a and b; the decimals (12 digits) are rounded.")
    add("#   Edge length 1.  T is built from regular 12-gons of side 1: their centres are the points m*A1 + n*A2")
    add("#   (m, n integers) and their vertices are centre + w_k (k = 0..11), where w_0 = (1+sqrt(3)/2, 1/2) and w_k")
    add("#   is w_0 turned counter-clockwise by 30*k degrees (|w_k|^2 = 2+sqrt(3)).  Every vertex of T lies on exactly")
    add("#   one 12-gon, so V(T) = { m*A1 + n*A2 + w_k }.  Two vertices are adjacent iff their distance is 1, the")
    add("#   smallest distance between vertices; every vertex then has degree 3 and lies on one square, one regular")
    add("#   hexagon and one regular 12-gon (corner angles 90, 120, 150 degrees).")
    add("#   L = Z*B1 + Z*B2 with B1 = %d*A1 + %d*A2 and B2 = %d*A1 + %d*A2 (index %d in the lattice Z*A1 + Z*A2)."
        % (u1, v1, u2, v2, ctx.index))
    add("#   D = { s*B1 + t*B2 : 0 <= s < 1, 0 <= t < 1 }, a half-open fundamental parallelogram of L; it contains")
    add("#   %d*12 = %d vertices of T." % (ctx.index, nper))
    add("#   C = { c + i*B1 + j*B2 : c one of the %d codewords listed below, i and j integers }; the list is C cap D."
        % ncode)
    add("#   Codeword lines: id, exact x, exact y, decimal x, decimal y, then m n k with c = m*A1 + n*A2 + w_k, then")
    add("#   the line number of the cw entry of the source witness that lies in the same orbit of L.")
    add("#   Source convention: the 'natural coordinates' of %s (unit triangular lattice, edge length" % os.path.basename(src))
    add("#   (3-sqrt(3))/6) multiplied by 3+sqrt(3) give the coordinates used here.")
    add("#")
    add("# HOW TO CHECK WITHOUT OUR CODE")
    add("#   Build V(T) on a window of 12-gons containing D with a margin of a few edges, join the pairs at distance 1,")
    add("#   mark C by translating the listed codewords by L, and for every vertex v of D check that N[v] cap C is")
    add("#   nonempty and differs from N[u] cap C for every u at graph distance 1 or 2 (closed neighbourhoods of")
    add("#   vertices at distance >= 3 are disjoint, so no other pair needs a comparison).")
    add("#")
    add("graph 4.6.12")
    add("edge_length 1")
    add("density %d/%d" % (ncode, nper))
    add("vertices_per_domain %d" % nper)
    add("codewords_per_domain %d" % ncode)
    add("# vector name x_exact y_exact x_decimal y_decimal")
    for name, p in (("A1", A1), ("A2", A2), ("B1", ctx.B1q), ("B2", ctx.B2q)):
        add("vector %s %s %s %s %s" % (name, p[0].exact(), p[1].exact(), p[0].dec(12), p[1].dec(12)))
    add("# w k x_exact y_exact x_decimal y_decimal")
    for k in range(12):
        p = W[k]
        add("w %d %s %s %s %s" % (k, p[0].exact(), p[1].exact(), p[0].dec(12), p[1].dec(12)))
    add("# codeword id x_exact y_exact x_decimal y_decimal m n k source_line")
    for idx, (K, rep) in enumerate(keys.items(), 1):
        p = from_int_pt(K)
        m, n, k = ctx.win.cell[ctx.win.index[K]]
        add("codeword %d %s %s %s %s %d %d %d %d"
            % (idx, p[0].exact(), p[1].exact(), p[0].dec(12), p[1].dec(12), m, n, k, rep[2]))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")


def parse_cartesian(path):
    vec, wk, reps, claim, meta = {}, {}, [], None, {}
    with open(path, encoding="utf-8") as f:
        for ln, line in enumerate(f, 1):
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            tok = s.split()
            if tok[0] == "vector" and len(tok) == 6:
                vec[tok[1]] = (q3_parse(tok[2]), q3_parse(tok[3]))
            elif tok[0] == "w" and len(tok) == 6:
                wk[int(tok[1])] = (q3_parse(tok[2]), q3_parse(tok[3]))
            elif tok[0] == "codeword" and len(tok) == 10:
                reps.append(("codeword %s (line %d)" % (tok[1], ln), (q3_parse(tok[2]), q3_parse(tok[3])), ln))
            elif tok[0] == "density" and len(tok) == 2:
                claim = F(tok[1])
            else:
                meta[tok[0]] = tok[1:]
    if vec.get("A1") != A1 or vec.get("A2") != A2 or [wk.get(k) for k in range(12)] != W:
        raise Fatal("input: the Cartesian witness describes a frame different from this script's")
    if meta.get("graph") != ["4.6.12"] or meta.get("edge_length") != ["1"]:
        raise Fatal("input: the Cartesian witness is not for 4.6.12 with edge length 1")
    if "B1" not in vec or "B2" not in vec or not reps:
        raise Fatal("input: missing B1, B2 or codewords")
    return vec["B1"], vec["B2"], reps, claim


# ============================================================================== main

def main(argv=None):
    ap = argparse.ArgumentParser(description="independent 4.6.12 identifying-code checker (cr2 idcode)")
    ap.add_argument("witness")
    ap.add_argument("--cartesian-in", action="store_true", help="the input is a Cartesian witness of this script")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--drop", type=int, metavar="K", help="negative control: drop the K-th orbit (1-based)")
    g.add_argument("--move", type=int, metavar="K", help="negative control: move the K-th orbit to a neighbour")
    g.add_argument("--scan-drops", action="store_true", help="negative control: drop each orbit in turn")
    ap.add_argument("--region", choices=("block", "domain"), default="block")
    ap.add_argument("--out", default=None, help="Cartesian witness path (default <witness>_cartesian.txt)")
    ap.add_argument("--no-write", action="store_true")
    args = ap.parse_args(argv)
    say = print
    t0 = time.time()
    say("cr2_i_indep4612: independent check of %s" % args.witness)
    try:
        if args.cartesian_in:
            B1q, B2q, reps, claim = parse_cartesian(args.witness)
            say("[input] Cartesian witness: %d codewords, claimed density %s" % (len(reps), claim))
        else:
            graph, period, cws, claim = parse_witness(args.witness)
            if graph != "4.6.12":
                raise Fatal("input: graph %r is not 4.6.12" % graph)
            pl = natural_pl()
            B1q = qmul(hexcart(period[0], period[1]), SCALE)
            B2q = qmul(hexcart(period[2], period[3]), SCALE)
            reps = [("cw line %d [%s]" % (ln, " ".join(map(str, cw))), cw_point(cw, pl), ln) for ln, cw in cws]
            say("[input] graph 4.6.12, period %s, %d cw lines, claimed density %s"
                % (" ".join(map(str, period)), len(cws), claim))
            say("[input] convention from make_p6m: pl = (%s, %s); this frame = natural coordinates * (3+sqrt3)"
                % (pl[0].exact(), pl[1].exact()))
            for rep in reps[:2]:
                say("[input]   %s -> %s" % (rep[0], qstr(rep[1])))
        ctx = setup(B1q, B2q, args.region, say)
        fails = list(ctx.fails)

        if args.drop is not None:
            K = args.drop
            if not 1 <= K <= len(reps):
                raise Fatal("--drop K needs 1 <= K <= %d" % len(reps))
            say("NEGATIVE CONTROL: dropping orbit %d of %d, %s" % (K, len(reps), reps[K - 1][0]))
            reps = reps[:K - 1] + reps[K:]
        if args.move is not None:
            K = args.move
            if not 1 <= K <= len(reps):
                raise Fatal("--move K needs 1 <= K <= %d" % len(reps))
            R = to_int_pt(reduce_q3(reps[K - 1][1], ctx.B1q, ctx.B2q))
            if R is None or R not in ctx.win.index:
                raise Fatal("--move: orbit %d is not a vertex" % K)
            v0 = ctx.win.index[R]
            others = set(to_int_pt(reduce_q3(r[1], ctx.B1q, ctx.B2q)) for i, r in enumerate(reps) if i != K - 1)
            cand = [w for w in sorted(ctx.adj[v0]) if ctx.key[w] not in others]
            if not cand:
                raise Fatal("--move: every neighbour of orbit %d is a codeword" % K)
            w = cand[0]
            say("NEGATIVE CONTROL: moving orbit %d, %s, from %s to its neighbour %s"
                % (K, reps[K - 1][0], ctx.win.desc(v0), ctx.win.desc(w)))
            reps = reps[:K - 1] + [("moved " + reps[K - 1][0], from_int_pt(ctx.win.pts[w]), reps[K - 1][2])] + reps[K:]

        keys = code_keys(ctx, reps, fails)
        say("[code] %d orbit representatives; %d are vertices of the tiling in distinct orbits of L"
            % (len(reps), len(keys)))

        if args.scan_drops:
            if fails:
                raise Fatal("scan: the code itself has failures: %s" % fails[0][1])
            say("NEGATIVE CONTROL (scan): dropping each of the %d orbits in turn; region D(O1), %d vertices"
                % (len(keys), len(ctx.dom1)))
            still = []
            for i, R in enumerate(keys, 1):
                ks = set(keys)
                ks.discard(R)
                is_code = [k in ks for k in ctx.key]
                fl, _, _, _, _ = identifying(ctx, is_code, ctx.dom1, stop_first=True)
                if not fl:
                    still.append((i, keys[R][0]))
            say("[scan] %d of %d single-orbit drops give a code that is NOT identifying (INVALID)"
                % (len(keys) - len(still), len(keys)))
            if still:
                say("[scan] drops that stay identifying (a better code, density %d/%d): %s"
                    % (len(keys) - 1, ctx.nper, "; ".join("%d: %s" % s for s in still)))
            else:
                say("[scan] so every codeword orbit is needed: the code is minimal under L")
            say("time %.1f s" % (time.time() - t0))
            return 0

        is_code = [k in keys for k in ctx.key]
        is_code_t = expand_by_translation(ctx, keys)
        if is_code_t != is_code:
            fails.append(("code", "the expansion by translations differs from the set of vertices in code orbits"))
        say("[code] expanded over the window by translations: %d codewords among %d vertices; equal to the set of"
            " window vertices whose orbit is a code orbit: %s"
            % (sum(is_code_t), len(is_code_t), "yes" if is_code_t == is_code else "NO"))
        c1 = sum(1 for v in ctx.dom1 if is_code_t[v])
        c2 = sum(1 for v in ctx.dom2 if is_code_t[v])
        dens = F(c1, len(ctx.dom1))
        say("[density] codewords in D(O1): %d of %d vertices; in D(O2): %d of %d"
            % (c1, len(ctx.dom1), c2, len(ctx.dom2)))
        if c1 != c2 or c1 != len(keys):
            fails.append(("density", "codeword counts disagree: D(O1) %d, D(O2) %d, orbits %d" % (c1, c2, len(keys))))
        if claim is not None and dens != claim:
            fails.append(("density", "density %d/%d = %s differs from the claimed %s" % (c1, ctx.nper, dens, claim)))
        say("[density] density = %d/%d = %s (claimed: %s)%s"
            % (c1, ctx.nper, Q3(dens).dec(10), claim if claim is not None else "none",
               "" if claim is None else (", matches" if dens == claim else ", MISMATCH")))
        say("[density] for comparison 13/30 = %s: the density is %s 13/30"
            % (Q3(F(13, 30)).dec(10), "below" if dens < F(13, 30) else "NOT below"))

        t1 = time.time()
        idf, n1, n2, hist, memo = identifying(ctx, is_code_t, ctx.region)
        n_empty = sum(1 for f in idf if f[0] == "empty")
        n_equal = sum(1 for f in idf if f[0] == "equal")
        say("[check] %d vertices; vertices at distance 2 per vertex: %s; pairs (v,u) compared: %d at distance 1,"
            " %d at distance 2 (%d in all) in %.1f s"
            % (len(ctx.region), ", ".join("%d x%d" % kv for kv in sorted(hist.items())), n1, n2, n1 + n2,
               time.time() - t1))
        say("[check] N[v] cap C empty: %d vertices; N[u] cap C = N[v] cap C: %d pairs" % (n_empty, n_equal))
        for f in idf:
            fails.append(("identifying", describe_id_fail(ctx, f, memo)))

        for cat in ("tiling", "code", "density", "identifying"):
            fc = [m for (c, m) in fails if c == cat]
            for m in fc[:3]:
                say("FAIL [%s] %s" % (cat, m))
            if len(fc) > 3:
                say("FAIL [%s] ... and %d more" % (cat, len(fc) - 3))
        say("time %.1f s" % (time.time() - t0))
        if fails:
            say("INVALID: [%s] %s" % fails[0])
            return 1
        say("VALID: identifying code of the 4.6.12 tiling, density %d/%d; checked %d vertices (%s), %d pairs"
            % (c1, ctx.nper, len(ctx.region), ctx.rdesc, n1 + n2))

        if not args.cartesian_in and args.drop is None and args.move is None and not args.no_write:
            out = args.out or os.path.splitext(args.witness)[0] + "_cartesian.txt"
            write_cartesian(out, args.witness, ctx, keys, c1, time.strftime("%Y-%m-%d %H:%M"))
            B1r, B2r, reps_r, claim_r = parse_cartesian(out)
            same = (B1r == ctx.B1q and B2r == ctx.B2q and claim_r == dens
                    and [to_int_pt(r[1]) for r in reps_r] == list(keys))
            say("[cartesian] wrote %s and re-read it: %s" % (out, "B1, B2, density and all %d codewords match"
                                                              % len(reps_r) if same else "MISMATCH"))
            if not same:
                return 1
        return 0
    except Fatal as e:
        say("INVALID: [fatal] %s" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main())
