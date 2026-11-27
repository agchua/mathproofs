"""cr2_i_cnfcheck.py -- independent soundness check of a free-patch CNF (cr2 idcode track).

usage: cr2_i_cnfcheck.py <dc|share> patch.cnf patch.vertices.txt [core.txt]

Rebuilds the graph with the geometry of cr2_i_verify.py (nothing from src\\) and checks that EVERY clause is
implied by "C is an identifying code of the infinite grid and every codeword in the centre set S is tight":
  * ID clause: all literals positive and the support contains N[u] or N[u] xor N[w] (d(u,w) <= 2).
  * dc clause (4.6.12 / 4.8.8): for some centre c (B_2(c) inside the patch, support inside B_2(c)) every
    assignment of B_2(c) falsifying the clause violates an identifying-code condition supported in B_2(c)
    or makes c a codeword whose final charge under rules R1, R2 (re-implemented here) is not 3.
  * share clauses: (-x_c -x_a -x_b) with c,a,b in some N[v] and one of them a centre; auxiliary z with
    definition clauses (-z l) only, and OR clauses (-x_c z1 .. zk) such that for every v in N[c] some z_i is
    defined by a subset of {x_c} + {-x_u : u in N[v] - c}  (so z := AND(definition) satisfies everything).
If core.txt (input clause ids used by an LRAT refutation) is given, prints a small set S of centres whose
tightness the core uses: then no identifying code has all codewords of S tight.
"""
import sys, itertools
from fractions import Fraction
from cr2_i_verify import make_p6m, make_int

