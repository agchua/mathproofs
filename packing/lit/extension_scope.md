# Extension scope: where else the exact-cover search could settle open finite cases

Date: 2026-11-26. This builds on `cyclic_audit.md` and does not repeat it.

## Tags

| Tag | Meaning |
|---|---|
| **[read]** | Read in the source's full text. These PDFs were read page by page: Axioms 15(1):35; Axioms 15(9):679; Hetman–Baicheva–Topalova, JACODESMATH 13(1) (2026) 111–119; Baicheva–Topalova, MEM 55 (2026) 329–339; Zhao–Qin, Adv. Math. (China) 49(5) (2020) 528–548. |
| **[read\*]** | Read in the source, but through an HTML page that the fetch tool summarised, so I never saw the exact wording. Sources: Buratti–Stinson (ar5iv of arXiv:2007.01908); Chang–Costa–Feng–Wang (ar5iv of arXiv:1901.06837); Banakh–Hetman–Ravsky (arXiv HTML of 2511.05191v3). |
| **[snippet]** | Abstract, metadata record or search snippet only. |
| **[own]** | My own arithmetic or derivation, not taken from any source. |
| **[unverified]** | I could not verify it. |

**Notation.** J(v,k) = floor((v−1)/(k(k−1))).

**"Near-perfect"** means v = k(k−1)s + 2. An optimal code then has J = s blocks and leaves only v/2 uncovered, so it is a cyclic (v,2,k,1) relative difference family.

**B–S theorem numbers.** The ar5iv text of Buratti–Stinson numbers its theorems differently from the published paper (Ars Math. Contemp. 20 (2021) 1–27) that Axioms 15(9):679 cites:
- The published Theorem 4.6 is a list of k mod 8 and s mod 4 conditions. In ar5iv the same conditions appear as "Corollary 4.6".
- The published Theorem 4.13 (s = 3) appears to be ar5iv Theorem 4.10.
- The published Theorem 4.12 (s = 2) appears to correspond to ar5iv Corollary 4.8 and Theorem 4.9.

I use the published numbers where Axioms quotes them and give the ar5iv number otherwise.

---

## 1. Wider tables for (v,5,1) and (v,6,1), and k = 7, 8

### 1a. What Axioms 15(1):35 actually lists [read]

The paper's Section 1.2 lists the following families. The bracketed numbers are reference numbers in that paper.

**k = 5:**
- Tang–Yin: optimal (15p,5,1), where p is a product of primes ≡ 1 (mod 4) and greater than 5.
- Chang–Ji:
  - optimal (4p,5,1) for prime p ≡ 1 (mod 10);
  - optimal (4up,5,1) for u = 2, 3 and prime p ≡ 11 (mod 20).
- Ma–Chang: optimal (3^s·5·w,5,1), where w is a product of primes ≡ 1 (mod 4).
- Direct constructions for optimal (gv,5,1) with 60 ≤ g ≤ 180, g ≡ 0 (mod 20), and v a product of primes greater than 5. Every length here is at least 420.
- Chen–Zhu: (p,5,1) difference family for prime p ≡ 1 (mod 20).
- Abel–Costa–Finizio: (20t+1,5,1) cyclic difference family for 1 ≤ t ≤ 50, except possibly t = 16, 25, 31, 34, 40, 45.
- Buratti–Pasotti: cyclic (pq,5,1) difference family for primes p, q ≡ 11 (mod 20).
- Hanani: cyclic (5p,5,1) design "for all p ≡ 1 (mod 4) and p ≠ 5".
- Nonexistence: v ≡ 22 (mod 40) (Buratti–Stinson).

**k = 6:**
- Chen–Zhu: (q,6,1) difference family for prime powers q ≡ 1 (mod 30), q ≠ 61. It is cyclic only when q is prime.
- Wang–Wang–Wang: optimal (gv,6,1) for g ∈ {15, 20, 105, 140}, with v a product of primes ≡ 7 (mod 12) and greater than 7.
- Nonexistence: (62,6) (Buratti–Stinson) and (92,6) (this paper).

