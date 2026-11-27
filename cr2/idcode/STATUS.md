# idcode track: tight identifying codes on 4.6.12, 3.4.6.4, 3^2.4.3.4 (cr2 session)

Updated 2026-11-26 (machine clock). Labels as in cr2\AGENT_RULES.md: PROVEN / COMPUTED / REPORTED.
Literature audit: lit\AUDIT.md (read-only). Brief vs source: no differences found for the bounds; the
discharging rules below were re-read from the source itself (see section 2).

## 1. Question

For each grid, is there an identifying code that makes the known lower-bound proof tight at every vertex?
A periodic such code has density exactly the lower bound. A free patch (ball B_R) on which tightness is
unsatisfiable shows that every identifying code of the infinite grid has a non-tight codeword in every
image of a fixed finite set S of vertices, which is what an improved bound needs.

## 2. Discharging rules for 4.6.12 (Sampaio, arXiv:2610.32192v4, Theorem 6), transcribed from the source

READ (raw) https://arxiv.org/html/2610.32192v4, Section 5, on 2026-11-26 (fetched as text with
Invoke-WebRequest, tags stripped, printed only). Setting: cubic graph, every vertex on exactly one 4-cycle
(its square); square neighbours = the two neighbours on the square; bridge neighbour beta(v) = the third.
S(v) = square neighbours of v that are codewords. Initial charge 7 on codewords, 0 elsewhere. Each codeword u:
- (R1) if b = beta(u) is not in C, u sends 3 to b if S(b) is empty, else 2.
- (R2) for a square neighbour s of u, l = |S(s)| >= 1: if s is not in C, u sends 1/l if beta(s) in C,
  3/l if beta(s) not in C; if s in C and beta(s) not in C, u sends 1/l (if s, beta(s) both in C: nothing).
The paper's proof: every non-codeword ends with exactly 3, every codeword with at least 3, hence d >= 3/7.

Implementation: src\cr2_i_enc.py (dc_send, dc_final); independent re-implementation in
verify\cr2_i_cnfcheck.py (give, charge).