def main():
    mode, cnfp, vertp = sys.argv[1], sys.argv[2], sys.argv[3]
    corep = sys.argv[4] if len(sys.argv) > 4 else None
    lines = open(vertp).read().splitlines()
    gname = lines[0].split()[2]
    if gname in ("4.6.12", "3.4.6.4"):
        S = make_p6m(gname, ((40, 0), (0, 40)))
        D = None
    else:
        S = make_int(gname, ((40, 0), (0, 40)))
    var2id, rep = {}, {}
    for ln in lines[1:]:
        f = ln.split()
        if gname in ("4.6.12", "3.4.6.4"):
            v = S.cwvert(f[1:7])
        elif gname == "4.8.8":
            v = (int(f[1]), int(f[2]), f[3])
        else:
            v = (int(f[1]), int(f[2]))
        i = S.ident(v)
        var2id[int(f[0])] = i
        rep[i] = v
    nvert = len(var2id)
    P = set(var2id.values())
    assert len(P) == nvert, "two variables name the same vertex"
    id2var = {i: x for x, i in var2id.items()}
    NB = {}
    def N(i):                                   # open neighbourhood (ids)
        if i not in NB:
            ws = S.nb(rep[i])
            out = []
            for w in ws:
                j = S.ident(w)
                rep.setdefault(j, w)
                out.append(j)
            NB[i] = out
        return NB[i]
    NCC, B2C = {}, {}
    def Nc(i):
        if i not in NCC:
            NCC[i] = frozenset([i] + N(i))
        return NCC[i]
    def ball2(i):
        if i not in B2C:
            b = set(Nc(i))
            for j in Nc(i):
                b |= Nc(j)
            B2C[i] = frozenset(b)
        return B2C[i]
    degs = {len(N(i)) for i in P}
    # ---------------------------------------------------------------- squares and rules (4.6.12, 4.8.8)
    SQ = {}
    def square(v):
        if v not in SQ:
            nb = N(v)
            cyc = []
            for a, b in itertools.combinations(nb, 2):
                for w in set(N(a)) & set(N(b)):
                    if w != v:
                        cyc.append((a, b, w))
            assert len(cyc) == 1, "vertex not on exactly one 4-cycle"
            a, b, w = cyc[0]
            br = [x for x in nb if x not in (a, b)]
            assert len(br) == 1
            SQ[v] = (a, b, w, br[0])
        return SQ[v]
    def give(u, x, inC):                        # u is a codeword, x a neighbour of u
        s1, s2, w, b = square(u)
        if x == b:
            if inC(x):
                return Fraction(0)
            q = square(x)
            return Fraction(3) if inC(q[0]) + inC(q[1]) == 0 else Fraction(2)
        q = square(x)
        ell = inC(q[0]) + inC(q[1])
        if not inC(x):
            return Fraction(1, ell) if inC(q[3]) else Fraction(3, ell)
        return Fraction(0) if inC(q[3]) else Fraction(1, ell)
    def charge(v, inC):
        c = Fraction(7) if inC(v) else Fraction(0)
        for x in N(v):
            if inC(v):
                c -= give(v, x, inC)
            if inC(x):
                c += give(x, v, inC)
        return c
    def idconds_inside(B):
        out = []
        cand = set(B)
        for x in B:
            cand.update(N(x))
        for x in cand:
            Nx = Nc(x)
            if Nx <= B:
                out.append(Nx)
            for y in ball2(x):
                if y != x:
                    Dd = Nx ^ Nc(y)
                    if Dd <= B:
                        out.append(Dd)
        return out
    centre_ok = {}
    def is_centre(c):
        if c not in centre_ok:
            centre_ok[c] = c in P and ball2(c) <= P
        return centre_ok[c]
    def is_id_clause(supp):
        cand = set(supp)
        for x in supp:
            cand.update(N(x))
        for u in cand:
            Nu = Nc(u)
            if Nu <= supp:
                return True
            for w in ball2(u):
                if w != u and (Nu ^ Nc(w)) <= supp:
                    return True
        return False
    LOC = {}
    def local(c):
        """B_2(c), positions, and exc[a] = pattern a is excusable (violates an ID condition supported in
        B_2(c), or c is a codeword with final charge != 3)."""
        if c not in LOC:
            B = sorted(ball2(c))
            idx = {x: p for p, x in enumerate(B)}
            masks = [sum(1 << idx[z] for z in Dd) for Dd in idconds_inside(set(B))]
            exc = bytearray(1 << len(B))
            for a in range(1 << len(B)):
                if any(not (a & m) for m in masks):
                    exc[a] = 1
                elif (a >> idx[c]) & 1:
                    inC = lambda z, a=a: (a >> idx[z]) & 1          # KeyError if the rules leave B_2(c)
                    if charge(c, inC) != 3:
                        exc[a] = 1
            LOC[c] = (B, idx, exc)
        return LOC[c]
    def dc_centres(lits):
        supp = [var2id[abs(l)] for l in lits]
        out = []
        for c in ball2(supp[0]):
            if not is_centre(c):
                continue
            if not set(supp) <= ball2(c):
                continue
            B, idx, exc = local(c)
            fval = 0; fmask = 0
            for l in lits:
                p = idx[var2id[abs(l)]]
                fmask |= 1 << p
                if l < 0:
                    fval |= 1 << p                                 # falsifying value of a negative literal
            free = [p for p in range(len(B)) if not (fmask >> p) & 1]
            good = True
            for bits in range(1 << len(free)):
                a = fval
                for t, p in enumerate(free):
                    if (bits >> t) & 1:
                        a |= 1 << p
                if not exc[a]:
                    good = False
                    break
            if good:
                out.append(c)
        return out
    # ---------------------------------------------------------------- read and classify clauses
    clauses = []
    cur = []
    for line in open(cnfp):
        if line[0] in "cp":
            continue
        for x in line.split():
            v = int(x)
            if v == 0:
                clauses.append(cur); cur = []
            else:
                cur.append(v)
    isaux = lambda l: abs(l) > nvert
    auxdef = {}
    kind = {}
    cents = {}
    bad = []
    orcl = []
    for ci, cl in enumerate(clauses, 1):
        if any(isaux(l) for l in cl):
            ax = [l for l in cl if isaux(l)]
            vx = [l for l in cl if not isaux(l)]
            if len(cl) == 2 and len(ax) == 1 and ax[0] < 0:
                auxdef.setdefault(-ax[0], set()).add(vx[0])
                kind[ci] = "auxdef"
            elif len(vx) == 1 and vx[0] < 0 and all(l > 0 for l in ax):
                orcl.append((ci, var2id[-vx[0]], ax))
                kind[ci] = "or"
            else:
                bad.append((ci, "unexpected aux clause"))
            continue
        supp = set(var2id[abs(l)] for l in cl)
        if all(l > 0 for l in cl) and is_id_clause(supp):
            kind[ci] = "id"
            continue
        if mode == "dc":
            cs = dc_centres(cl)
            if cs:
                kind[ci] = "dc"; cents[ci] = cs
            else:
                bad.append((ci, "dc clause not implied"))
        else:
            ids = [var2id[abs(l)] for l in cl]
            if len(cl) == 3 and all(l < 0 for l in cl) and any(set(ids) <= Nc(v) for v in frozenset().union(*[Nc(i) for i in ids])):
                cs = [i for i in ids if is_centre(i)]
                if cs:
                    kind[ci] = "atmost2"; cents[ci] = cs
                    continue
            bad.append((ci, "share clause not recognised"))
    for (ci, c, ax) in orcl:
        if not is_centre(c):
            bad.append((ci, "OR clause at a non-centre")); continue
        xc = id2var[c]
        defs = [auxdef.get(a, set()) for a in ax]
        ok = True
        for v in Nc(c):
            allowed = {xc} | {-id2var[u] for u in Nc(v) if u != c}
            if not any(d <= allowed for d in defs):
                ok = False
        if ok:
            cents[ci] = [c]
        else:
            bad.append((ci, "OR clause misses some v in N[c]"))
    cnt = {}
    for k in kind.values():
        cnt[k] = cnt.get(k, 0) + 1
    print("graph %s, %d vertex variables, degrees %s, %d clauses: %s" % (gname, nvert, sorted(degs), len(clauses), cnt))
    if bad:
        print("UNSOUND or unrecognised clauses: %d, first: %s" % (len(bad), bad[:5]))
        sys.exit(1)
    print("SOUND: every clause is implied by 'identifying code + every codeword in the centre set is tight'")
    if corep:
        core = [int(x) for x in open(corep).read().split()]
        need = [ci for ci in core if ci in cents]
        chosen = set()
        left = set(need)
        while left:
            freq = {}
            for ci in left:
                for c in cents[ci]:
                    freq[c] = freq.get(c, 0) + 1
            best = max(sorted(freq), key=lambda c: freq[c])
            chosen.add(best)
            left = {ci for ci in left if best not in cents[ci]}
        kinds = {}
        for ci in core:
            kinds[kind.get(ci, "?")] = kinds.get(kind.get(ci, "?"), 0) + 1
        print("core: %d clauses %s; tightness centres used: |S| = %d" % (len(core), kinds, len(chosen)))
        outp = corep.replace(".core.txt", "") + ".centres.txt"
        with open(outp, "w") as f:
            f.write("# centres S whose tightness the LRAT core uses (variable numbers of the patch CNF)\n")
            f.write(" ".join(str(id2var[c]) for c in sorted(chosen, key=lambda c: id2var[c])) + "\n")
        print("wrote", outp)

if __name__ == "__main__":
    main()
