"""cr2_i_lrat.py -- small independent LRAT checker (text format) with unsat-core extraction.

usage: cr2_i_lrat.py in.cnf proof.lrat [core_out.txt]
Checks every added clause by reverse unit propagation along its hint list (RUP only; a negative hint, i.e. a
RAT step, is rejected), requires the empty clause to be derived, and writes the ids of the input clauses that
the derivation of the empty clause uses (transitively) to core_out.txt.
"""
import sys

def read_cnf(path):
    cls = []
    cur = []
    for line in open(path):
        if line.startswith("c") or line.startswith("p"):
            continue
        for x in line.split():
            v = int(x)
            if v == 0:
                cls.append(tuple(cur)); cur = []
            else:
                cur.append(v)
    return cls

def check(cnf_path, lrat_path, core_path=None):
    cls = read_cnf(cnf_path)
    db = {i + 1: c for i, c in enumerate(cls)}
    ninput = len(cls)
    hints_of = {}
    empty = None
    nadd = ndel = 0
    last = ninput
    for ln, line in enumerate(open(lrat_path), 1):
        f = line.split()
        if not f:
            continue
        cid = int(f[0])
        if f[1] == "d":
            for x in f[2:]:
                v = int(x)
                if v:
                    db.pop(v, None)
            ndel += 1
            continue
        nums = [int(x) for x in f[1:]]
        z = nums.index(0)
        lits = nums[:z]
        hints = nums[z + 1:]
        assert hints and hints[-1] == 0, "line %d: bad format" % ln
        hints = hints[:-1]
        if cid <= last:
            return False, "line %d: clause id %d not increasing" % (ln, cid)
        last = cid
        val = {}
        for l in lits:
            val[abs(l)] = l < 0              # literal of the new clause is false
        ok = False
        for h in hints:
            if h <= 0:
                return False, "line %d: RAT/negative hint not supported" % ln
            c = db.get(h)
            if c is None:
                return False, "line %d: hint %d not in database" % (ln, h)
            unit = None; nfree = 0; sat = False
            for l in c:
                v = val.get(abs(l))
                if v is None:
                    nfree += 1; unit = l
                elif v == (l > 0):
                    sat = True; break
            if sat:
                return False, "line %d: hint %d satisfied" % (ln, h)
            if nfree == 0:
                ok = True; break
            if nfree > 1:
                return False, "line %d: hint %d not unit" % (ln, h)
            val[abs(unit)] = unit > 0
        if not ok:
            return False, "line %d: no conflict for clause %d" % (ln, cid)
        db[cid] = tuple(lits)
        hints_of[cid] = hints
        nadd += 1
        if not lits:
            empty = cid
            break
    if empty is None:
        return False, "empty clause not derived"
    # core: input clauses reachable from the empty clause
    core, stack, seen = set(), [empty], set()
    while stack:
        x = stack.pop()
        if x in seen:
            continue
        seen.add(x)
        if x <= ninput:
            core.add(x)
        else:
            stack.extend(hints_of[x])
    if core_path:
        with open(core_path, "w") as f:
            f.write("\n".join(str(x) for x in sorted(core)) + "\n")
    return True, "VERIFIED: %d input clauses, %d added, %d deletion lines, empty clause id %d, core %d input clauses" % (
        ninput, nadd, ndel, empty, len(core))

if __name__ == "__main__":
    ok, msg = check(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    print(("OK " if ok else "FAIL ") + sys.argv[2].split("\\")[-1] + ": " + msg)
    sys.exit(0 if ok else 1)
