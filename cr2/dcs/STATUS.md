# STATUS - track dcs (covering schemes / difference covering arrays over Z_q), cr2 session

Last update: 2026-11-26 ~23:30 machine time. State during all work: LIGHT. No job of this track is running.

## 0. Frontier (from the literature audit lit\AUDIT.md of the audit agent; I read the audit, not its sources)

- Object: CS(N;2,k,Z_q) of Castoldi et al. = N x k difference covering array over Z_q. S_k(q) = CSN(2,k,Z_q).
- REPORTED (audit, READ: Yin, DCC 37 (2005), abstract): for even q, S_k(q) >= q+1 for k >= 3; S_4(q) = q+1 for all even q.
- REPORTED (audit, READ: Demirkale-Donovan-Kokkala-Marbach, arXiv 1512.00997v2, Table 2): 4 cyclic MNOLS(n) exist for
  n = 10, 12, 14, 16, 18 and not for n = 8; via the P1/P2 correspondence this gives DCA(5, n+1; n) over Z_n for
  n = 10..18 (so S_5(10) = 11, S_5(12) = 13, ... S_5(18) = 19), and says that a 9 x 5 scheme over Z_8 cannot satisfy
  P1/P2 under any normalisation. The audit found S_5(8) open in everything it could read; the full text of
  [R4] Castoldi et al., JCD 2026 (doi 10.1002/jcd.70037) was NOT readable, so whether [R4] settles S_5(8) is unknown.
- Differences from the brief: S_5(8), listed as open in [9,13], is 9 (section 4: verified witnesses + Lemma 4).
  S_5(10) and S_5(12) are already settled in the literature (audit). S(4)=5, S(6)=8 are confirmed by computation.

## 1. Mathematics (PROVEN, by hand; written in my own words)

**Lemma 1 (invariance).** If A is an N x k scheme over Z_q, so is every array obtained by
(a) adding a constant to all entries of one row, (b) adding a constant to all entries of one column,
(c) permuting rows, (d) permuting columns, (e) multiplying every entry by a unit u of Z_q.
Proof. Fix columns i != j. (a) leaves every difference A[r][i]-A[r][j] unchanged. (b) adds the same constant b_i - b_j
(or 0) to all differences of the pair; a translation is a bijection of Z_q, so a covering set stays covering.
(c) permutes the rows, i.e. the index set of the differences. (d) maps the pair (i,j) to another pair, possibly
reversing the order; A[r][j]-A[r][i] = -(A[r][i]-A[r][j]) and negation is a bijection. (e) multiplies all differences
by u, a bijection. QED

**Lemma 2 (normal form, N = q+1, k >= 2).** If a k-column scheme with q+1 rows exists, one exists with column 0 = 0,
row 0 = 0 and column 1 = c1 := (0,0,1,2,...,q-1).
Proof. (1) Subtract A[r][0] from row r, for every r (Lemma 1a): column 0 = 0. Column 1 now lists the differences of
the pair (1,0), so its q+1 entries cover the q residues; the multiplicities are >= 1 and add up to q+1, so exactly one
value v has multiplicity 2 (rows r1 != r2) and every other value has multiplicity 1.
(2) Subtract v from column 1 (1b): column 1 has 0 exactly in rows r1, r2 and each of 1..q-1 exactly once; column 0
is untouched. (3) For every j >= 2 subtract A[r1][j] from column j (1b): row r1 becomes 0 (its entries in columns
0 and 1 are already 0); columns 0 and 1 are untouched. (4) Permute rows (1c): r1 first, r2 second, then the other
q-1 rows in increasing order of their column-1 entry, which are 1,...,q-1. Now column 0 = 0, row 0 = 0, column 1 = c1.
Every step is an operation of Lemma 1, so the result is a scheme. QED

**Theorem 3.** For k >= 2: a k-column scheme with q+1 rows exists iff Gamma_q has a clique of size k-2, where
K = {c in Z_q^(q+1): c[0] = 0, c covers Z_q, c - c1 covers Z_q} and c ~ c' iff c - c' covers Z_q.
Proof. (=>) Take the normal form of Lemma 2 and let c_j be its column j (j >= 2). Row 0 = 0 gives c_j[0] = 0; the pair
(0,j) gives "c_j covers"; the pair (1,j) gives "c1 - c_j covers", equivalently (negation) "c_j - c1 covers"; so c_j in K.
For i != j >= 2 the pair (i,j) gives c_i ~ c_j. Two equal columns would have all differences 0, which does not
cover Z_q (q >= 2), so the c_j are k-2 distinct, pairwise adjacent vertices. (<=) For a clique {c_2,...,c_(k-1)}
the array with columns 0, c1, c_2, ..., c_(k-1) satisfies every pair condition by the definitions. QED
Remark: "covers" is symmetric under negation, so ~ is symmetric; unit multiplication (Lemma 1e) is not used.
**Hole found in the brief's normalisation: none.** (The only point the brief leaves implicit is the multiplicity
count in step (1), and that the pair (1,j) condition is c1 - c_j, which is equivalent to c_j - c1 by negation.)

