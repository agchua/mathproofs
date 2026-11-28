# Literature audit: optimal (v,5,1) and (v,6,1) OOCs / cyclic difference packings

Audit date: 2026-11-26. Scope: the eight (v,k) pairs in the research brief: (143,5), (144,5), (146,5), (162,5), (122,6), (123,6), (124,6), (126,6). Controls: (92,6) and (142,5).

Tags used on each claim:
- **[read]**: read in the source's full text.
- **[snippet]**: from an abstract, metadata record or search snippet only.
- **[unverified]**: could not verify.
- **[own]**: my own computation or arithmetic, not taken from any source.

J(v,k) = floor((v-1)/(k(k-1))). For lambda = 1 this equals the Johnson bound floor(floor((v-1)/(k-1))/k), by the nested-floor identity [own].

---

## Headline findings

1. **The brief's main citation is real, and so is its "open" list, but "open" only means the authors' search failed.** Baicheva & Topalova, Axioms 15(1):35 (2026), Section 3.1, say they "have not found examples" of optimal codes for (v,5,1) with v = 143, 144, 146, 162, 167 and for (v,6,1) with v = 122, 123, 124, 126. They state that "the question of the existence of such codes remains open" [read]. Their search stopped after one code was found or after several days on a PC. They state explicitly that failing to find a code does not mean none exists [read]. The brief leaves out (167,5).
2. **(126,6) is not open. An optimal code exists and has been public since January 2024.** Hetman, arXiv:2401.08274, "Steiner systems S(2,6,121/126) based on difference families" (v1 16 Jan 2024, v5 9 Apr 2025), lists (126,6,1) difference families over Z_v. Each has 4 full base blocks plus the short block {0,21,42,63,84,105} [read, via arXiv HTML v5]. I checked the first listed family: its 4 full blocks are a valid (126,6,1) OOC with 4 = J(126,6) codewords, leaving exactly {21,42,63,84,105} uncovered [own]. Baicheva & Topalova (Jan 2026) missed this. The blocks are in `cyclic_controls.json`.
3. **None of the other seven pairs is settled in any source I found.** That includes the September 2026 follow-up (Axioms 15(9):679) and the May 2026 conference paper.

---

## Q1. Do the cited papers exist, and what do they say?

### 1a. Baicheva & Topalova, Axioms 15(1):35 (2026): EXISTS
- **Citation.** T. Baicheva, S. Topalova, "On the Existence of Optimal (v,5,1) and (v,6,1) Binary Cyclically Permutable Constant-Weight Codes", *Axioms* 2026, 15(1), 35. Received 3 Dec 2025, published 1 Jan 2026. DOI 10.3390/axioms15010035.
  - Read via the full-text PDF https://mdpi-res.com/d_attachment/axioms/axioms-15-00035/article_deploy/axioms-15-00035.pdf [read].
  - https://www.mdpi.com/2075-1680/15/1/35 returned HTTP 403 to my fetcher.
- **Bound.** Size ≤ floor((v-1)/(k(k-1))), because |ΔC| = k(k-1) (§1.1) [read].
- **"Optimal"** means the code reaches that bound [read].
- **"Perfect"** means the size is exactly (v-1)/(k(k-1)), so all nonzero differences are covered. Perfect codes are equivalent to cyclic (v,k,1) difference families. Optimal codes are "(v,k; floor((v-1)/k(k-1))) difference packings" [read].
- **Scope.** k = 5 with v ≤ 181, and k = 6 with v ≤ 151. The paper says "We cannot find an optimal code for 9 of the considered parameter sets" (§1.2) [read].
- **Search method (§2)** [read]:
  - They used their classification algorithm from Baicheva–Topalova, DCC 87 (2019) 365–374.
  - It builds an array L of all k-subsets of Z_v with distinct differences, then backtracks over L.
  - It discards partial solutions that an automorphism of Z_v (a multiplier) maps to one already built. This is isomorph rejection only. It does **not** restrict the search to codes with prescribed automorphisms.
  - The run stopped "after having constructed one code, or after having worked for several days on a personal computer".
  - The search is complete in principle but was cut off by the time limit. No hardware details are given beyond "personal computer".
