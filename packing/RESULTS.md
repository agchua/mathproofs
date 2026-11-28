# Cyclic difference packings — results of 26–27 November 2026

A (v,k,1) optical orthogonal code / cyclic difference packing is a set of k-subsets ("base blocks") of Z_v whose ordered differences a−b (a≠b in the same block), taken over all blocks, are pairwise distinct. At most J(v,k) = ⌊(v−1)/(k(k−1))⌋ blocks are possible; a code with J(v,k) blocks is called optimal.

Baicheva & Topalova, *On the Existence of Optimal (v,5,1) and (v,6,1) Binary Cyclically Permutable Constant-Weight Codes*, Axioms 15(1):35 (January 2026), §3.1, report that they could not find optimal codes for (v,5,1) with v = 143, 144, 146, 162, 167 and for (v,6,1) with v = 122, 123, 124, 126, and state that existence "remains open". (126,6) was in fact already known (Hetman, arXiv:2401.08274).

## Status after this session

| (v,k) | J | Status | Uncovered nonzero residues |
|---|---|---|---|
| (143,5) | 7 | **optimal code found** | ±8 |
| (144,5) | 7 | **optimal code found** | ±70, 72 |
| (146,5) | 7 | **optimal code found** | ±24, ±56, 73 |
| (167,5) | 8 | **optimal code found** | ±30, ±44, ±83 |
| (123,6) | 4 | **optimal code found** | ±28 |
| (124,6) | 4 | **optimal code found** | ±36, 62 |
| (162,5) | 8 | **optimal (perfect) code found** — every nonzero residue except 81 is a difference | 81 |
| (122,6) | 4 | **optimal (perfect) codes found** — two independent complete searches find exactly the same 330 codes, which fall into 11 classes under the 30 multipliers (26 November, 23:34–23:59) | 61 |
| (126,6) | 4 | already known (Hetman 2024) | – |

Further results, outside the paper's list (26 November 23:58 – 27 November 06:46, two compute turns):

| (v,k) | J | Status | Uncovered |
|---|---|---|---|
| (152,6) | 5 | **optimal (perfect) code found**; listed as open in `lit\extension_scope.md` (the next k=6 case of the form 30s+2 after 122) | 76 |
| k=6, v = 153–180 | 5 | **optimal codes found** for all 28 lengths (wider table, `results\ext\table_k6.md`; 153 and 155–165 in turn 1, 154 and 166–180 on 27 November 05:26–05:43). With (152,6) every length 152–180 now has an optimal code. **(156,6) is not new**: the lines of PG(3,5) under a Singer cycle give an optimal (156,6) code (classical; found by the second literature check `lit\novelty_check_t2.md`, rebuilt here by computation). No known family covers any of the other lengths in the sources checked (`lit\novelty_check.md`, `lit\novelty_check_t2.md`; 175 is an explicit exception of the CCFW family) | see table |
| (242,5) | 12 | **optimal (perfect) code found** — every nonzero residue except 121 is a difference (v = 20·12+2, a perfect-type length); random search, seed 403, 2,560 CPU-s (27 November 06:09). Not known in the sources checked (`lit\novelty_check_t2.md` §1): the only family of this type, Chang–Costa–Feng–Wang (2q,2,5,1), needs q prime, and 121 = 11² | 121 |
| k=5, v = 182–257 | 9–12 | optimal codes found for 70 of 76 lengths (`results\ext\table_k5.md`, plus (242,5) above). Not found within 300 CPU-s: 182 and 222 (cannot exist, ≡ 22 mod 40), 241 (exists by Chen–Zhu), 223, 224, 243. Per-length literature status (`lit\novelty_check_t2.md` §3): 9 found lengths are already covered by known families (185, 195, 201, 202, 205, 221, 244, 248, 255); 59 found lengths (242 among them) are not covered by any family found; for 225 and 245 it depends on how a family statement is read | see table |
| (114,8) | 2 | no perfect code: complete search, one implementation, not cross-checked | – |
| (128,7) | 3 | no perfect code: complete search, one implementation, not cross-checked | – |
| (146,9) | 2 | no perfect code: complete search (64 slices, 61,645 CPU-s, finished 27 November 17:25), one implementation, not cross-checked | – |

