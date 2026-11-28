# Novelty check, round 2: perfect (242,5); optimal (v,6) for 172–180; k = 5 coverage for 182–257

Date: 2026-11-27, about 40 minutes of web reading. This adds to `novelty_check.md`, `extension_scope.md` and `cyclic_audit.md` and does not repeat them.

**Tags:** [read] = read in the full text (here: Axioms 15(1):35, extracted from the PDF, including the fonts of the Table 1 entries; CCFW Theorem 8 via ar5iv); [review] = zbMATH Open review text only; [restated] = statement as restated in Axioms 15(1):35 §1.2, original not read; [snippet] = abstract, search snippet or fetch-tool summary; [own] = my own arithmetic or computation; [unverified] = could not check.

## Verdicts

1. **Perfect (242,5,1) code = cyclic (242,2,5,1)-RDF = cyclic 5-GDD of type 2^121: not known in the sources checked.** No direct construction, recursive construction or general theorem reaches it. The one family of this exact type, CCFW (2q,2,5,1), needs q prime, and 121 = 11² is not prime. The recursive route is blocked [own]. Details in §1.
2. **Optimal (v,6,1) codes, v = 172–180: not known in the sources checked, for all nine lengths.** No family in the sources fits any of them. 175 = 25·7 is an *explicit exception* in CCFW Theorem 8(3).
   - **Correction for the earlier range 152–171:** an optimal **(156,6,1)** code is classical. It comes from the Singer cycle of PG(3,5), which also gives a cyclic S(2,6,156). `extension_scope.md` §1c/§3 and `novelty_check.md` item 3 say 156 is undecided or that nothing was found; that is wrong. Details in §2.
3. **k = 5, v = 182–257: 74 of the 76 lengths classified, 2 undecided** (table in §3):
   - **Settled by the literature, 12 lengths:**
     - 10 exist: 185, 195, 201, 202, 205, 221, 241, 244, 248, 255.
     - 2 cannot exist: 182, 222.
   - **Not covered by any family I could identify, 62 lengths.**
   - **Could not decide, 2 lengths:** 225 and 245. Whether they are covered depends on how a family statement is read.
   - Of the study's 70 found lengths, 59 fall in the "not covered" group (242 among them), 9 are already known (all ten known lengths except 241), and 2 are undecided (225, 245).

## 1. (242,5): details

- **The CCFW family needs a prime.** CCFW (Chang–Costa–Feng–Wang, arXiv:1901.06837) Theorem 3 gives (2q,2,5,1) relative difference families for q ≡ 1 (mod 20). Theorem 8(1) gives optimal (2q,5,1) codes. Both are stated for prime q only; the fetch tool's reading of ar5iv says Theorems 3, 5 and 8 begin "Let q be a prime" [read via ar5iv summary].
  - 121 ≡ 1 (mod 20), but it is not prime.
  - Z_2 × F_121 ≅ Z_2 × Z_11 × Z_11 is not cyclic, so even a prime-power version (if one exists, e.g. in Buratti 1998 or Momihara 2009, neither read [unverified]) would give only a non-cyclic 5-GDD of type 2^121, not a code over Z_242.
- **No recursive route** [own]:
  - Z_242 ≅ Z_2 × Z_121. The subgroups containing the involution 121 have orders 2, 22 and 242.
  - The standard "fill the subgroup" recursion needs a cyclic (22,2,5,1)-RDF, i.e. a perfect (22,5,1) code. That cannot exist: 22 ≡ 22 (mod 40) (Buratti–Stinson, published Theorem 4.6: k ≡ 5 (mod 8) and s = 1 odd).
  - Product constructions with a difference matrix over Z_11 need the same Z_22 ingredient. Lifting a (Z_2,5,μ)-SDF lands in Z_2 × F_q, which is cyclic only for q prime.
- **Not in the 2026 tables.**
  - Axioms 15(1):35 (Baicheva–Topalova) covers k = 5 only up to v ≤ 181 [read, §1.2: "k = 5 and v ≤ 181"].
  - Axioms 15(9):679, Table 1, covers only v ≡ 0 (mod 4) (odd s) [per `novelty_check.md`]. 242 ≡ 2 (mod 4), s = 12.
  - The m = 0 parity condition passes, e.g. (a0,a1,a2) = (2,0,10) [own, `extension_scope.md` §2c].
