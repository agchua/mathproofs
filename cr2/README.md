# cr2: small exact values in combinatorial designs and codes

Proofs, witnesses, checkers and small certificates from the research session "cr2" (November 2026). It ran three
tracks: maximal pairs of orthogonal partial Latin squares (`mopls/`), difference covering schemes (`dcs/`) and
identifying codes on Archimedean tilings (`idcode/`).

**How this was made.** All of the work was done by AI agents (Claude, by Anthropic, running in Claude Code), directed
by the owner of this repository. Hand proofs were written by an agent and then read line by line by another agent.
Nothing here has been peer reviewed, and the final review of the main results has not happened yet. Treat every
result as preliminary.

**Status labels used below and in the notes.**
- PROVEN: a written proof that was checked line by line, or an object checked by at least two independently
  written verifiers.
- COMPUTED: the result of a computer search, so it also depends on the encoding and the tools. Where an LRAT
  certificate is mentioned, it was checked by checkers written here; no standard checker (drat-trim, cake_lpr) was
  used.
- REPORTED: taken from the literature, not reproduced here.

## 1. Maximal pairs of orthogonal partial Latin squares (`mopls/`)

F(n) is the smallest number of filled cells in a maximal pair of orthogonal partial Latin squares of order n.
The comparison values are from Donovan, Grannell and Yazici, Des. Codes Cryptogr. 93 (2025) 5099–5113, Table 1.

| n | F(n) here | status | 2025 table |
|---|---|---|---|
| 4 | **8** | witness PROVEN; minimality COMPUTED by two independent methods | 10 |
| 5 | 11 | COMPUTED | 11 |
| 6 | 15 ≤ F(6) ≤ 18 | lower bound COMPUTED | 18 |
| 7 | **19** | PROVEN | 19 (value of a construction) |
| 8 | 24 ≤ F(8) ≤ 26 | lower bound PROVEN | 26 |

- **F(4) = 8** (`RESULT_F4.md`). The 2025 paper lists 10 for n = 4 and says a computer search showed this is least
  possible. Our 8-cell example is `out/w_n4_K8_A.txt`. Minimality: K = 7 is UNSAT by SAT with LRAT proofs, and
  separately an exhaustive branch-and-bound search (no SAT) finds no maximal set of size 7 or less. That search
  also counts the minimum sets: 35,458,560 maximal 8-sets, forming 14 orbits under the full symmetry group (order
  7,962,624).
- **F(7) = 19** (`PROOF_N7.md`, Theorem N7). The lower bound is a hand proof. Its core is cross-checked by computer
  (Section 9): n = 7 with at most 18 cells and the proof's normalisation is UNSAT, and the certificate
  `cnf/e7_K18y_n7.cnf` + `cnf/e7_K18y_n7.lrat` is accepted by three independently written checkers
  (`mopls/verify/cr2_m_lratchk.c`, `dcs/verify/cr2_d_lrat.py`, `idcode/verify/cr2_i_lrat.py`). The upper bound
  is our own example, three orthogonal blocks of orders 3, 3, 1 (`out/w_n7_K19_blk331.txt`).