**Lemma 4 (lower bound; classical, stated in Yin 2005 per the audit).** For even q and k >= 3, S_k(q) >= q+1
(and S_k(q) >= q for every q, k >= 2, since one pair needs q distinct differences).
Proof. Suppose N = q. Then every pair of columns has its q differences all distinct. By Lemma 1a make column 0 = 0.
Then columns 1, 2 and (column 1 - column 2) are each permutations of Z_q. Let s = sum of all elements of Z_q =
q(q-1)/2 = (q/2)(q-1) = -q/2 = q/2 (mod q), nonzero for even q. Summing column 1 - column 2 over the rows gives
s - s = 0, but it is a permutation, so the sum is s != 0. Contradiction. QED

**Count relation (used for the brute-force validation).** Let S(k) = set of (q+1) x k schemes with row 0 = 0 and
column 0 = 0, and c_m = number of m-cliques of Gamma_q (c_0 = 1). Then |S(k)| = C(q+1,2) (q-1)! (k-2)! c_(k-2).
Proof. For u = column 1 of A in S(k) (u[0] = 0, u covers Z_q: there are C(q+1,2)(q-1)! such u, namely the surjections
from q+1 rows onto Z_q, divided by q for u[0] = 0), let S_u = {A in S(k): column 1 = u}. For a row permutation pi,
the map Phi_pi(A) = "apply pi, then subtract the new row 0 from every column" maps S(k) to S(k) bijectively
(inverse Phi_(pi^-1)) and S_u onto S_u' with u' = (u o pi^-1) - u[pi^-1(0)]. For each valid u choose pi sending
r1 -> 0, r2 -> 1 and the row with value v+i to row i+1 (as in Lemma 2): then u' = c1. So |S_u| = |S_c1| for all u,
and S_c1 is the set of ordered (k-2)-tuples of pairwise adjacent vertices: |S_c1| = (k-2)! c_(k-2). QED

## 2. Code (all compiled / run through cr2\tools\light_run.ps1)

- src\cr2_d_dca.c -> bin\cr2_d_dca.exe : `qplus1 q outdir [from= to= tl= direct=0|1 low]` clique route;
  `check files` (separate C definition check of witness files); `count q N k` (tiny exhaustive count).
  K is enumerated by backtracking over rows 1..q with "at most one repeated value so far" in c and in c - c1 (exact
  pruning: q+1 entries cover Z_q iff they have at most one repeat). Neighbours j > i of each vertex i come from an
  inverted bitset index (bit j of idx[r][v] iff K_j[r] = v; then N+(i) = AND_{g=1..q-1} OR_{r=1..q} idx[r][c_i[r]-g]);
  every index edge is re-tested directly; the graph induced on N+(i) is built by direct pair tests and all its
  cliques are enumerated (each clique of Gamma_q is counted once, at its smallest vertex). For |K| <= 20000 (or
  direct=1) all edges are also counted by testing every pair directly, without the index.
  Memory: |K|(q+1) bytes + index |K|/64 * q(q+1) words. Cost of the index step ~ |K|^2 q(q-1)/128 word operations.
- verify\cr2_d_verify.py : the brief's verify_scheme, applied to witness files (second, independent checker).
- verify\cr2_d_brute.py : exhaustive count of S(k) for small q, compared with the count relation.
- verify\cr2_d_lrat.py : own strict LRAT checker (RUP hints only, no RAT), independent of CaDiCaL.
- src\cr2_d_cnf.py : DIMACS generator (`gen`, `genmany`) and model decoder (`decode`, `decodemany`). Encoding in its
  docstring: one-hot x(r,j,v); y(p,r,g) defined in both directions from the x's; coverage clauses OR_r y(p,r,g);
  unit clauses for row 0 = column 0 = 0. Symmetry modes: 0 none; 1 rows 1..N-1 non-decreasing in column 1;
  2 = 1 + columns 2..k-1 non-decreasing in row 1; 3 = column 1 fixed to c1 (Lemma 2, only N = q+1) + the column
  sort of mode 2. Modes 1 and 2 are safe by Lemma 1 alone (sorting rows 1..N-1 keeps row 0 and column 0 zero;
  then permuting columns 2..k-1 keeps rows and columns 0, 1). Mode 3 depends on Lemma 2, so it is not independent
  of the clique route's normalisation; it is used only as a third route, never alone.
