"""cr2_d_lrat.py - small strict LRAT checker (RUP steps only), written for the cr2 track dcs.

Usage: cr2_d_lrat.py <formula.cnf> <proof.lrat> [<formula2.cnf> <proof2.lrat> ...]
Text LRAT as written by CaDiCaL --lrat --no-binary:
  "<id> <lit>* 0 <hint id>* 0"   add a clause; every hint, in order, must be unit under the current partial
                                  assignment (negation of the new clause plus the units found so far) or falsified
                                  (conflict: the step is accepted); a satisfied or non-unit hint is an error
  "<id> d <id>* 0"                delete clauses
Negative hints (RAT steps) are rejected. Accepts iff the empty clause is derived. Exit code 0 iff all accepted.
"""
import sys


def read_cnf(path):
    clauses, nv, nc = {}, None, None
    cur, cid = [], 0
    with open(path, encoding="ascii") as f:
        for line in f:
            t = line.split()
            if not t or t[0] == "c":
                continue
            if t[0] == "p":
                nv, nc = int(t[2]), int(t[3])
                continue
            for x in map(int, t):
                if x == 0:
                    cid += 1
                    clauses[cid] = tuple(cur)
                    cur = []
                else:
                    cur.append(x)
    if nc is not None and cid != nc:
        raise ValueError("header says %d clauses, found %d" % (nc, cid))
    return clauses, nv


def check(cnf, lrat):
    clauses, nv = read_cnf(cnf)
    n_orig = len(clauses)
    adds = dels = hints_used = 0
    last_id = n_orig
    with open(lrat, encoding="ascii") as f:
        for lineno, line in enumerate(f, 1):
            t = line.split()
            if not t or t[0] == "c":
                continue
            cid = int(t[0])
            if t[1] == "d":
                for x in t[2:]:
                    x = int(x)
                    if x == 0:
                        break
                    if x not in clauses:
                        return False, "line %d: deleting unknown clause %d" % (lineno, x)
                    del clauses[x]
                    dels += 1
                continue
            nums = [int(x) for x in t[1:]]
            z = nums.index(0)
            lits, hints = nums[:z], nums[z + 1:]
            if not hints or hints[-1] != 0:
                return False, "line %d: hints not terminated" % lineno
            hints = hints[:-1]
            if cid <= last_id or cid in clauses:
                return False, "line %d: clause id %d not fresh" % (lineno, cid)
            true = set()
            for l in lits:
                if l in true:
                    return False, "line %d: tautological lemma" % lineno
                if abs(l) > nv:
                    return False, "line %d: variable out of range" % lineno
                true.add(-l)
            conflict = False
            for h in hints:
                if h <= 0:
                    return False, "line %d: RAT / bad hint %d not supported" % (lineno, h)
                cl = clauses.get(h)
                if cl is None:
                    return False, "line %d: hint %d unknown or deleted" % (lineno, h)
                hints_used += 1
                unit, nfree = 0, 0
                for l in cl:
                    if l in true:
                        return False, "line %d: hint %d is satisfied" % (lineno, h)
                    if -l in true:
                        continue
                    nfree += 1
                    unit = l
                if nfree == 0:
                    conflict = True
                    break
                if nfree > 1:
                    return False, "line %d: hint %d is not unit" % (lineno, h)
                true.add(unit)
            if not conflict:
                return False, "line %d: hints end without conflict" % lineno
            clauses[cid] = tuple(lits)
            last_id = cid
            adds += 1
            if not lits:
                return True, "empty clause derived at line %d (%d additions, %d deletions, %d hint steps)" % (lineno, adds, dels, hints_used)
    return False, "no empty clause (%d additions)" % adds


def main(a):
    if len(a) < 2 or len(a) % 2:
        print(__doc__)
        return 2
    bad = 0
    for i in range(0, len(a), 2):
        ok, msg = check(a[i], a[i + 1])
        print("ACCEPTED" if ok else "REJECTED", a[i], a[i + 1], "-", msg)
        bad += not ok
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
