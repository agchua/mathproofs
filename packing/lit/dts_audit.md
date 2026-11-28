# DTS literature audit

Date: 2026-11-26. Web read-only; nothing downloaded or run, apart from a local difference check on the copied rulers.

Labels used below:
- **[read in source]**: I read the full text myself (the PDFs of Shearer 1999 and arXiv:2312.13415v4).
- **[read in source, fetch summary]**: read through the WebFetch tool, which returns a model-written extract of the page (quotes and numbers as given, but not seen by me as raw text).
- **[abstract/snippet only]**: from an abstract, metadata or search-result snippet.
- **[could not verify]**: no readable source found.

Notation: n = number of rulers, k = marks − 1 (k+1 marks per ruler). Shearer writes M(I,J) with I = n and J = k ("a_ij, 1<=i<=I, 0<=j<=J"), so his M(I,J) is our m(n,k). The staircase-code paper writes (L,M) with L = n and M = k.

## Bottom line

| case | trivial LB n·k(k+1)/2 | best LB found (Shearer 1999 LP) | published UB (JCD 2026) | previous UB | target | target allowed by LB? |
|---|---|---|---|---|---|---|
| (7,5) | 105 | **108** | **112** | 113 | 111 | yes (LB-to-UB gap 4) |
| (8,5) | 120 | **123** | **128** | 129 | 127 | yes (gap 5) |
| (9,5) | 135 | **138** | **145** | 146 | 144 | yes (gap 7) |
| (5,6) | 105 | **113** | **118** | 119 | 117 | yes (gap 5) |
| (6,5) | 90 | 92 | not in Table 1 | – | – | – |
| (10,5) | 150 | 153 | 163 | 164 | – | – |
| (4,6) | 84 | 91 | not in Table 1 | – | – | – |
| (6,6) | 126 | 136 | 144 | 145 | – | – |

LB values are from Shearer's Table 1, which I read in the PDF myself. UB values are from Table 1 of arXiv:2502.19517 (fetch summary). No lower-bound result beats Shearer's for these cases in what I found. The JCD paper itself names Shearer [27] as the latest improvement of the Kløve and Lorentzen–Nilsen bounds. So no known lower bound rules out any of the four targets. I found no improvement on any of the four upper bounds since the paper.

## Q1. Shehadeh, Kingsford & Kschischang

**Identity.**
- arXiv:2502.19517 is titled "New Difference Triangle Sets by an FPGA-Based Search Technique". It has v1 (26 Feb 2025) and v2 (9 Jun 2025). https://arxiv.org/abs/2502.19517 [read in source, fetch summary]
- Crossref for doi:10.1002/jcd.22009 gives the title "New Difference Triangle Sets by a Field-Programmable Gate Array-Based Search Technique". It lists J. Combin. Des. 34(1), pp. 37–50, print January 2026, online 2 Oct 2025. https://api.crossref.org/works/10.1002/jcd.22009 [abstract/snippet only (metadata)]
- The brief's citation is therefore correct. The arXiv version uses the shorter title.

**Table 1** (new bound, previous best in parentheses). https://arxiv.org/html/2502.19517 [read in source, fetch summary]
- (7,5) 112 (113); (8,5) 128 (129); (9,5) 145 (146); (10,5) 163 (164).
- (5,6) 118 (119); (6,6) 144 (145).
- (6,5) and (4,6) are **not** in Table 1. The k=5 row starts at n=7 and the k=6 row starts at n=5.
- Other rows. k=5: n=11..15 give 180, 196, 213, 230, 249. k=6: n=7..15 give 170, 196, 221, 247, 273, 298, 322, 351, 373. k=7: n=4..15 give 134, 170, 208, 249, 281, 317, 351, 391, 430, 461, 498, 523. k=4: n=12..15 give 120 (122), 131 (133), 140 (143), 151 (154).
- The paper's text says the (12,4) and (13,4) sets come from its reference [13] (Higher-order staircase codes), which is by the same authors. That paper gives the 122 and 133 as Shearer's 2008 IBM report values (RC24623).

**Incumbent rulers.**
- Appendix A omits the all-zero first column ("We exclude the first column of all DTSs ... since it always consists of zeros"). I restored the 0.
- I copied the rulers twice, from /html/2502.19517 and /html/2502.19517v2, and both copies were identical.
- Each set passed the local check: k+1 increasing marks from 0, all n·k(k+1)/2 differences distinct, and the stated scope. They are in dts_incumbents.json. [read in source, fetch summary, plus local check]

(7,5), scope 112:
```
0 11 58 75 98 112 | 0 12 32 50 103 111 | 0 22 41 89 104 110 | 0 28 52 83 108 109
0 13 62 72 105 107 | 0 9 16 60 102 106 | 0 27 30 66 95 100
```

