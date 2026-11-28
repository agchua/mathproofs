# Novelty check: perfect (122,6), (152,6), (162,5); optimal (v,6,1) for 152-165; perfect (114,8), (128,7)

Date: 2026-11-27. This adds to `cyclic_audit.md` and `extension_scope.md` and does not repeat them.

New this round: searches of the relative-difference-family (RDF) and strong-difference-family (SDF) literature; zbMATH Open via its API (title searches); and full texts of Buratti–Stinson, CCFW, Axioms 15(1):35 and 15(9):679, MEM 2026 and JACODESMATH, extracted with pdftotext, so the theorem statements below were read verbatim.

**Tags:** [read] = read in the full text; [snippet] = abstract, search snippet or fetch-tool summary only; [unverified] = could not check; [own] = my own arithmetic, not a literature claim.

## Verdicts

1. **(122,6), a cyclic (122,2,6,1)-RDF.** No prior construction found. No general theorem reaches q = 61.
2. **(152,6) and (162,5), cyclic RDFs.** No prior construction found for either.
3. **Optimal (v,6,1)-OOCs, 152 ≤ v ≤ 165.** No prior construction found for any v in the range, within the families checked. Recursive constructions were not checked (see item 3).
4. **Perfect (114,8,1) and (128,7,1).** No prior result either way: no nonexistence proof and no construction. Every published necessary condition I found is satisfied (Buratti–Stinson Theorems 4.3, 4.5, 4.7, 4.10 and 5.3, Corollary 4.8; Axioms 15(9):679 Theorem 2 for 128), so nothing contradicts the complete searches. The DCC 2019 k = 7 classification stops at v = 127 (snippet-level evidence).

## Item 1: (122,6)

**Still listed open in 2026.**
- Axioms 15(1):35, Table 4, k = 6 row: "106–120 121 ? 125 ? 127–150 151". So 122–124 and 126 are "?" [read].
- Axioms 15(9):679, Table 1, covers only v ≡ 0 (mod 4), i.e. s odd [read]. 122 has s = 4, so it is outside.
- The Discussion of 15(9):679 speaks of codes "whose existence remains undecided" [read].

**CCFW**, "Strong difference families of special types", arXiv:1901.06837 [read]:
- Theorem 3 (prime q) lists (Z_h × F_q, Z_h × {0}, k, 1)-DFs:
  - k = 5: (2q,2,5,1) for q ≡ 1 (mod 20), plus h = 10 and h = 12.
  - k = 6: only h ∈ {5, 15} (q ≡ 1 mod 12) and h ∈ {25, 30, 35, 45} (q ≡ 1 mod 6). No h = 2.
- Theorem 8 gives optimal (2q,5,1)-OOCs but no (2q,6,1)-OOCs.
- The only SDFs over Z_2 in the paper are (Z_2,5,20) and (Z_2,3,12).

**Momihara's lifting theorem**, restated in Costa–Feng–Wang, arXiv:1702.07500 (FFA 2018), Theorem 1.4 = Momihara, DCC 51 (2009), Theorems 5.8–5.9 [snippet]:
- A (G,k,μ)-SDF with μ = λd gives a (G × F_q, G × {0}, k, λ)-DF.
- For odd λ this needs q ≡ d+1 (mod 2d) and q > Q(d, k−1), a Weil-type bound.
- CFW has no k = 6 result and nothing with |G| = 2. In CFW, 61 appears only as a possible exception for k = 13 [snippet].

**Why no general theorem reaches q = 61** [own]:
- A (Z_2,6,μ)-SDF with t blocks needs Σ(a_i − b_i)² = 6t, where a_i and b_i count the 0s and 1s in block i. This first becomes solvable at t = 4, with blocks holding 1, 2, 2 and 3 ones. So μ ≥ 60.
- The lift then needs q ≡ 61 (mod 120) and q > Q(60,5), which is astronomically larger than 61.
- At q = 61, C_0^60 is trivial, so lifting is the same problem as finding the RDF directly. The forced parity pattern (0,1,2,1) matches the unique solution in cyclic_audit.md.

**Other routes checked.**
- A (2,6,1) difference matrix over Z_2 cannot exist (k is at most the smallest prime factor of |G|), so Buratti's 1998 DM × DF recursion is unavailable [own].
- Chen–Zhu's (q,6,1)-DF theorem has a q = 61 exception, quoted in Axioms 15(1):35 §1.2 [read].
- zbMATH title searches [snippet]:
  - Cyclic GDDs: block size 3 only.
  - "relative difference famil*": only Buratti 1998, Buratti et al. 2011 (variable block sizes), Momihara 2009, and Zhao et al. JCTA 2024 (block size 4).

## Item 2: (152,6) and (162,5)