- **Section 3.1 on the eight pairs** [read]:
  - Tables 1–4 mark each length as theory, computer result, struck-through (nonexistence) or "?". The "?" means "we could not find optimal codes ... the question of the existence of such codes remains open".
  - The text names v = 143, 144, 146, 162, 167 for k = 5 and v = 122, 123, 124, 126 for k = 6.
  - All eight brief pairs are "?" both before (Tables 1–2) and after (Tables 3–4) the paper. The brief's list is accurate, except that it omits (167,5).
- **Why v = k(k-1)t+2 gets special treatment** [read]:
  - (162,5) = 20·8+2 and (122,6) = 30·4+2 are the two gaps of this form. This motivated §3.2.
  - For such v, an optimal code leaves only v/2 uncovered (Lemma 2).
  - Theorems 1 and 2 give linear counting equations: Theorem 1 covers v ≡ 2 (mod 4), Theorem 2 covers v ≡ 0 (mod 4).
  - Corollary 1: an optimal (20t+2,5,1) code can exist only if t is even. The paper notes this is already Buratti–Stinson 2020, Theorem 4.6.
  - Section 4 says the solutions of these equations "might be useful" for the (k(k-1)t+2) cases "whose existence remains undecided". It gives no nonexistence result for (162,5) or (122,6).
- **Codes.** Appendix Tables A1 and A2 list one code for each new length, with the 0 omitted from every codeword [read]. Lengths: k = 5 at 90–100, 103–104, 106–120, 122–123, 126–131, 133–134, 136–140, 147–160, 166, 168–180; k = 6 at 106–120, 125, 127–150.
- **Nonexistence of (92,6)** is Proposition 1 in §3.3 (details under Q3) [read].

### 1b. Follow-up: Baicheva, Yoveva & Topalova, Axioms 15(9):679 (2026): EXISTS
- **Citation.** T. Baicheva, Ts. Yoveva, S. Topalova, "On the Existence of Optimal (k(k−1)s+2, k, 1) Binary Cyclically Permutable Constant Weight Codes", *Axioms* 2026, 15(9), 679. Received 24 Jul, published 11 Sep 2026. DOI 10.3390/axioms15090679.
  - Metadata: https://api.crossref.org/works/10.3390/axioms15090679 [snippet].
  - Full text: https://mdpi-res.com/d_attachment/axioms/axioms-15-00679/article_deploy/axioms-15-00679.pdf [read].
- **Content.**
  - Theorem 2 generalizes the counting conditions to v = k(k-1)s+2 with 2^n | v, n ≥ 2.
  - A computer check covers k ≤ 200 and s ≤ 10. Table 1 lists only v divisible by 4, so s is odd.
  - The new infinite family is: no optimal (3k(k-1)+2,k,1) code exists for k = 16u+6. With k = 6 this gives v = 92 [read].
- **Effect on the eight pairs.** It settles none of them.
  - k = 5 never appears in its table, because 20s+2 is never divisible by 4.
  - (122,6) has s = 4 and v ≡ 2 (mod 4), so it is outside the theorem's scope.
  - The paper says solutions of its equations do "not prove the existence of codes" [read]. It does not mention 122, 162 or the other pairs [read].

### 1c. May 2026 conference paper, DOI 10.55630/mem.2026.55.329-339: EXISTS
- **Citation.** T. Baicheva, S. Topalova, "New optimal (v,k,1) optical orthogonal codes with k = 3, 5, 6", *Mathematics and Education in Mathematics* 55 (2026) 329–339. Proceedings of the 55th Spring Conference of the Union of Bulgarian Mathematicians, Tryavna, 5–9 April 2026. Crossref publication date 2026-05-19.
  - Full text: https://www.math.bas.bg/smb/2026_PK/tom_2026/pdf/329-339.pdf [read].
- **Content.**
  - It deliberately does not classify. Algorithm A takes only the lexicographically smallest e candidates at each level (e = 1–3), and only e0 = 51 (k = 5) or e0 = 11 (k = 6) candidates for the second codeword. It produces large sets of multiplier-inequivalent codes.
  - Covered ranges: k = 5 for 90 ≤ v ≤ 123; k = 6 for 106 ≤ v ≤ 120 (Table 3; the text says up to 121) [read].