**Additional families** (Chang–Costa–Feng–Wang, Theorem 8) [read\*]:
- k = 5: optimal (2q,5,1) and (12q,5,1) for prime q ≡ 1 (mod 20); optimal (10q,5,1) for prime q ≡ 1 (mod 12).
- k = 6: optimal (5q,6,1) and (15q,6,1) for prime q ≡ 1 (mod 12), except (5·13,6).
- k = 6: optimal (25q,6,1), (30q,6,1), (35q,6,1) and (45q,6,1) for prime q ≡ 1 (mod 6), except (25·7,6).
- k = 7: (21q,7,1) for q ≡ 1 (mod 12); (35q,7,1) and (49q,7,1) for q ≡ 1 (mod 6), except q = 7.
- k = 8: (63q,8,1) for prime q ≡ 1 (mod 8) with q > 17.

**Caveats on applying these families:**
- **Hanani is ambiguous.** Read with p any integer, the family covers every v ≡ 5 (mod 20) except 25. But no cyclic (45,5,1) difference family exists (JACODESMATH Table 2 [read]), so p must be restricted somehow, probably to primes. I therefore count only v = 5p with p prime and p ≡ 1 (mod 4). This decides nothing in the lists below, because 185 and 205 qualify under either reading.
- **One "theoretical" entry is unexplained.** Axioms Table 1 marks v = 165 for k = 5 as theoretical, but none of the families above produces it. There may be families I could not see, such as the recursive g-regular constructions of Yin 1998 and Fuji-Hara–Miao 2000. Every "undecided" list below therefore means "not covered by the families listed in this file" [unverified].

### 1b. k = 5 beyond v = 181 [own, from the families above]

J = 9 for 181–200 and J = 10 for 201–220.

**Decided in 182–210:**
- Do not exist: 182 (≡ 22 mod 40).
- Exist:
  - 185 (5·37, Hanani)
  - 195 (15·13, Tang–Yin)
  - 201 (20·10+1, Abel–Costa–Finizio)
  - 202 (2·101, Chang–Costa–Feng–Wang)
  - 205 (5·41, Hanani)

**First 20 undecided values above 181:** 183, 184, 186, 187, 188, 189, 190, 191, 192, 193, 194, 196, 197, 198, 199, 200, 203, 204, 206, 207. These are followed by 208, 209, 210, 211, …

Most residues are uncovered. Only v ≡ 1 (mod 20), v ≡ 22 (mod 40), and sparse multiples like 4p, 8p, 12p, 2q, 10q, 15p and 5p are decided.

### 1c. k = 6 beyond v = 151 [own, from the families above]

J = 5 for 152–181, J = 6 for 182–211, and J = 7 for 212–241.

**Decided in 152–250 (all exist):**
- 181, 211, 241 (primes ≡ 1 mod 30, Chen–Zhu)
- 185 (5·37), 195 (15·13), 210 (30·7), 245 (35·7) (Chang–Costa–Feng–Wang)

No nonexistence result is known above 92.

**First 20 undecided values above 151:** 152 through 171, every one of them. The run continues with 172–180, 182–184, 186–194, 196–209, and so on.

### 1d. k = 7 and k = 8 tables

**Tables found:**
- **J = 1 (single codeword).** This is exactly the modular-Golomb-ruler problem. Buratti–Stinson's Table 1 is exact for k ≤ 11 [read\*]:
  - k = 7: exists iff v = 43 or v ≥ 48.
  - k = 8: exists iff v = 57 or v ≥ 63.
  - k = 9: exists iff v = 73, v = 80, or v ≥ 85.
  - k = 10: exists iff v = 91 or v ≥ 107.
- **Perfect / cyclic difference family cases only** (JACODESMATH Tables 1–2) [read]:
  - k = 7: 91 and 169 exist; 43, 49, 85, 127, 133 and 175 do not.
  - k = 8: 57 exists; 64, 113, 120, 169 and 176 do not.
- **Baicheva–Topalova, DCC 87 (2019) 365–374**, "k = 5, 6 and 7 and small lengths". It is paywalled.
  - For k = 5 and k = 6 it classifies up to v ≤ 89 and v ≤ 105 respectively (MEM 2026 [read]).
  - Its k = 7 range is not stated anywhere I could read. It includes v = 127, because JACODESMATH credits it with (127,7,1) nonexistence [read].
  - The Semantic Scholar summary mentions the (127,7) result too [snippet].