- src\cr2_d_sat.ps1 : helper that runs cr2_cadical.exe through light_run (result file data\<name>.sol, proof
  proofs\<name>.lrat, log logs\sat_<name>.log).

## 3. Results

### 3.1 Clique route, q+1 rows (COMPUTED by bin\cr2_d_dca.exe; logs\clique_q*.log)

| q | rows | \|K\| | edges | triangles | 4-cliques | omega | k_max | run time |
|---|---|---|---|---|---|---|---|---|
| 4 | 5 | 12 | 12 | 4 | 0 | 3 | 5 | 0.00 s |
| 6 | 7 | 104 | 226 | 0 | 0 | 2 | 4 | 0.00 s |
| 8 | 9 | 1416 | 6528 | 480 | 0 | 3 | 5 | 0.00 s (+0.03 s all-pairs check) |
| 10 | 11 | 28992 | 466008 | 10320 | 0 | 3 | 5 | 1.5 s (+15.6 s all-pairs check) |
| 12 | 13 | 769280 | (partial: smallest vertex < 3200: 418362) | (partial: 3502) | (partial: 0) | >= 3 | >= 5 | K: 7.6 s; full run ~12 min, RUN_QUEUE item 1 |

Odd q (Lemma 2 and Theorem 3 do not use parity), known-answer tests: for prime q the array A[r][j] = r*j plus
one zero row is a (q+1) x q scheme, so k_max >= q.

| q | rows | \|K\| | edges | triangles | larger cliques | omega | k_max |
|---|---|---|---|---|---|---|---|
| 3 | 4 | 5 | 2 | 0 | - | 2 | 4 |
| 5 | 6 | 35 | 147 | 249 | - | 3 | 5 (= q, consistent) |
| 7 | 8 | 391 | 1426 | 6850 | 4: 24005, 5: 33613 | 5 | 7 (= q, consistent) |

What would falsify these: a bug in the K enumeration or in the clique enumeration. Checks built in: every vertex
re-tested against the definition; every index edge re-tested directly; for q = 4, 6, 8, 10 the edge count was
reproduced by testing all pairs directly (no index); witnesses re-read and checked by a separate C routine.
External checks: the brute-force count for q = 4 (section 3.3) and the SAT route (section 3.2).

### 3.2 SAT route (COMPUTED: src\cr2_d_cnf.py + tools\cr2_cadical.exe; proofs checked by verify\cr2_d_lrat.py)

Modes: 0 none, 1 row sort, 2 row sort + row-1 column sort, 3 column 1 = c1 + row-1 column sort, 4 column 1 = c1 +
lex column order, 5 row sort + lex column order, 6 = 4 + implied counting clauses, 7 = 5 + implied counting
clauses (src\cr2_d_cnf.py docstring). Modes 0, 1, 2, 5, 7 use only Lemma 1 (independent of Lemma 2); modes 3, 4, 6
use Lemma 2. CPU = CaDiCaL "total process time".
LRAT = text proof in proofs\, "checked" = ACCEPTED by verify\cr2_d_lrat.py.