- **Effect on the eight pairs.** None is covered. It gives the same bound and definitions as above, and links to .rar files of codes at moi.math.bas.bg, which I did not download [read].

### 1d. "Hetman et al. (2026)": EXISTS
- **Citation.** I. Hetman, T. Baicheva, S. Topalova, "Construction of (v,k,1) cyclic difference families with small parameters", *J. Algebra Comb. Discrete Struct. Appl.* 13(1) (2026) 111–119. Published online 22 Dec 2025. DOI 10.13069/jacodesmath.v13i1.389.
  - https://jacodesmath.com/index.php/jacodesmath/article/view/389 [snippet: abstract only].
- **Content.**
  - It classifies all inequivalent cyclic difference families (perfect codes, plus a short block when k | v) for 18 parameter sets [snippet].
  - The May 2026 paper cites it for classifications at (101,5) and (121,6) [read, in the May paper].
  - I could not see its parameter list, so whether it includes (126,6) is [unverified].
- **Separate, single-author preprint (more important for (126,6)).** I. Hetman, arXiv:2401.08274, https://arxiv.org/abs/2401.08274v5 and https://arxiv.org/html/2401.08274v5.
  - It constructs (126,6,1) difference families over Z_126 [read].
  - It reports 8 non-isomorphic (126,6,1) families, or 64 counting "mirrorings" [snippet, ar5iv].
  - It warns there is "no solid proof" that its algorithm is exhaustive or correct [snippet, arXiv abstract]. That caveat does not affect existence, because I verified the blocks [own].
  - A later preprint, arXiv:2504.14931 (Apr 2025), again lists S(2,6,126), as a point-transitive Steiner system [snippet].

---

## Q2. Does older literature settle any of the eight?

### Families I checked
I read these through the "known results" section of Axioms 15(1):35 [read], and Chang–Costa–Feng–Wang in full. Fitting the eight lengths to each family is my own arithmetic [own].

**Weight 5:**
- **Tang–Yin 2002, (15p,5,1):** none of the four k = 5 lengths is divisible by 15.
- **Chang–Ji 2004:**
  - (4p,5,1) needs a prime p ≡ 1 (mod 10). For 144, 144/4 = 36 is not prime.
  - (4up,5,1) with u = 2 or 3 needs a prime p ≡ 11 (mod 20). For 144, 144/8 = 18 and 144/12 = 12 are not prime.
  - 146 and 162 are not divisible by 4, and 143 is odd.
- **Ma–Chang 2004/2005:** (3^s·5·v,5,1) needs 5 | v, which none satisfies. The (gv,5,1) family with 60 ≤ g ≤ 180 needs v ≥ 7·60.
- **Chen–Zhu 1999, Abel–Costa–Finizio 2004, Buratti–Pasotti 2010 (difference families):** these apply only to v ≡ 1 (mod 20), and none of 143, 144, 146, 162 is.
- **Hanani 1975, cyclic (5p,5,1) designs:** v must be divisible by 5, and none is.
- **Chang–Costa–Feng–Wang, arXiv:1901.06837 (Theorem 8)** [read]:
  - Optimal (2q,5,1) and (12q,5,1) codes exist for every prime q ≡ 1 (mod 20); (10q,5,1) for every prime q ≡ 1 (mod 12).
  - 146 = 2·73 fails because 73 ≢ 1 (mod 20). 162 = 2·81 fails because 81 is not prime. 144 = 12·12 fails because 12 is not prime.

**Weight 6:**
- **Chen–Zhu 1998, (q,6,1) for q ≡ 1 (mod 30):** none of 122, 123, 124, 126 is ≡ 1 (mod 30).
- **Wang–Wang–Wang 2015, (gv,6,1):** needs v ≥ 15·19.
- **Chang–Costa–Feng–Wang (Theorem 8)** [read]: optimal (gq,6,1) codes for g ∈ {5,15} or g ∈ {25,30,35,45}. None of these g divides 122, 123, 124 or 126.