- **F(8) ≥ 24** (`PROOF_N7.md`, Theorem N8): hand proof. A computer cross-check (n = 8, at most 23 cells, with only
  the proof's pivot normalisation) is UNSAT after 281 s, with no certificate.
- **F(6) ≥ 15**: at most 14 cells is UNSAT in all 49 pieces of a split by maximum line frequency and column
  profile, each piece with a checked LRAT proof. This depends on the symmetry breaking and the split, whose
  soundness is written out in `STATUS.md` but not machine-checked. Work in progress: at most 15 cells is UNSAT in
  48 of the 49 pieces so far.
- **F(n) ≥ ⌈n²/3⌉ + 1 for n = 4, ..., 8 and 16, ..., 20** (`PROOF_LB.md`). The proof of Theorem 2.3 of
  arXiv:2602.09908, stated there for n ≥ 21, works for every n ≥ 3. This gives 18, 23, 87, 98, 109, 122, 135 for
  n = 7, 8, 16, ..., 20, so F(17) ∈ {98, 99} and F(19) ∈ {122, 123} with the published constructions. The cases
  n = 16, ..., 20 also use Tarry's theorem that there is no pair of orthogonal Latin squares of order 6 (REPORTED).

Encoding: `src/cr2_m_gen.py` (usage in its header); `src/cr2_m_n7units.py` adds the normalisation units of
Section 9.

## 2. Difference covering schemes (`dcs/`)

- **CSN(2,5,Z_8) = 9** (`RESULT_S8.md`). There is a 9 × 5 array over Z_8 in which, for every pair of columns, the
  row differences cover all of Z_8, and 8 rows are not enough. PROVEN: the witness passes a Python verifier, a
  separate C checker and a Lean `decide` check (`lean/cr2_d_witness.lean`), and two independent searches found two
  different witnesses; the lower bound q + 1 for even q is a short classical argument, written out in the result
  file. The bounds quoted to us were [9, 13], from Castoldi, Martinhão, Monte Carmelo, Perondi and dos Santos,
  J. Combin. Des. 35(1) (2027), doi:10.1002/jcd.70037. **Novelty is not confirmed**: we could not read that paper's
  full text.
- CSN(2,5,Z_9) = 10 and CSN(2,5,Z_3) = 5 (`RESULT_SIDE.md`): witnesses verified; probably already known.
- `out/` holds the witness arrays; a name such as `cr2_d_q8_N9_k5.txt` gives q, the number of rows N and the
  number of columns k. CSN(2,5,Z_10) = 11 and CSN(2,5,Z_12) = 13 were already known and are not claimed.

## 3. Identifying codes on three Archimedean tilings (`idcode/`)

- **Lower bounds for periodic identifying codes**: density ≥ 3/7 + 1/3626 on 4.6.12, ≥ 37/108 on 3.4.6.4, and
  ≥ 73/252 on the snub square tiling 3².4.3.4 (`RESULT_IDCODE.md`). The bounds we compared with are [3/7, 13/30],
  [1/3, 11/30] and [2/7, 9/28] (R. Sampaio, arXiv:2610.32192v4). In particular no periodic code of density 3/7
  exists on 4.6.12.
- Basis: finite obstructions on patches of 505, 41 and 113 vertices are UNSAT, with LRAT certificates in
  `cnf/patch_*` (CNF, proof, vertex list, centre set, core). The certificates were accepted by the LRAT checkers
  written separately in the three tracks, and `verify/cr2_i_cnfcheck.py` checks that every clause follows from the
  definitions. The counting argument that turns the obstructions into density bounds was checked by hand; the
  3.4.6.4 case also has a hand proof. **Open**: the extension from periodic codes to all codes (an averaging
  argument in `RESULT_IDCODE.md` that has not been checked).
- Searches for periodic codes on 4.6.12 with density below the upper bound 13/30 (COMPUTED, no proofs kept): none
  for any period lattice of index 11, 12, 19 or 20; indices 16–18 are partly done.

## 4. How to check

Python 3 for the `.py` checkers, any C compiler for the `.c` ones, Lean 4 for the `.lean` file. Every script states
its usage in its first lines. Examples, from this folder:

```
python mopls/verify/cr2_m_verify_ref.py mopls/out/w_n4_K8_A.txt mopls/out/w_n7_K19_blk331.txt
cc -O2 -o cr2_m_verify2 mopls/verify/cr2_m_verify2.c && ./cr2_m_verify2 mopls/out/w_n4_K8_A.txt
cc -O2 -o cr2_m_lratchk mopls/verify/cr2_m_lratchk.c && ./cr2_m_lratchk mopls/cnf/e7_K18y_n7.cnf mopls/cnf/e7_K18y_n7.lrat
python dcs/verify/cr2_d_lrat.py mopls/cnf/e7_K18y_n7.cnf mopls/cnf/e7_K18y_n7.lrat
python dcs/verify/cr2_d_verify.py dcs/out
lean dcs/lean/cr2_d_witness.lean
python idcode/verify/cr2_i_lrat.py idcode/cnf/patch_4612_dc_R20.cnf idcode/cnf/patch_4612_dc_R20.lrat
python idcode/verify/cr2_i_cnfcheck.py dc idcode/cnf/patch_4612_dc_R20.cnf idcode/cnf/patch_4612_dc_R20.vertices.txt
```

`mopls/PROOF_N7.md` (Section 9) lists SHA256 values of its witness and certificate files; `.gitattributes` keeps
every file here byte for byte so that they match.

## 5. Not included

- The SAT solver: CaDiCaL 3.0.1, the unmodified binary bundled with the Lean toolchain. Get it from upstream.
- Compiled binaries, the large CNF and proof files (several hundred MB), third-party data files, and our
  literature notes (they contain transcriptions from papers).