| q | N | k | mode | answer | CPU | LRAT | witness / note |
|---|---|---|---|---|---|---|---|
| 4 | 4 | 3 | 1 | UNSAT | 0.02 s | 5.6 KB, checked | expected (N = q, even q, Lemma 4) |
| 4 | 4 | 3 | 0 | UNSAT | 0.03 s | 8.6 KB, checked | |
| 4 | 5 | 5 | 0, 1, 3, 4, 5 | SAT | < 0.1 s | - | out\cr2_d_q4_N5_k5_sat_s0/1.txt verified |
| 4 | 5 | 6 | 1 | UNSAT | 0.17 s | 483 KB, checked | k_max(4) = 5 confirmed (mode 1 is independent of Lemma 2) |
| 4 | 5 | 6 | 3, 4, 5, 6, 7 | UNSAT | < 0.1 s | 50 / 43 / 120 / 35 / 85 KB, all checked | |
| 6 | 7 | 4 | 1, 3, 4, 6, 7 | SAT | < 0.1 s | - | out\cr2_d_q6_N7_k4_sat_s1.txt verified |
| 6 | 7 | 5 | 1 | UNSAT | 19.2 s | 53.8 MB, checked | S_5(6) >= 8 (independent of Lemma 2) |
| 6 | 7 | 5 | 0 | killed at 60 s | - | partial proof deleted | |
| 6 | 7 | 5 | 3 / 4 / 5 / 6 / 7 | UNSAT | 1.0 / 0.9 / 6.6 / 0.4 / 2.3 s | 3.7 / 3.1 / 21.7 / 1.8 / 10.2 MB, all checked | |
| 6 | 8 | 5 | 1, 5 | SAT | 0.05 s | - | out\cr2_d_q6_N8_k5_sat_s1.txt verified: S_5(6) = 8 |
| 8 | 9 | 5 | 1 | SAT | 6.7 s | - | out\cr2_d_q8_N9_k5_sat_s1.txt verified |
| 8 | 9 | 5 | 3 | SAT | < 60 s | - | |
| 8 | 9 | 6 | 1, 3, 6, 7 | killed at 60 s (mode 3: 45 s CPU) | - | partial proofs (150-180 MB) deleted | RUN_QUEUE |
| 8 | 9 | 6 | 6, no proof | killed at 60 s | - | - | RUN_QUEUE |
| 10 | 11 | 5 | 1 | killed at 60 s | - | - | |
| 10 | 11 | 5 | 6 | SAT | 7.2 s | - | out\cr2_d_q10_N11_k5_sat_s6.txt (both routes find an 11 x 5 scheme) |
| 12 | 13 | 5 | 6 | killed at 60 s | - | - | (the clique route already has a verified 13 x 5 witness) |
| 3 | 4 | 5 | 1, 7 | UNSAT | 0.02 s | 19 / 19 KB, checked | agrees with omega(Gamma_3) = 2 (odd-q side check) |
| 3 | 4 | 4 | 1 | SAT | 0.02 s | - | agrees with k_max(3) = 4 |
| 9 | 9 | 5 | 1 | UNSAT | 16.1 s | 45.2 MB, checked | CSN(2,5,Z_9) >= 10 by our own certificate (RESULT_SIDE.md) |
| 9 | 10 | 5 | 1 | killed at 60 s | - | - | (clique route has the verified 10 x 5 witness) |
| 3 | 5 | 5 | 1 | SAT | 0.02 s | - | out\cr2_d_q3_N5_k5_sat_s1.txt: so CSN(2,5,Z_3) = 5 (side result) |

### 3.3 Validation

- Independent Python recount (verify\cr2_d_kcount.py: K built from "repeated pair + bijection" instead of row
  backtracking, adjacency by set tests on all pairs, cliques by plain recursion; logs\kcount_q4_q6_q8.log):
  q = 4: 12 / 12 / 4, omega 3; q = 6: 104 / 226 / 0, omega 2; q = 8: 1416 / 6528 / 480, omega 3. Identical to 3.1.
- q = 4 brute force (verify\cr2_d_brute.py, every column vector at every position, logs\brute_q4.log): number of
  5 x k schemes with row 0 = column 0 = 0 is 1, 60, 720, 1440, 1440, 0 for k = 1..6; the count relation with the
  clique counts (12 vertices, 12 edges, 4 triangles, 0 4-cliques) predicts 60, 720, 1440, 1440, 0: AGREE for every k.
- q = 6 exhaustive count in C (`cr2_d_dca.exe count 6 7 4`, a separate routine: every column vector with first entry
  0 that covers Z_6, then column by column; logs\count_q6.log): 2520, 262080, 1139040 schemes with 2, 3, 4 columns;
  prediction 2520, 2520*104 = 262080, 2520*2*226 = 1139040: AGREE.
- Odd primes q = 5, 7: k_max = q, consistent with the known lower bound q (and Lemma 4 does not apply to odd q).
- Core Lean (lean\cr2_d_witness.lean, `decide`, kernel-checked; logs\lean_witness.log, exit 0): the 9 x 5 witnesses
  over Z_8 from both routes, the 11 x 5 over Z_10, the 8 x 5 over Z_6, the 5 x 5 over Z_4 and the 10 x 5 over Z_9
  are schemes; the negative control (one entry of the Z_8 witness changed) is proved NOT to be one.