- **Searches.** The exact-string search for "(242,5,1)", "(242,2,5,1)" or "type 2^{121}" returned nothing [snippet]. Searches for cyclic RDFs over Z_{2p²} and cyclic 5-GDDs of type 2^u found only the block-size-4 literature (arXiv:2306.11997) and CCFW [snippet].

## 2. k = 6, v = 172–180

**Families checked**, each fitted by hand [own]:
- **Chen–Zhu** (q,6,1)-DF, prime q ≡ 1 (mod 30), q ≠ 61 [restated, Axioms ref. 22]: the nearest lengths are 151 and 181.
- **CCFW Theorem 8** [read via ar5iv, quoted]:
  - Part (2): (5q,6,1) and (15q,6,1) for prime q ≡ 1 (mod 12), except (5,13,6). This gives 185, 195, …, nothing in 172–180.
  - Part (3): (25q,6,1), (30q,6,1), (35q,6,1) and (45q,6,1) for prime q ≡ 1 (mod 6), except (g,q,k) = (25,7,6), i.e. **175 is explicitly excluded**. 30·7 = 210 is the next length.
- **Wang–Wang–Wang** (gv,6,1), g ∈ {15, 20, 105, 140}, v a product of primes ≡ 7 (mod 12) and > 7 [restated, Axioms ref. 19; also search snippet]: the smallest length is 15·19 = 285.
- **Geometric constructions** [own]:
  - k = 6 = q+1 forces q = 5. PG(d,5) gives v = 31, 156, 781.
  - The affine construction would need q = 6, which is not a prime power.
- **Tables:** Axioms 15(1):35 Tables 2 and 4 stop at 151 [read]. MEM 2026 covers 106–121, and JACODESMATH 13(1) has cyclic DFs only at 31, 91, 121 and 126 [per `novelty_check.md`].
- **Factorisations of 172–180** [own]: 2²·43, 173, 2·3·29, 5²·7, 2⁴·11, 3·59, 2·89, 179, 2²·3²·5.
  - None has a prime factor ≡ 1 (mod 30), so radical/cyclotomic DF ingredients are absent.
  - 175 is the only one with the shape of a known family, and it is the listed exception.
- **Exact-string search** for (172|174|175|176|178|180, 6, 1): nothing [snippet].

**Not read [unverified]:** the g-regular recursive constructions of Yin, Discrete Math. 185 (1998) 201–219, and Fuji-Hara & Miao, IEEE IT 46 (2000) 2396–2406 (Axioms §1.2 cites these as [20] and [4]); also Chang–Miao 2003, Yin, JCTA 97 (2002) 272–284, Momihara, DCC 51 (2009), and the Handbook packing tables. The abstracts found (OpenAlex, zbMATH) name no specific lengths [snippet/review]. One indirect check: the Axioms "before" table for k = 6 marks nothing between 122 and 150 as known, although it draws on [4] and [20] [read].

### Correction: (156,6,1) is classical (PG(3,5), Singer cycle)

- **The construction.** The points of PG(3,5) can be identified with Z_156 = GF(625)^*/GF(5)^*, on which the Singer cycle acts regularly. The 806 lines then fall into 5 full orbits and one short orbit of length 26 (a line spread). The 5 full-orbit base blocks therefore form a (156,6,1) code with 5 = J(156,6) blocks, i.e. an optimal code. Adding the short block {0,26,52,78,104,130} gives a cyclic S(2,6,156).
- **Checked here [own]** with a short Python script, primitive polynomial x⁴+x³+2x²+2 over GF(5):
  - full base blocks `{0,3,43,67,84,146} {0,1,70,102,127,136} {0,2,50,65,73,109} {0,7,19,35,95,117} {0,4,18,118,123,129}`;
  - 150 distinct differences;
  - uncovered residues 26, 52, 78, 104, 130.