**Smallest undecided k = 7 value: could not determine.**
- J = 1 (43–84) is fully decided.
- v = 85 does not exist: no difference family [read].
- v = 86 does not exist: B–S Theorem 4.6 with k = 7, s = 2 [read].
- If DCC 2019 does not cover J = 2, the first undecided value is 87. Otherwise it is the first value above DCC 2019's k = 7 range [unverified].

**Smallest undecided k = 8 value: v = 114** [own, from the [read] items above]. J = 1 holds up to 112, and (113,8) does not exist as a perfect code. No table of optimal (v,8,1) codes with J ≥ 2 exists as far as I found.

**Fit.** Excellent:
- k = 5 sweeps near v = 200 have J = 9–10 blocks over Z_v, with multipliers as the symmetry.
- k = 6 sweeps for 152–171 have J = 5.
- k = 7 and k = 8 with J = 2 have only two blocks, so they are trivial for exhaustive search. A first complete table of optimal (v,8,1) codes for 114 ≤ v ≤ 168 is essentially free.

---

## 2. Near-perfect cases v = k(k−1)s + 2 (cyclic (v,2,k,1) relative difference families)

### 2a. Conditions used

1. **B–S Theorem 4.6** (published numbering), from the list in Axioms 15(9):679 §1.3 [read]. No optimal code exists when:
   - k ≡ 3 (mod 8) and s ≡ 2, 3 (mod 4);
   - k ≡ 5 (mod 8) and s odd;
   - k ≡ 7 (mod 8) and s ≡ 1, 2 (mod 4).
2. **B–S Corollary 4.8** (ar5iv). No optimal (2k(k−1)+2, k, 1) code exists if k has a prime p ≡ 3 (mod 4) to an odd power. Its Remark 5 lists k = 3, 6, 7, 11, 12, 14, 15, 19, 21, 22, 23, 24 [read\*].
   - B–S Theorem 4.7 adds a sum-of-two-squares condition for even k and s = 2. I could not see its set R, so I have not checked it [unverified].
3. **B–S Theorem 4.10 = published 4.13** (s = 3) [read\*, and read via 15(9):679]:
   - k = (4^{a+1}(24c+7)+2)/3, giving k = 10, 38, …;
   - k = 4^{a+1}(8c+5), giving k = 20, 80, ….
4. **B–S Corollary 3.4** (s = 1) [read\*, wording from ar5iv]. A (k²−k+2, k)-MGR exists only if:
   - k ≢ 7 (mod 8);
   - for k ≡ 2 (mod 8): k−2 is a square and k is a sum of two squares;
   - for k ≡ 3, 6 (mod 8): k−2 is a square;
   - for k ≡ 0, 1 (mod 8): k is a square and (k−2)x² + 2y² = z² has a nontrivial solution;
   - for k ≡ 4, 5 (mod 8): k is a square and (k−2)x² − 2y² = z² has a nontrivial solution.
   - B–S also say only two examples with v = k²−k+2 are known: (8,3) and (14,4) [read\*].
5. **Axioms 15(1):35, Theorem 1 / 15(9):679, equations (3)–(4)** (m = 0 parity condition; equivalent to B–S Theorem 4.3) [read]. The system is Σ_j a_j = s and Σ_j j(k−j) a_j = ⌊v/4⌋.
   - I solved it by hand for every case below that is not in their table [own].
6. **Axioms 15(9):679, Theorem 2** (higher powers of 2 dividing v) [read].
   - Their Table 1 checks it for k ≤ 200, odd s ≤ 9 (only v ≡ 0 mod 4).
   - New nonexistence: (3k(k−1)+2, k) for k = 16u+6 (k = 6, 22, 54, …).
   - I hand-checked two cases outside their range [own]:
     - (332,6), s = 11: the m = 0 solutions are (0,4,0,7), (1,1,3,6), (0,3,4,4), (1,0,7,3) and (0,2,8,1). The level-1 equation (= 41, odd) is solvable from (1,1,3,6).
     - (392,6), s = 13: one branch passes levels m = 0, 1 and 2.
7. **Exact MGR table** for s = 1 and k ≤ 11 (B–S Table 1) [read\*].

