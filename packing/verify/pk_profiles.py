#!/usr/bin/env python3
"""pk_profiles.py -- necessary-condition profiles for cyclic (v,k) packings with
p = floor(q / C(k,2)) blocks, q = floor((v-1)/2), s = q - p*C(k,2) unused distances.

Exact integer enumeration only.  Writes profiles.json and profiles.md next to this file.
Run:  python pk_profiles.py

Conditions (each is necessary for a p-block family to exist):

PARITY (even v).  For even v a circular distance has the parity of a-b.  A block with
a even and k-a odd points has a*(k-a) odd distances.  The odd distances in 1..q
(q < v/2, so v/2 is excluded automatically) number O = ceil(q/2); all of them are
covered except the u_o odd unused ones, so sum_blocks a_i(k-a_i) = O - u_o, for some
0 <= u_o <= s with u_o <= O and s-u_o <= #even distances.

DIVISOR d | v, 1 < d < v.  Because d | v, d divides (a-b) mod v (and the circular
distance) iff a = b (mod d).  A block with residue-class counts r_0..r_{d-1} has
sum C(r_i,2) distances divisible by d.  Summed over blocks this equals M_d - u_d, with
M_d = #multiples of d in 1..q and u_d = #unused distances divisible by d.
Two per-block value sets are reported:
  plain : r_i <= v/d (a class has only v/d elements)                 -- the brief's model
  capped: additionally r_i(r_i-1) <= v/d - 1.  Points of one class are c + d*t_j and
          their ordered differences are d*((t_j - t_l) mod v/d); these must be distinct
          and nonzero, so the r_i(r_i-1) values (t_j - t_l) mod v/d are distinct nonzero
          residues mod v/d.  (For v/d = 2 this forbids two points in a class: they would be
          antipodal.)
A condition is INFEASIBLE if no multiset of p per-block values hits the required total
for any admissible u.  Infeasibility would prove nonexistence of a p-block family.
"""

import json
import os
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))

TARGETS = [(143, 5), (144, 5), (146, 5), (162, 5), (122, 6), (123, 6), (124, 6), (126, 6)]
CONTROLS = [(142, 5), (92, 6)]


def multisets(values, p, target):
    """All nondecreasing p-tuples from sorted `values` with sum == target."""
    values = sorted(values)
    out = []

    def rec(start, left, total, acc):
        if left == 0:
            if total == target:
                out.append(tuple(acc))
            return
        for idx in range(start, len(values)):
            x = values[idx]
            # values sorted ascending: if even all-x remaining overshoots, stop
            if total + x * left > target:
                break
            # cannot reach target even with the largest value
            if total + x + values[-1] * (left - 1) < target:
                continue
            acc.append(x)
            rec(idx, left - 1, total + x, acc)
            acc.pop()

    rec(0, p, 0, [])
    return out


def partitions(n, max_part, max_parts):
    """Partitions of n (nonincreasing tuples) into at most max_parts parts, each <= max_part."""
    out = []

    def rec(left, mx, acc):
        if left == 0:
            out.append(tuple(acc))
            return
        if len(acc) == max_parts:
            return
        for part in range(min(left, mx), 0, -1):
            acc.append(part)
            rec(left - part, part, acc)
            acc.pop()

    rec(n, max_part, [])
    return out


def as_counts(sol, values):
    return {str(x): sol.count(x) for x in values}


def basic(v, k):
    q = (v - 1) // 2
    c = comb(k, 2)
    p = q // c
    s = q - p * c
    return q, c, p, s


def parity_profile(v, k):
    q, c, p, s = basic(v, k)
    odd_total = sum(1 for x in range(1, q + 1) if x % 2 == 1 and 2 * x != v)
    even_total = sum(1 for x in range(1, q + 1) if x % 2 == 0 and 2 * x != v)
    values = sorted({a * (k - a) for a in range(k + 1)})
    cases = []
    for u_o in range(s + 1):
        u_e = s - u_o
        if u_o > odd_total or u_e > even_total:
            continue
        need = odd_total - u_o
        sols = multisets(values, p, need)
        cases.append({
            "odd_unused": u_o, "even_unused": u_e, "required_odd_total": need,
            "solutions": [list(t) for t in sols],
            "solution_counts": [as_counts(t, values) for t in sols],
        })
    feasible_u = [cs["odd_unused"] for cs in cases if cs["solutions"]]
    return {
        "odd_distances": odd_total, "even_distances": even_total,
        "per_block_values": values, "cases": cases,
        "feasible_odd_unused": feasible_u, "feasible": bool(feasible_u),
    }