**Nonexistence results:**
- **Buratti–Stinson 2020** (Ars Math. Contemp.; arXiv:2007.01908 [snippet]): as summarized in Axioms 15(9):679 §1.3 [read], Theorems 4.6, 4.12 and 4.13 cover v = k(k-1)s+2 for:
  - k ≡ 3, 5, 7 (mod 8) with certain s (for k = 5: s odd, i.e. v ≡ 22 mod 40);
  - s = 2 with infinitely many even k;
  - s = 3 with special k.
- None of these covers (162,5) (s = 8 even) or (122,6) (s = 4). The other six pairs are not of the form k(k-1)s+2 [own].

**Not read directly** [unverified]:
- Chung–Salehi–Wei 1989, Yin 1998, Fuji-Hara–Miao 2000, the 2007 Handbook tables (Abel–Buratti difference families; Stinson–Wei–Yin packings). I saw these only through the citations above.
- Chang–Fuji-Hara–Miao 2003 is about weight 4, so it is irrelevant here.

### Parity checks (my own derivation, not a source)
Even v: v/2 can never be a difference. A block with i even and k−i odd elements contributes 2i(k−i) odd differences. Applying the odd-difference count of Buratti–Stinson Theorem 4.3 / Axioms Theorem 1:

| (v,k) | Integer solutions (a0, a1, a2[, a3]) | Excluded? |
|---|---|---|
| (162,5) | (0,4,4) and (1,1,6) | No |
| (122,6) | unique solution (0,1,2,1) | No |
| (144,5) | feasible | No |
| (146,5) | feasible | No |
| (124,6) | feasible | No |
| (126,6) | feasible | No |

Odd v ((143,5), (123,6)): no parity argument is known.

**Structural note** [own]. The number of nonzero residues left uncovered by a J-block code:

| (v,k) | Uncovered residues |
|---|---|
| (143,5) | 2 |
| (144,5) | 3 |
| (146,5) | 5 |
| (162,5) | 1 (only 81) |
| (122,6) | 1 (only 61) |
| (123,6) | 2 |
| (124,6) | 3 |
| (126,6) | 5 |

So (162,5) is equivalent to a cyclic (162,2,5,1) relative difference family, and (122,6) to a cyclic (122,2,6,1) relative difference family. All eight are near-perfect, so "easy by computer" is not obvious, though no obstruction is known.

Analogous lengths with smaller t were found by the same authors: (103,5), (104,5), (106,5), (123,5), and (122,5), which leaves only {61}. This fits, but does not prove, the idea that the t = 7 gaps are artifacts of the search budget [own inference].

### Status table

| (v,k) | J | Status | Source(s) | Confidence |
|---|---|---|---|---|
| (143,5) | 7 | Open. No construction, no nonexistence proof; the B&T search was stopped after several days. | Axioms 15(1):35 §3.1, Tables 1 and 3 [read] | High that it is listed open; medium-high that nothing since settles it |
| (144,5) | 7 | Open (same) | same [read] | same |
| (146,5) | 7 | Open (same) | same [read] | same |
| (162,5) | 8 | Open. Form 20t+2 with t even, so Buratti–Stinson 4.6 does not apply; Axioms Thm 1 is solvable [own]; 15(9):679 does not apply. | Axioms 15(1):35 §3.1–3.2 [read]; 15(9):679 [read] | same |
| (122,6) | 4 | Open. Form 30t+2; Thm 1 is solvable [own]; v ≡ 2 (mod 4), so the (92,6)-style refinement is unavailable. | same | same |
| (123,6) | 4 | Open | Axioms 15(1):35 [read] | same |
| (124,6) | 4 | Open | Axioms 15(1):35 [read] | same |
| (126,6) | 4 | **EXISTS.** The 4 full base blocks of Hetman's cyclic S(2,6,126) form an optimal code. The Axioms "?" is out of date. | arXiv:2401.08274 v1–v5 (2024–25) [read]; verified [own] | **High** (checked by computer) |
| (167,5) (omitted by brief) | 8 | Open | Axioms 15(1):35 [read] | as above |

---

## Q3. Controls

