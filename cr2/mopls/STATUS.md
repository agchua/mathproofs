# mopls track (cr2) - STATUS, 2026-11-27 (third round, about 01:00; round 5 added 10:05)

## Round 5 (LIGHT feasibility tests, 2026-11-27 09:40-10:00, track agent)

All runs: CaDiCaL 3.0.1 through tools\light_run.ps1 (60 s wall-clock kill) with `--lrat --no-binary`; every UNSAT
proof was checked by bin\cr2_m_lratchk.exe (logs\lratcheck.txt) and deleted. CPU = CaDiCaL process time. Lines in
logs\runs.txt. Everything here is COMPUTED; nothing new is PROVEN.

**F(6) >= 16 (n = 6, K = 15): not realistic with certificates in the K = 14 split. NOT queued.**
CNFs: data\k15_specs.txt (the K = 14 lines of data\split_specs.txt and data\round3_cubes.txt with K = 15) gives
cnf\ms6_K15_M{1,2,5,6}.cnf and the 45 cubes cnf\cu6_K15_M3_*, cu6_K15_M4_* (18 MB, kept; `cr2_m_prep.py gen:k15_specs.txt`
regenerates them in 12 s).

| piece | K = 14 CPU | K = 15 result | K = 15 CPU | proof |
|---|---|---|---|---|
| M1 | 0.08 s | UNSAT | 0.08 s | 0.09 MB, checked |
| M2 | 0.09 s | UNSAT | 0.11 s | 0.07 MB, checked |
| M6 | 12.7 s | UNSAT | 29.0 s | 80.9 MB, checked |
| M5 | 48.8 s | TIMEOUT | - | 144.6 MB written by the kill |
| cube M3_222 | 6.1 s | UNSAT | 29.8 s | 66.8 MB, checked |
| cube M4_2222 | 4.3 s | UNSAT | 12.5 s | 29.5 MB, checked |
| cube M4_4432 | 2.4 s | UNSAT | 33.0 s | 91.9 MB, checked |
| cube M4_4422 | 10.5 s | TIMEOUT | - | 115.1 MB by the kill |
| cube M4_3332 | 14.6 s | TIMEOUT | - | 143.2 MB by the kill |
| cube M3_333 | 28.4 s | TIMEOUT | - | 141.8 MB by the kill |

K = 14 cube times of the HEAVY runs are from logs\heavy\cu6_K14_*.log (the slowest K = 14 cube was M3_332, 48.6 s).
From K = 14 to K = 15 the time grew x2.3 to x13.7 where both runs finished, and at least x4 where K = 15 timed out.
Open at K = 15: M3, M4 (42 of 45 cubes not settled) and M5. Estimate for the whole set: 259 CPU-s at K = 14 times 5-10,
about 20-45 CPU-min without proofs. Proofs grow at 2.5-3 MB per CPU-second, so every piece above about 85 CPU-s passes
the 250 MB cap: probably M5 and the 8 cubes that took >= 7 s at K = 14, maybe more (M4_4432 went from 2.4 s to 33 s,
92 MB). With 4 threads the concurrent proofs
would also pass the 380 MB track limit. A certificate needs a finer split of those pieces first (M5 with --colprof
gives 126 cubes for f = 5). The bound stays F(6) >= 15 (COMPUTED, all proofs checked).

**Theorem N8 certificate (cnf\e8_K23y_n8.cnf in cubes): the k = 6 cell split is too weak. NOT queued.**
- src\cr2_m_cubes.py (new). `write` = selftest (a clean toy split must be accepted and four corruptions rejected:
  flipped unit, changed base clause, extra unit, missing cube; PASSED), then the 2^k cubes, the manifest
  data\<tag>_manifest.txt, queue lines data\<tag>_queue.txt, then `verify`. `verify` checks that every cube file is the
  base byte for byte after its header (same variable count, clause count + k) followed by exactly its k units in
  manifest order; that the 2^k sign patterns read from the files are distinct (so all are present); and that the
  SHA-256 of the base and of each cube match the manifest.
