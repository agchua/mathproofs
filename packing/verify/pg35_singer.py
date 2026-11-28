# Independent check: the lines of PG(3,5) under a Singer cycle give a cyclic (156,6,1) packing with 5 base blocks.
# GF(625) = GF(5)[x]/(f) for a primitive quartic f found by brute force; points of PG(3,5) = GF(625)*/GF(5)* = Z_156.
import itertools

P = 5

def mul(a, b, f):          # polynomials as lists of 4 coefficients (low degree first), reduced mod monic f (len 5)
    r = [0] * 7
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] = (r[i + j] + x * y) % P
    for d in range(6, 3, -1):
        c = r[d]
        if c:
            for t in range(5):
                r[d - 4 + t] = (r[d - 4 + t] - c * f[t]) % P
    return r[:4]

def order_of_x(f):
    x = [0, 1, 0, 0]; e = [1, 0, 0, 0]
    for n in range(1, 625):
        e = mul(e, x, f)
        if e == [1, 0, 0, 0]:
            return n
    return None

f = None
for c in itertools.product(range(P), repeat=4):
    cand = list(c) + [1]
    if cand[0] == 0:
        continue
    if order_of_x(cand) == 624:
        f = cand
        break
print("primitive polynomial (low->high):", f)

# discrete logs
x = [0, 1, 0, 0]; e = [1, 0, 0, 0]; log = {}
for n in range(624):
    log[tuple(e)] = n
    e = mul(e, x, f)
assert len(log) == 624

def pt(v):                 # projective point of a nonzero vector = log mod 156
    return log[tuple(v)] % 156

elems = {n: None for n in range(624)}
pow_ = []
e = [1, 0, 0, 0]
for n in range(624):
    pow_.append(e); e = mul(e, x, f)

lines = set()
for i in range(156):
    for j in range(i + 1, 156):
        a, b = pow_[i], pow_[j]
        pts = set()
        for s in range(P):
            for t in range(P):
                if s == 0 and t == 0:
                    continue
                v = [(s * a[k] + t * b[k]) % P for k in range(4)]
                pts.add(pt(v))
        assert len(pts) == 6
        lines.add(frozenset(pts))
print("lines:", len(lines))

# orbits under translation x -> x+1 mod 156
seen = set(); orbits = []
for L in lines:
    if L in seen:
        continue
    orb = set()
    for s in range(156):
        M = frozenset((y + s) % 156 for y in L)
        orb.add(M)
    seen |= orb
    orbits.append((len(orb), sorted(L)))
print("orbit lengths:", sorted(o[0] for o in orbits))
full = [o[1] for o in orbits if o[0] == 156]
diffs = [(a - b) % 156 for B in full for a in B for b in B if a != b]
print("full orbits:", len(full), "differences:", len(diffs), "distinct:", len(set(diffs)))
print("uncovered:", sorted(set(range(1, 156)) - set(diffs)))
print("PACKING OK" if len(diffs) == len(set(diffs)) == 150 and len(full) == 5 else "FAILED")

# the subagent's blocks
sub = [[0,3,43,67,84,146],[0,1,70,102,127,136],[0,2,50,65,73,109],[0,7,19,35,95,117],[0,4,18,118,123,129]]
d2 = [(a - b) % 156 for B in sub for a in B for b in B if a != b]
print("subagent blocks: differences", len(d2), "distinct", len(set(d2)), "uncovered", sorted(set(range(1, 156)) - set(d2)))