**(152,6), s = 5.**
- Axioms 15(9):679 Table 1 marks k = 6, s = 5 "yes": the necessary conditions hold, but there is no construction [read].
- 152 is beyond the v ≤ 151 scope of Axioms 15(1):35 [read].
- Z_152 ≅ Z_8 × Z_19, and {0,76} lies inside Z_8. So no Z_2 × F_q lift applies, and a Z_8 × F_19 lift degenerates as above [own].
- Wang–Wang–Wang (gv,6,1) needs gv ≥ 285 [read, via Axioms 15(1):35 §1.2].

**(162,5), s = 8.**
- Buratti–Stinson Theorem 4.5 excludes k ≡ 5 (mod 8) only for s odd [read].
- CCFW (2q,5,1) needs a prime q ≡ 1 (mod 20) [read]. 81 = 3^4 is not prime, and Z_2 × F_81 ≅ Z_2 × Z_3^4 is not cyclic anyway [own].
- Still "?" in Axioms 15(1):35 Tables 1 and 3 [read, per cyclic_audit.md].

No source names either parameter set. Searches for "(162,5,1)" and "(152,6,1)" found nothing [snippet].

## Item 3: optimal (v,6,1), 152 ≤ v ≤ 165

**Families**, fitted by hand [own]:
- Chen–Zhu (prime q ≡ 1 mod 30): the nearest lengths are 151 and 181.
- CCFW Theorem 8 [read]: 5q and 15q (q ≡ 1 mod 12) give 65, 185, 195, …; 25q, 30q, 35q and 45q (q ≡ 1 mod 6) give 175, 210, …. 155 = 5·31 and 165 = 15·11 fail the congruence.
- Wang–Wang–Wang: nothing below 285.

**Tables.**
- Axioms 15(1):35 stops at 151 [read].
- MEM 55 (2026) covers k = 6 only for "106 ≤ v ≤ 121" [read].
- JACODESMATH 13(1) has k = 6 cyclic DFs only at 31, 91, 121 and 126, and no 156 [read].

No cyclic S(2,6,156) or (156,6,1) cyclic DF was found [snippet].

**Correction (27 November, `novelty_check_t2.md` §2):** this was a miss. The lines of PG(3,5) under a Singer cycle give a cyclic S(2,6,156): 5 full orbits plus the short orbit {0, 26, …, 130}. So an optimal (156,6,1) code is classical, and 156 is not a new length. The packing session rebuilt this by computation.

**Caveat [unverified]:** I did not read the recursive constructions of Yin 1998, Fuji-Hara–Miao 2000 and Chang–Miao 2003, or the Handbook tables (Abel–Buratti; Stinson–Wei–Yin). The "before" table of Axioms 15(1):35 shows no theoretical k = 6 entries for 106–150 except 121 and 151. That suggests these constructions do not reach this range, but it was not checked above 151.

## Item 4: perfect (114,8,1) and (128,7,1)

**Buratti–Stinson**, arXiv:2007.01908 = Ars Math. Contemp. 20 (2021); arXiv numbering [read]:
- Theorem 4.7 (ℓ = 1, k even) requires k/2 = i² + j². The proof allows 0 ≤ i, j ≤ k/2, so a zero term is allowed. For k = 8, 4 = 2² + 0² passes.
- Corollary 4.8 does not apply to 8 = 2³.
- Theorem 4.5 / Corollary 4.6: for k = 7 only "v ≡ 44, 86 mod 168" is excluded, and 128 is not.
- Theorem 4.10 (s = 3) covers only k = (4^{a+1}(24c+7)+2)/3 or k = 4^{a+1}(8c+5).
- Theorem 5.3 passes [own]: 16 = 4² + 0² for (114,8); 19 = 3² + 3² + 1² for (128,7).

**Baicheva–Yoveva–Topalova**, Axioms 15(9):679:
- Table 1 marks k = 7, s = 3 "yes" [read].
- The full text never mentions v = 128 or (k = 8, s = 2) [read, grep]. The Table 1 row "114" is k = 114, not v = 114.

**DCC 87 (2019).**
- The abstract gives no ranges. It singles out that "a (127, 7, 1) cyclic difference family does not exist" [snippet].
- The authors' homepage lists "(v,7,1) CPCW codes with v ≤ 127", next to v ≤ 89 (k = 5) and v ≤ 105 (k = 6) [snippet]. The last two match the ranges MEM 2026 states for k = 5 and 6 [read]. MEM cites them as its ref. [4], which is a weight-3 paper, so ref. [5] (DCC 2019) is presumably meant.
- So (128,7) lies one length past that classification.

**k = 8.**
- No table of optimal (v,8,1)-OOCs with J ≥ 2 was found.
- JACODESMATH Table 2 (cyclic DFs only) lists no CDF for (113,8), (120,8), (169,8) and (176,8) [read].

**Existence claims.** No source claims that either code exists, so there is no conflict with the negative searches.

## Sources checked