All blocks are in `cyclic_controls.json`, with 0 prepended to each Axioms codeword (the paper omits it). Every code there passed a difference check: J blocks, all ordered differences distinct and nonzero [own].

**Codes with J(v,k) blocks:**
- **k = 5** [read, Axioms Table A1]:
  - 6 blocks: (122,5), which leaves only {61} and is the 20t+2 analogue of (162,5); (123,5), which leaves {41,82}; (140,5).
  - 7 blocks: (147,5), (148,5), (149,5), (160,5).
  - 8 blocks: (166,5), (168,5).
- **k = 6:**
  - (120,6), 3 blocks [read, Axioms Table A2].
  - (125,6), (127,6), (128,6), 4 blocks [read, Axioms Table A2].
  - (121,6), perfect, 4 blocks [read, Hetman arXiv:2401.08274].
  - (126,6), 4 blocks [read, Hetman arXiv:2401.08274].
- **Tiny sanity check:** perfect (61,5) [read, May 2026 paper, Example 1.1].
- **(141,5):** not tabulated in any source I read. It exists in theory, as a (20t+1,5,1) difference family with t = 7 (Abel–Costa–Finizio, per Axioms [read]), but I found no base blocks [unverified].

**Stated reasons for nonexistence:**
- **(142,5).** 142 = 20·7+2 with t odd, i.e. v ≡ 22 (mod 40).
  - Buratti–Stinson 2020, Theorem 4.6. Re-derived as Axioms 15(1):35 Corollary 1: for v ≡ 2 (mod 4), Equation (5) gives 4a1+6a2 = (v−2)/4. For v = 142 that is 35, which is odd, while the left side is even [read].
- **(92,6).** Axioms 15(1):35, Proposition 1 (§3.3) [read]:
  - Since v ≡ 0 (mod 4), Theorem 2 gives a0+a1+a2+a3 = 3, 15a0+10a1+7a2+6a3 = 22, 5a1+8a2+9a3 = 23. The unique solution is (0,1,0,2).
  - The first 46 rows split again (v/4 = 23 is odd). Counting pairs between the 23-row halves gives 2a3,1+4a5,1+6a5,2 = 11: even = odd, a contradiction.
  - It was first shown by computer in Baicheva–Topalova, DCC 2019.
  - Generalized in Axioms 15(9):679 to k = 16u+6 with s = 3 [read].

---

## Q4. Activity after January 2026

**Found:**
- The May 2026 MEM paper (does not cover the eight) [read].
- The September 2026 Axioms 15(9):679 follow-up (does not settle any of the eight) [read].
- Banakh–Hetman–Ravsky, arXiv:2511.05191 (v3 May 2026) on S(2,6,226) and S(2,6,441). Not relevant [snippet].

**Searched, with nothing relevant:**
- Semantic Scholar citations of Axioms 15(1):35 list only the two Baicheva–Topalova follow-ups and one 2024 editorial [snippet]. https://api.semanticscholar.org/graph/v1/paper/DOI:10.3390/axioms15010035/citations
- Crossref author query for Baicheva from 2025-06 onward.
- arXiv searches for weight-5/6 OOCs and difference packings.
- Web searches. The only new OOC preprint, arXiv:2610.30003, is about (v,5,3,1), which is a different lambda.

**Limits of this check:**
- No sign that anyone else is working on the eight, and no sign that the authors know about Hetman's (126,6) blocks.
- Coverage is limited to Semantic Scholar, Crossref, arXiv and general web search. I did not check Google Scholar, MathSciNet or zbMATH [unverified].

---

## Could not verify
- The MDPI HTML pages (HTTP 403). I used the mdpi-res PDFs instead.
- The full text and parameter list of the JACODESMATH Hetman–Baicheva–Topalova paper.
- Primary texts of Buratti–Stinson 2020 (I used Axioms 15(9):679's summary), Chung–Salehi–Wei, Yin, Fuji-Hara–Miao, Ma–Chang, Chang–Ji, Buratti–Pasotti and the Handbook tables.
- Base blocks for (141,5).
- Whether the "8 non-isomorphic (126,6,1) DFs" count is correct (snippet only). Existence itself is verified.