### 2b. k = 3 and 4
Both are completely solved [read].
- k = 3, v = 6s+2: exists iff s ≢ 2, 3 (mod 4).
- k = 4, v = 12s+2: always exists.

### 2c. Every case with k ≥ 5 and v ≤ 400

| k | s | v | Status | Source / tag |
|---|---|---|---|---|
| 5 | odd (1,3,…,19) | 22, 62, 102, 142, 182, 222, 262, 302, 342, 382 | does not exist | B–S Thm 4.6 [read] |
| 5 | 2 | 42 | does not exist | computer, B&T 2019 (Axioms Tables 1/3) [read] |
| 5 | 4 | 82 | exists | B&T 2019 / Axioms Ex. 3 [read] |
| 5 | 6 | 122 | exists | Axioms 15(1):35 Table A1 [read] |
| 5 | 8 | 162 | open in literature; **settled by your project** | — |
| 5 | 10 | 202 | exists | Chang–Costa–Feng–Wang 2q, q = 101 [read\*] [own fit] |
| 5 | 12 | **242** | **open**; passes parity, e.g. (a0,a1,a2) = (2,0,10) | [own] |
| 5 | 14 | **282** | **open**; passes, e.g. (2,1,11) | [own] |
| 5 | 16 | **322** | **open**; passes, e.g. (2,2,12) | [own] |
| 5 | 18 | 362 | exists | Chang–Costa–Feng–Wang 2q, q = 181 [read\*] [own fit] |
| 6 | 1 | 32 | does not exist | MGR table [read\*] |
| 6 | 2 | 62 | does not exist | B–S [read] |
| 6 | 3 | 92 | does not exist | Axioms Prop. 1; 15(9):679 [read] |
| 6 | 4 | 122 | open (your queued search) | [read] |
| 6 | 5 | **152** | **open**; Thm 2 holds ("yes") | 15(9):679 Table 1 [read] |
| 6 | 6 | **182** | **open**; parity passes, e.g. a3 = 5, a0 = 1 | [own] |
| 6 | 7 | **212** | **open**; "yes" | [read] |
| 6 | 8 | **242** | **open**; passes, e.g. (1,0,3,4) | [own] |
| 6 | 9 | **272** | **open**; "yes" | [read] |
| 6 | 10 | **302** | **open**; passes, e.g. (1,0,6,3) | [own] |
| 6 | 11 | **332** | **open**; passes m = 0 and m = 1 | [own] |
| 6 | 12 | **362** | **open**; passes, a3 = 10, a0 = 2 | [own] |
| 6 | 13 | **392** | **open**; passes m = 0, 1, 2 (one branch) | [own] |
| 7 | 1, 2, 5, 6, 9 | 44, 86, 212, 254, 380 | does not exist | B–S Thm 4.6 [read] |
| 7 | 3 | **128** | **open?**; "yes"; DCC 2019 coverage unknown | [read] / [unverified] |
| 7 | 4 | **170** | **open**; parity passes (12+12+12+6) | [own] |
| 7 | 7 | **296** | **open**; "yes" | [read] |
| 7 | 8 | **338** | **open**; passes (a3 = 7) | [own] |
| 8 | 1 | 58 | does not exist | MGR table [read\*] |
| 8 | 2 | **114** | **open**; parity passes (12+16); Cor 4.8 n/a; Thm 4.7 unchecked | [own] / [unverified] |
| 8 | 3–7 | **170, 226, 282, 338, 394** | **open**; all pass parity | [own] |
| 9 | 1 | 74 | does not exist | MGR table [read\*] |
| 9 | 2–5 | **146, 218, 290, 362** | **open**; pass parity (18s = sum of 18s); Cor 4.8 n/a (9 = 3²) | [own] |
| 10 | 1 | 92 | does not exist | MGR table [read\*]; Table "0 no" |
| 10 | 2 | **182** | **open**; passes (21+24); Thm 4.7 unchecked | [own] |
| 10 | 3 | 272 | does not exist | 15(9):679 "0 no"; B–S 4.13 with k = 10 [read] |
| 10 | 4 | **362** | **open**; passes (24+24+21+21) | [own] |
| 11 | 1 | 112 | does not exist | MGR table [read\*] |
| 11 | 2, 3 | 222, 332 | does not exist | B–S Thm 4.6 [read] |
| 12 | 1 | 134 | does not exist | Cor 3.4 (12 not a square) [read\*]; parity fails [own] |
| 12 | 2 | 266 | does not exist | Cor 4.8 (12 = 4·3) [read\*]; parity fails [own] |
| 12 | 3 | **398** | **open**; passes (36+36+27) | [own] |
| 13 | 1 | 158 | does not exist | B–S 4.6 [read] |
| 13 | 2 | **314** | **open**; passes (36+42) | [own] |
| 14 | 1 | 184 | does not exist | Table "0 no" [read] |
| 14 | 2 | 366 | does not exist | Cor 4.8 [read\*]; parity fails [own] |
| 15 | 1 | 212 | does not exist | B–S 4.6; Table "0 no" [read] |
| 16 | 1 | **242** | **open**; passes Cor 3.4 (14+2 = 4²) and parity (j = 6) | [own] |
| 17 | 1 | 274 | does not exist | Cor 3.4 (17 not a square); parity fails [own] |
| 18 | 1 | **308** | **open**; passes Cor 3.4 (16 square, 18 = 9+9) and Table "yes" | [read] [own] |
| 19 | 1 | 344 | does not exist | B–S 4.6; "0 no" [read] |
| 20 | 1 | 382 | does not exist | Cor 3.4; parity fails [own] |