| Source | Tag | Used for |
|---|---|---|
| Baicheva & Topalova, Axioms 15(1):35 (2026), mdpi-res PDF | [read] | §1.2; Tables 2 and 4 |
| Baicheva, Yoveva & Topalova, Axioms 15(9):679 (2026), mdpi-res PDF | [read] | §1.3; Table 1; §6 |
| Buratti & Stinson, arXiv:2007.01908 PDF | [read] | Theorems 4.5, 4.7, 4.10, 5.3; Corollaries 4.6, 4.8 |
| Chang, Costa, Feng & Wang, arXiv:1901.06837 PDF | [read] | Theorems 3 and 8; SDF tables |
| Costa, Feng & Wang, arXiv:1702.07500 (ar5iv) | [snippet] | Theorem 1.4 (Momihara's theorem), via fetch summary |
| Momihara, DCC 51 (2009), doi 10.1007/s10623-008-9259-6 | [snippet] | Abstract only (general) |
| Baicheva & Topalova, DCC 87 (2019), doi 10.1007/s10623-018-0534-x | [snippet] | Springer abstract; no ranges; Crossref has no abstract |
| moi.math.bas.bg/~tsonka (authors' data page) | [snippet] | "v ≤ 127" for k = 7 (link text, via fetch summary) |
| Baicheva & Topalova, MEM 55 (2026) 329–339 PDF | [read] | k = 5: 90–123; k = 6: 106–121 |
| Hetman, Baicheva & Topalova, JACODESMATH 13(1) (2026) PDF | [read] | Tables 1 and 2 |
| Huczynska & Ng, arXiv:2411.06955v2 (survey) | [snippet] | Nothing relevant for λ = 1, k ≥ 5 |
| zbMATH Open API | [snippet] | Titles only; reviews say "contents unavailable due to conflicting licenses" |

**Not reached:** Google Scholar (redirected to google.com/sgsync, not followed); the zbmath.org web interface (403); MathSciNet (subscription only); one Semantic Scholar call (429). Buratti, JCD 7 (1999), and the Handbook were not read [unverified].

## Searches run (repeatable)

**WebSearch, standard mode:**
1. `relative difference family "Z_2" "F_q" block size 6 strong difference family "q ≡ 1 (mod 60)"`
2. `optimal optical orthogonal codes weight 6 "(2q,6,1)" OR "2p,6,1" relative difference family`
3. `Baicheva Topalova Designs Codes and Cryptography 2019 87 365 optimal optical orthogonal codes weight 5 6 7 small lengths`
4. `"relative difference families" "block size six" OR "block size 6" cyclic GDD type 2`
5. `Momihara "Strong difference families, difference covers, and their applications for relative difference families" abstract`
6. `Buratti Stinson "modular Golomb rulers" optimal optical orthogonal codes nonexistence "2k(k-1)+2" Theorem 4.7`
7. `"(122,6,1)" optical orthogonal code OR difference family OR "cyclic 6-GDD"`
8. `"Classification of optimal (v,k,1) binary cyclically permutable constant weight codes with k=5, 6 and 7 and small lengths"`
9. `Baicheva Topalova optimal "(v, 7, 1)" cyclically permutable constant weight codes classification "v ≤" OR "lengths up to"`
10. `"relative difference family" "Z_2 \times F_q" OR "Z2 × Fq" OR "(2q,2,k,1)" construction cyclotomy`
11. `"cyclic" "GDD" "type 2^" "block size 6" OR "6-GDD" relative difference family Z_2 optimal optical orthogonal code`
12. `Buratti "Old and new designs via difference multisets and strong difference families" relative difference families Z_2 × F_q block size`
13. `optimal "(v,8,1)" optical orthogonal codes OR "cyclic difference packing" weight 8 small lengths existence table`
14. `Momihara 2009 "Designs, Codes and Cryptography" 51 253-273 strong difference families difference covers relative difference families abstract "(q"`
15. `"(162,5,1)" OR "(162, 5, 1)" OR "(152,6,1)" OR "(152, 6, 1)" optical orthogonal code OR difference packing OR "relative difference family"`
16. `cyclic Steiner system "S(2,6,156)" OR "(156,6,1)" difference family OR "2-(156,6,1)"`
17. (extended mode) `cyclic relative difference family block size 6 group of order 2 "2p" prime p ≡ 1 (mod 30) optimal optical orthogonal code weight six construction`

**zbMATH API** (`https://api.zbmath.org/v1/document/_search?search_string=...`): `au:Baicheva ti:cyclically`; `ti:"relative difference famil*"`; `ti:cyclic & (ti:GDD* | ti:"group divisible")`; `ti:"optical orthogonal codes" ti:weight`; `ti:"optical orthogonal codes" & (ti:six | ti:6 | ti:seven | ti:eight)` (returned 502).

**Direct look-ups:** Crossref `api.crossref.org/works/<doi>` for the DCC 2019 DOI; Semantic Scholar `graph/v1/paper/DOI:10.1007/s10623-018-0534-x`; Springer abstract pages via the idp.springer.com cookie redirect.
