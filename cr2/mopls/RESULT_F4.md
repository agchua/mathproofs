# F(4) = 8: minimum maximal pair of orthogonal partial Latin squares of order 4 (cr2 mopls track, 2026-11-26/27)

**Statement.** The least number of filled cells in a maximal pair of orthogonal partial Latin squares of
order 4 is 8. Equivalently: the smallest C in [4]^4 such that two tuples of C agree in at most one coordinate
and every tuple of [4]^4 agrees in at least two coordinates with a member of C has |C| = 8.
Existence: PROVEN (explicit witness, two verifiers, core Lean, hand check). Minimality: COMPUTED twice
(SAT with checked LRAT proofs; an independent exhaustive search).

**Prior claim.** D. M. Donovan, M. J. Grannell, E. S. Yazici, Des. Codes Cryptogr. 93 (2025) 5099-5113,
DOI 10.1007/s10623-025-01704-x (open access, CC BY 4.0), Table 1: n = 4, partition 3+1+0, F = 10; the text
says a computer search shows "these values of F are least possible for n = 4, 5" (as transcribed in
lit\AUDIT.md from https://link.springer.com/article/10.1007/s10623-025-01704-x, read 2026-11-26).
arXiv:2611.13961v1 (same authors, Nov 2026): read in full (all 25 pages) by a separate reading agent, notes in
lit\R5_NOTES.md: it states no value or bound for k = 2 and n <= 20, never mentions order 4, reports no computer
search, and neither repeats nor corrects the 2025 values or the 2025 computer-search claim. Our n = 5 value agrees with the paper (11).

**Witness** out\w_n4_K8_A.txt (row col sym1 sym2): 0010 0331 1100 1322 2032 2223 3113 3201
```
first square   second square        every row, column, symbol class used exactly twice;
1 . . 3        0 . . 1              all six coordinate-pair projections are Hamiltonian
. 0 . 2        . 0 . 2              8-cycles of K_{4,4}; no block structure
3 . 2 .        2 . 3 .
. 1 0 .        . 3 1 .
```
**Why it is maximal** (an entry pair (x,y) fits an empty cell iff x is new to its row and column in square 1,
y likewise in square 2, and (x,y) is an unused pair; used pairs: 10 31 00 22 32 23 13 01):
(0,1): x in {2}, y in {2}, pair 22 used. (0,2): no x (row {1,3}, column {2,0}). (1,0): no x ({0,2},{1,3}).
(1,2): x in {1,3}, no y (row {0,2}, column {3,1}). (2,1): no x ({3,2},{0,1}). (2,3): x in {0,1}, y in {0},
pairs 00, 10 used. (3,0): x in {2}, no y ({3,1},{0,2}). (3,3): no x ({1,0},{3,2}). All 8 empty cells blocked.
A second witness out\w_n4_K9_B.txt (row frequencies 2,2,3,1) is in STATUS.md section 0.

**Checks of the witness**
- verify\cr2_m_verify_ref.py (the brief's reference code): `w_n4_K8_A.txt n=4 |C|=8 PASS`.
- bin\cr2_m_verify2.exe (C; pairwise agreement + 4-clique search in the unused-pair graph): `PASS`.
- lean\MoplsF4.lean (core Lean 4.37.0-rc1, no Mathlib) via `cr2\tools\lean_check.ps1 lean\MoplsF4.lean`:
  `packing W = true`, `maximal W = true`, `packing Wbroken = true`, `maximal Wbroken = false` (Wbroken = W minus
  0010; 0010 itself is then uncovered), all `by decide`; exit 0; `#print axioms` for each: `[propext]`.

**Minimality, method 1: SAT** (src\cr2_m_gen.py; specification in its docstring and STATUS.md section 2).
Variables z_t, pair variables y, triple variables w; at-most-one per pair value by the product encoding
through w; saturation clause per tuple; cardinality by sequential counters. Symmetry breaking S1-S7
(relabel rows, columns, symbols so row 0 is (0,i,i,i), i < f, then order rows / columns / symbols by
column 0 and row 1); soundness proofs: STATUS.md section 3; empirical check: 180 random symmetric images
canonicalised, 0 clause violations (negative control: 35/96 fail). Validated on n = 3 (SAT and brute
force agree: F(3) = 3) and n = 5 (F(5) = 11, as published). n = 4, K = 7 (CaDiCaL 3.0.1, light_run):
- `v4_K7_B` (S1+S2 only, card z): UNSAT, 30.1 s, proof 121.7 MB -> `LRAT CHECK OK ... step id 307528`.
- `v4_K7_Y2` (S1+S2, card y): UNSAT 7.5 s, 22.7 MB -> `LRAT CHECK OK ... step id 87145`.
- `v4_K7_C` (S1-S7): UNSAT 1.1 s, 3.45 MB -> `LRAT CHECK OK ... step id 25254` (proof kept).
- `v4_K7_D` (S1-S7, card y): UNSAT 1.0 s, 3.49 MB -> `LRAT CHECK OK ... step id 18456`.
Command: `light_run.ps1 -Exe cr2_cadical.exe -ArgLine " --report=false --lrat --no-binary -w X.sol X.cnf X.lrat"`;
checker: `bin\cr2_m_lratchk.exe X.cnf X.lrat` (my RUP-only checker; it rejects a corrupted proof). K = 9 and
K = 8 are SAT, even without symmetry breaking (`v4_K8_A`, 0.12 s), giving the witness above.

**Minimality, method 2: exhaustive search** (src\cr2_m_exh.c; fix 0000 in C, which loses nothing since the
relabelling group is transitive; covering branch-and-bound that produces each maximal set exactly once).
- `cr2_m_exh.exe 4 8 force 50`: `COMPLETE after 2.78 s, 7196249 nodes`; maximal sets of size 1..7: `0`;
  size 8: `1108080` containing 0000, so 1108080 * 256 / 8 = 35,458,560 maximal 8-sets.
- `cr2_m_exh.exe 4 8 force 50 orbits`: `14` orbits under S_4 wr S_4 (order 7,962,624), `moves leaving the
  list: 0`, `sum of orbit sizes: 35458560`; stabiliser orders 24,16,2,48,64,16,8,4,4,1,1,8,2,2, each equal to a
  brute-force recount. Representatives (all pass both verifiers, logs\verify_orb4.txt): data\orb4_00_stab24.txt
  ... data\orb4_13_stab2.txt. 11 orbits are 2-regular; 3 have one coordinate with frequencies 3,2,2,1.
- Sanity: `cr2_m_exh.exe 3 3 all 50 orbits`: 216 maximal 3-sets, 1 orbit, stabiliser 144 (= brute force).

**SHA256** (files kept)
29E6301958A6B83A89450207B0FEE9EDC84C7A1912511878EC806BB43FF6EB1E out\w_n4_K8_A.txt
8A712FE6180DD3F357EDA4C4FB832D6AE2ECED219AD80DC0B153E21E3C36F701 out\w_n4_K9_B.txt
778A245D76C6A92FDF2FDBF634D1043A9D55E8051369B21C2579A9E22EC77F52 lean\MoplsF4.lean
41479A6661987018094A586A1DAF5D18AE5CBF200C2373FE69836A6486391566 cnf\v4_K7_C.cnf ; 8C6FE2323B6348A3848F9DED6760B6E8BFAF55462CE939302B6300C41B46C009 cnf\v4_K7_C.lrat
D29D4A4BF6FB66AF87203AA2857C5BC392798BDD9702ABA297FD1598F0923EE7 cnf\v4_K7_B.cnf ; 886A01A80F479A5CF79E7701B92590772A892AFE8A261F98065592E24A53265E cnf\v4_K7_D.cnf
30470119BA751C57432497911C543EAEC69FD05C82AD33A38E398ACFFBB1438E src\cr2_m_gen.py ; 5B1D573B305F6641E8948C25E177BC6E2CD2156469A8DB7BF0E98770315AC0E3 src\cr2_m_exh.c
orb4_00..13: 2F250B35..73A9 DAF19B6A..30DC 35DEC051..79DF A58C2946..5AB4 7A711D4B..40AC C3331171..2DD8 6F81AFB9..30BC
             BDF6A661..404A EF690490..BD6A 1526A1E7..347C E6811A5E..7C86 1A9CAFB4..05DC 26BF8400..3885 53265A00..1D09
(full orbit-file hashes: `Get-FileHash data\orb4_*.txt`). Other proofs were deleted after their check.

## Separately: F(6) >= 14 (COMPUTED)

Split by f = the maximum frequency of a line (row, column, first or second symbol). Permuting coordinates
and relabelling makes a line of maximum frequency row 0, so every MOPLS(6) with <= K cells satisfies one of
the six CNFs "D + every line has <= f entries + row 0 = (0,i,i,i), i < f" (f = 1..6; proof: STATUS.md
section 3, --maxline). K = 12: all six UNSAT (0.06/0.06/18.6/12.7/5.4/1.9 s); K = 13: all six UNSAT
(0.09/0.11/55.7/31.0/15.5/4.0 s); all 12 LRAT proofs passed cr2_m_lratchk (logs\lratcheck.txt), then were
deleted for disk (CNFs ms6_K1[23]_M*.cnf and command lines kept; regenerable by src\cr2_m_gen.py).
So 14 <= F(6) <= 18 (upper bound: R6 Table 1). Caveats: rests on the soundness of S1-S7 and the maxline
split (written proofs + the empirical test, not machine-checked), on the encoding (validated n = 3, 4, 5),
and on one proof checker written by this track; not independently reproduced. K = 14: f = 1, 2, 5, 6
UNSAT, f = 3, 4 queued for HEAVY. The published lower bound ceil(36/3) = 12 (arXiv:2602.09908, Thm 2.1).