**Fit.** Very good for s ≤ 4. The group is Z_v. There are J = s blocks and exactly one uncovered difference (v/2), so the problem is an exact cover of Z_v^* \ {v/2}. The Axioms Theorem 1/2 solutions fix how many blocks have each parity split (a_j), which is a useful pruning constraint, and multipliers can be used for symmetry breaking.
- (114,8), (146,9) and (182,10) are two-block exhaustive searches.
- (128,7) has three blocks.
- (242,16) and (308,18) are single-block relative difference set problems. They are better attacked with multiplier theory than with exact cover, so the fit is poor.

---

## 3. Cyclic (v,k,1) difference families, k = 6 and k = 7

The main source is JACODESMATH 13(1) [read]. It classifies 18 new sets and gives Table 1 (classified) and Table 2 (nonexistence).
- k = 6 classified: 31 (1 family), 91 (4), 121 (48), 126 (64). No family exists for 36, 61, 66 or 96.
- k = 7 classified: 91 (2), 169 (4). No family exists for 43, 49, 85, 127, 133 or 175.
- (q,7,1) difference families exist for prime powers q ≡ 1 (mod 42), except q = 43 and "possibly" q = 127 (later shown not to exist), **211**, 31⁶, and primes in [261239791, 1.236597·10¹³] with (−3)^((q−1)/14) = 1. This is Chen–Wei–Zhu as restated in JACODESMATH [read].
- Compute reported: (169,7,1) and (175,7,1) each took about 2 weeks on a 12-core Ryzen with algorithm A2, for complete classification.

The paper says classification of anything not in its tables is open. It does not say which cases are undecided for existence.

**k = 6, smallest undecided** [own; I found no source settling them]:
- v ≡ 1 (mod 30): 31, 91, 121, 151, 181, 211, 241, 271 are decided. **301 = 7·43** is the first undecided value; 361 = 19² is undecided cyclically too, because Chen–Zhu works over GF(361).
- v ≡ 6 (mod 30), with a short orbit: 36, 66, 96 do not exist and 126 exists. **156** is the first undecided value: 5 full blocks plus the short block {0, 26, …, 130}. It is followed by 186, 216, ….
- The Handbook's Abel–Buratti difference-family tables might cover 156 or 301. I could not read them [unverified].
- **Correction (27 November, `novelty_check_t2.md` §2): 156 is not undecided.** The lines of PG(3,5) under a Singer cycle form exactly this structure: 5 full orbits and the short orbit {0, 26, …, 130}, i.e. a cyclic S(2,6,156) and an optimal (156,6,1) code. The packing session rebuilt this by computation.

**k = 7, smallest undecided:**
- **211**, which has 5 full blocks. It is a prime, and Chen–Wei–Zhu list it as a possible exception [read].
- **217 = 7·31**, with short orbit [own].
- Then 253 = 11·23 and 259 = 7·37 [own].