- **Attribution.** This is the projective-geometry OOC construction usually credited to Chung, Salehi & Wei, IEEE Trans. Inform. Theory 35 (1989) 595–604, cited by Axioms 15(1):35 §1.1 as ChSW89 [attribution from memory; CSW 1989 not read this round, unverified]. The underlying fact, that the points and lines of PG(n,q) form a cyclic 2-design under the Singer group, is textbook.
- **What it changes.** The k = 6 sweep result for 156 is not new. The open-case lists in `extension_scope.md` §1c/§3 and the "no prior construction" verdict in `novelty_check.md` item 3 should drop 156. I did not edit those files.
- **The same argument for k = 5.** It gives PG(d,4): v = 21, 85, 341, none in 182–257.

## 3. k = 5, v = 182–257: per-length table

**Families used.** Abbreviations and the exact statements applied:
- [BS] Buratti & Stinson, *Ars Math. Contemp.* 20 (2021) 1–27, published Theorem 4.6 (k ≡ 5 (mod 8), s odd ⇒ no optimal code with v = 20s+2), so v ≡ 22 (mod 40) is impossible [restated in Axioms §1.2 (ref. 7) and 15(9):679 §1.3].
- [CZ99] Chen & Zhu, *J. Combin. Des.* 7 (1999) 21–30: (p,5,1)-DF for prime p ≡ 1 (mod 20) [restated, ref. 23].
- [ACF04] Abel, Costa & Finizio, *Discrete Appl. Math.* 143 (2004) 43–53: (20t+1,5,1)-DF for 1 ≤ t ≤ 50, except possibly t = 16, 25, 31, 34, 40, 45 [restated, ref. 26].
- [H75] Hanani, *Discrete Math.* 11 (1975) 255–369: cyclic (5p,5,1) design for p ≡ 1 (mod 4), p ≠ 5 [restated, ref. 29]. Here p is read as a **prime** (see "Reading questions" below).
- [MC04] Ma & Chang, *IEEE Trans. Inform. Theory* 50 (2004) 1848–1850: optimal (3^s·5·w,5,1) for every s ≥ 0, with w a product of primes ≡ 1 (mod 4) [review, zbMATH 1303.94044; restated, refs. 16–17]. w = 1 is admitted, as Axioms Table 1 does for 45 and 135 (both in normal = "theoretical" font [read, font decoded]).
- [TY02] Tang & Yin, *Sci. China Ser. A* 45 (2002) 1268–1275: optimal (15p,5,1), p a product of primes ≡ 1 (mod 4) and > 5 [restated, ref. 18; no review or abstract reachable].
- [CJ04] Chang & Ji, *J. Combin. Des.* 12 (2004) 346–361: optimal (4p,5,1) for prime p ≡ 1 (mod 10), and (4up,5,1) for u = 2, 3 and prime p ≡ 11 (mod 20) [restated, ref. 14; the zbMATH review 1071.94031 only says "a certain subset of primes"].
- [CCFW] Chang, Costa, Feng & Wang, arXiv:1901.06837:
  - Theorem 8(1): optimal (2q,5,1) and (12q,5,1) for prime q ≡ 1 (mod 20);
  - Theorem 8(2): (10q,5,1) for prime q ≡ 1 (mod 12) [read via ar5iv, quoted].
- **Checked but giving nothing in 182–257:**
  - Buratti & Pasotti, *Des. Codes Cryptogr.* 56 (2010) 1–20 (pq, with p and q primes ≡ 11 (mod 20)): the smallest length above 121 is 341.
  - Ma & Chang, *J. Combin. Des.* 13 (2005) 54–69 ((gv,5,1) with 60 ≤ g ≤ 180, g ≡ 0 (mod 20), v a product of primes > 5): the smallest length is 420. Its review's residue list mod 1800 also has nothing in range [review, Zbl 1056.05027].
  - PG(d,4): 21, 85, 341.
  - AG(d,5) minus a point: 24, 124, 624.

"Not covered" means not produced by any family above (the generating script and its output are summarised below). "This study" is from `results\ext\table_k5.md` and `RESULTS.md`.

