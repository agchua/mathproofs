#!/usr/bin/env python3
"""make_optimal_lean.py -- write packing\\lean\\OptimalCyclic.lean (and a one-case smoke-test file).

    python make_optimal_lean.py            -> OptimalCyclic.lean with the seven cases below
    python make_optimal_lean.py --smoke V K -> OptimalCyclic_smoke_v<V>_k<K>.lean with one case
    python make_optimal_lean.py --set2     -> OptimalCyclic2.lean with CASES2 (results of 26-27 November:
                                              (122,6), (152,6) and the k=6 table lengths 153, 155-165)
    python make_optimal_lean.py --set3     -> OptimalCyclic3.lean with CASES3 (27 November, turn 2:
                                              k=6 lengths 154, 166-180 and the perfect (242,5) code)

The definition IsCyclicPacking and the bound (cyclic_packing_card_le, cyclic_packing_length_le) are
copied from packing\\lean\\CyclicBound.lean (everything before its `#print axioms` lines).
Each witness is checked with pk_verify.py first; J must equal (v-1) // (k(k-1)).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pk_verify as pv  # noqa: E402

LEAN = os.path.normpath(os.path.join(HERE, "..", "lean"))
WIT = os.path.normpath(os.path.join(HERE, "..", "results", "witnesses"))
CASES = [(143, 5, 7), (144, 5, 7), (146, 5, 7), (162, 5, 8), (167, 5, 8), (123, 6, 4), (124, 6, 4)]
CASES2 = [(122, 6, 4), (152, 6, 5)] + [(v, 6, 5) for v in [153] + list(range(155, 166))]
# results of 27 November, turn 2: k=6 lengths 154 and 166-180, and the perfect (242,5) code
CASES3 = [(154, 6, 5)] + [(v, 6, 5) for v in range(166, 181)] + [(242, 5, 12)]


def bound_source():
    text = open(os.path.join(LEAN, "CyclicBound.lean"), encoding="utf-8").read()
    body = text[text.index("import "):text.index("#print axioms")]
    return body.rstrip() + "\n"


def case_source(v, k, J):
    obj = json.load(open(os.path.join(WIT, f"cyc_v{v}_k{k}.json"), encoding="utf-8-sig"))
    assert obj["v"] == v and obj["k"] == k
    nb, unused = pv.verify_cyclic(obj["blocks"], v, k)
    assert nb == J and J == (v - 1) // (k * (k - 1)), (v, k, nb, J)
    rows = ",\n   ".join("[" + ", ".join(str(x) for x in B) + "]" for B in obj["blocks"])
    w = f"witness_v{v}_k{k}"
    return f"""
/-- Witness for ({v},{k}): {J} blocks of Z_{v} (pk_verify: unused distances {unused}). -/
def {w} : List (List Nat) :=
  [{rows}]

theorem {w}_ok : IsCyclicPacking {v} {k} {w} := by decide +kernel

/-- The maximum number of blocks of a cyclic ({v},{k}) packing is exactly {J}. -/
theorem optimal_cyclic_v{v}_k{k} :
    (∃ blocks : List (List Nat), blocks.length = {J} ∧ IsCyclicPacking {v} {k} blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking {v} {k} blocks → blocks.length ≤ {J}) :=
  ⟨⟨{w}, by decide, {w}_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v{v}_k{k}
"""


def header(cases, not_formalised="anything about the open case (122,6), uniqueness or classification"):
    names = ", ".join(f"({v},{k}): {J}" for v, k, J in cases)
    return (
        f"/- Formalised: for each listed (v,k) the maximum size of a cyclic (v,k) packing is exactly J ({names}):\n"
        "   a witness (checked by `decide +kernel` on IsCyclicPacking) plus the counting bound length*k(k-1) <= v-1,\n"
        f"   proved for all v, k. NOT formalised: {not_formalised}. -/\n"
    )


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--smoke":
        v, k = int(sys.argv[2]), int(sys.argv[3])
        cases = [c for c in CASES + CASES2 + CASES3 if c[0] == v and c[1] == k]
        out = os.path.join(LEAN, f"OptimalCyclic_smoke_v{v}_k{k}.lean")
        hdr = header(cases)
    elif len(sys.argv) == 2 and sys.argv[1] == "--set2":
        cases = CASES2
        out = os.path.join(LEAN, "OptimalCyclic2.lean")
        hdr = header(cases, "the number of (122,6) codes (330 found by two complete searches), "
                            "uniqueness or classification")
    elif len(sys.argv) == 2 and sys.argv[1] == "--set3":
        cases = CASES3
        out = os.path.join(LEAN, "OptimalCyclic3.lean")
        hdr = header(cases, "uniqueness or classification")
    else:
        cases = CASES
        out = os.path.join(LEAN, "OptimalCyclic.lean")
        hdr = header(cases)
    text = hdr + bound_source() + "".join(case_source(*c) for c in cases)
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {out} ({len(cases)} cases)")


if __name__ == "__main__":
    main()