## Witnesses (one per case; more in `results\cyc_v<v>_k<k>.jsonl`)

**(143,5), 7 blocks**
`{0,10,16,39,53} {0,25,28,49,82} {0,4,40,62,88} {0,31,32,44,78} {0,7,18,45,87} {0,2,19,70,79} {0,15,20,50,91}`

**(144,5), 7 blocks**
`{0,14,20,27,46} {0,5,40,49,94} {0,21,25,37,59} {0,24,47,57,86} {0,2,17,65,68} {0,8,36,77,88} {0,18,60,61,91}`

**(146,5), 7 blocks**
`{0,2,11,41,49} {0,13,20,57,79} {0,5,6,58,68} {0,18,35,69,100} {0,16,28,43,76} {0,14,50,54,75} {0,19,42,45,74}`

**(167,5), 8 blocks**
`{0,1,8,13,23} {0,21,25,39,66} {0,9,20,67,116} {0,28,57,90,127} {0,2,56,91,94} {0,19,43,74,106} {0,17,65,81,115} {0,6,42,88,114}`

**(162,5), 8 blocks — perfect**
`{0,15,21,26,59} {0,8,36,66,98} {0,29,42,54,89} {0,19,46,56,107} {0,1,17,40,93} {0,2,20,24,87} {0,7,48,57,91} {0,3,52,83,97}`

**(123,6), 4 blocks**
`{0,2,3,14,50,85} {0,20,26,39,69,92} {0,4,9,25,33,67} {0,15,22,32,59,77}`

**(124,6), 4 blocks**
`{0,5,19,22,45,75} {0,15,44,48,50,82} {0,13,20,31,41,78} {0,1,9,25,52,64}`

**(122,6), 4 blocks — perfect** (one of the 11 multiplier classes; all 11 are in `results\cyc_v122_k6.jsonl`)
`{0,6,9,24,28,36} {0,2,31,48,71,87} {0,5,26,67,68,78} {0,7,32,45,65,79}`

**(152,6), 5 blocks — perfect**
`{0,5,6,22,52,63} {0,13,36,50,69,104} {0,18,20,44,71,110} {0,10,31,65,74,103} {0,8,12,15,40,85}`

**(242,5), 12 blocks — perfect**
`{0,19,22,43,78} {0,54,65,80,154} {0,5,25,92,161} {0,34,71,72,135} {0,18,49,95,152} {0,16,61,68,109} {0,4,62,102,132} {0,32,42,55,115} {0,50,97,125,176} {0,14,99,105,138} {0,12,94,96,123} {0,9,17,53,129}`

The k=6 table witnesses (153–180) are in `results\witnesses\cyc_v<v>_k6.json`.

## (122,6): how the count was established

A parity argument (a block with a even points has a(k−a) odd differences) forces every perfect (122,6) code to have block types {5,8,8,9} by number of odd points, so it has exactly one block of type 5. Two programs searched all codes completely, written separately and working in different coordinates:

| total | `src\pk_cyc_exh.c` (distance masks over Z_122) | `verify\pk_z61.c` (Z_2 × Z_61) |
|---|---|---|
| type-5 blocks up to translation and reflection | 913,836 | 913,836 |
| disjoint type-5/type-9 pairs | 9,347,293,830 | 9,347,293,830 |
| perfect codes | 330 | 330 |
| classes under the 30 multipliers u ~ −u | 11 | 11, the same 11 |

CPU time: 1,295 s and 2,268 s. The 330 codes are what both complete searches find, a computational classification rather than a proof; neither program has been checked by a third party.

## How each witness was checked

