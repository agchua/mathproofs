# No MOPLS(7) has 18 cells (F(7) >= 19) and no MOPLS(8) has 23 cells (F(8) >= 24)

cr2 mopls track, math agent, 2026-11-27 (written 03:05-03:35 machine time).

## Status (read first)

- **PROVED HERE** by hand, with elementary arguments and no computation: **an MOPLS(7) cannot have exactly 18
  filled cells** (Theorem N7, Section 5).
- PROOF_LB.md (Corollary F, PROVED there) gives F(7) >= 18. Together: **F(7) >= 19**.
- ~~REPORTED, not re-verified here: an MOPLS(7) with 19 cells exists~~ **Now PROVEN by the main session**
  (Section 9): the three-block construction with blocks of orders 3, 3, 1 (out\w_n7_K19_blk331.txt) has 19 cells
  and passes both verifiers. Hence **F(7) = 19**.
- **Main-session review (2026-11-27, 03:16-03:31):** Sections 1-5 and 7 were read line by line by the main session
  (Opus); no gap found. The computer cross-check suggested in Section 6 was run: UNSAT, with LRAT proofs accepted by
  three independently written checkers (Section 9). The final review the user reserved for Fable is still to come.
- Consistency with earlier computation (STATUS.md): the n = 7, K = 18 SAT runs all timed out and found no witness, and
  no MOPLS(8) with <= 25 cells was found. Both are consistent with Theorems N7 and N8, though neither proves anything.
- **Also PROVED HERE** (Section 7, secondary target): **an MOPLS(8) cannot have exactly 23 filled cells**. With
  F(8) >= 23 (PROOF_LB.md), this gives **F(8) >= 24**. The best known upper bound is 26 (REPORTED).
- **Not done:** no computer cross-check of Theorem N8 (n = 8). The general cases n = 17, 19 (Section 8) were not
  attempted. (The Section 6 cross-check of Theorem N7 was run afterwards by the main session: Section 9.)
- No novelty is claimed. The set-up (Section 1) is the main session's derivation, built on the method of
  PROOF_LB.md (Donovan-Grannell-Yazici, arXiv:2602.09908). I re-checked every step. Sections 2-5 and 7 are the new part.

## 0. Conventions

M is an MOPLS(7) with |M| = 18. Y is the set of first symbols, Z the set of second symbols, |Y| = |Z| = 7.
For a row r, Y(row r) and Z(row r) are the sets of first and second symbols in row r; Y(col c) and
Z(col c) are the same for a column. Both squares are partial Latin, so |Y(row r)| = |Z(row r)| = r(r), the number
of filled cells of row r. Likewise c(c) is the number of filled cells of column c. A cell (r, c) **accepts** the pair yz when
it is empty, y is not in Y(row r) or Y(col c), z is not in Z(row r) or Z(col c), and yz is unused. M is
maximal, so no cell accepts any pair. "Pair" always means (first symbol, second symbol). f(x) is the frequency
of a point x (row, column or symbol).

## 1. The set-up (main session's steps, each re-checked)

**S1 (m = 2).** The average row frequency is 18/7 < 3, so the minimum frequency m over all 28 points is at most 2.
Inequality (1) of PROOF_LB.md, F >= (n-m-t)^2/2 + (n-3m)^2/6 + n^2/3, gives F >= 16/6 + 49/3 = 19 for m = 1 and
F >= 49/6 + 49/3 > 18 for m = 0. (The proof of Theorem C in PROOF_LB.md works verbatim for m = 0: A is empty and
every second symbol must cover every cell of T.) Hence m = 2:

- **(F4)** every one of the 28 points has frequency >= 2.

**S2 (pivot, t).** The first symbols have average frequency 18/7 < 3 and all frequencies are >= 2, so some first symbol y1
has f(y1) = 2. Its two cells are in different rows and columns. Permute rows and columns so that they are (1,1) and (2,2),
with second symbols z1 and z2. Here z1 != z2, because the pairs y1z1 and y1z2 are distinct. Let D be the block of rows
3..7 and columns 3..7; y1 occurs in no row or column of D. Let T be a largest set of empty cells of D with no two in a line,
and t = |T|. Permute rows 3..7 and, separately, columns 3..7 so that T = {(i,i) : 3 <= i <= t+2}. The sum bound of
Theorem C (PROOF_LB.md) reads 2F >= 2m^2 + (n-m)^2 + (n-m-t)^2 = 33 + (5-t)^2. Since 2F = 36, we get (5-t)^2 <= 3,
so t is 4 or 5.