- Split: the y01 ("cell filled") variables of cells (0,1), (1,0), (2,2), (2,3), (3,2), (3,3) = vars 4098, 4105, 4115,
  4116, 4123, 4124; 64 cubes cnf\cb8_K23n8_<bits>.cnf (bit i = sign of var i), 1.14 MB each. Verify: `CUBES VERIFIED`
  (64 files, all 2^6 patterns, base SHA-256 B91FE6D3...).
- Test: cb8_K23n8_111001 ((0,1), (1,0), (2,2), (3,3) filled, (2,3), (3,2) empty) TIMEOUT at 60 s, 63.0 MB of proof by
  the kill; cb8_K23n8_001001 TIMEOUT, 89.2 MB. Each cube costs more than about 50 CPU-s, over 1/5 of the whole base
  (262 CPU-s without proof). Local cells barely split the work: the base stays symmetric in rows 2..7, columns 2..7,
  first symbols 1..7 and second symbols 2..7. 64 such cubes would need >= 55 CPU-min and 64 proofs of >= 60-90 MB.
  At n = 8 the proof grows at 1.1-1.6 MB per CPU-second, so a whole-base text proof would be about 300-420 MB.
- Kept: the two tested cubes (2.3 MB). The other 62 were deleted (67 MB). `cr2_m_cubes.py write cnf\e8_K23y_n8.cnf
  cb8_K23n8 0.1,1.0,2.2,2.3,3.2,3.3 8` rewrites all 64 identically (same SHA-256 as in the manifest) in 5 s.
- Not tried (time box): (a) binary LRAT (drop --no-binary; typically 2-3x smaller, not measured here), which needs a
  binary reader in verify\cr2_m_lratchk.c, and might bring the whole-base proof under the cap; (b) breaking the
  residual symmetry of the n8 normalisation (needs a soundness argument), or a split on global quantities such as the
  frequencies of rows and columns 0, 1; (c) a HEAVY probe of the two kept cubes without proof (commented lines in
  data\heavy_queue.txt section 7) to measure the true time per cube.

## Third round

**Lower bounds, PROVED HERE (PROOF_LB.md):** F(n) >= ceil(n^2/3) + 1 for n = 4, 5, 6, 7, 8, 16, 17, 18, 19, 20,
i.e. 7, 10, 13, 18, 23, 87, 98, 109, 122, 135. Read in full from arXiv:2602.09908v1 (2026-11-27): the proof of
Theorem 2.3 (stated for n >= 21) uses only m = floor(n/3) >= 1. n >= 21 is needed only for the
construction. PROOF_LB.md writes the whole argument out (Lemmas A, B, Theorem C = inequality (1),
Corollary D, Theorem E for all n >= 3, Corollary F). n = 7, 8 are elementary (they need only "no OLS(2)");
n = 16..20 use Tarry's theorem (no OLS(6), REPORTED). So **F(7) >= 18 and F(8) >= 23 are now proved**, and
our n = 7, K = 17 and n = 8, K = 22 SAT runs are only cross-checks.
n = 17 at 98 cells: m = 5, t in {11, 12}, frequency slack 1, sum slack <= 2. n = 19 at 122 cells: m = 6,
t = 12 only (t = 13 needs F >= 127). These constraints are derived, but neither case is excluded
(PROOF_LB.md, last section).

