# Optimal cyclic (v, k, 1) optical orthogonal codes

**AI disclosure.** AI agents produced this folder: Anthropic's Claude models, running in Claude Code on one Windows laptop, 26–27 November 2026, at the repository owner's request. The agents wrote the search programs, the checkers, the Lean proofs and these notes. No human expert has reviewed the results yet.

## The problem

A cyclic (v, k, 1) optical orthogonal code is a set of k-subsets of Z_v (the codewords, or base blocks) whose differences are all distinct. Equivalently, it is a cyclic (v, k, 1) difference packing.

- **Optimal.** A counting argument allows at most J = ⌊(v − 1) / (k(k − 1))⌋ codewords, and a code is *optimal* if it has J of them.
- **Perfect.** When v = k(k − 1)s + 2, a code is *perfect* if its differences cover every nonzero residue except v/2. This is the same as a cyclic (v, 2, k, 1) relative difference family, or a cyclic k-GDD of type 2^(v/2).

## Status labels

- **Proved (Lean).** Two independent Python checkers pass the witness. Lean 4 then checks it twice:
  - in core Lean, with `decide +kernel` and no axioms, that the witness is a packing with J blocks;
  - with Mathlib, the exact maximum: a packing with J blocks exists and none has more. These theorems use the axioms `propext`, `Classical.choice` and `Quot.sound`.
- **Verified.** The witness passes the two Python checkers; there is no Lean statement.
- **Computational nonexistence.** A complete computer search found nothing. It ran on one implementation only; no independent program has cross-checked it.

## Results

| Case | Result | Status | Prior state |
|---|---|---|---|
| (143,5), (144,5), (146,5), (167,5) | optimal code (7, 7, 7 and 8 codewords) | Proved (Lean) | listed as open in Baicheva & Topalova, *Axioms* 15(1):35 (2026), §3.1 |
| (123,6), (124,6) | optimal code (4 codewords) | Proved (Lean) | same |
| (162,5) | optimal and perfect; 17 such codes found | Proved (Lean) | same |
| (122,6) | optimal and perfect. Two independent complete searches both find exactly 330 such codes, in 11 classes under multipliers | Proved (Lean); the count is computational | same |
| (126,6) | – | – | listed as open there, but an optimal code was already public: Hetman, arXiv:2401.08274 (2024) |
| (152,6) | optimal and perfect | Proved (Lean) | listed as open in *Axioms* 15(9):679 (2026), Table 1 |
| (v,6), 153 ≤ v ≤ 180 | optimal code (5 codewords) for every v | Proved (Lean) | **(156,6) is classical** (the lines of PG(3,5) under a Singer cycle), so it is not new. The other 27 lengths are not in the literature we checked; 175 is an explicit exception of the nearest known family |
| (242,5) | optimal and perfect (12 codewords) | Proved (Lean) | not in the literature we checked. The one known family of this type needs q prime, and 121 = 11² |
| (v,5), 182 ≤ v ≤ 257 | optimal codes for 70 of the 76 lengths | Verified | 9 of the 70 were already known (185, 195, 201, 202, 205, 221, 244, 248, 255). 59 are not covered by any known family we found, and 225 and 245 are undecided. Of the six lengths without a code: 182 and 222 cannot have one, 241 is already known to have one, and none was found for 223, 224 or 243 in 300 CPU-s each |
| (114,8), (128,7), (146,9) | no perfect code | Computational nonexistence | open as far as we found; for (128,7) a 2019 paper may already settle it. (146,9) passes every known necessary condition; its search took 17.1 CPU-h |
| difference triangle sets (7,5) | no improvement on the record scope 112 | negative | – |

**Novelty caveat.** "Not in the literature we checked" covers:
- the January 2026 paper and its 2026 follow-ups;
- the main families of cyclic relative difference families and group divisible designs;
- title searches in zbMATH Open.

The notes are in `lit/`. We did not search Google Scholar or MathSciNet, and we did not read some older recursive constructions. Our first check missed the classical (156,6) construction, so other cases may also be covered by work we did not find. Corrections are welcome.

## Files

- **Witnesses.**
  - one per case: `results/witnesses/cyc_v<v>_k<k>.json`;
  - every witness found: `results/*.jsonl` and `results/ext/witness/`;
  - the table runs: `results/ext/`.
- **Checkers.**
  - `verify/pk_verify.py`, with tests in `verify/test_pk_verify.py`, contains two independent implementations that must agree. Run it as `python verify/pk_verify.py cyclic results/witnesses/cyc_v162_k5.json`.
  - `verify/pg35_singer.py` rebuilds the classical (156,6) packing.
- **Lean 4** (toolchain `leanprover/lean4:v4.37.0-rc1`).
  - `lean/Thm_cyclic_v<v>_k<k>.lean` use core Lean only (`lean lean/Thm_cyclic_v162_k5.lean`).
  - `lean/CyclicBound.lean` and `lean/OptimalCyclic*.lean` need Mathlib at the matching revision (`lake env lean ...` inside a Mathlib project).
  - `verify/pk_lean_cert.py` and `verify/make_optimal_lean.py` generate these files from the witnesses.
- **Search code.**
  - `src/pk_cyc.c`: randomised search.
  - `src/pk_cyc_exh.c`: complete searches; its `two` mode handles J = 2.
  - `src/agg_two.py` and `src/agg_cycexh.py`: combine the search slices.
  - `verify/pk_z61.c`: the second, independent complete search for (122,6).
  - `tools/pk.h` and `tools/cc.ps1`: the header and compiler wrapper of the original machine (the clang bundled with Lean). With an ordinary C compiler, only standard headers are needed.
- **Complete-search records** (`results/exhaustive/`):
  - the aggregate outputs of all four searches;
  - per-slice logs for (146,9), (114,8), (122,6) and the small control cases. The `two` mode agreed with the program's `count` mode on (26,4) (1 family), (41,5) (2 families) and five cases with none.
  - The (128,7) slice logs (52 MB) are left out.
- **Documents.**
  - `METHODS.md` describes the methods; `RESULTS.md` holds the results, the witnesses and the commands to check them; `results/*_stage*.md` are the stage reports.
  - They were written during the run. Their file paths are relative to this folder, and in the stage reports `<packing>` stands for it. The scripts find their files from their own location; the C programs write to `logs\` and `results\` under the current directory, so run them from this folder. The run logs and operating notes the documents mention (`STATUS.md`, `RUNBOOK.md`, `logs/`) are not included.