(8,5), scope 128:
```
0 14 49 85 122 128 | 0 11 23 77 105 127 | 0 3 45 100 109 126 | 0 30 63 87 121 125
0 13 44 83 103 124 | 0 1 48 53 113 120 | 0 16 18 92 102 117 | 0 19 46 75 107 115
```

(9,5), scope 145:
```
0 33 55 76 142 145 | 0 11 47 115 128 144 | 0 5 42 72 137 143 | 0 28 63 103 121 141
0 24 26 80 126 140 | 0 19 34 98 108 139 | 0 44 51 83 135 136 | 0 48 57 107 130 134
0 12 61 106 123 131
```

(5,6), scope 118:
```
0 22 48 55 99 105 118 | 0 10 45 75 92 103 117 | 0 12 16 43 80 114 116
0 5 20 66 74 106 115 | 0 1 24 53 91 109 112
```

**Lower bounds as the paper states them.** [read in source, fetch summary]
- The paper gives no lower-bound column. Its text gives the trivial bound and, for k=4, the parity bound (10n, or 10n+1 for odd n).
- It then says: "Improved lower bounds on m(n,k) are provided by Kløve in [1]", "Better lower bounds are provided by Lorentzen and Nilsen via linear programming in [8]", and "these are further improved by Shearer in [27]".
- [27] is EJC 6 (1999) R31. The paper gives no numbers for the k=5 or k=6 cases.

**Algorithm and compute.** [read in source, fetch summary]
1. It is a hardware variant of the Koubi–Mata-Montero–Shalaby stochastic hill-climbing DTS search. The DTS is built mark by mark. A row is abandoned after a threshold number of failed attempts, and a completed row may be replaced.
2. Marks are sampled from per-position discrete distributions. Samples are drawn by inverse CDF using LFSR randomness. The parameters are estimated offline from easier, larger-scope solutions, rescaled to the target scope.
3. Mark insertion uses bitmask operations on the "used differences" set (Algorithm 1 of the staircase paper) and is pipelined. Many independent workers run on one FPGA, and the first success wins.
4. Main runs: 6–8 Xilinx Kintex-7 XC7K325T boards at 250–300 MHz, 75–90% utilization, about 15–18 W each. **Average time per new DTS: about 4–5 days.** Some runs used an Altera Stratix IV. No per-case time is given for (7,5), (8,5), (9,5) or (5,6).
5. Comparison case: a 16-core Ryzen 9 7950X ran software for over 70 days on (14,4) and found nothing. One Kintex-7 with 48 workers found it in 10 days.
6. Code: https://github.com/applecoffeecake/dts-search-hdl (ref [34]). Software predecessor: https://github.com/applecoffeecake/dts-search.

## Q2. Lower bounds

**Shearer 1999.** "Improved LP Lower Bounds for Difference Triangle Sets", EJC 6 (1999) R31, doi:10.37236/1463. PDF: https://www.combinatorics.org/ojs/index.php/eljc/article/download/v6i1r31/pdf/ [read in source]

- Table 1 "Lower Bounds for M(I,J)" covers 1<=I<=15 and 5<=J<=20.
  - Row J=5, I=1..15: 17 32 47 62 77 92 108 123 138 153 168 183 199 214 229.
  - Row J=6, I=1..15: 24 46 69 91 113 136 158 181 203 225 248 270 292 315 337.
  - So (7,5) ≥ 108, (8,5) ≥ 123, (9,5) ≥ 138, (5,6) ≥ 113. Neighbours: (6,5) ≥ 92, (10,5) ≥ 153, (4,6) ≥ 91, (6,6) ≥ 136.
- Remark 2 gives closed forms: M(I,5) ≥ (91I+6)/6 and M(I,6) ≥ (179I+9)/8. Rounding these up reproduces the table (for example (91·7+6)/6 = 107.17, so ≥ 108).
- Shearer says his bounds are "generally improvements (compare [1], [3])". [1] is the CRC Handbook, which quotes Kløve; [3] is Lorentzen–Nilsen. His example: for M(15,10), Kløve gives 958, Lorentzen–Nilsen 962 and Shearer 974.
- He also reports exhaustive-search values M(2,9)=121, M(3,7)=100, M(5,5)=79 and M(9,4)=91, and says the earlier claim of 83 for M(5,5) is wrong.