| v | factorisation | J | literature status | family / reason | this study |
|---|---|---|---|---|---|
| 182 | 2·7·13 | 9 | does not exist | v ≡ 22 (mod 40) [BS] | not found (300 CPU-s) |
| 183 | 3·61 | 9 | not covered | – | found |
| 184 | 2³·23 | 9 | not covered | – | found |
| 185 | 5·37 | 9 | known to exist | [H75] p = 37; [MC04] s = 0, w = 37 | found |
| 186 | 2·3·31 | 9 | not covered | – | found |
| 187 | 11·17 | 9 | not covered | – | found |
| 188 | 2²·47 | 9 | not covered | – | found |
| 189 | 3³·7 | 9 | not covered | – | found |
| 190 | 2·5·19 | 9 | not covered | – | found |
| 191 | prime | 9 | not covered | – | found |
| 192 | 2⁶·3 | 9 | not covered | – | found |
| 193 | prime | 9 | not covered | – | found |
| 194 | 2·97 | 9 | not covered | – | found |
| 195 | 3·5·13 | 9 | known to exist | [MC04] s = 1, w = 13; [TY02] p = 13 | found |
| 196 | 2²·7² | 9 | not covered | – | found |
| 197 | prime | 9 | not covered | – | found |
| 198 | 2·3²·11 | 9 | not covered | – | found |
| 199 | prime | 9 | not covered | – | found |
| 200 | 2³·5² | 9 | not covered | – | found |
| 201 | 3·67 | 10 | known to exist | [ACF04] t = 10 | found |
| 202 | 2·101 | 10 | known to exist | [CCFW] Thm 8(1), 2q with q = 101 | found |
| 203 | 7·29 | 10 | not covered | – | found |
| 204 | 2²·3·17 | 10 | not covered | – | found |
| 205 | 5·41 | 10 | known to exist | [H75] p = 41; [MC04] s = 0, w = 41 | found |
| 206 | 2·103 | 10 | not covered | – | found |
| 207 | 3²·23 | 10 | not covered | – | found |
| 208 | 2⁴·13 | 10 | not covered | – | found |
| 209 | 11·19 | 10 | not covered | – | found |
| 210 | 2·3·5·7 | 10 | not covered | – | found |
| 211 | prime | 10 | not covered | – | found |
| 212 | 2²·53 | 10 | not covered | – | found |
| 213 | 3·71 | 10 | not covered | – | found |
| 214 | 2·107 | 10 | not covered | – | found |
| 215 | 5·43 | 10 | not covered | – (43 ≡ 3 mod 4) | found |
| 216 | 2³·3³ | 10 | not covered | – | found |
| 217 | 7·31 | 10 | not covered | – | found |
| 218 | 2·109 | 10 | not covered | – | found |
| 219 | 3·73 | 10 | not covered | – | found |
| 220 | 2²·5·11 | 10 | not covered | – | found |
| 221 | 13·17 | 11 | known to exist | [ACF04] t = 11 | found |
| 222 | 2·3·37 | 11 | does not exist | v ≡ 22 (mod 40) [BS] | not found (300 CPU-s) |
| 223 | prime | 11 | not covered | – | not found (300 CPU-s) |
| 224 | 2⁵·7 | 11 | not covered | – | not found (300 CPU-s) |
| 225 | 3²·5² | 11 | **could not decide** | [H75] only if p may be composite (p = 45); [MC04] only if w may contain 5 (s = 2, w = 5) | found |
| 226 | 2·113 | 11 | not covered | – | found |
| 227 | prime | 11 | not covered | – | found |
| 228 | 2²·3·19 | 11 | not covered | – | found |
| 229 | prime | 11 | not covered | – | found |
| 230 | 2·5·23 | 11 | not covered | – | found |
| 231 | 3·7·11 | 11 | not covered | – | found |
| 232 | 2³·29 | 11 | not covered | – | found |
| 233 | prime | 11 | not covered | – | found |
| 234 | 2·3²·13 | 11 | not covered | – | found |
| 235 | 5·47 | 11 | not covered | – (47 ≡ 3 mod 4) | found |
| 236 | 2²·59 | 11 | not covered | – | found |
| 237 | 3·79 | 11 | not covered | – | found |
| 238 | 2·7·17 | 11 | not covered | – | found |
| 239 | prime | 11 | not covered | – | found |
| 240 | 2⁴·3·5 | 11 | not covered | – | found |
| 241 | prime | 12 | known to exist | [CZ99]; [ACF04] t = 12 | not found (300 CPU-s) |
| 242 | 2·11² | 12 | not covered | – (see §1) | found (perfect, seed 403) |
| 243 | 3⁵ | 12 | not covered | – | not found (300 CPU-s) |
| 244 | 2²·61 | 12 | known to exist | [CJ04] 4p, p = 61 | found |
| 245 | 5·7² | 12 | **could not decide** | [H75] only if p may be composite (p = 49) | found |
| 246 | 2·3·41 | 12 | not covered | – | found |
| 247 | 13·19 | 12 | not covered | – | found |
| 248 | 2³·31 | 12 | known to exist | [CJ04] 4up, u = 2, p = 31 | found |
| 249 | 3·83 | 12 | not covered | – | found |
| 250 | 2·5³ | 12 | not covered | – | found |
| 251 | prime | 12 | not covered | – | found |
| 252 | 2²·3²·7 | 12 | not covered | – | found |
| 253 | 11·23 | 12 | not covered | – | found |
| 254 | 2·127 | 12 | not covered | – | found |
| 255 | 3·5·17 | 12 | known to exist | [MC04] s = 1, w = 17; [TY02] p = 17 | found |
| 256 | 2⁸ | 12 | not covered | – | found |
| 257 | prime | 12 | not covered | – | found |