**S3 (t = 4).** Let Z_D = Z \ {z1, z2} (5 symbols). For (i,i) in T and z in Z_D: (i,i) is empty, y1 is in neither
row i nor column i, and y1z is unused (y1 pairs only with z1, z2). By maximality z is in row i or column i; say z
*covers* (i,i). An occurrence of z at (r,c) covers at most the two T-cells (r,r) and (c,c), and covers two only if
r and c are both T-indices (then r != c, since a T-cell is empty). If t = 5, every z in Z_D has to cover 5 cells, so
f(z) >= 3, and F >= f(z1) + f(z2) + 5*3 >= 19. Hence t = 4, T = {(3,3),(4,4),(5,5),(6,6)}, and 7 is the only index of D
outside T.

**S4 (z').** If every z in Z_D had f(z) >= 3, then F >= 4 + 15 = 19. So some z' in Z_D has f(z') = 2. Its two
occurrences cover the 4 cells of T, so each covers exactly two and the covered sets are disjoint. Hence both lie in D,
at (p1,q1) and (p2,q2), with p1, q1, p2, q2 the four distinct T-indices. Apply one permutation of the indices 3..7 to
the rows and the columns of D: p1 -> 3, p2 -> 4, q1 -> 5, q2 -> 6, 7 -> 7. T stays on the diagonal. Now z'
occurs exactly at (3,5) and (4,6). Let u1 and u2 be the first symbols there.

**S5 (full block).** Let B = {5,6,7} x {3,4,7} (rows x columns). Rows 5,6,7 contain neither y1 (rows 1,2 only) nor z'
(rows 3,4 only). Columns 3,4,7 contain neither y1 (columns 1,2) nor z' (columns 5,6). The pair y1z' is unused because
z' is not z1 or z2. So an empty cell of B would accept y1z'. Hence **all 9 cells of B are filled.**

**S6 (counts).** By (F4), r(i) >= 2 for rows 1,2,3,4 and c(j) >= 2 for columns 1,2,5,6. By S5, r(i) >= 3 for rows 5,6,7 and
c(j) >= 3 for columns 3,4,7. For rows, these bounds sum to 4*2 + 3*3 = 17 = |M| - 1, and the same holds for columns.
Hence **exactly one row rho has one cell more than its bound, and every other row is at its bound. Likewise there is
exactly one such column kappa.** A row i in {5,6,7} with i != rho has exactly 3 cells, namely its cells in B: call it a
**clean row**. A column j in {3,4,7} with j != kappa is a **clean column**: its only cells are its 3 cells in B. At
least two rows and at least two columns of B are clean.

Facts used below:

- **(F1)** y1 occurs exactly at (1,1) with z1 and at (2,2) with z2. Its only pairs are y1z1 and y1z2.
- **(F2)** z' occurs exactly at (3,5) with u1 and at (4,6) with u2. Its only pairs are u1z' and u2z'.
- **(F3)** u1 != u2 (the pairs u1z', u2z' are distinct), y1 is not in {u1, u2} (by F1), z1 != z2, and z' is not in {z1, z2}.
- (F4), the full block B (S5), and rho, kappa with the clean rows and columns (S6).

Write Y4 = Y \ {y1, u1, u2} and Z4 = Z \ {z1, z2, z'}. Each has 4 elements by (F3).

## 2. Two lemmas (PROVED)

**Lemma 1.** Let j be a clean column.
(a) For p in {1,2}: Y \ {u1,u2} is contained in Y(row p) united with Y(col j).
(b) For p in {3,4}: Z \ {z1,z2} is contained in Z(row p) united with Z(col j).

*Proof.* The cells of column j are in rows 5,6,7, so (p, j) is empty for p <= 4. (a) z' is not in row p (p in {1,2})
and not in column j (j in {3,4,7}), by (F2). For y not in {u1,u2}, the pair yz' is unused (F2). If moreover y were in
neither Y(row p) nor Y(col j), then (p,j) would accept yz'. (b) y1 is not in row p (p in {3,4}) and not in column j, by (F1).
For z not in {z1,z2}, y1z is unused. If z were in neither Z(row p) nor Z(col j), then (p,j) would accept y1z. ∎

**Lemma 2.** Let i be a clean row.
(a) For q in {1,2}: Y \ {u1,u2} is contained in Y(row i) united with Y(col q).
(b) For q in {5,6}: Z \ {z1,z2} is contained in Z(row i) united with Z(col q).

*Proof.* The cells of row i are in columns 3,4,7, so (i, q) is empty. (a) z' is not in row i (i >= 5) and not in column q
(q in {1,2}); argue as in Lemma 1(a). (b) y1 is not in row i and not in column q (q in {5,6}); argue as in Lemma 1(b). ∎

**Partition remark.** Both 5-sets Y \ {u1,u2} and Z \ {z1,z2} have 5 elements. In Lemma 1, if row p has exactly 2 cells,
the inclusion with sizes 2 + 3 = 5 forces the two sets on the right to be **disjoint, with union exactly the 5-set**.
In particular neither of them meets {u1,u2} (respectively {z1,z2}). The same holds in Lemma 2 when column q has exactly 2 cells.

## 3. The symbols nu and z'' (PROVED)

**Proposition 3.** There are nu in Y4 and z'' in Z4 such that, with Y_B = Y4 \ {nu} and Z_B = Z4 \ {z''} (3 symbols each),

1. each of row 1, row 2, column 1 and column 2 contains a cell with first symbol nu;
2. each of row 3, row 4, column 5 and column 6 contains a cell with second symbol z'';
3. every clean row i has Y(row i) = Y_B and Z(row i) = Z_B, and every clean column j has Y(col j) = Y_B and Z(col j) = Z_B;
4. every cell of B has its first symbol in Y_B and its second symbol in Z_B, with one possible exception: the cell
   (rho, kappa), and that only when rho is in {5,6,7} and kappa is in {3,4,7}.

*Proof.* There are three cases.

*Case (alpha): kappa is not in {3,4,7}.* Then columns 3, 4 and 7 are all clean. Only rho exceeds its bound, so some
p0 in {1,2} has r(p0) = 2. For each j in {3,4,7}, Lemma 1(a) and the partition remark give
Y(row p0) ⊔ Y(col j) = Y \ {u1,u2}. Now y1 is in Y(row p0) by (F1). So Y(row p0) = {y1, nu} for some nu in Y4, and then
Y(col j) = Y4 \ {nu} = Y_B, the **same** 3-set for all three j. Therefore every cell of B has its first symbol in Y_B.
In the same way some p0' in {3,4} has r(p0') = 2. By Lemma 1(b), Z(row p0') ⊔ Z(col j) = Z \ {z1,z2}, and z' is in
Z(row p0') by (F2). So Z(row p0') = {z', z''} with z'' in Z4, and Z(col j) = Z_B for all j. This proves item 4 with no
exception. For item 3: the clean columns are done. A clean row has 3 cells, all in B, with distinct first symbols from the
3-set Y_B, so Y(row i) = Y_B; likewise Z(row i) = Z_B. For item 1: row p0 contains nu. For the other row p1 of {1,2},
Lemma 1(a) with any j applies: nu is in Y \ {u1,u2} but not in Y_B = Y(col j), so nu is in row p1. For q in {1,2}, take a
clean row i (one exists). By Lemma 2(a), nu is not in Y_B = Y(row i), so nu is in column q. Item 2 follows in the same
way from Lemma 1(b) and Lemma 2(b).

*Case (beta): rho is not in {5,6,7}.* This is the transpose of case (alpha). All rows 5, 6, 7 are clean. Some q0 in {1,2}
has c(q0) = 2. By Lemma 2(a) and the partition remark, Y(col q0) ⊔ Y(row i) = Y \ {u1,u2} for each i in {5,6,7}. Since y1
is in Y(col q0) (it sits at (q0,q0)), Y(col q0) = {y1, nu} and Y(row i) = Y_B for every i. Some q0' in {5,6} has c(q0') = 2.
Lemma 2(b), together with the fact that z' lies in columns 5 and 6, gives Z(col q0') = {z', z''} and Z(row i) = Z_B for
all i. The rest is as in case (alpha), with rows and columns exchanged: the other column of {1,2} contains nu by
Lemma 2(a), and rows 1, 2 contain nu by Lemma 1(a) applied with a clean column, whose first symbols are Y_B. Item 4 holds
with no exception.

*Case (gamma): rho is in {5,6,7} and kappa is in {3,4,7}.* Then rows 1-4 and columns 1, 2, 5, 6 all have exactly 2 cells.
Let j be a clean column (two exist). Lemma 1(a) with p = 1 and with p = 2 (partition remark) gives Y(row p) = {y1, nu_p}
and Y(col j) = Y4 \ {nu_p}. Comparing the two, nu_1 = nu_2 =: nu, and Y(col j) = Y_B for both clean columns. Lemma 1(b)
with p = 3, 4 gives Z(row 3) = Z(row 4) = {z', z''} and Z(col j) = Z_B for both clean columns. Now let i be a clean row
(two exist). Lemma 2(a) with q = 1, 2 gives Y(col 1) = Y(col 2) = {y1, nu'} and Y(row i) = Y4 \ {nu'} for both clean rows.
Suppose nu' != nu. Then nu is in Y(row i) for each clean row i. The cells of row i lie in columns 3, 4, 7, and in a clean
column every first symbol is in Y_B, which does not contain nu. So nu sits at (i, kappa) for both clean rows i, which puts two
nu's in column kappa. This is impossible, so nu' = nu. In the same way, Lemma 2(b) with q = 5, 6 gives
Z(col 5) = Z(col 6) = {z', z'''} and Z(row i) = Z4 \ {z'''}, and z''' = z'' (otherwise z'' would sit at (i, kappa) for both
clean rows). This gives items 1, 2 and 3. Item 4: a cell of B lying in a clean row or in a clean column has its first symbol
in Y_B and its second in Z_B. The only cell of B lying in neither is (rho, kappa). ∎

**Supplement (used in Section 5).** In case (gamma), Y(col 1) = Y(col 2) = {y1, nu}, and columns 1 and 2 have exactly
2 cells each.

## 4. Twelve requirements and their witnesses (PROVED)

The following 12 statements all hold:

| label | statement | why it holds |
|---|---|---|
| Q1, Q2 | row 1 (resp. row 2) has a cell with first symbol nu | Prop. 3, item 1 |
| Q3, Q4 | column 1 (resp. 2) has a cell with first symbol nu | Prop. 3, item 1 |
| Q5, Q6 | row 3 (resp. 4) has a cell with second symbol z'' | Prop. 3, item 2 |
| Q7, Q8 | column 5 (resp. 6) has a cell with second symbol z'' | Prop. 3, item 2 |
| Q9 | a cell other than (1,1) has second symbol z1 | f(z1) >= 2 (F4) |
| Q10 | a cell other than (2,2) has second symbol z2 | f(z2) >= 2 |
| Q11 | a cell other than (3,5) has first symbol u1 | f(u1) >= 2 |
| Q12 | a cell other than (4,6) has first symbol u2 | f(u2) >= 2 |

A filled cell that makes a statement true (it is in the named line, or is not the excluded cell, and carries the named
symbol) is a **witness** of it. The **score** s(e) of a filled cell e is the number of Q1..Q12 it witnesses. Every Qk
has at least one witness, so the sum of s(e) over all 18 cells is at least 12.

**Lemma 4.** (a) s(e) <= 2 for every filled cell e.
(b) s(e) = 0 if e is one of (1,1), (2,2), (3,5), (4,6), or if e has its first symbol in Y_B and its second symbol in Z_B.

*Proof.* Let e = (r,c) carry the pair yz. Q1-Q4, Q11 and Q12 can only be witnessed through y: Q1-Q4 need y = nu, Q11 needs
y = u1 and Q12 needs y = u2, and nu, u1, u2 are distinct. So the first symbol contributes at most
[r in {1,2}] + [c in {1,2}] when y = nu, at most 1 when y is u1 or u2, and 0 otherwise. Likewise Q5-Q10 can only be
witnessed through z, which contributes at most [r in {3,4}] + [c in {5,6}] when z = z'', at most 1 when z is z1 or z2,
and 0 otherwise. So s(e) >= 3 would need one of two situations.

- y = nu and (r,c) in {1,2} x {1,2}. Since (1,1) and (2,2) carry y1 != nu, e is (1,2) or (2,1). Row 1 and column 1 contain
  z1 (at (1,1)), and row 2 and column 2 contain z2 (at (2,2)). The cell (1,2) lies in row 1 and column 2, and (2,1) lies in
  row 2 and column 1. So z is neither z1 nor z2, and e witnesses neither Q9 nor Q10. Q5-Q8 need r in {3,4} or c in {5,6}.
  Hence s(e) = 2.
- z = z'' and (r,c) in {3,4} x {5,6}. Since (3,5) and (4,6) carry z' != z'', e is (3,6) or (4,5). Row 3 and column 5
  contain u1 (at (3,5)), and row 4 and column 6 contain u2 (at (4,6)). The cell (3,6) lies in row 3 and column 6, and (4,5)
  lies in row 4 and column 5. So y is neither u1 nor u2, and Q1-Q4 need r in {1,2} or c in {1,2}. Hence s(e) = 2.

This proves (a). For (b): (1,1) carries y1z1. y1 is not in {nu, u1, u2}, z1 != z'' and z1 != z2, and Q9 excludes (1,1) itself.
The cells (2,2), (3,5) (carrying u1z', with Q11 excluding it) and (4,6) are checked the same way. A cell with y in Y_B
and z in Z_B has y not in {nu, u1, u2} and z not in {z'', z1, z2}. ∎

**Corollary 5.** Case (gamma) holds: rho is in {5,6,7} and kappa is in {3,4,7}. The cell (rho, kappa) carries a pair
u_k z_l with k, l in {1,2}, and each of Q1..Q12 has **exactly one** witness.

*Proof.* The 4 cells (1,1), (2,2), (3,5), (4,6) lie outside B, so exactly 18 - 9 - 4 = 5 filled cells are neither in
B nor one of these four. In cases (alpha) and (beta), every cell of B has score 0 (Prop. 3, item 4, and Lemma 4(b)),
so at most 5 cells have positive score. The total score is then at most 10 < 12, a contradiction. In case (gamma), at most
those 5 cells and (rho, kappa) have positive score, so the total is at most 12. It is also at least 12, so equality holds
throughout: each of these 6 cells has score exactly 2, and each Qk has exactly one witness. The cell (rho, kappa) lies in a
row from {5,6,7} and a column from {3,4,7}, so it can witness only Q9-Q12: at most one of Q11, Q12 through its first symbol
and at most one of Q9, Q10 through its second. A score of 2 therefore forces its first symbol into {u1,u2} and its second
into {z1,z2}. ∎

## 5. End of the proof (PROVED)

By Corollary 5, (rho, kappa) carries u_k z_l. The witnesses of Q11 (if k = 1) or Q12 (if k = 2) are exactly the
occurrences of u_k other than its cell in (F2), and there is exactly one. So f(u_k) = 2, and u_k occurs exactly twice:
with z' (at (3,5) or (4,6)) and with z_l (at (rho, kappa)). **The only pairs with first symbol u_k are u_k z' and u_k z_l.**

Let i be a clean row. By Prop. 3, item 3, Y(row i) = Y_B and Z(row i) = Z_B. By the Supplement, column 1 has exactly two
cells: (1,1), carrying y1z1, and one more, whose second symbol we call s1. Also Y(col 1) = {y1, nu}. The cell (i,1) is empty,
because the cells of row i are in columns 3,4,7. The symbol u_k is in neither Y(row i) = Y_B nor Y(col 1) = {y1, nu}. So by
maximality, u_k z is used for every z outside Z(row i) and Z(col 1), that is, for every z in
Z \ (Z_B ∪ {z1, s1}) = {z2, z', z''} \ {s1}. Since u_k pairs only with z' and z_l, the set {z2, z''} \ {s1} is contained in
{z_l}. Now z'' is not z_l (z'' is in Z4), so s1 = z''. Then z2 != s1, so z2 = z_l.

Column 2 gives the same with the roles of z1 and z2 exchanged. It has exactly two cells: (2,2), carrying y1z2, and one with
second symbol s2. Also Y(col 2) = {y1, nu}, and (i,2) is empty. So {z1, z''} \ {s2} is contained in {z_l}, which gives
s2 = z'' and z1 = z_l. Hence z1 = z_l = z2, contradicting (F3). ∎

**Theorem N7 (PROVED).** No MOPLS(7) has exactly 18 filled cells. With PROOF_LB.md, F(7) >= 19. With the REPORTED
19-cell construction, F(7) = 19.

## 6. Notes for a referee

- **Where |M| = 18 enters:** S1 (m <= 2, and m = 1 excluded because (1) gives 19 > 18), S2 (t >= 4), S3 (t = 5 would need
  19 cells), S4 (some z' of frequency 2, else 19 cells), and S6 (row and column slack exactly 1). At |M| = 19 each of S1,
  S3, S4 and S6 fails, so the argument says nothing against the published 19-cell example. That is the expected
  behaviour: the proof does not prove too much.
- **Where "no OLS(2)" hides:** in Lemma 4. The cells (1,2) and (2,1) cannot carry z1 or z2, and (3,6) and (4,5) cannot carry
  u1 or u2. This is the constant diagonal of a Latin square of order 2. It caps every cell's score at 2. Without that cap,
  cells of the two 2 x 2 corners could witness 3 requirements.
- **Only one pivot is used** (a first symbol of frequency 2, in Section 1). The symmetry of the four groups is not needed
  beyond the fact that such a first symbol exists.
- **Suggested independent cross-check (NOT run):** use the track's existing generator src\cr2_m_gen.py
  (`7 18 ... -o out.cnf`; its z_t variable for 0-based t = (row, col, sym1, sym2) is 1 + ((t0*7+t1)*7+t2)*7+t3). Append
  unit clauses for the normalisation of S2 and S4, relabelling y1, u1, u2 as first symbols 0, 1, 2 and z1, z2, z' as
  second symbols 0, 1, 2. That means z(0,0,0,0), z(1,1,0,1), z(2,4,1,2), z(3,5,2,2), and the negation of every other
  z_t with sym1 = 0 or with sym2 = 2 (f(y1) = f(z') = 2). Expected answer: UNSAT. This would confirm Sections 2-5 by
  COMPUTATION; it does not re-check S1-S4, which produce the normalisation. **Caution for validation:** these units are
  sound only at |M| = 18 (S1-S4 use it), so the same units at K = 19 need not be SAT. Validate the plain encoding instead,
  e.g. F(4) = 8 (K = 7 UNSAT, K = 8 SAT), which the track has already done.

## 7. Secondary target: n = 8 with 23 cells is also impossible (PROVED HERE), so F(8) >= 24

This section was found after Sections 1-6, in the remaining time box. It is short and fully argued. It does not use
Sections 2-5.

**Theorem N8 (PROVED).** No MOPLS(8) has exactly 23 filled cells. With F(8) >= 23 (PROOF_LB.md, Corollary F), this gives
**F(8) >= 24**. The best known upper bound is 26 (REPORTED, R6 Table 1 via PROOF_LB.md), so F(8) is in {24, 25, 26}.

Let M be an MOPLS(8) with |M| = 23.

**(a) m = 2.** The average frequency is 23/8 < 3, so m <= 2. By (1), m = 1 gives F >= 25/6 + 64/3 = 25.5 and m = 0 gives
F >= 64/6 + 64/3 = 32. So m = 2, and every point has frequency >= 2.

**(b) Set-up.** As in S2, take a first symbol y1 with f(y1) = 2, at (1,1) with z1 and at (2,2) with z2. Let D be rows and
columns 3..8, and T a largest set of empty cells of D with no two in a line, placed at (i,i) for i = 3..t+2. By (1),
F >= 22 + (6-t)^2/2, so t is 5 or 6. Let b_i be Theorem C's lower bound for r(i) + c(i): b_i = 4 for i = 1, 2;
b_i = 6 for each T-index i; and, if t = 5, b_8 = 2*6 - 5 = 7 (Lemma B in D). The sum of the b_i is 44 (t = 6) or 45
(t = 5), and the sum of r(i) + c(i) is 2F = 46. With s_i = r(i) + c(i) - b_i >= 0, **the s_i sum to 2 (t = 6) or to 1 (t = 5).**

**(c) Second symbols.** Let Z_D = Z \ {z1, z2} (6 symbols). Exactly as in S3, every z in Z_D covers every T-cell. An
occurrence at (r,c) covers at most the T-cells (r,r) and (c,c), so at most 2. It covers none if it lies in
A = {1,2} x {1,2}, since neither coordinate is then a T-index. Since t >= 5,
f(z) >= 3 for z in Z_D, and so f(z1) + f(z2) <= 23 - 18 = 5.

**(d) The extra z1, z2 cells cost diagonal slack.** Let E be the set of filled cells other than (1,1) and (2,2) whose
second symbol is z1 or z2. Then |E| = f(z1) + f(z2) - 2 >= 2 by (a). **No cell of E lies in A = {1,2} x {1,2}:** a z1
cell must avoid row 1 and column 1, and the only such cell of A is (2,2), which carries z2. Symmetrically, a z2 cell in A
would have to be (1,1), which carries z1. (This is the order-2 obstruction.) Now bound the slack.

- For a T-index i, the cell (i,i) is empty, so row i and column i share no cell. Their cells include at least one occurrence
  of each of the 6 symbols of Z_D, and also every cell of E lying in row i or column i. Hence s_i >= (number of E-cells in
  row i or column i).
- If t = 5, then r(8) + c(8) = r_D(8) + c_D(8) + (cells of row 8 or column 8 outside D), and Lemma B gives
  r_D(8) + c_D(8) >= 7. Hence s_8 >= (number of E-cells outside D in row 8 or column 8).

Summing over i >= 3, the total of these s_i is at least the sum over e in E of delta(e), where delta(e) counts the coordinates
of e that are T-indices, plus 1 if t = 5, e is outside D and e lies in row 8 or column 8. Since e is not in A, it has a
coordinate in 3..8. Hence **delta(e) >= 1, except when t = 5 and e = (8,8).**

**(e) Tightness.** If t = 6: s_3 + ... + s_8 >= (sum of delta over E) >= |E| >= 2 = s_1 + ... + s_8. If t = 5: only one
cell is (8,8), so s_3 + ... + s_8 >= |E| - 1 >= 1 = s_1 + ... + s_8. Since every s_i >= 0, in both cases
**|E| = 2 and s_1 = s_2 = 0.** So:

- f(z1) = f(z2) = 2;
- r(1) = c(1) = r(2) = c(2) = 2 (each is >= 2, and r(i) + c(i) = 4 for i = 1, 2);
- the six symbols of Z_D have frequencies summing to 23 - 4 = 19, each >= 3. Hence **every z in Z_D has f(z) <= 4, and
  exactly one, call it z*, has f(z*) = 4.**

**(f) The cells (1,2) and (2,1) are filled.** Suppose (1,2) is empty. Row 1 and column 2 have 2 cells each and both
contain y1, so at most 3 first symbols occur in row 1 or column 2. At least 5 first symbols y remain. Z(row 1) and
Z(col 2) together contain at most 2 symbols of Z_D, so some z in Z_D lies in neither. For each of the >= 5 remaining y,
(1,2) would accept yz unless yz is used. So f(z) >= 5, contradicting (e). The same argument, with r(2) = c(1) = 2, shows
that (2,1) is filled.

**(g) Contradiction.** The cell (1,2) shares row 1 with (1,1) (z1) and column 2 with (2,2) (z2), so its second symbol w is
in Z_D. This occurrence covers no T-cell, so the other f(w) - 1 <= 3 occurrences of w must cover >= t >= 5 T-cells, at
most 2 each. That forces f(w) - 1 >= 3, so f(w) = 4 and w = z*. In the same way (2,1) carries z*. But then the two
occurrences of z* other than (1,2) and (2,1) cover at most 4 < 5 T-cells. Contradiction. ∎

**Referee notes for Theorem N8.** |M| = 23 enters in (a) (m = 2), (b) (t >= 5 and total slack <= 2), (c) and (e)
(second-symbol slack 1). At |M| = 24, m = 3 becomes possible and the slacks grow, so nothing is claimed there. As in
Theorem N7, the engine is that a 2 x 2 diagonal block cannot absorb the second occurrences of its own symbols. The proof
uses only the pivot set-up of PROOF_LB.md (Theorem C and Lemma B).

## 8. Outlook (not done)

- n = 8 at 24 cells (next step towards F(8)): m is 2 or 3. If m = 3, every one of the 32 points has frequency exactly 3
  (24/8 = 3). If m = 2, (1) allows t in {4, 5, 6}, the second-symbol count has slack 2, and at t = 4 the diagonal sum bound
  is tight (2F = 48 = 8 + 36 + 4). Only these numbers were checked.

- n = 3s+1 in general (e.g. n = 19 at 122 cells): S1-S6 carry over with blocks of orders s, s, s+1, and the row and
  column slack is again exactly 1 (bounds s^2 + s^2 + (s+1)^2 = F - 1). Lemmas 1 and 2 carry over. The symbol nu becomes a
  set N of s-1 first symbols, and likewise for z''. The counting step needs a replacement for "every score <= 2". For
  s = 2 the score cap came from the order-2 obstruction; for s = 6 it would have to come from the non-existence of
  OLS(6) in a stable form. Not attempted.
- n = 3s+2 (e.g. n = 17 at 98, n = 20 at 135): the proof of Theorem N8 used that the s x s block A cannot hold extra
  copies of z1, ..., zs. For s >= 3, A can hold a Latin square on Z_A, and then the obstruction has to be found in the
  other blocks (orders s+1, s+1) or in A being an OLS(s). Not attempted.

## 9. Upper bound and computer cross-check (main session, 2026-11-27 03:26-03:31)

**Upper bound F(7) <= 19 (PROVEN).** Take three blocks of orders 3, 3, 1 on pairwise disjoint sets of rows, columns,
first symbols and second symbols, each a pair of orthogonal Latin squares: block 1 puts ((i+j) mod 3, (i+2j) mod 3) at
(i, j) for i, j in {0,1,2}; block 2 is the same shifted by 3 in all four coordinates; block 3 is the single cell (6,6)
with pair 66 (0-based). It is maximal: an empty cell (r, c) has r in the rows of one block i and c in the columns of
another block j. Row r contains all first and second symbols of block i, and column c all those of block j, so a pair
placeable there would have both symbols in the third block k. Every such pair is already used in block k. The pair
therefore has 9 + 9 + 1 = 19 cells. File out\w_n7_K19_blk331.txt: verifier1 (verify\cr2_m_verify_ref.py, the
brief's reference code, through src\cr2_m_prep.py verify:) `n=7 |C|=19 PASS`; verifier2 (bin\cr2_m_verify2.exe)
`n=7 |C|=19 PASS`. (Block orders 1, 3, 4 give 26 for n = 8, and 1, 1, 4 give 18 for n = 6. These are the R6 Table 1
values.)

**Cross-check of Sections 2-5 (COMPUTED).** The base CNFs come from src\cr2_m_gen.py with NO symmetry breaking (`7 18`
and `7 18 --card y`). src\cr2_m_n7units.py appends units that encode exactly the normalisation of S2-S4. With y1, u1, u2
relabelled as first symbols 0, 1, 2 and z1, z2, z' as second symbols 0, 1, 2 (0-based cells):
- true: (0,0,0,0), (1,1,0,1), (2,4,1,2), (3,5,2,2);
- false: every other tuple with sym1 = 0 or sym2 = 2;
- mode n7t also: every tuple in the four T cells (2,2), (3,3), (4,4), (5,5).
The unit counts printed, 4 + 633 (n7) and 4 + 777 (n7t), agree with the hand count in the script's docstring. The
launcher was mopls\endturn_n7.ps1 (HEAVY). Proofs were re-run under tools\light_run.ps1 with
`cr2_cadical.exe --report=false --lrat --no-binary -w X_p.hsol X.cnf X.lrat`.

| instance | result | time | proof | checks |
|---|---|---|---|---|
| e7_K18y_n7 (card y, no T units: fewest assumptions) | UNSAT | about 2 s | 2.6 MB, kept: cnf\e7_K18y_n7.lrat | bin\cr2_m_lratchk.exe `LRAT CHECK OK` (step id 53914); dcs\verify\cr2_d_lrat.py `ACCEPTED`; idcode\verify\cr2_i_lrat.py `VERIFIED` |
| e7_K18_n7t (card z, with T units) | UNSAT | about 6 s | 55.4 MB, deleted after the checks | cr2_m_lratchk `LRAT CHECK OK` (step id 245145); cr2_d_lrat.py `ACCEPTED` |
| e7_K18y_n7t (card y, with T units) | UNSAT | about 2 s | not made | - |
| e7_K30_n7t (plumbing check, K = 30) | SAT | about 7 s | - | decoded witness out\w_e7_K30_n7t.txt (30 cells) passes both verifiers, has sym1 = 0 exactly at (0,0,0,0), (1,1,0,1), sym2 = 2 exactly at (2,4,1,2), (3,5,2,2), and no entry in a T cell |

What it shows: given S1-S4 (checked by hand; they produce the normalisation and use |M| = 18), no MOPLS(7) with at
most 18 cells satisfies the normalisation. That confirms Sections 2-5 by an independent method. It rests on the plain
encoding (validated at n = 3, 4, 5: STATUS.md, RESULT_F4.md) and on the unit script. The SAT run at K = 30 shows that
the units are consistent and land on the intended tuples.

**Theorem N8 (n = 8), computer cross-check without certificate (COMPUTED).** cnf\e8_K23y_n8.cnf = `8 23 --card y`
(plain) + units n8: y1 -> first symbol 0 at (0,0) with second symbol 0 and at (1,1) with second symbol 1, and no other
tuple with first symbol 0. That normalisation needs only step (a) of Section 7 (m = 2 from (1), so some first symbol has
frequency 2), not the rest of the proof. Result: UNSAT after 281 s (03:34:06-03:38:47, cr2_cadical, no proof). So no
MOPLS(8) with at most 23 cells has a first symbol of frequency 2, which confirms F(8) >= 24 almost independently of
Theorem N8. No LRAT proof was made: it would pass the disk cap, so a cube split comes first (queued in data\heavy_queue.txt).
Searches at K = 24 and 25 (e8_K24yS, e8_K25yS with S1-S7; e8_K25y plain) gave no result in 6 minutes each.

SHA256:
- 85D2288B18240B0871747094AB49C022D20FBDDB07CE3CAB7BED7A492FDB9EF4 out\w_n7_K19_blk331.txt
- 499DAA96E13BEC1C4C0A83E80D8F5BED54B0EC541C4CB27BC7A3C0D3DC8A5239 out\w_e7_K30_n7t.txt
- D0D585B8636C70ED6AAF95FF79C52CCD7722D76B3F4283F8ED9393F615D6D3A8 cnf\e7_K18y_n7.cnf
- C67B0DFED0613F7E8587DA896B7B342CB1CBBA945B4DA2D531F19A37A5AA68B4 cnf\e7_K18y_n7.lrat
- 792050B0DA1EB46757F9B2F62A2466C7340D634368B3D747F382190729EDA2E0 cnf\e7_K18_n7t.cnf
- 2D1022B6514BD5E8A530DB5799B6B483857E32D9E9121E536CBD2F9825978288 cnf\e7_K18y_n7t.cnf
- EE96850CF0A4399B91DD04C398D403B47A1F3BE1E07AC711A2D3FF20D34FFA5C cnf\e7_K30_n7t.cnf
- 04047A4F3CF5124F748D0457597ECDE40FAA2955C17D2761BCF1051C516E5255 src\cr2_m_n7units.py
- 76B3E373B5DC3D573C80E536D40D85011BD8D9192269B2C9480ABEA06002FAAD src\cr2_m_gen.py (current version)