**Kløve 1989** (IEEE Trans. Inf. Theory 35:879–886) and **Lorentzen–Nilsen 1991** (IEEE Trans. Inf. Theory 37:1486–1488):
- Their numeric values for (7,5), (8,5), (9,5) and (5,6) are **[could not verify]**. Both papers are paywalled, and the Wayback Machine (for Shearer's tables) was blocked to my fetch tool.
- Per Shearer, they are generally no better than his bounds, so his values are the operative ones.

**Verdict.** Scopes 111 for (7,5), 127 for (8,5), 144 for (9,5) and 117 for (5,6) are all above the best lower bounds I found (108, 123, 138, 113).
- For k=5 there is no parity obstruction like the one for k=4. Each ruler's difference sum has odd coefficients (−5, −3, −1, 1, 3, 5). This is my own observation, not from a source.
- I found nothing post-1999 that raises these lower bounds. The 2026 JCD paper cites nothing newer [read in source, fetch summary].

## Q3. Improvements since, and the "public benchmark"

- **Benchmark.** It is **HorizonMath**: Wang et al., arXiv:2603.15617 (16 Mar 2026), ICML 2026 listing, https://ewang26.github.io/HorizonMath, dataset https://huggingface.co/datasets/squashenthus/HorizonMath.
  - The task "Minimum-Scope Difference Triangle Set (7,5)" (id `dts_7_5_min_scope`) has baseline 112, direction minimize, and asks for scope ≤ 111.
  - The project page ("August 2026 draft") lists six model discoveries, none of them DTS. The dataset has no entry beating 112. **Current best is 112.** [read in source, fetch summary]
  - The dataset's baselines.json gives the wrong paper title for the source ("Difference Triangle Sets for OFDM-Based Radar Waveform Design"), although its arXiv id 2502.19517 is correct. [read in source, fetch summary]
  - The benchmark originally used (5,4); its notes say "Problem changed from (5,4) to (7,5)".
- **Newer results.** Web searches for 2025–2026 DTS improvements found no improvement on m(7,5), m(8,5), m(9,5) or m(5,6). [abstract/snippet only; absence of evidence, not proof]

## Q4. k = 4, perfect (n,4)-DTS = perfect (20n+1,5,1) difference family

**Bound and conjecture.**
- m(n,4) ≥ 10n for even n and 10n+1 for odd n. A perfect (scope 10n) set is possible only for even n.
- The (v,5,1)-PDF nonexistence for v ≡ 21 (mod 40) (Kotzig–Turgeon 1977) is the same parity fact. Liu–Feng–Wang–Zhang (arXiv:2510.20446v1, Prop. 1.1(iii)) state no (v,5,1)-PDF exists for v ≡ 21 (mod 40) or v ∈ {41, 81}, i.e. n odd, n=2, n=4. Laufer double-checked v=81. [read in source, fetch summary]
- The JCD paper says the 10n / 10n+1 optimum "is conjectured to be exact for all n excluding n∈{2,3,4}" and "We extend the verification of this conjecture to n=15". [read in source, fetch summary]

**Known perfect (n,4)-DTS** (n even):

| n | v | source of the set |
|---|---|---|
| 6, 8 | 121, 161 | Laufer, Ann. Discrete Math. 12 (1982) 193–201. Explicit sets in arXiv:2312.13415v4 App. C [read in source]. Ma & Yi (arXiv:2608.13739) also say Mathon records D5(6) and D5(8) [read in source, fetch summary]. |
| 10 | 201 | Khansefid, Taylor & Gagliardi, CSI tech. rep. CSI-88-0-03 (1988). Explicit set in arXiv:2312.13415v4 App. C [read in source]. |
| 12 | 241 | Shehadeh et al., Higher-order staircase codes (arXiv:2312.13415v4 §VI; IEEE TIT 71 (2025) 2517–2538) [read in source]. |
| 14 | 281 | Shehadeh–Kingsford–Kschischang 2025/2026, Appendix A [read in source, fetch summary]. |
| 16, 18, 20 | 321, 361, 401 | Orden, Nov 2026, not peer reviewed. Only n=16 is printed on the web page, and I verified it. The 18 and 20 sets are only in Zenodo files, which I did not open. |

- The staircase paper also gives optimal odd sets: n=5 (scope 51), n=7 (scope 71), n=13 (scope 131). Shearer 1999 gives n=9 (scope 91). I checked all four locally. I put only the perfect sets in the JSON.
- The staircase-paper sets for n=6, 8, 10 also meet that paper's sum-of-lengths bound 9n²+1.5n: 333, 588 and 915 (my check).
- **Recursive construction.** Wild (1986) and Kotzig–Turgeon give: perfect (L1,4) and (L2,4) imply perfect (20·L1·L2 + L1 + L2, 4). This is Theorem 5 of arXiv:2312.13415v4 [read in source].
  - With the seeds above, the smallest new n is 20·36+12 = 732.
  - 22 = 20·1·1+1+1 would need a perfect (1,4)-DTS, i.e. a perfect 5-mark Golomb ruler, which does not exist.
  - So **n=22 does not follow from the known recursion** (my derivation).
- **Ge, Miao & Sun 2010** (JCD 18:415–449), **Abel–Buratti** (Handbook 2nd ed., difference families chapter), **Mathon 1987** and **Shearer's Handbook DTS chapter**: full texts not accessible, so their k=5 existence lists are **[could not verify]**. The sources I could read cite Ge–Miao–Sun only for k=3 and k=4 results.
- **n = 22 (v = 441).** I found **no source claiming a perfect (22,4)-DTS or a (441,5,1)-PDF**, and no source claiming nonexistence. Status as far as I can verify: **open / not reported**. Since the Handbook and Ge–Miao–Sun full texts were not read, this is not a definitive literature negative.

**Orden page.** https://cyborgmathematics.com/writing/difference-triangle-sets-from-zero [read in source, fetch summary]
- Author is Tyler Satchel Orden. Dated 16 Nov 2026, updated 20 Nov 2026. It credits Claude agents for computing and drafting, and says it is not peer reviewed.
- **Claims:**
  - Optimal (n,4) sets for n=16..21 with scopes 160, 171, 180, 191, 200, 211; 16, 18 and 20 are perfect.
  - The unused distance is 166 for n=17, 176 for n=19 and 190 for n=21.
  - It quotes Shearer's tables for n=2, 3, 4 (scopes 22, 32, 41). These match the staircase paper's appendix.
  - It says "Each perfect (n,4) set also gives a perfect (20n+1,5,1) difference family", but it admits the PDF literature (Wild, Kotzig–Turgeon, Shearer 2007/2008) was not read.
- **Zenodo record** doi:10.5281/zenodo.24096220 (v2; v1 is 10.5281/zenodo.24064865).
  - Title: "Six optimal difference triangle sets for k = 4 ...". CC BY 4.0.
  - Contains check_dts.py, six .txt set files and a README.
  - Publication date shows as 10 Nov 2026, the description says v2 is dated 2026-11-09, and the page says 9 Nov. These small date inconsistencies are as found. [read in source, fetch summary]
- **Hardware and time.**
  - One shared laptop with four worker threads, run overnight.
  - The method found an optimal (14,4) in 34 s on one thread.
  - The (17,4) set came 280 s into the run (11:15 p.m. Pacific, 7 Nov 2026); (21,4) came at 9:59 a.m. the next morning, about 11 h in.
  - Three other parameter settings ran 240 s each without a find first. No restart counts or time limits are given.
- **n=22.** The page and the Zenodo record **say nothing about n=22, scope 220 or (441,5,1)**. The brief's "possible next case" is the brief's own inference.

**"Construction identity" (precise form).**
- Orden attributes it to the staircase-code paper. That paper's Proposition 9 proof [read in source] states, for a normalized ruler 0=d0<d1<d2<d3<d4:
  `(d2−d0)+(d4−d2)+(d1−d0)+(d2−d1)+(d3−d2)+(d4−d3) = 2·d4`.
  Hence 2·Σ d4 ≥ 1+2+…+6n, and Σ d4 ≥ 9n²+1.5n for even n.
- Orden's version, in gap form:
  - Write the gaps as (a, i1, i2, b) and reflect if needed so that a < b. Let s = i1 + i2.
  - The six **small** distances are {a, b, i1, i2, a+i1, i2+b}. They sum to 2L, where L = a+i1+i2+b.
  - The four **large** distances form the **tile** s + {0, a, b, a+b}.
- Search heuristic, as described:
  1. Choose the 6n small values at random, close to {1..6n}.
  2. Cover the remaining values with n tiles, one per ruler, using random restarts and a time limit.
  3. For each tiling, try every split s = i1 + i2 so that each ruler's small values are exactly the chosen ones.
  4. Check every result in full.
- In a perfect set where the small values are exactly {1..6n}, the tiles must partition {6n+1..10n}.
- The page gives no further parameters, so it is not fully reproducible from the page alone (the page says so itself).
- In the printed (16,4) set, the small values span 1..104 and the large ones 86..160, so the split is only approximate in that witness (my check).

## Discrepancies with the brief

- The four upper bounds and their source are correct.
- The arXiv title differs slightly from the journal title.
- The "active public benchmark" is HorizonMath's (7,5) task, and it is still at 112.
- The Orden page and dataset exist and make the n=16..21 claim. Only the n=16 witness was verified here.
- The Orden page does not mention n=22.

## Could not verify

- Kløve and Lorentzen–Nilsen numeric bounds for the four cases.
- The k=5 existence content of Mathon 1987, Abel–Buratti (Handbook), Ge–Miao–Sun 2010 and Shearer's Handbook chapter.
- Shearer's archived IBM tables (dtsub.html / dtsopt.html): Wayback was blocked and the IBM report RC24623 refused connection.
- Orden's n=17..21 sets (Zenodo files not opened).
- Per-case FPGA run times for (7,5), (8,5), (9,5) and (5,6).
