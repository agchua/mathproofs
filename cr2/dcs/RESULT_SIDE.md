# Side results (outside the brief): CSN(2,5,Z_9) = 10 and CSN(2,5,Z_3) = 5   (cr2 track dcs, 2026-11-26)

Same object and checkers as RESULT_S8.md. Novelty caveat for both: the audit (lit\AUDIT.md section 5) found no
exact value, but calls these small cases "very likely already in DCC 2023 or [R4]", neither of which was read.

## CSN(2,5,Z_9) = 10 - PROVEN (certificate + witness)
Lower bound 10:
- Ours: the CNF "a 9 x 5 scheme over Z_9 exists" (src\cr2_d_cnf.py, mode 1: row 0 = column 0 = 0, rows sorted by
  column 1; independent of the clique normalisation) is UNSAT: CaDiCaL 16.1 s; text LRAT proofs\dca_q9_N9_k5_s1.lrat
  (45.2 MB, SHA256 3923732F63A3C74CEA45EC3499806A96FF58092972C90CB8A012649BA3A6740F) ACCEPTED by
  verify\cr2_d_lrat.py against data\dca_q9_N9_k5_s1.cnf (SHA256 7FE9310C953EF95058C7A2F5EC921E1441EC1447626BF5BBDD44E9413A8D6734);
  logs\lrat_q9_N9_k5.log. Fewer than 9 rows cannot give 9 distinct differences. The encoding was validated on
  q = 4, 6 in both directions (STATUS.md 3.2).
- REPORTED: Pan, Abel, Bunjamin, Feng, Tsang Ung, Wang, DCC 90 (2022) 367-386, doi 10.1007/s10623-021-00981-6
  (abstract READ by the audit): Z_9 is among the exceptions for a (G,5,1) difference matrix; a 9 x 5 scheme over Z_9
  is exactly the transpose of such a matrix.
Upper bound 10: out\odd\cr2_d_q9_N10_k5.txt (clique route; omega(Gamma_9) = 3, 6681 vertices, 2088 triangles),
SHA256 DEC9D8F0827F267D07C8EEE9DDF28F562F6FAF23F673BEB2D98034B9AA61984C; PASS in Python verify_scheme, PASS in
`cr2_d_dca.exe check`, Lean theorem a9_ok in lean\cr2_d_witness.lean (exit 0).
    0 0 0 0 0 / 0 0 1 6 8 / 0 1 0 2 8 / 0 2 4 7 6 / 0 3 6 1 2 / 0 4 8 7 5 / 0 5 3 4 7 / 0 6 2 8 3 / 0 7 7 5 1 / 0 8 5 3 4

## CSN(2,5,Z_3) = 5 - PROVEN (certificate + witness)
Lower bound 5: no 4 x 5 scheme over Z_3, by both routes: clique route omega(Gamma_3) = 2 (k_max = 4 with 4 rows),
and SAT modes 1 and 7 UNSAT with text LRAT proofs\dca_q3_N4_k5_s1.lrat (19 KB, SHA256
7EAF16C61BF3430A602AF822CAD02663B134A98BCA2F2A9CFE9DF567C9CC8C7D; CNF SHA256
1BD7CE2512715E37157C27F5319AA4D1B9948CDA7ACD71812671C8705CF2DA03) and _s7.lrat, both ACCEPTED (logs\lrat_final.log).
Fewer rows are excluded too (adding a row to a 3-row scheme would give a 4-row one). REPORTED weaker bound: >= 4
(no (Z_3,5,1) difference matrix; Pan et al. 2022, via the audit).
Upper bound 5: out\cr2_d_q3_N5_k5_sat_s1.txt (SAT route), SHA256 C1A7BCF3545F30DF8681526454D3C5DEF6F7F5076A0F1E2A9128DCCFCD7239A2,
PASS in Python and C (not in the Lean file).
    0 0 0 0 0 / 0 0 1 2 1 / 0 0 2 1 2 / 0 1 0 1 2 / 0 2 1 1 2