1. `verify\pk_verify.py` — written independently of the search program; two implementations (unordered circular distances, and ordered differences mod v) that must agree. Every line of every witness file passes.
2. A third, separate inline check of the ordered differences (count = J·k(k−1), all distinct, none zero, none equal to v/2).
3. A Lean 4 certificate per case, core Lean only, proved by `decide` (kernel evaluation); `#print axioms` reports no axioms. Files: `lean\Cert_cyclic_v<v>_k<k>_b<J>_axioms.lean`. Each file contains the Boolean checker `cyclicOK` (block sizes, range, no zero or antipodal distance, all distances distinct) and the theorems `cyclicOK v k witness = true` and `witness.length = J`.
4. A Lean 4 theorem per case that does not go through the Boolean checker: `lean\Thm_cyclic_v<v>_k<k>.lean` defines `IsCyclicPacking v k blocks` (every block has k distinct points below v, and equal ordered differences mod v force the same block and the same ordered pair) and proves `∃ blocks, blocks.length = J ∧ IsCyclicPacking v k blocks` by `decide +kernel`, again with no axioms. `lean\Thm_negative_controls.lean` shows the definition rejects a witness with one point changed. The counting bound itself is not formalised.

Re-run, from `C:\Users\User\mamser\packing`:

```powershell
python verify\pk_verify.py cyclic results\cyc_v143_k5.jsonl
```

```powershell
& "C:\Users\User\.elan\toolchains\leanprover--lean4---v4.37.0-rc1\bin\lean.exe" lean\Cert_cyclic_v143_k5_b7_axioms.lean
```

## How they were found

`src\pk_cyc.c`: enumerate every valid base block up to translation and reflection as a bitmask of its distances, then a randomised depth-first search that always branches on the smallest uncovered distance, with restarts. First witness after 0.1–1 CPU-second for k=5 and about 50 CPU-seconds for k=6. The January 2026 paper used a fixed-order backtracking search with isomorph rejection, stopped after several days; random restarts avoid being trapped in one barren part of the tree.

## Caveats

- Novelty rests on a literature audit (`lit\cyclic_audit.md`) that read the January 2026 paper, its two 2026 follow-ups and the main older families, and found nothing settling these seven cases. Google Scholar, MathSciNet and zbMATH were not searched, and some older primary sources were read only through summaries. Treat "new" as provisional until someone in the field confirms.
- The existence theorems are stated over lists of natural numbers in core Lean, not with Mathlib's `ZMod` or design-theory definitions. The upper bound J(v,k) is formalised separately with Mathlib (`lean\CyclicBound.lean`), and `lean\OptimalCyclic.lean` combines the two into "the maximum is exactly J" for the first seven cases (checked 26 November, 23:46). `lean\OptimalCyclic2.lean` and `lean\OptimalCyclic3.lean` do the same for (122,6), (152,6), (242,5) and every k=6 length 153–180 (checked 27 November, 06:14 and 06:18). All 38 statements depend on the axioms propext, Classical.choice and Quot.sound. The k=5 table lengths have no Lean statements.
- (162,5) and (122,6) were the two cases of the form v = k(k−1)t+2 that the January 2026 paper singled out; both are now settled. For (162,5), 17 perfect codes were found, the first after 13 CPU-seconds of search. For (122,6) a random search found nothing in 96 CPU-seconds, and the complete searches above found the 330 codes.
- (152,6) was found by the random search (seed 301, 361 CPU-s); the table run with a different seed did not find it within 1,200 CPU-s. "Not found" in the tables means only that the CPU limit ran out.
- A perfect (v,k) code of this form is the same thing as a cyclic (v,2,k,1) relative difference family. A search of that literature (`lit\novelty_check.md`, 27 November) found no earlier construction for (122,6), (152,6), (162,5) or the k=6 lengths 152–165, and no known result about (114,8) or (128,7). A second round (`lit\novelty_check_t2.md`, 27 November morning) found nothing for (242,5) or the k=6 lengths 172–180. It also corrected the first round: (156,6) is classical (PG(3,5)). Google Scholar and MathSciNet were still not searched, and the recursive constructions of Yin (1998), Fuji-Hara–Miao (2000) and Chang–Miao (2003) were not read.