def divisor_values(v, k, d, capped):
    m = v // d
    cap = m
    if capped:
        cap = 0
        while cap + 1 <= m and (cap + 1) * cap <= m - 1:
            cap += 1
    vals = set()
    parts_used = []
    for part in partitions(k, cap, d):
        vals.add(sum(comb(r, 2) for r in part))
        parts_used.append(part)
    return sorted(vals), cap


def divisor_profile(v, k, d):
    q, c, p, s = basic(v, k)
    M = sum(1 for x in range(1, q + 1) if x % d == 0 and 2 * x != v)
    res = {"d": d, "class_size": v // d, "multiples_in_1_q": M}
    for model in ("plain", "capped"):
        values, cap = divisor_values(v, k, d, capped=(model == "capped"))
        cases = []
        for u in range(s + 1):
            if u > M or s - u > q - M:
                continue
            need = M - u
            sols = multisets(values, p, need) if values else []
            cases.append({"unused_divisible": u, "required_total": need,
                          "num_solutions": len(sols),
                          "solutions": [list(t) for t in sols]})
        feas = [cs["unused_divisible"] for cs in cases if cs["num_solutions"]]
        res[model] = {"max_points_per_class": cap, "per_block_values": values,
                      "cases": cases, "feasible_unused_divisible": feas,
                      "feasible": bool(feas)}
    return res


def profile(v, k, role):
    q, c, p, s = basic(v, k)
    out = {"v": v, "k": k, "role": role, "q": q, "C(k,2)": c, "p_blocks": p, "s_unused": s}
    out["parity"] = parity_profile(v, k) if v % 2 == 0 else None
    out["divisors"] = [divisor_profile(v, k, d) for d in range(2, v) if v % d == 0]
    infeasible = []
    if out["parity"] is not None and not out["parity"]["feasible"]:
        infeasible.append("parity")
    for dp in out["divisors"]:
        for model in ("plain", "capped"):
            if not dp[model]["feasible"]:
                infeasible.append(f"divisor {dp['d']} ({model})")
    out["infeasible_conditions"] = infeasible
    return out


def fmt_counts(cs):
    return "(" + ",".join(f"{val}:{n}" for val, n in cs.items() if n) + ")"


def write_md(profiles, path):
    L = ["# Necessary-condition profiles (generated by pk_profiles.py)", "",
         "p = floor(q/C(k,2)) blocks, s = unused distances. Parity: multisets of per-block",
         "odd-distance counts a(k-a). Divisor d: multisets of per-block counts sum C(r_i,2)",
         "of distances divisible by d (plain: r_i <= v/d; capped: also r_i(r_i-1) <= v/d-1).",
         "Solutions are listed as value:count. See the module docstring for derivations.", ""]
    for P in profiles:
        L.append(f"## ({P['v']},{P['k']}) [{P['role']}]  q={P['q']}  p={P['p_blocks']}  s={P['s_unused']}")
        L.append("")
        par = P["parity"]
        if par is None:
            L.append("- parity: n/a (odd v)")
        else:
            L.append(f"- parity: {par['odd_distances']} odd / {par['even_distances']} even distances; "
                     f"per-block odd counts in {par['per_block_values']}")
            for cs in par["cases"]:
                sols = cs["solution_counts"]
                shown = ", ".join(fmt_counts(x) for x in sols) if sols else "NONE"
                L.append(f"  - odd unused={cs['odd_unused']} (need {cs['required_odd_total']}): "
                         f"{len(sols)} solution(s): {shown}")
            L.append(f"  - feasible odd-unused counts: {par['feasible_odd_unused']}"
                     + ("" if par["feasible"] else "  **INFEASIBLE**"))
        for dp in P["divisors"]:
            parts = []
            for model in ("plain", "capped"):
                md = dp[model]
                desc = "; ".join(f"u={cs['unused_divisible']}: {cs['num_solutions']}" for cs in md["cases"])
                parts.append(f"{model} vals {md['per_block_values']} -> [{desc}]"
                             + ("" if md["feasible"] else " **INFEASIBLE**"))
            L.append(f"- d={dp['d']} (class size {dp['class_size']}, M_d={dp['multiples_in_1_q']}): "
                     + " | ".join(parts))
        L.append(f"- infeasible conditions: {P['infeasible_conditions'] or 'none'}")
        L.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def _get(profiles, v, k):
    return next(P for P in profiles if P["v"] == v and P["k"] == k)


def expectation_checks(profiles):
    """The values the brief expects, recomputed from the enumeration (True = confirmed)."""
    out = []
    P = _get(profiles, 162, 5)["parity"]
    triples = sorted((c["0"], c["4"], c["6"]) for cs in P["cases"] for c in cs["solution_counts"])
    out.append(("(162,5): #blocks with 0,4,6 odd distances is (0,4,4) or (1,1,6)",
                triples == [(0, 4, 4), (1, 1, 6)], f"found {triples}"))
    P = _get(profiles, 122, 6)["parity"]
    sols = [s for cs in P["cases"] for s in cs["solutions"]]
    out.append(("(122,6): per-block odd-distance counts exactly {5,8,8,9}",
                sols == [[5, 8, 8, 9]], f"found {sols}"))
    P = _get(profiles, 144, 5)["parity"]
    out.append(("(144,5): the one unused distance is even",
                P["feasible_odd_unused"] == [0], f"feasible odd-unused counts {P['feasible_odd_unused']}"))
    P = _get(profiles, 142, 5)["parity"]
    out.append(("(142,5): impossible by parity", not P["feasible"],
                f"feasible odd-unused counts {P['feasible_odd_unused']}"))
    P = _get(profiles, 92, 6)["parity"]
    out.append(("(92,6): parity alone does not rule it out", P["feasible"],
                f"solutions {[s for cs in P['cases'] for s in cs['solutions']]}"))
    return out


HAND = """## Hand derivations

- (142,5) control, parity: q = 70, p = 7, s = 0, so all 35 odd distances 1,3,...,69 must be
  covered.  A 5-point block with a even points has a(5-a) in {0,4,6} odd distances, an even
  number, so 7 blocks cover an even number of odd distances, never 35.  Hence no 7-block
  (142,5) cyclic packing exists (the d=2 condition is the same fact counted on even distances).
- (144,5), parity: 36 odd distances in 1..71; per-block odd counts are even, so the covered
  odd total is even and the number of odd unused distances must be even, i.e. 0 (s = 1):
  the single unused distance is even.
- No target has an infeasible condition, so nothing here proves nonexistence for a target.
"""


def main():
    profiles = [profile(v, k, "target") for v, k in TARGETS]
    profiles += [profile(v, k, "control") for v, k in CONTROLS]
    checks = expectation_checks(profiles)
    any_target_infeasible = any(P["infeasible_conditions"] for P in profiles if P["role"] == "target")
    with open(os.path.join(HERE, "profiles.json"), "w", encoding="utf-8") as f:
        json.dump({"profiles": profiles,
                   "expectation_checks": [{"claim": c, "confirmed": ok, "detail": d} for c, ok, d in checks]},
                  f, indent=1)
    md_path = os.path.join(HERE, "profiles.md")
    write_md(profiles, md_path)
    with open(md_path, "a", encoding="utf-8") as f:
        f.write("## Expected values from the brief\n\n")
        for c, ok, d in checks:
            f.write(f"- {'CONFIRMED' if ok else 'WRONG'}: {c} ({d})\n")
        f.write("\n")
        if any_target_infeasible:
            f.write("## WARNING: some target has an infeasible condition -- re-derive by hand!\n\n")
        else:
            f.write(HAND)
    for c, ok, d in checks:
        print(f"{'CONFIRMED' if ok else 'WRONG'}: {c} ({d})")
    for P in profiles:
        par = P["parity"]
        ptxt = "n/a" if par is None else (
            f"feasible u_odd={par['feasible_odd_unused']}" if par["feasible"] else "INFEASIBLE")
        print(f"({P['v']},{P['k']}) {P['role']:7s} q={P['q']} p={P['p_blocks']} s={P['s_unused']} "
              f"parity: {ptxt}; infeasible: {P['infeasible_conditions'] or 'none'}")
    return profiles


if __name__ == "__main__":
    main()