Validation (COMPUTED, src\cr2_i_dcval.py, both 4.6.12 and 4.8.8, all vertex types):
- (ii) exhaustive. The final charge of v depends only on the code in B_2(v) (9 vertices; the rules read
  v, its 3 neighbours, the opposite vertex w of its square, beta of both square neighbours, and the two
  square neighbours of beta(v); a lookup outside B_2 would raise an error and none did), so r = 2. Of the
  512 patterns of B_2, 350 violate no ID condition lying inside B_2; for all of them a non-codeword centre
  ends with exactly 3 and a codeword centre with at least 3 (max 7). 32 patterns have a codeword centre
  with charge exactly 3 (the tight patterns, listed by cr2_i_dcval.py). Positive excesses occurring:
  1/2, 1, ..., 4, so delta = 1/2 (all amounts sent are multiples of 1/2 because l <= 2: PROVEN).
  So R1, R2 are a correct discharging proof of 3/7 for these two graphs (the check is exhaustive over
  every possible neighbourhood; together with the conservation of charge it is the paper's argument).
- (i) 108 random identifying codes (greedy deletions from V, partly stopped early) on 9 lattices for each
  graph: total final charge = 7|C| and every vertex >= 3 in all of them.
- Note on lit\AUDIT.md section 4b: its tight case T2 (b in C, s1, s2, w not in C, exactly one b_i in C)
  also needs S(b) non-empty, otherwise I(u) = I(b) = {u, b}. With that correction the T-list gives exactly
  the 32 enumerated tight patterns.

## 3. Encodings (src\cr2_i_enc.py)

Variables x_v (v codeword). All sets are computed in the infinite graph and then mapped to variables.
- ID: for every vertex u: OR_{z in N[u]} x_z; for every w with 1 <= d(u,w) <= 2: OR_{z in N[u] xor N[w]} x_z.
- Share tightness of c (3.4.6.4: Delta = 4, bound 1/3; snub: Delta = 5, bound 2/7; controls tri, kagome,
  square): for every v in N[c] and every pair a != b in N[v] - {c}: (-x_c -x_a -x_b); auxiliaries
  z_{c,v} (v in N[c]) with (-z x_c) and (-z -x_u) for every u in N[v] - {c}; and (-x_c OR_v z_{c,v}).
  This says: if c is a codeword then |I(v)| <= 2 for all v in N[c] and I(v) = {c} for some v in N[c],
  i.e. share(c) = 1 + Delta/2.
- Discharge tightness (4.6.12, control 4.8.8): for each codeword centre c, the patterns of B_2(c) with c in C,
  valid for the ID conditions inside B_2(c), and final charge != 3 are blocked. Blocking cubes are
  generalised greedily, a literal being dropped only if every pattern the larger cube covers is such a
  pattern or violates an ID condition inside B_2(c) (also present in the CNF). 172 bad patterns per type,
  covered by 17-21 cubes of 3-5 literals.
- Torus with period lattice L = <(a,0),(b,c)> (HNF, 0 <= b < a, in translation coordinates): variables =
  vertex orbits; every condition of every orbit representative, projected. Tightness at every vertex.
- Free patch P = B_R(v0): variables for P only; ID conditions with support inside P (also from pairs u, w
  with u just outside P); tightness clauses for every centre c with B_2(c) inside P.
- Cardinality (validation only): sequential counter (Sinz 2005), at most K codewords.
- Cardinality, excess form ("cardx", 4.6.12 only): unary e_{c,j} = [charge(c) >= 3 + j/2], j = 1..8,
  forced by cubes over B_2(c); sequential counter "sum e <= 2(7K - 3n)". Equivalent to |C| <= K, because
  on a torus 7|C| = sum of final charges = 3n + sum of excesses. Agreed with the plain counter on every
  instance both finished (4.8.8 index 8, 15 lattices; 4.6.12 index 3 and 4); about 10x faster.
- Solver: cr2\tools\cr2_cadical.exe. This build rejects "-t" (no wall-clock option); every call is bounded
  by the Python subprocess timeout (child killed), inside the 60 s light_run kill. (The 57 "UNKNOWN(rc=1)"
  rows at the top of logs\results.tsv are the first run, refused because of "-t"; rerun afterwards.)

## 4. Graph checks and validation (COMPUTED)

- src\cr2_i_checks.py, all PASS: D6 has 12 elements; A, B, C3 involutions, orders of AB, A.C3, B.C3 are
  exactly 6, 3, 2; every graph regular of the right degree (3, 4, 5; controls 6, 4, 3, 4), simple, symmetric;
  geometric drawing (p6m points of the in-centre, resp. of the point on mirror A equidistant from B, C3)
  has distinct points and all edges of equal length (0.211325 = 1/(3+sqrt3), resp. 0.366025); cyclic face
  sizes around every vertex type 4.6.12, 3.4.6.4, 3.3.4.3.4 (controls 3^6, 3.6.3.6, 4.8.8, 4^4); the
  rotation system on a torus has V - E + F = 0; twin-free; equal sphere sizes for all types; left
  multiplications are automorphisms (30 random elements); 3.4.6.4 cosets well defined; snub: explicit
  affine automorphisms map type 0 to each of the 4 types (vertex-transitive); 4.6.12: the unique 4-cycle
  through g is g, gB, gBC3, gC3 and the bridge is gA.
- Torus solver vs known optima (plain counter, every HNF lattice of the index): triangular index 8: K=2 SAT
  on 3 lattices, K=1 UNSAT on all 15; index 12: K=3 SAT on 4, K=2 UNSAT on all 28 (optimum 1/4); kagome
  index 4: K=4 SAT on all 7, K=3 UNSAT on all (1/3); 4.8.8 index 7: K=12 SAT on (7,1,1), (7,6,1), K=11
  UNSAT on all 8 (3/7). 4.6.12 index 10, paper's lattice HNF (10,2,1) (= <(2,1),(-4,3)>, Gram [[7,-4],[-4,13]]):
  plain counter timed out at 50 s; excess form found a 13/30 code in 5.3 s.
- Tightness encodings, controls: 4.8.8 dc-tight tori index 1-6 all UNSAT (forced: 3/7 needs 7 | index),
  index 7 SAT on (7,1,1), (7,6,1) (all charges 3, density 3/7); 4.8.8 free patches SAT for R = 10, 20, 24, 30.
  Share-tight: triangular SAT on (2,0,2) (density 1/4), kagome SAT on all lattices of index 1-3 (1/3),
  square grid (optimum 7/20 > 1/3) UNSAT on all tori of index 3, 6 and on free patches from R = 4 on;
  triangular and kagome free patches SAT up to R = 14 and 18.
- Independent checker verify\cr2_i_verify.py (geometric adjacency, nothing from src): VALID on every
  witness in out\; mutation self-test: deleting any one codeword orbit is reported INVALID in 52/52 cases
  for the 4.6.12 13/30 code, 12/12 (4.8.8 3/7), 2/2 (tri), 4/4 (kagome).

## 5. Results

### Tight codes on tori (COMPUTED; every HNF lattice of each index, no cardinality constraint)
- 4.6.12 (dc-tight): UNSAT on all lattices of index 1-7, 14, 21, 28 (153 lattices, n up to 336, each < 0.5 s).
- 3.4.6.4 (share-tight): UNSAT on all lattices of index 1-10 (87 lattices).
- snub (share-tight): UNSAT on all lattices of index 7, 14 (32 lattices).
Consistent with the free-patch results (sanity link: patch UNSAT implies every torus UNSAT; no torus SAT).

### Free patches (PROVEN by certificate, see 5.1): P = B_R(v0), v0 = (0,0,0)
| grid | first UNSAT R | \|P\| | centres with B_2 in P | clauses | LRAT (text) | last SAT R | delta |
|---|---|---|---|---|---|---|---|
| 4.6.12 (dc) | 20 | 505 | 412 | 8089 | 399 KB | 19 (\|P\|=457) | 1/2 |
| 3.4.6.4 (share) | 4 | 41 | 13 | 663 | 2.7 KB | 3 (\|P\|=25) | 1/6 |
| snub (share) | 6 | 113 | 54 | 3828 | 11 KB | 5 (\|P\|=81) | 1/6 |
| square (control) | 4 | 41 | 13 | 683 | 3.5 KB | 3 | 1/6 |
Larger R stay UNSAT (checked up to 24 / 20 / 20). Reduced centre sets S (tightness clauses only for S;
src\cr2_i_run.py minS): 3.4.6.4 |S| = 6 = N[v0] plus one vertex at distance 2, minimal under single
deletions; snub |S| = 12 (distances 0-4 from v0), minimal under single deletions; 4.6.12 |S| = 259 (core
iterations + partial deletion; not minimal; queued).
delta (smallest positive excess of a non-tight codeword): 4.6.12: all transfers are multiples of 1/2, so
excess >= 1/2 (PROVEN), and 1/2 occurs (COMPUTED). Share grids: shares are sums of 1/|I(v)| with at most
one |I(v)| = 1, so a non-tight codeword has excess >= min(1/2, 1/2 - 1/3) = 1/6 (PROVEN); 1/6 occurs for
3.4.6.4 and snub (COMPUTED, src\cr2_i_delta.py; tight local patterns at a codeword: 4 for 3.4.6.4, 8 for
snub, 32 for 4.6.12).

### 5.1 Statements and how they are checked
For each grid G with its patch P and set S (files in cnf\):
  no identifying code of the infinite grid G has every codeword of S tight
(4.6.12: final charge exactly 3 under R1, R2; share grids: share exactly 1 + Delta/2). Since the graphs are
vertex-transitive, the same holds for every image of S under an automorphism. So every identifying code has
a codeword of excess >= delta in every image of S; in particular no identifying code is tight everywhere and
no periodic code has density 3/7 (4.6.12), 1/3 (3.4.6.4) or 2/7 (snub).
Certificates (all in cr2\idcode\cnf\): patch_4612_dc_R20[_minS], patch_3464_share_R4[_minS],
patch_snub_share_R6[_minS], patch_square_share_R4: .cnf, .lrat (CaDiCaL --lrat --no-binary),
.vertices.txt (variable -> vertex in natural coordinates), .core.txt, .centres.txt, .S.txt.
Checked by verify\cr2_i_certify.py = verify\cr2_i_lrat.py (own RUP checker of the text LRAT: every proof
VERIFIED, empty clause derived) + verify\cr2_i_cnfcheck.py (graph rebuilt geometrically, rules R1, R2
re-implemented; every clause of every certificate CNF shown to be implied by "identifying code + every
codeword of S tight": all SOUND). The core of each refutation names the set S used (|S| = 259 / 6 / 12).

DERIVED, not checked (for the coordinator): double counting over the automorphisms g (each g S holds a
non-tight codeword, each codeword lies in g S for |S| |Stab| elements g) gives, for periodic codes,
#non-tight codewords >= n/|S|, hence density >= 3/7 + 1/(14|S|) = 3/7 + 1/3626 (4.6.12),
(1 + 1/(6|S|))/(1 + Delta/2) = 37/108 (3.4.6.4) and 73/252 (snub).

### Codes found (COMPUTED, verified by verify\cr2_i_verify.py)
- 4.6.12, density 13/30, lattice HNF (10,2,1), 120 vertex orbits, 52 codeword orbits: out\4612_card_10_2_1.txt
  (matches the paper's value; not a new density).
- Controls: 4.8.8 3/7 (index 7), 7/16 (index 8); triangular 1/4; kagome 1/3 (out\*.txt).
### Cardinality searches below 13/30 for 4.6.12 (COMPUTED, excess form, lattices up to D6 symmetry)
- index 6, K = 31: all 3 classes UNSAT. index 13, K = 67: all 4 classes UNSAT.
- index 11, K = 57: classes (1,0,11), (11,1,1) UNSAT; (11,2,1) open (queued).
- index 12, K = 62: (1,0,12), (2,0,6), (2,1,6), (3,0,4) UNSAT; (3,1,4), (4,2,3), (6,2,2), (6,5,2) queued.

## 6. Files
src\cr2_i_graph.py (graphs, tori, balls, faces, HNF classes), src\cr2_i_enc.py (encodings, rules),
src\cr2_i_run.py (driver: card, cardx, tight, patch, minS), src\cr2_i_checks.py, src\cr2_i_dcval.py,
src\cr2_i_delta.py; verify\cr2_i_verify.py, verify\cr2_i_lrat.py, verify\cr2_i_cnfcheck.py,
verify\cr2_i_certify.py; out\ (witnesses), cnf\ (certificates), logs\results.tsv; RUN_QUEUE.md;
heavy_batch.ps1 (HEAVY launcher, tested with -DryRun only).

## 6b. Follow-up (2026-11-27, see RESULT_IDCODE.md)
- Bounds for periodic codes (PROVEN given the certificates; coordinator checked the double counting):
  4.6.12 >= 3/7 + 1/3626, 3.4.6.4 >= 37/108 (also hand proof, RESULT_IDCODE.md), snub >= 73/252.
- External LRAT checkers on all 7 proofs: dcs\verify\cr2_d_lrat.py ACCEPTED all; mopls cr2_m_lratchk.c
  (own compiled copy bin\cr2_i_mlratchk.exe) LRAT CHECK OK on all.
- MILP m(S) (src\cr2_i_milp.py; model checked against direct computation on 12 random codes, deviation
  < 1e-15): 3.4.6.4 m(B_1) = 0, m(B_2) = 1/3, m(B_3) = 2/3, m(6-set) = 1/6; snub m(B_1) = m(B_2) = 0,
  m(12-set) = 1/6; 4.6.12 m(B_2) = 0 (and m(B_r) = 0 for r <= 17 from the SAT patch B_19). Larger r queued.

## 7. Fragile points
- The two checkers of the certificates were written in the same session by the same agent; they share the
  reading of rules R1, R2 (transcribed above from the source). They do not share code.
- The soundness check is local and exhaustive per clause; the LRAT checker is small (RUP only). No Lean.
- "Tight" for 4.6.12 refers to the paper's rules R1, R2; other discharging rules could still be tight.
- The bound numbers in "DERIVED" above are my arithmetic only.

## 8. Independent check of the 83/192 code (2026-11-27, verification agent; COMPUTED)
- out\4612_card_4_2_4.txt (L = <(4,0),(2,4)>, index 16): VALID by verify\cr2_i_indep4612.py (stdlib only; of
  cr2_i_verify.py only the header and make_p6m were read, for the witness convention; nothing from src\).
  Own tiling: regular unit 12-gons on the triangular lattice of spacing 3+sqrt3, exact Q(sqrt3) arithmetic,
  edges = pairs at the minimum distance 1, degree 3 / angles 90,120,150 / traced faces 4,6,12 at every inner
  vertex. 83 cw points are vertices in distinct orbits; half-open parallelogram (2 origins): 192 vertices, 83
  codewords; ID conditions on 1728 vertices (9 domains, margin 17 edges), 13824 pairs at distance 1-2: all hold.
- Negative controls: --drop 1 INVALID (82/192, 9 empty + 54 equal); --move 1 INVALID (36 equal pairs);
  --scan-drops: 83/83 single-orbit drops INVALID (code minimal under L).
- Self-describing witness out\4612_card_4_2_4_cartesian.txt (exact + 12-digit decimals, edge 1); the whole
  check rerun from that file alone (--cartesian-in): VALID. The literature value 13/30 was not re-checked here.