**Tally** [own, generated by a short script from the family list above]:

| Literature status | Count | Lengths |
|---|---|---|
| Known to exist | 10 | 185, 195, 201, 202, 205, 221, 241, 244, 248, 255 |
| Does not exist | 2 | 182, 222 |
| Could not decide | 2 | 225, 245 |
| Not covered | 62 | all the rest |

- The study's six "not found" lengths split as follows: 182 and 222 are impossible, 241 exists, and 223, 224 and 243 are not covered by any family.
- **New relative to the families identified: 59 lengths**, counting 242.

**Reading questions and residual doubt** (why the "not covered" verdicts are provisional):
- **Axioms Table 1 marks some lengths "theoretical" that the families above do not explain.** In Table 1 ("before the present study") the entries 89, 105, 125 and 165 are set in the normal (theoretical) font, read from the PDF font resources: normal = URWPalladioL-Roma, italic = URWPalladioL-Ital [read].
  - 105 = 5·21, 125 = 5·25 and 165 = 5·33 fit Hanani's (5p,5,1) only if p may be a composite ≡ 1 (mod 4). That reading would also cover **225 = 5·45 and 245 = 5·49**.
  - But the same reading would give a cyclic (45,5,1) design, which JACODESMATH 13(1) Table 2 lists as nonexistent [per `extension_scope.md`]. So it cannot be literally right.
  - The Sage documentation attributes a (5q,5,1)-BIBD for prime powers q ≡ 1 (mod 4) to a construction of Clayton Smith [snippet]. That points to a prime(-power) hypothesis, and only a prime q makes Z_5 × F_q cyclic.
  - 125 would also follow from [MC04] if w may contain the prime 5 (w = 25); the same reading would cover 225 (s = 2, w = 5).
  - Without the original statements I leave 225 and 245 undecided.
- **89, a prime ≡ 9 (mod 20), is marked theoretical too**, and no family I found explains it. So an unidentified family for some prime lengths may exist. The primes in range carry this caveat: 191, 193, 197, 199, 211, 223, 227, 229, 233, 239, 251, 257.
- **The recursive g-regular constructions were not read** (Yin 1998; Fuji-Hara–Miao 2000; Chang–Miao 2003; Yin JCTA 2002; Chu–Golomb 2003, whose abstract claims only asymptotic optimality [snippet]). The same applies to the older direct sources cited as theoretical in Axioms Table 1: Moreno–Zhang–Kumar–Zinoviev 1995, Nguyen–Györfi–Massey 1992, Brickell–Wei 1987 and Bitan–Etzion 1995 [unverified]. One of these may account for 89, 105, 125 and 165.

## Sources checked this round

