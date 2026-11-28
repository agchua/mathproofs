# RESULT: lower bounds for identifying codes on 4.6.12, 3.4.6.4 and 3^2.4.3.4 (cr2 idcode track, 2026-11-27)

Old bounds, REPORTED: R. M. Sampaio, arXiv:2610.32192v4 (19 Nov 2026), Thm 10 / Table 1 (read 2026-11-26,
https://arxiv.org/html/2610.32192v4): 4.6.12 in [3/7, 13/30] (Thm 6, discharging); 3.4.6.4 in [1/3, 11/30]
and snub square 3^2.4.3.4 in [2/7, 9/28] (general bound 2/(D+2) of [16]).

## Theorems (periodic codes); PROVEN given the certificates below (B also by hand)
A (4.6.12). Every periodic identifying code has density >= 3/7 + 1/3626 = 1555/3626 (~0.428847).
B (3.4.6.4). Every periodic identifying code has density >= 37/108 (~0.342593).
C (3^2.4.3.4). Every periodic identifying code has density >= 73/252 (~0.289683).

## Theorem D (upper bound on 4.6.12; added 2026-11-27 18:45 by the main session). PROVEN
There is a periodic identifying code of the 4.6.12 tiling of density **83/192 (~0.432292) < 13/30** (~0.433333;
13/30 - 83/192 = 1/960). Period lattice of index 16 with basis (4,0), (2,4) in the hexagonal basis, so 192 vertices
and 83 codewords per period. Found by SAT in the 17:26 compute turn (src\cr2_i_run.py, `cardx 4.6.12 16 83 4,2,4`,
671 s). Witness `out\4612_card_4_2_4.txt` (SHA256 309422200F2FD2A42D794D3F019F63E071C04FB401B8A0ABDADD63FB369DD64F).
Checked VALID by two verifiers: verify\cr2_i_verify.py, and verify\cr2_i_indep4612.py (SHA256 BE70AAAC00269B34C442
8702551CB4F42AF119BEE9EBDC61C925A031796DD61D), which was written without reading the encoder or the rest of
cr2_i_verify.py (only its witness-format convention, make_p6m). It builds the tiling from 12-gons in exact
a + b*sqrt(3) arithmetic, checks degree 3, the angles and the faces, and compares all 13,824 pairs at distance 1 or 2
over 9 fundamental domains; dropping or moving any codeword makes it fail. A self-contained witness in exact
Cartesian coordinates: `out\4612_card_4_2_4_cartesian.txt` (SHA256 F7F07ECF229F54A3D63BC63286EF88B51FECED0A8DB5E7A77BF
DEB9C68C20FF8), which the checker also accepts on its own (--cartesian-in).
With Theorem A, the best density of a periodic identifying code on 4.6.12 lies in [1555/3626, 83/192]. At index 16,
83 codewords is optimal, since 82/192 < 1555/3626. A periodic code is a code, so 83/192 also bounds all codes.
COMPUTED (2026-11-27 fifth turn, UNSAT runs without proofs): 83/192 is the least density of a periodic identifying
code whose period lattice has index <= 20. Indices 6, 11, 12, 13, 17, 18, 19, 20: every D6-class of lattices is
UNSAT at the largest size below 13/30; indices 1-5, 8-10, 15 admit no size strictly between 3/7 and 13/30; at 7 and
14 the only candidate size gives density exactly 3/7, excluded by Theorem A; index 16 is 83/192 (82 is excluded by
Theorem A).

## Proof
Excess of a codeword c: share grids 1 + D/2 - sh(c), sh(c) = sum_{v in N[c]} 1/|I(v)| (D = 4, 5); 4.6.12:
final charge of c minus 3 under rules R1, R2 of Sampaio's Theorem 6 (transcription: STATUS.md section 2).
(1) 4.6.12 (COMPUTED exhaustively, src\cr2_i_dcval.py): the final charge of v depends only on the code on
B_2(v); over all 350 patterns of B_2 violating no ID condition inside B_2, a non-codeword ends with exactly
3 and a codeword with >= 3; transfers are multiples of 1/2. So excess >= 0, a positive excess is >= 1/2, and
on a torus 7|C| = 3n + total excess. Only this validity is used, not agreement with the paper's wording.
(1') Share grids: at most one v in N[c] has I(v) = {c}; so excess >= 0, a positive one >= 1/2 - 1/3 = 1/6.
(2) Local lemma: for the set S in the certificate (|S| = 259, 6, 12) every identifying code of the infinite
grid has a codeword of positive excess in S, so excess >= m = 1/2, 1/6, 1/6 on S; likewise on every gS.
(3) Double counting (checked by the coordinator). G = automorphisms, transitive, finite stabiliser H,
containing the period lattice L. For each g in a set F of representatives of L\G (|F| = |H| |V/L|), gS
carries excess >= m. For fixed s the map Lg -> L(gs), L\G -> L\V, has all fibres of size |H| (two fibre
elements differing by t != t' in Stab(s) share an L-coset only if a conjugate of t t'^(-1), of finite order
and != 1, lies in L, impossible). So total excess per period >= m|V/L|/|S|, hence n <= (1 + D/2)|C| - mn/|S|
(share) and 7|C| >= 3n + mn/|S| (4.6.12): density >= (2/(D+2))(1 + m/|S|), resp. 3/7 + m/(7|S|).
A: 3/7 + (1/2)/(7*259); B: (1/3)(1 + (1/6)/6) = 37/108; C: (2/7)(1 + (1/6)/12) = 73/252.

Hand proof of the lemma for B. At a vertex v: triangle {v, a, b}; other neighbours h_a, h_b with squares
(v, a, q_a, h_a), (v, b, q_b, h_b) (the hexagon at v contains h_a, v, h_b); the square across the edge ab is
(a, b, x_b, y_a), x_b ~ b, y_a ~ a, x_b ~ y_a. So N[a] = {a, v, b, q_a, y_a}, N[b] = {b, v, a, q_b, x_b},
N[h_a] = {h_a, v, q_a, s, s'}. "c tight": c in C, |I(w)| <= 2 for all w in N[c], some w in N[c] has I(w) = {c}.
Lemma 1. If c is a tight codeword then I(c) = {c}, every neighbour w of c has |I(w)| = 2, and x_b, y_a (for
c's triangle) are codewords. Proof: if a in C, |I(c)| <= 2 gives I(c) = {c, a} and |I(a)| <= 2 gives
I(a) = {c, a} = I(c); same for b. If h_a in C, I(c) = {c, h_a} and |I(h_a)| <= 2 gives I(h_a) = I(c); same
for h_b. So I(c) = {c}, and I(w) != I(c) forces |I(w)| = 2. If q_a in C then I(a) = I(h_a) = {c, q_a}; so
q_a, q_b are not in C, and the second codeword of I(a), from {b, q_a, y_a}, is y_a; likewise x_b. (Only
"|I(w)| <= 2 on N[c]" and identification are used.) So x_b, y_a are adjacent codewords: neither is tight.
Lemma 2. For S = {v, a, b, h_a, h_b, x_b} no identifying code has every codeword of S tight. Proof: some
codeword c is in N[v]. c = v: Lemma 1 gives codewords x_b ~ y_a, so x_b is not tight. c = a: a's triangle is
{a, v, b}, the square across vb is (v, b, q_b, h_b), Lemma 1 gives codewords h_b ~ q_b, so h_b is not tight.
c = b: the same with h_a. Else v, a, b are not in C and, say, h_a in C: |I(v)| = 2 (Lemma 1) forces h_b in C;
q_a, q_b are neighbours of tight codewords, so not in C; then I(b) is in {x_b}, I(a) in {y_a}, so x_b ~ y_a are
codewords and x_b is not tight. QED. The solver's set (cnf\patch_3464_share_R4_minS.S.txt: v, its 4
neighbours and variable 12 = y_a) is the mirror image (the reflection fixing v swaps a, b and x_b, y_a).
Snub: the 12-centre core was not proved by hand (certificate only). Its tight codewords also have no codeword
neighbour and force codewords at distance 2 (COMPUTED, src\cr2_i_handaid.py), but the contradiction needs 12
centres up to distance 4.

## Remark (separate): all identifying codes. DERIVED by me, not checked.
Sampaio, Section 2 (as in [16]): "d(C) = inf_w d_w(C), where d_w(C) = limsup_{r->oo} |C cap N_r[w]|/|N_r[w]|",
and all Archimedean grids have slow growth (|N_{r+t}[w]|/|N_r[w]| -> 1). Average over balls instead of
periods. The |H| |N_{r-rho}[w]| elements g with g v0 in N_{r-rho}[w] (rho = radius of S about v0) have gS inside
N_r[w], each with excess >= m, and a codeword lies in at most |S||H| of them; so the excess on C cap N_r[w] is
>= m|N_{r-rho}[w]|/|S|. Share grids: sum over c in C cap N_r of sh(c) >= |N_{r-1}[w]|. 4.6.12: transfers are
>= 0 and go only to neighbours, so sum_{v in N_{r-1}} final(v) <= 7|C cap N_r[w]|. Divide by |N_r[w]| and
let r -> oo: the liminf, hence d_w(C) for every w, hence d(C), satisfies the same bounds A, B, C.

## Certificates (cr2\idcode\cnf\): SHA256 of .cnf, then of .lrat
A f1cdde2c5208457fa5eb81dd53646b2eee6f11a0fca236e90a1a3e14a76d17c4 cb97e9da2b03a8e00b478fc4d0787b109af57545755c31503beea189ec4d369e patch_4612_dc_R20_minS
B aa5e136024c6089d532bfe897c7b718f3c649773bd220c153a9c889ad220f4f3 df34399c19239f3cbcca9560e2b8c684e6a0f53bac3fd2d43b6204e5ca5a978d patch_3464_share_R4_minS
C 8fa10a02a7538589ee3aae900798ea36b290c6d355d786ee6b85c86858453965 2dd6119920421c466f6742925a2c036bb90cb72f798d5c9c56149e54c950827c patch_snub_share_R6_minS
SHA256 of .vertices.txt (variable -> vertex) and .S.txt (the set S, variable numbers):
A 40ef3b29fccf7b69ba3f13228ba5ade4685127f7b371fb92742ada3cfb741e6e 0ac00f10d7cf80906955ae81089e63b83dae86550e76192dd7921e00f2f2b19d
B 486b16a5e23bea61bbaef8d0f9907b12e1d70d929a4f3fb75166355f927dd748 449c563fddd0cd1503d6ffc714f82de3275fdf21a8885810408658b695c8dd95
C c527118d599e6d5d48abaccdebd69d57ea1bfd48de0e4749fab2fb25c6976efd 67657c7601227d3c1a0aacfb2453257b479c6cfd490e376a2f91de6304491a5b
Also kept, all centres: patch_4612_dc_R20 (cnf 5a25b604...4c5f4a, lrat 555f8551...ec7), patch_3464_share_R4,
patch_snub_share_R6, patch_square_share_R4 (control).

## Checkers (each run through cr2\tools\light_run.ps1) and outputs
- verify\cr2_i_certify.py dc:<base> | share:<base>: own RUP LRAT checker plus a clause-soundness check that
  rebuilds the graph geometrically: A, B, C "LRAT OK ... VERIFIED" and "SOUND: every clause is implied by
  'identifying code + every codeword in the centre set is tight'"; the cores use |S| = 259, 6, 12.
- dcs\verify\cr2_d_lrat.py <cnf> <lrat> (other track, unmodified): ACCEPTED for all 7 proofs, e.g. "ACCEPTED
  patch_4612_dc_R20_minS.cnf patch_4612_dc_R20_minS.lrat - empty clause derived at line 5073 (4247 additions...)".
- idcode\bin\cr2_i_mlratchk.exe <cnf> <lrat> (byte copy of mopls\verify\cr2_m_lratchk.c, compiled here):
  "LRAT CHECK OK: empty clause derived at step id ..." for all 7 proofs.
- src\cr2_i_milp.py (HiGHS, COMPUTED): m(S) = 1/6 exactly for the sets of B and C, as the certificates need.

## Caveats
- The soundness checker and the rule code were written by one agent from one transcription of R1/R2; A only
  needs that the implemented rules form a valid discharging, which (1) checks exhaustively. No Lean check.
- |S| = 259 for A is not minimal (deletion pass queued). Ball sets did not beat the small sets so far
  (COMPUTED): 3.4.6.4 m(B_2) = 1/3, |S| = 13 (40/117); m(B_3) = 2/3, |S| = 25 (77/225); snub m(B_1) = m(B_2) = 0;
  4.6.12 m(B_r) = 0 for r <= 17 (a B_19 patch with all centres of B_17 tight exists). Larger r are queued.
- Nothing here is claimed to be new; novelty is for the coordinator to check.