**Cubes for n = 6, K = 14, f = 3, 4 (--colprof).** Extra symmetry step 1': after Step 1 (row 0 =
(0,i,i,i), i < f), the f row-0 tuples may be permuted simultaneously (relabel the values i < f in
columns, first and second symbols by the same permutation). Choose the order that makes the
frequencies of columns 0..f-1 non-increasing. Steps 2-5 never move columns < f and never change column
frequencies (Step 4 permutes columns >= f only; Steps 2, 3, 5 relabel symbols >= f or permute rows).
Maxline (Step 0) is unaffected. So "freq(col 0) >= ... >= freq(col f-1)" is sound with s1..s7, maxline and
rowf. Each column j < f has between 1 entry (it holds (0,j,j,j)) and f entries (maxline). The cubes are
the non-increasing profiles in [1, f]^f: 10 for f = 3 and 35 for f = 4. They are disjoint and
exhaustive, so each cube needs no further symmetry argument. Empirical test: verify\cr2_m_canon_test.py
(step 1' added; negative control skip=1), logs\canon_test.txt.

**Symmetric search (--aut).** An imposed automorphism g is encoded as z_t -> z_{g(t)} for all t, so that
g(C) = C. It is never combined with s1..s7. **A failed symmetric search proves nothing about the
unrestricted problem**: UNSAT there means only "no solution invariant under that g".
Automorphism groups of the 14 order-4 optima (bin\cr2_m_aut.exe, logs\aut_n4.txt): orders 24, 16, 2, 48,
64, 16, 8, 4, 4, 1, 1, 8, 2, 2 (equal to the stabiliser orders found by the orbit count). The elements
are mostly involutions: value involutions in 2-4 coordinates, or a swap of two coordinates combined
with value permutations. Orbits 00 and 03 also have order-3 elements cycling three coordinates; orbit
04 has elements of order 4 and 8 built on the coordinate 4-cycle.
Searches run, each 60 s in LIGHT with --card y and no symmetry breaking. Types: c3 = coordinate 3-cycle,
c4 = coordinate 4-cycle, tsw = (rows cols)(sym1 sym2), tr = rows<->cols, inv = value involution in all
coordinates, v33 = (3-cycle)(3-cycle), v5 = 5-cycle, v42 = 4-cycle + 2-cycle.
- n = 6, K = 17: tr UNSAT 0.4 s (trivial: (r,c,a,b) and (c,r,a,b) agree twice); v5 UNSAT 1.0 s;
  v42 UNSAT 0.8 s; c3, c4, tsw, inv, v33 TIMEOUT.
- n = 7, K = 18: c3 UNSAT 54 s; v33 UNSAT 4.4 s; v5 UNSAT 1.0 s; c4, inv TIMEOUT.
- n = 8, K = 25: v5 UNSAT 2.7 s; c3, c4, inv, v33 TIMEOUT.
- **No symmetric witness found.** The UNSAT lines mean only "no MOPLS with <= K cells is invariant
  under that g". n = 16..20 were not attempted (the CNFs have over a million clauses).
**Cube timings (LIGHT, LRAT-checked):** cu6_K14_M3_222 6.1 s, M3_333 28.4 s, M3_221 0.8 s, M4_2222 4.3 s.
41 cubes remain and are queued (RUN_QUEUE.md).

# (second pass, about 23:50)

## Second pass (after the coordinator's go-ahead): open-case results, K by K

All runs: CaDiCaL 3.0.1 through light_run, 60 s wall-clock kill (about 10-20 s CPU on this machine).
D = --card y + s1..s7; Y = --card y, no symmetry breaking; M<f> = D + --maxline --rowf f.

| n | K | result | runs |
|---|---|---|---|
| 6 | 17 | TIMEOUT | D, Y, M3, M4 |
| 6 | 16, 15 | TIMEOUT | D |
| 6 | 14 | open | D TIMEOUT; M1, M2, M5, M6 UNSAT (proofs checked); M3, M4 queued |
| 6 | 13 | **UNSAT** | D TIMEOUT; M1..M6 0.09 + 0.11 + 55.7 + 31.0 + 15.5 + 4.0 s, all 6 proofs checked |
| 6 | 12 | **UNSAT** | D 24.7 s (no proof); M1..M6 0.06 + 0.06 + 18.6 + 12.7 + 5.4 + 1.9 s, all 6 LRAT proofs checked |
| 7 | 18 | TIMEOUT | D, Y, M3 |
| 7 | 17 | open | M1, M2, M7 UNSAT (proofs checked); M3..M6 TIMEOUT |
| 8 | 25 | TIMEOUT | D, Y, M4 |
| 8 | 22 | open | M1, M2 UNSAT (proofs checked); M8 TIMEOUT; M3..M7 queued |

No witness was found for n = 6, 7, 8 (a timeout proves nothing).
- **F(6) >= 14, COMPUTED** (K = 12 and K = 13 UNSAT in all six f cases, every proof LRAT-checked).
  This is one more than the audit's DERIVED bound 13. M2 at K = 12 (every line used at most twice)
  contains the 2-regular case (all 24 lines used exactly twice), the equality case of Theorem 2.1 of
  arXiv:2602.09908: none exists.
- Exhaustive search, independent of SAT (src\cr2_m_exh.c, section B): n = 4 has no maximal set of
  size <= 7 (COMPLETE, 2.8 s), so **F(4) = 8 holds by two independent methods**.
- Orbit count for n = 4: 35,458,560 maximal sets of size 8, in **14 orbits** under the full
  symmetry group of order 7,962,624 (section B).

## 0. Difference from the brief (first pass)

The validation step disagrees with the published computer result for n = 4, so, as the brief
instructs, the open cases (n = 6, 7, 8) were NOT run in the first pass. The coordinator then
said to go on (second pass above).

- **n = 4: an MOPLS(4) with 8 filled cells exists** (file `out\w_n4_K9_B.txt`, printed below).
  PROVEN: explicit object; both independent verifiers accept it, and I checked all 8 empty cells by hand.
  The brief and the source say 10 is least possible for n = 4: R6 = Donovan, Grannell, Yazici,
  Des. Codes Cryptogr. 93 (2025) 5099-5113, Table 1 (n = 4: partition 3+1+0, F = 10) and the text
  "A computer search shows that these values of F are least possible for n = 4, 5" (REPORTED, as
  transcribed in lit\AUDIT.md from https://link.springer.com/article/10.1007/s10623-025-01704-x,
  read 2026-11-26 by the audit agent). The definitions agree: maximal = no entry pair can be put
  into any empty cell, which is exactly "every tuple of [n]^4 agrees in >= 2 coordinates with a
  chosen tuple".
- **F(4) = 8**: K = 7 is UNSAT. COMPUTED, with LRAT proofs checked by my own checker (section 4).
- **n = 5**: see section 4 (K = 11 SAT, K = 10 UNSAT agrees with the published 11).
- The newer preprint R5 (arXiv:2611.13961, Nov 2026, 25 pp.) could not be read (no HTML); it may
  already correct the small values. Novelty is for the coordinator to check.

```
8-cell MOPLS(4) (rows 0..3, columns 0..3; first square | second square; . = empty)
0 1 . .    0 1 . .
. 2 . 0    . 0 . 2
3 . 2 1    2 . 1 3
. . 3 .    . . 3 .
tuples (row col sym1 sym2): 0000 0111 1120 1302 2032 2221 2313 3233
```

## 1. Frontier (from lit\AUDIT.md, read-only; no new web reading by this agent)

R6 Table 1: F = 10, 11, 18, 19, 26 for n = 4..8 (constructions); "least possible for n = 4, 5" by
computer search; n = 6, 7, 8 "nothing smaller found". Lower bound F >= ceil(n^2/3) (P-2602
Theorem 2.1, arXiv:2602.09908). The audit's DERIVED +1 (13, 18, 23 for n = 6, 7, 8) is unverified.

## 2. Encoding (src\cr2_m_gen.py; the docstring is the specification)

Variables: z_t (t in [n]^4, var 1 + ((t0 n + t1) n + t2) n + t3), y[s][a][b] for the 6 coordinate
pairs, w[T][a][b][c] for the 4 coordinate triples ("some chosen tuple has these 3 coordinates").
- z_t -> w[T](t_T) (4 per t); w -> OR of its n z's; w -> y for its 3 pairs; y -> OR_c w[T](a,b,c)
  for one triple T containing the pair. So y and w are exactly the ORs of their z's.
- At-most-one per (s,a,b), default **product encoding through w** (`--amo prod`): for every triple
  T, pair s inside T and value of s, pairwise AMO over the n w's along the third coordinate. Two
  distinct chosen tuples equal on pair (i,j) differ in k or in l, so they violate the AMO of triple
  (i,j,k) or of triple (i,j,l); conversely a packing satisfies every such AMO. Size 12 n^2 C(n,2)
  binary clauses. Alternative `--amo seq`: Sinz sequential counter over the n^2 z's of each group.
- Saturation: for every t, OR over the 6 pairs of y[s](t_s).
- Cardinality (Sinz sequential counter): `--card z` sum z <= K (the brief's default);
  `--card y` sum_{a,b} y[s][a][b] <= K for each of the 6 pairs; `--card zy` both. `--card y` alone is
  exact: z -> y01 and the AMO make the true y01 variables exactly the filled cells, so
  sum y01 = |C|; for a genuine C with y = OR, sum y[s] = |C| for every s.
- Soundness of the whole encoding: a genuine MOPLS with <= K cells, with w, y set to the ORs,
  satisfies every clause; conversely the z's of any model form a packing (AMO), are maximal
  (saturation -> some y -> some w -> some z in the group) and have <= K tuples.

## 3. Symmetry breaking and why each switch is sound

Symmetries used: independent relabelling of the values in each coordinate (preserves agreement
counts, hence packing, maximality and |C|), and (for --maxline only) permuting the 4 coordinates.
Each claim below: every MOPLS C can be mapped by symmetries to one satisfying ALL switches used.
The steps are applied in this order; each step preserves what the earlier ones established.

- Step 1 (S1, S2). C is nonempty (some tuple must cover (0,0,0,0)). Move a nonempty row to row 0.
  Its tuples (0,c_i,a_i,b_i), i < f, have distinct c_i, distinct a_i and distinct b_i (pairs
  (row,col), (row,sym1), (row,sym2)). Relabel columns c_i -> i, first symbols a_i -> i, second symbols
  b_i -> i. Now row 0 = {(0,i,i,i) : i < f}, f >= 1: S1 (z(0,0,0,0)) and S2 (no other row-0 tuple;
  u_c = z(0,c,c,c) is a prefix: u_c -> u_{c-1}). From here on only rows other than 0 are permuted,
  and only values >= f are relabelled in coordinates 1, 2, 3; these keep S1, S2. Note u_c false
  <=> c >= f.
- Step 2 (S7). Let A = first symbols >= f occurring in column 0. Relabel first symbols >= f so that
  A = {f, ..., f+|A|-1}. Clause: y12(0,v) -> u_{v-1} or y12(0,v-1) for v >= 1.
- Step 3 (S3, S4). Rows r >= 1 with an entry in column 0 have pairwise distinct first symbols there
  (pair (col,sym1)). Permute rows 1..n-1: those rows first, by increasing first symbol of the
  column-0 entry, then the others. Clauses: y01(r+1,0) -> y01(r,0); not(w012(r,0,v) and
  w012(r+1,0,v')) for v' <= v. Keeps S7 (a statement about column 0 as a set).
- Step 4 (S5). Columns c >= f have no row-0 entry. Permute them: those with a row-1 entry first, by
  increasing first symbol of that entry (distinct: same row), then the others. Column 0 is not moved
  (f >= 1), so S3, S4, S7 survive. Clauses (for c >= 1, active when u_c is false, i.e. c, c+1 >= f):
  u_c or not y01(1,c+1) or y01(1,c); u_c or not(w012(1,c,v) and w012(1,c+1,v')) for v' <= v.
- Step 5 (S6). Reading column 0 down rows 1, 2, ..., list its second symbols that are >= f:
  b_1, b_2, ..., b_h (distinct). Relabel second symbols >= f with b_i -> f+i-1. No earlier step
  involves second symbols >= f. Clause: w013(r,0,v) -> u_{v-1} or OR_{1<=r'<r} w013(r',0,v-1).
  (Row 0's column-0 entry has second symbol 0 < f, so the earlier occurrence is in a row >= 1.)
- --rowf F fixes f = F: a case split (an UNSAT claim needs every F = 1..n).
- --maxline: before Step 1, choose a line (row, column, first-symbol or second-symbol class) of
  maximum frequency, permute coordinates so it is a row and relabel it row 0. Steps 1-5 do not change
  line frequencies and keep row 0, so every line has <= f entries, f = |row 0|. Encoded with unary
  "at least j" counters per line: (at least k+1 in a line) -> u_k.

Empirical check of these proofs (verify\cr2_m_canon_test.py): random symmetric images (random
relabelling of each coordinate and random coordinate permutation) of every known witness are
canonicalised by exactly Steps 0-5 and must satisfy every generated clause over z/y/w, plus
|C| <= K and the maxline bound. 180 images (n = 3..8, with and without maxline): 0 failures.
Negative control (sorting in Steps 3-5 replaced by random order): 35 of 96 images fail, so the
test does detect wrong clauses.

## 4. Validation (CaDiCaL 3.0.1, single thread, via light_run; time = CaDiCaL process time)

Switch sets: A = no symmetry, --card z (the brief's default); B = A + s1 s2; C = s1..s7, --card zy;
D = s1..s7, --card y; Y0 = --card y only; Y2 = Y0 + s1 s2; Y4 = Y0 + s1..s4; E = --amo seq + s1 s2;
M<f> = D + --maxline --rowf f; N<f> = Y2 + --maxline --rowf f. Proofs checked with
bin\cr2_m_lratchk.exe (verify\cr2_m_lratchk.c, my own RUP-only checker; it rejects a corrupted proof).

| n | K | result | runs (time) | label |
|---|---|---|---|---|
| 3 | 3 | SAT | A 0.03 s | |
| 3 | 2 | UNSAT | A 0.05 s, B 0.02 s, C 0.02 s; 3 proofs checked | COMPUTED |
| 3 | - | brute force (src\cr2_m_brute3.py): no maximal set of size 1 or 2, 216 of size 3 | | COMPUTED, agrees: F(3) = 3 |
| 4 | 10 | SAT | A 0.06 s, C 0.06 s | |
| 4 | 9 | **SAT**, solution has 8 cells | B, C, D 0.05-0.08 s | disagrees with R6 |
| 4 | 8 | SAT (A, no symmetry breaking: a second, balanced 8-cell solution) | A 0.12 s | witness PROVEN |
| 4 | 7 | UNSAT | B 30.1 s, Y2 7.5 s, C 1.1 s, D 1.0 s, all proofs checked; Y0 TIMEOUT | COMPUTED: F(4) = 8 |
| 5 | 11 | SAT (both solutions are 3+1+1 diagonal up to relabelling) | D 0.03 s, Y0 0.52 s; A TIMEOUT | |
| 5 | 10 | UNSAT | D (no proof) UNSAT inside 60 s; D, Y2, Y4 with proof TIMEOUT; A, B TIMEOUT; M1..M5 0.03 + 0.14 + 12.8 + 3.5 + 0.4 s, proofs checked; N1..N5 0.03 + 2.2 + 28.1 + 6.7 + 1.6 s | COMPUTED: F(5) = 11, agrees with R6 |

Agreement: every switch set that finished gave the same answer (n = 3 K = 2; n = 4 K = 7; n = 5 K = 10).
The only symmetry-free UNSAT that finished is n = 3 (A). For n = 4 the weakest set that finished is
S1 + S2 (B, Y2); for n = 5 it is S1 + S2 + maxline split (N1..N5), or S1..S7 without the split (D,
no proof kept). Their soundness proofs are in section 3.

The stop condition of the brief (n = 4, K = 9 or n = 5, K = 10 not provable UNSAT in 60 s) does
not apply as written: n = 4, K = 9 is SAT; n = 5, K = 10 is UNSAT in 60-s runs with the split.

## 5. The 8-cell MOPLS(4) witnesses (both pass verifier 1 and verifier 2)

out\w_n4_K9_B.txt (found with S1, S2): printed in section 0. Row frequencies 2, 2, 3, 1; every
column, first symbol and second symbol occurs exactly twice.

out\w_n4_K8_A.txt (found with no symmetry breaking):
```
1 . . 3    0 . . 1
. 0 . 2    . 0 . 2
3 . 2 .    2 . 3 .
. 1 0 .    . 3 1 .
tuples: 0010 0331 1100 1322 2032 2223 3113 3201
```
Structure: every row, column, first symbol and second symbol occurs exactly twice (all 16 lines
have frequency 2, F = 2n = n^2/2). Each of the six coordinate-pair projections uses 8 of the 16
pairs and, as a bipartite graph on 4 + 4 vertices, is a single Hamiltonian 8-cycle of K_{4,4}
(checked by hand for all six). There is no block structure: it is not a union of OLS blocks on a
split of [4], unlike the diagonal construction 3+1 (10 cells). The R6 construction needs complete
OLS blocks because a tuple with exactly two coordinates in a block must be covered through that
block's pair; this example instead covers through a "2-factor" pattern.
Graph form of the 2-regular case (PROVEN, elementary): if every line of C has frequency exactly 2,
make C the vertex set of a graph G and, for each coordinate k and value v, join the two tuples with
t_k = v by an edge of colour k. G is 4-regular on 2n vertices, each colour class is a perfect
matching, and packing = no two vertices are joined twice (G is simple). A tuple (v_0,..,v_3) of
[n]^4 picks one edge of each colour; it agrees in >= 2 coordinates with a vertex x iff x lies on two
of the picked edges. So C is maximal iff G has no rainbow matching of size 4 (four pairwise
disjoint edges of four different colours). Greedy: pick an edge of colour 0; it meets at most 2
edges of each other colour; colour 1 still has n-2 free edges, colour 2 then n-4, colour 3 n-6.
Hence for n >= 7 a rainbow 4-matching always exists: no 2-regular MOPLS(n) for n >= 7. For n = 4
the witness is such a G on 8 vertices in which every two colour classes form a Hamiltonian 8-cycle
(a "perfect" 4-edge-colouring) and no rainbow perfect matching exists.
Generalisation: a 2-regular MOPLS(n) has 2n cells; Theorem 2.1 of arXiv:2602.09908 (F >= n^2/3)
allows this only for n <= 6, and n = 5 has none (K = 10 UNSAT). For n = 6, 2n = 12 = n^2/3 would be
the equality case, which the audit (DERIVED, unverified) excludes. So this pattern says nothing
about n = 17, 19 directly; it does show that small-n minima need not come from block constructions.
Second pass: n = 6 has no 2-regular MOPLS either (K = 12, f = 2: UNSAT, proof checked). So the
2-regular family is {n = 4} only: none for n = 5, 6 (COMPUTED), none for n >= 7 (PROVEN above).

## A. Lower-bound splits (second pass)

An UNSAT claim for K needs all f = 1..n (M<f>: row 0 is a line of maximum frequency f; soundness in
section 3). Every UNSAT below has an LRAT proof checked by bin\cr2_m_lratchk.exe and then deleted
(verdicts in logs\lratcheck.txt). Times = CaDiCaL CPU seconds.
- n = 6, K = 12: f = 1..6 UNSAT (0.06, 0.06, 18.6, 12.7, 5.4, 1.9 s). F(6) >= 13.
- n = 6, K = 13: f = 1..6 UNSAT (0.09, 0.11, 55.7, 31.0, 15.5, 4.0 s). **F(6) >= 14, COMPUTED.**
  This is above the bound ceil(n^2/3) = 12 of Theorem 2.1 of arXiv:2602.09908 and above the audit's
  DERIVED 13, if those are the current published bounds (REPORTED via lit\AUDIT.md). The published
  upper bound is 18 (R6 Table 1), so 14 <= F(6) <= 18.
- n = 6, K = 14: f = 1, 2, 5, 6 UNSAT (0.08, 0.09, 48.8, 12.7 s); f = 3, 4 not run in LIGHT
  (f = 3 at K = 13 already took 56 s) -> HEAVY. If both UNSAT: F(6) >= 15.
- n = 7, K = 17: f = 1, 2, 7 UNSAT (0.11, 0.20, 50.2 s); f = 3, 4, 5, 6 TIMEOUT at 60 s -> HEAVY.
  If all UNSAT: F(7) >= 18 (the audit's DERIVED bound), so F(7) in {18, 19}.
- n = 8, K = 22: f = 1, 2 UNSAT (0.17, 0.28 s); f = 8 TIMEOUT; f = 3..7 not run -> HEAVY.

## B. Exhaustive search for n = 4, independent of SAT (src\cr2_m_exh.c -> bin\cr2_m_exh.exe)

Method: covering branch-and-bound. Fix (0,0,0,0) in C (sound: the relabelling group is transitive
on [n]^4). Repeatedly take the uncovered tuple u with the fewest candidates (addable tuples that
agree with u in >= 2 coordinates); branch over them, forbidding earlier candidates in later branches,
so each maximal set is produced exactly once. Pruning: size <= KMAX; a counting bound; a disjoint-
candidate-sets bound. Checks: n = 3 gives 216 maximal 3-sets (= the brute force) in 1 orbit with
stabiliser 144; with and without the second bound the n = 4 counts are identical.
- n = 4, KMAX = 8, (0,0,0,0) fixed: COMPLETE (2.8 s; 3.9 s with the extra bound): no maximal set
  of size 1..7; 1,108,080 maximal sets of size 8 contain (0,0,0,0), so 1,108,080 * 256 / 8 =
  35,458,560 maximal 8-sets in all. COMPUTED; F(4) = 8 now by SAT (LRAT) and by this search.
- Orbits under S_4 wr S_4 (order 7,962,624), exact: union-find on the 1,108,080 sets with the moves
  S -> h_s S (h_s maps s in S to 0000) and the generators of Stab(0000); these moves connect exactly
  the members of each orbit that contain 0000 (proof in the source comment). **14 orbits**; each
  orbit's stabiliser order (24, 16, 2, 48, 64, 16, 8, 4, 4, 1, 1, 8, 2, 2) was recomputed by brute
  force over the whole group and agrees; orbit sizes sum to 35,458,560. Representatives:
  data\orb4_00..13_stab*.txt; structure: logs\struct_n4.txt.
- Structure (src\cr2_m_struct.py): 11 of the 14 orbits are 2-regular (all 16 lines used twice) and
  every coordinate-pair projection is a union of even cycles, C8 or C4 + C4 (the patterns of six
  projections range from all six C8 (stab 2) to all six C4 + C4 (stab 48)). The other 3 orbits
  (stabilisers 2, 1, 1) have one coordinate with frequencies 3, 2, 2, 1; the three projections through
  that coordinate are not 2-regular, the other three are C8. None has block structure: the used-pair
  graph is connected on all 4 x 4 values in every orbit.
- n = 5, KMAX = 10: INCOMPLETE after 50 s (15.3 M nodes, none found so far); queued for HEAVY.

## C. HEAVY scheduler and the no-orphan guarantee

- heavy_batch.ps1 (track root) runs data\heavy_queue.txt; see RUN_QUEUE.md. Tested with -DryRun only.
- LIGHT runs: light_run kills the whole process tree with taskkill /T /F at 60 s; cr2_m_sat.ps1 then
  searches Win32_Process for any cr2_cadical.exe whose command line names the CNF of that run and
  kills it; every line of logs\runs.txt records "orphan=none" (none was ever found).
- HEAVY runs: each solver PID is registered with cr2\tools\cr2_deadline.ps1 (stops it at its end
  time even if the scheduler dies) and also killed by the scheduler at its end time.

## 6. Files

- src\cr2_m_gen.py (encoder), src\cr2_m_decode.py (model -> witness), src\cr2_m_prep.py (one-process
  driver: diag, brute3, gen batches, decode), src\cr2_m_diag.py (diagonal constructions),
  src\cr2_m_brute3.py (n = 3 brute force), src\cr2_m_sat.ps1 (CaDiCaL through light_run; log lines
  in logs\runs.txt).
- verify\cr2_m_verify_ref.py (verifier 1, the brief's reference code), verify\cr2_m_verify2.c ->
  bin\cr2_m_verify2.exe (verifier 2: pairwise agreement counts + 4-clique search in the 4-partite
  graph of unused pairs), verify\cr2_m_lratchk.c -> bin\cr2_m_lratchk.exe (LRAT checker),
  verify\cr2_m_canon_test.py (symmetry-breaking test).
- data\diag_n*.txt (diagonal witnesses n = 3..8; all pass both verifiers), data\bad_*.txt (three
  broken sets; both verifiers reject them), data\val_specs*.txt, data\open_specs.txt.
- out\w_n4_K9_B.txt, out\w_n4_K8_A.txt (8-cell MOPLS(4)), out\w_n5_K11_*.txt.
- cnf\*.cnf, *.sol. Proofs are deleted after a successful check (coordinator's rule); kept only
  v3_K2_A, v3_K2_C, v4_K7_C (small). logs\lratcheck.txt has every checker verdict.
- Second pass: src\cr2_m_exh.c (exhaustive search, orbits), src\cr2_m_struct.py (structure report),
  src\cr2_m_prove.ps1 (solve with proof, check, delete), heavy_batch.ps1, data\heavy_queue.txt,
  data\open_specs*.txt, data\split_specs.txt, data\orb4_*.txt, logs\exh.txt, logs\struct_n4.txt.

## 7. Open items

- HEAVY: heavy_batch.ps1 (RUN_QUEUE.md). Check R5 (arXiv:2611.13961) for corrected small values
  before anything is said about n = 4.
- Lean was not used (the 8-cell witness is small enough to check by hand; see section 0).