**k = 5, for comparison:** (20t+1,5,1) cyclic difference families with t = 16, 25, 31, 34, 40, 45, i.e. **v = 321, 501, 621, 681, 801, 901**. These have been listed as open since Abel–Costa–Finizio 2004, and JACODESMATH restates them in 2025 [read]. None is pq with p, q ≡ 11 (mod 20) [own].

**Fit.** Good: a perfect difference family is a pure exact cover of Z_v^*, plus a fixed short block when k | v.
- (156,6) needs 5 blocks over Z_156.
- (211,7) needs 5 blocks over Z_211. Z_211^* has order 210 = 2·3·5·7, so assuming a multiplier of order 5 or 7 collapses the search drastically. (Chen–Wei–Zhu's own radical construction evidently fails there, so this assumption may need to be dropped.)
- (321,5) needs 16 blocks over Z_3 × Z_107. That is large but k = 5 is cheap.

Complete classification (2 weeks for (169,7)) is far harder than finding a single family.

---

## 4. Steiner systems S(2,6,v)

**The Handbook list of 29 undecided values** (quoted in Banakh–Hetman–Ravsky's introduction, citing Handbook §IV.3.4) [read\*]: 51, 61, 81, 166, 226, 231, 256, 261, 286, 316, 321, 346, 351, 376, 406, 411, 436, 441, 471, 501, 561, 591, 616, 646, 651, 676, 771, 796, 801.

**Settled since then:**

| v | Paper | Group | Kind of difference family |
|---|---|---|---|
| **226** | Banakh–Hetman–Ravsky, arXiv:2511.05191 (v1 Nov 2025, v3 18 May 2026) | (Z5×Z5×Z3)⋊Z3, order 225, nonabelian | 1-rotational (fixed point ∞). 7 inequivalent families of 15 base blocks: 4 full, 10 with stabiliser of order 3, 1 with stabiliser of order 5 (the ∞ block). Automorphism group SmallGroup(900,92); search exhaustive for that group. [read\*] |
| **441** | same | (Z7⋊Z3)×(Z7⋊Z3), order 441, nonabelian | Point-regular. 6 families of 20 base blocks: 12 full, 8 with stabiliser of order 3 (short orbits of length 147). Search not exhaustive. [read\*] |

**Correction to the brief's premise.** Hetman's arXiv:2401.08274 (121, 126) and arXiv:2504.14931 (111, 121, 126, plus S(2,7,169) and S(2,7,175)) give new cyclic or point-transitive constructions for v that are **not** on the list. In the 2504.14931 abstract the groups are commutative except for 111 [snippet]. Banakh–Hetman–Ravsky claim only two of the 29, and arXiv:2504.04293 (2025) says all 29 were "still open" [snippet].

**Current undecided list: 27 values** (29 minus 226 and 441) [own, from read\* sources]: 51, 61, 81, 166, 231, 256, 261, 286, 316, 321, 346, 351, 376, 406, 411, 436, 471, 501, 561, 591, 616, 646, 651, 676, 771, 796, 801. Search coverage was web, arXiv and MathWorld; I did not check MathSciNet [unverified].

**Can a difference family over a group of order v or v−1 work?** [own derivation; please double-check]
- **Residues.** Every remaining value is ≡ 16 or 21 (mod 30), except 61.
- **Abelian groups.** With λ = 1, the only allowed short block is a coset of a subgroup of order 6, which covers 5 differences. Then:
  - Point-regular needs v−1 = 30a + 5d with d pairwise trivially-intersecting subgroups of order 6. For v ≡ 16 (mod 30), 3 ∤ v; for v ≡ 21 (mod 30), v is odd. Either way no subgroup of order 6 exists, so this is impossible.
  - 1-rotational has one block {∞} ∪ (coset of a subgroup of order 5), and the remainder n−5 (n = v−1) would have to be ≡ 0 (mod 30). In fact n−5 ≡ 10 or 15 (mod 30), and the same subgroup argument fails.
  - v = 61: Z_61 is excluded (no (61,6,1) difference family), and no abelian group of order 60 works.
  - **So no remaining value admits a cyclic or abelian difference family of order v or v−1.**
- **Nonabelian groups.** Short blocks can be unions of 2 or 3 cosets of a *non-normal* subgroup of order 3 or 2, as in the 226 and 441 constructions.
  - Point-regular, v ≡ 21 (mod 30): needs ≡ 2 (mod 3) blocks with stabiliser of order 3. That requires a nonabelian group of order v with non-normal subgroups of order 3. Of the remaining values this is possible only for 81, 231, 351, 471 and 651. Groups of order 51, 261, 321, 411, 501, 561, 591, 771 and 801 are all abelian.
  - v ≡ 16 (mod 30): needs an odd number of blocks with stabiliser of order 2, which requires non-normal involutions (e.g. dihedral D_{v/2}). This is possible for all 12 values.
  - 1-rotational for 166 is impossible: every group of order 165 has a central Z3.

**Fit.** Poor as the tool stands, since it is mask-based over Z_v. It would need non-commutative "differences" x⁻¹y, short-orbit blocks with prescribed stabilisers, and in practice a prescribed larger automorphism group, which is how 226 was found. Treat this as a separate project.

---

## 5. Two-dimensional codes as difference packings over Z_u × Z_v

**Terminology.** The brief's definition (difference packings over Z_n × Z_m) is what the literature calls optical orthogonal signature pattern codes (OOSPCs), i.e. (u×v,k,1)-DPs [read, Zhao–Qin 2020, Lemma 6.1].

"2-D OOC (n×m,k,λ)" in the wavelength/time literature usually means codes invariant under Z_m only, i.e. semicyclic packings. Examples are Wang & Wang, DCC 2011, on semicyclic 4-GDDs with the AM-OPPW restriction, settled for even m "with some possible exceptions" [snippet]. I scoped the OOSPC meaning.

**Facts** [read, Zhao–Qin, Adv. Math. China 49(5) 2020, §0, Table 1, §7]:
- An optimal (u×v,k,1)-DP is equivalent to an optimal 1-D (uv,k,1) code when gcd(u,v) = 1. Only gcd > 1 is new.
- k = 3 is settled: Pan–Chang, IEEE IT 61 (2015) [cited; snippet].
- **k = 4: only infinite families.**
  - Pan–Chang, Discrete Math 313 (2013); Pan–Chang, Sci. Sin. Math. 44 (2014), "Further results on optimal (m,n,4,1)-OOSPCs" (not read).
  - Zhao–Qin Thm 0.1: u, v with all prime factors ≡ 1 (mod 4) and > 5, and gcd(u,v,6) = 3.
  - Zhao–Qin Thm 0.2: (3v × gv), v odd, g ∈ {1,3,6}.
  - Explicit optimal (3×v,4,1)-DPs for v ∈ {6,8,9,12,16}.
  - The authors say known results are "limited mainly for k ≤ 4".
- **k = 5:** "The direct constructions on (gu×hv, g×h, 5, 1)-DFs are remained as a problem for future work". The paper ends by calling for more constructions for k = 4, 5 [read]. The related work I found:
  - Ji–Ding–Wang–Ge, IEEE IT 64 (2018), asymptotically optimal OOSPCs (title only).
  - AMC 2019, "optimal balanced (m,n,{4,5},1)-OOSPCs" (title only).
  - arXiv:2610.10973 (Oct 2026), a G-invariant Erdős–Hanani theorem: the Johnson bound is attained asymptotically [snippet].

**Smallest undecided sizes for k = 4 and k = 5: could not determine.** I did not read Pan–Chang 2013/2014, the main k = 4 sources. For k = 5 essentially nothing with gcd(u,v) > 1 seems to be published [read: Zhao–Qin's statement as of 2020; snippet-level for 2020–2026].

**One structural point** [own]: if u and v are both even, Z_u × Z_v has 3 involutions, none of which can ever be covered. Below some size this can make the Johnson bound unattainable.

**Fit.** Good. Z_u × Z_v is abelian and the mask formulation carries over directly. But the novelty of a small-case sweep cannot be judged until Pan–Chang 2013/2014 are checked. k = 5 with gcd(u,v) > 1 (e.g. 3×3t, 5×5t, 2×2t) looks the least explored.

---

## Ranked top ten targets

"Open" means not settled in any source I found.

| # | Target | Blocks / group | Evidence it is open | Why it ranks here |
|---|---|---|---|---|
| 1 | **(114,8)** optimal code = cyclic (114,2,8,1) relative difference family | J = 2, Z_114; only 57 uncovered | Smallest undecided k = 8 length: MGR table up to 112, no (113,8) difference family [read/read\*]. Parity passes, Cor 4.8 n/a [own]. **Check B–S Thm 4.7 first** [unverified]. | Exhaustive search is trivial; either answer is new |
| 2 | **(146,9)** | J = 2, Z_146 | Passes every known condition (Thm 4.7 is even-k only; 9 = 3² escapes Cor 4.8) [own] | Same as #1, and cleaner |
| 3 | **(182,10)** | J = 2, Z_182 | Parity passes (21+24) [own]; Thm 4.7 unchecked | Trivial exhaustive search |
| 4 | **(128,7)** | J = 3, Z_128 (v = 2⁷, all Thm 2 levels apply) | Table 1 of 15(9):679 says the conditions hold [read]; DCC 2019 may already cover it [unverified] | Smallest open near-perfect k = 7 case; cheap |
| 5 | **(152,6)** | J = 5, Z_152 | Thm 2 "yes" [read]; outside the Axioms range [read] | Next k = 6 near-perfect after 122; natural sequel to your (92,6)/(122,6) line |
| 6 | **(242,5), (282,5), (322,5)** | J = 12, 14, 16, Z_v | Parity passes [own]; no family covers them [own] | Would complete the picture "20s+2 exists iff s even ≥ 4" up to 362 (42 ✗; 82, 122, 162 (yours), 202, 362 ✓) |
| 7 | **k = 5 sweep, v = 183–207** (the first 20 undecided) | J = 9–10 | Not covered by any family above [own; caveat on unseen recursive families] | Direct extension of B&T's Table 3; sub-second each at your rates |
| 8 | **(211,7,1) cyclic difference family** | 5 full blocks, Z_211 (prime; multipliers of order 3, 5, 7 available) | Named "possible exception" in Chen–Wei–Zhu, restated in JACODESMATH 2026 [read] | Long-standing named open case; yes would also give a cyclic S(2,7,211) |
| 9 | **(321,5,1) cyclic difference family** (also 501, 621, 681, 801, 901) | 16 blocks, Z_321 ≅ Z_3 × Z_107 | Open since 2004, restated 2025/26 [read] | Named open case; perfect exact cover, k = 5 cheap, but many blocks |
| 10 | **k = 6 sweep, v = 152–171**, and the **k = 8, J = 2 table 115–168** | J = 5 (k = 6) / J = 2 (k = 8) | Not covered by any family [own]; no k = 8 table exists [read/unverified] | Bulk results; the k = 8 table is close to free |

**Honourable mentions** [own]:
- Near-perfect cases (170,7), (170,8), (218,9), (226,8), (314,13).
- (156,6,1) cyclic difference family with short orbit, which would give a cyclic S(2,6,156).
- (217,7,1) cyclic difference family.
- (242,16) and (308,18): single-block relative difference sets. Multiplier theory may kill them faster than search.

**Not recommended for this tool:** the 27 open S(2,6,v). Cyclic and abelian groups are ruled out (§4), so nonabelian group machinery would be needed.

## Main caveats

1. **Undecided means not covered by the families I could read.** I did not read the Handbook tables, Yin 1998, Fuji-Hara–Miao 2000, the Wang–Wang–Wang proceedings, Pan–Chang 2013/2014, or DCC 2019. An unexplained "theoretical" mark on (165,5) in Axioms Table 1 shows some coverage is missing.
2. **DCC 2019's k = 7 range is unknown.** That decides whether (128,7) and the k = 7, J = 2 range are new.
3. **B–S Theorem 4.7 was not checked.** It may exclude (114,8) and (182,10), which are even k with s = 2. Read the published B–S paper before announcing either.
4. **B–S, Chang–Costa–Feng–Wang and Banakh–Hetman–Ravsky were read through summarised HTML.** The facts are content-level but not verbatim.
5. **Hand checks need a machine recheck.** The parity and Theorem 2 checks marked [own] were done by hand (one branch only for (392,6)), and should be rechecked by machine before use.
