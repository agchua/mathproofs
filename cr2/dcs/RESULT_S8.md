# RESULT: CSN(2,5,Z_8) = S_5(8) = 9   (cr2 track dcs, 2026-11-26)

Claim. The least N for which an N x 5 array over Z_8 exists whose 10 column pairs each have difference set
{A[r][i] - A[r][j] : r} = Z_8 is N = 9. Label: PROVEN (lower bound by the proof below; upper bound by explicit
witnesses checked by three independent checkers, two of them written separately in two languages, plus Lean).

## Interval before (as audited, lit\AUDIT.md, read 2026-11-26)
- Lower bound 9: Yin, Des. Codes Cryptogr. 37 (2005) 281-292, abstract READ by the audit
  (https://link.springer.com/article/10.1007/s10623-004-3991-3): for even q a cyclic DCA with k >= 3 columns needs
  n >= q+1 rows (Z_q is the cyclic group, so this is our object). Also proved below.
- Upper bound 13 = (3q+2)/2: per the task brief from [R4] Castoldi, Martinhao, Monte Carmelo, Perondi, dos Santos,
  "Exact Values and Bounds on Covering Schemes of Strength Two", J. Combin. Des. 35(1) (2027) 5-17,
  doi 10.1002/jcd.70037 (metadata READ via https://api.crossref.org/works/10.1002/jcd.70037). NOT VERIFIED: the
  full text of [R4] could not be read (Wiley returned 403 / Cloudflare), so its theorems, tables and open-problem
  list are unknown to us. Audit verdict: S_5(8) "OPEN as far as found", interval [9, 13].
- New value: S_5(8) = 9.

## Lower bound, in full (Lemma 4 of STATUS.md, q = 8)
Suppose an 8 x 5 scheme A over Z_8 exists (fewer than 8 rows cannot give 8 distinct differences for a pair).
1. With 8 rows, the 8 differences of every column pair are 8 distinct residues, i.e. all of Z_8 once each.
2. Subtracting A[r][0] from every entry of row r keeps every difference A[r][i]-A[r][j]; now column 0 is zero.
3. The pair (j,0) now lists column j itself, so columns 1 and 2 are permutations of Z_8 (each residue once).
4. The pair (1,2) lists D[r] = A[r][1] - A[r][2], which by step 1 is also a permutation of Z_8.
5. Let s = 0+1+...+7 = 28 = 4 (mod 8). Summing over the 8 rows: sum D = sum col1 - sum col2 = s - s = 0 (mod 8).
6. But D is a permutation, so sum D = s = 4 (mod 8), and 4 != 0. Contradiction.
Hence N >= 9. (Only 3 columns were used: in fact S_k(q) >= q+1 for every even q and k >= 3.)

## Witnesses (format: "q N k", then N rows; columns 0..4)
out\cr2_d_q8_N9_k5.txt (clique route, cr2_d_dca.c)  SHA256 7135B329FC03636C55034FEC640F0860ECD83842AD66928863E5E0CDE37FBE4C
    0 0 0 0 0 / 0 0 1 3 4 / 0 1 0 7 6 / 0 2 5 1 3 / 0 3 7 4 1 / 0 4 6 6 2 / 0 5 2 5 7 / 0 6 4 2 5 / 0 7 3 4 2
out\cr2_d_q8_N9_k5_sat_s1.txt (SAT route, cr2_d_cnf.py mode 1 + CaDiCaL)  SHA256 AB8E56E31F056627A9B6012EA5C83C73D0F752F16A8600C2BA36A32905A1D860
    0 0 0 0 0 / 0 0 4 4 5 / 0 1 6 7 4 / 0 2 5 3 1 / 0 3 2 5 7 / 0 4 3 7 2 / 0 5 3 2 6 / 0 6 7 1 0 / 0 7 1 6 3
(The coordinator also checked the first one by hand: all 10 pairs cover Z_8.)

## Verifier commands and outputs (all from C:\Users\User\mamser\cr2, state LIGHT)
Python (the brief's verify_scheme, verify\cr2_d_verify.py):
    powershell -NoProfile -ExecutionPolicy Bypass -File tools\light_run.ps1 -Py C:\Users\User\mamser\cr2\dcs\verify\cr2_d_verify.py -ArgLine "C:\Users\User\mamser\cr2\dcs\out C:\Users\User\mamser\cr2\dcs\out\odd C:\Users\User\mamser\cr2\dcs\out\partial"
    -> PASS ...\out\cr2_d_q8_N9_k5.txt q=8 N=9 k=5 / PASS ...\out\cr2_d_q8_N9_k5_sat_s1.txt q=8 N=9 k=5 / verified 35 files, 0 failed
C (separate reader and definition check in bin\cr2_d_dca.exe, mode check):
    powershell -NoProfile -ExecutionPolicy Bypass -File tools\light_run.ps1 -Exe C:\Users\User\mamser\cr2\dcs\bin\cr2_d_dca.exe -ArgLine "check C:\Users\User\mamser\cr2\dcs\out\cr2_d_q8_N9_k5.txt C:\Users\User\mamser\cr2\dcs\out\cr2_d_q8_N9_k5_sat_s1.txt"
    -> PASS ...\cr2_d_q8_N9_k5.txt (q=8 N=9 k=5) / PASS ...\cr2_d_q8_N9_k5_sat_s1.txt (q=8 N=9 k=5)   (logs\final_checks.log)
Lean 4 core, kernel-checked `decide` (lean\cr2_d_witness.lean, SHA256 A12BECA5CE0CC1723C71D452DEF682F2613096362E9F31DC0925DC791E4B3851;
the file embeds copies of both arrays as A8a, A8b; theorems a8a_ok, a8b_ok : isScheme 8 9 5 _ = true, and
a8bad_fails for a one-entry corruption):
    powershell -NoProfile -ExecutionPolicy Bypass -File tools\lean_check.ps1 C:\Users\User\mamser\cr2\dcs\lean\cr2_d_witness.lean
    -> [true, true, true, true, true, true, false]   lean_check: exit=0   (no errors; logs\lean_witness.log)

## How it was found (context, not needed for the proof)
Clique route: with 9 rows every 5-column scheme normalises to columns 0, c1 = (0,0,1,...,7) plus a triangle of a
graph on 1416 vectors (6528 edges, 480 triangles, no 4-clique). Normalisation proof: STATUS.md section 1. Counts
reproduced by an independent Python program; SAT route found a different array in 6.7 s.

## Novelty caveats (for the coordinator; we do NOT claim "new")
1. [R4] is unread. Its abstract says it treats the five-column case as open and gives upper bounds and
   "near-exact" values from Ding-Yin holey difference matrices; it may or may not contain S_5(8) = 9.
2. Demirkale, Donovan, Hall, Khodkar, Rao (Graphs Combin. 32 (2016); arXiv 1502.02332), Lemma 2.2, second
   sentence, read literally: for even p every DCA(k, 2p+1; 2p) has k < p+1. For p = 4 that would forbid a 9 x 5
   scheme over a group of order 8, i.e. this array. It must be meant for the P1/P2 class: (a) the sentence before
   restricts the bounds to DCAs with P1 and P2; (b) the proof is derived from the Raghavarao-Shrikhande-Shrikhande
   MNOLS bound, which counts squares = columns - 1; (c) read literally at p = 2 it would forbid DCA(k,5;4) for
   k >= 3, but our verified 5 x 5 scheme over Z_4 (out\cr2_d_q4_N5_k5.txt, checked in C, Python and Lean) has
   5 columns. So the literal reading is false, and the lemma does not contradict this result.
3. The 2019 enumeration (Demirkale, Donovan, Kokkala, Marbach, JCD 27 (2019); arXiv 1512.00997, Table 2: no set of
   4 cyclic MNOLS(8)) covers only arrays that satisfy P1 and P2 for some zero row and zero column. Consistently,
   neither witness satisfies P1 and P2 under any of its 45 normalisations (verify\cr2_d_p1p2.py; positive control
   data\control\p1p2_control_q4_N5_k3.txt passes 2 of 15; logs\p1p2_control.log). So the enumeration does not
   decide S_5(8), and this result does not contradict it.
4. Other possible prior sources not read by the audit: Castoldi et al. DCC 91 (2023) full text, Li-van Rees 2007,
   Ding-Yin 2006.