- Final re-check (logs\final_checks.log, 2026-11-26 ~23:30): all 35 witness files in out\, out\odd, out\partial PASS
  both verify\cr2_d_verify.py (Python) and `cr2_d_dca.exe check` (C). LRAT proofs of q3 N4 k5 (modes 1, 7), q4 k6
  (modes 6, 7), q6 N7 k5 (modes 6, 7): ACCEPTED (logs\lrat_final.log).
- P1/P2 consistency check (verify\cr2_d_p1p2.py, Demirkale et al. properties as quoted in the audit): none of the
  5-column witnesses satisfies P1 and P2 under any of its N*k normalisations. For q = 8 this is what the published
  enumeration (no cyclic 4-MNOLS(8)) requires. Weak check: the script has no positive control (no P1/P2 witness
  at hand).
- LRAT checker negative controls (logs\lrat_batch3.log): proof with the final empty-clause line removed: REJECTED;
  one hint removed from the first lemma: REJECTED; a valid proof checked against the other CNF (mode 0 instead of
  1): REJECTED. All genuine proofs of section 3.2 marked "checked": ACCEPTED (q4 k6 modes 1,3,4,5; q6 N7 k5 modes
  1,3,4,5; q4 N4 k3 modes 0,1).

## 4. Conclusions so far (labels as in AGENT_RULES.md section 5)

- S_5(4) = 5 and S_5(6) = 8 (brief's values): confirmed. S_5(6) >= 8: clique route (omega(Gamma_6) = 2, with the
  normalisation proof of section 1) and SAT route mode 1 (independent of Lemma 2) agree, LRAT 53.8 MB checked by
  verify\cr2_d_lrat.py. S_5(6) <= 8: verified witness out\cr2_d_q6_N8_k5_sat_s1.txt. PROVEN (certificate + witness).
- **S_5(8) = 9.** Upper bound: 9 x 5 witnesses over Z_8 from both routes (out\cr2_d_q8_N9_k5.txt clique route,
  out\cr2_d_q8_N9_k5_sat_s1.txt SAT route), each passing the C check, the Python verify_scheme and core Lean `decide`
  (lean\cr2_d_witness.lean). Lower bound: Lemma 4. PROVEN. Per the audit this cell was open in every source it
  could read; [R4] itself was not readable, so novelty is for the coordinator to decide.
- S_5(10) = 11 (witnesses from both routes: out\cr2_d_q10_N11_k5.txt, three checkers, and
  out\cr2_d_q10_N11_k5_sat_s6.txt, two checkers) - REPORTED as already known (audit: 4 cyclic
  MNOLS(10), Li-van Rees 2007 / arXiv 1512.00997). A rediscovery.
- S_5(12) = 13: witness out\partial\cr2_d_q12_N13_k5.txt (from a partial run; verified) - also REPORTED known.
- k_max for q+1 rows (COMPUTED, clique route): 5, 4, 5, 5 for q = 4, 6, 8, 10. The k = 6 non-existence is
  confirmed by the SAT route with checked LRAT only for q = 4. For q = 8, 10 it is clique-route only (SAT k = 6 did
  not finish in 60 s; RUN_QUEUE items 2, 3), so "no 9 x 6 scheme over Z_8" and "no 11 x 6 scheme over Z_10" are
  COMPUTED, not yet claims.
- Side result, odd q (outside the brief): omega(Gamma_9) = 3, so a 10 x 5 scheme over Z_9 exists
  (out\odd\cr2_d_q9_N10_k5.txt). The audit reports CSN(2,5,Z_9) >= 10 (no (Z_9,5,1)-DM, Pan et al. 2022) with the
  exact value NOT FOUND; together: CSN(2,5,Z_9) = 10 if that lower bound is right. Also CSN(2,5,Z_3) = 5: no 4 x 5
  scheme over Z_3 (clique route omega(Gamma_3) = 2 and SAT mode 1 UNSAT with LRAT) and a verified 5 x 5 SAT witness.
  The audit says these small odd cases are "very likely already in DCC 2023 or [R4]".

## 5. Open items

- RUN_QUEUE item 1 (q = 12 full clique run, ~12 min): decides whether a 13 x 6 scheme over Z_12 exists.
- RUN_QUEUE items 2-3: SAT + LRAT confirmation of k_max(8) = 5 and k_max(10) = 5.
- q = 14: clique route infeasible on this machine (memory and ~1e15 operations); S_5(14) = 15 is REPORTED known.