| Source | Tag | Used for |
|---|---|---|
| Baicheva & Topalova, Axioms 15(1):35 (2026), PDF https://mdpi-res.com/d_attachment/axioms/axioms-15-00035/article_deploy/axioms-15-00035.pdf | [read] | §1.2 family list (verbatim); Tables 1–4 with fonts decoded; reference list |
| Chang, Costa, Feng & Wang, arXiv:1901.06837, https://ar5iv.labs.arxiv.org/html/1901.06837 | [read via fetch] | Theorem 8(1)–(4) quoted, incl. exception (25,7,6); Theorem 3, prime q only |
| zbMATH Open API, https://api.zbmath.org/v1/document/_search | [review] | Ma–Chang 2004 (Zbl 1303.94044); Ma–Chang 2005 (Zbl 1056.05027); Chang–Ji 2004 (Zbl 1071.94031, vague); Yin 2002 (review: recursive, no lengths); Tang–Yin 2002 and Yin 1998 (no review text) |
| OpenAlex API (abstracts) | [snippet] | Fuji-Hara–Miao 2000 (doi 10.1109/18.887852): "many infinite series", none named; Chu–Golomb 2003 (doi 10.1109/TIT.2003.818387): asymptotic only; Yin 1998: no abstract |
| Chen & Wei, "A few more cyclic Steiner 2-designs", Electron. J. Combin. 13 (2006) R10 | [read] | k = 4 only; nothing for k = 5 or 6 |
| SageMath BIBD documentation, https://doc.sagemath.org/html/en/reference/combinat/sage/combinat/designs/bibd.html | [snippet] | (5q,5,1)-BIBD for prime powers q ≡ 1 (mod 4) (Clayton Smith) |
| Huczynska & Ng, arXiv:2411.06955v2 | [snippet] | abstract only; no λ = 1, k ≥ 5 family list seen |
| Own computation (short Python) | [own] | PG(3,5) Singer orbits; k = 5 coverage tally |

**Not reached:**
- The MDPI HTML pages returned 403; the mdpi-res PDF worked.
- Zendy's page for Chang–Ji was empty.
- No abstract or review was available for Tang–Yin 2002, Yin 1998 or Chang–Miao 2003. OpenAlex did not find Chang–Miao 2003.
- Not attempted: Hanani 1975, the Handbook chapters, MathSciNet and Google Scholar. Semantic Scholar was not used this round.
- The two PDFs above were saved automatically by the fetch tool in its own tool-results folder. They were read with `pdftotext` and a short stream decoder via temporary scratchpad copies, which have been deleted.

## Searches run

**WebSearch** (standard mode):
1. `cyclic 5-GDD "type 2" relative difference family block size five "(v,2,5,1)" optical orthogonal code`
2. `Yin "A general construction for optimal cyclic packing designs" Journal of Combinatorial Theory Series A 2002 abstract`
3. `optimal "(v,6,1)" optical orthogonal codes OR "cyclically permutable" weight 6 lengths 2026`
4. `Tang Yin "The combinatorial construction for a class of optimal optical orthogonal codes" Science in China 2002 "(15p,5,1)" OR "15p"`
5. `Chang Ji "Optimal (4up,5,1) optical orthogonal codes" Journal of Combinatorial Designs 2004 abstract prime "p ≡ 1 (mod 10)" OR "mod 20"`
6. `"(242,5,1)" OR "(242, 5, 1)" OR "type 2^{121}" OR "(242,2,5,1)" optical orthogonal code OR difference family OR GDD`
7. `cyclic Steiner 2-design block size 5 "5p" "p ≡ 1 (mod 4)" cyclic (5p,5,1) BIBD construction prime Hanani OR Buratti`
8. `relative difference family "Z_2 \times Z_{p^2}" OR "Z_{2p^2}" OR "2p^n" block size 5 cyclic GDD type 2 construction`
9. `"(175,6,1)" OR "(176,6,1)" OR "(174,6,1)" OR "(180,6,1)" OR "(172,6,1)" OR "(178,6,1)" optical orthogonal code OR cyclic packing OR difference family`

**zbMATH API:**
- `ti:"optical orthogonal codes" & ti:"weight five"`
- `ti:"optical orthogonal code*" & (ti:five | ti:5)`
- `au:Yin, Jianxing & (ti:optical | ti:"cyclic packing*")`

**OpenAlex** `works?search=` by title: Fuji-Hara–Miao 2000; Yin 1998; Chu–Golomb 2003; "Constructions for optimal optical orthogonal codes" Chang Miao (not found).
