# Lower bounds for maximal pairs of orthogonal partial Latin squares at small orders

cr2 mopls track, 2026-11-27. **PROVED HERE** (except where a step is marked otherwise): for
n in {4, 5, 6, 7, 8, 16, 17, 18, 19, 20},

    F(n) >= ceil(n^2/3) + 1 :  7, 10, 13, 18, 23, 87, 98, 109, 122, 135.

F(n) is the least number of filled cells of an MOPLS(n). For n = 7 and 8 the proof is completely
elementary. For n = 16..20 it also uses the classical fact that no pair of orthogonal Latin squares of
order 6 exists (Tarry, 1900; REPORTED, not re-proved here).

**Source and credit.** The argument is that of D. M. Donovan, M. J. Grannell and E. S. Yazici,
arXiv:2602.09908v1 (Lemma 1.1, Lemma 2.2, Theorem 2.1 with inequality (1), Theorem 2.3). The full
text was read at https://arxiv.org/html/2602.09908v1 on 2026-11-27. Their Theorem 2.3 is stated for
n >= 21 (its three cases say n >= 21, 22, 23). **Finding:** every step of its proof uses only
m = floor(n/3) >= 1, together with small conditions n > 1, n > 2, n >= 3 that the paper notes itself.
n >= 21 enters only through the *construction* (Corollary 2.2.1), which needs orthogonal Latin squares
of orders floor(n/3) and floor(n/3)+1. So the structure theorem (Theorem E below) holds for every
n >= 3, and it gives the bound above wherever the forced block orders include 2 or 6. Below the
argument is written out in full, in my own words, with the small-n points checked. Our computations
agree and go further at n = 4 and 6: F(4) = 8 and F(6) >= 14 (COMPUTED; RESULT_F4.md, STATUS.md).

## Setting

An MOPLS(n) M is a set of filled cells (r, c), each carrying an entry pair (y, z): first symbol y,
second symbol z. Both squares are partial Latin squares, every ordered pair yz occurs at most once,
and M is maximal. An empty cell (r, c) can take yz iff y is in neither row r nor column c of the first
square, z likewise in the second square, and yz is unused.

The four groups (rows, columns, first symbols, second symbols) play symmetric roles, since M is a set
of 4-tuples pairwise agreeing in at most one coordinate. So any statement may be applied with the
groups permuted. The frequency f(x) of a point x is the number of filled cells containing it.
F = |M| = the sum of the frequencies over any one group. m = the minimum frequency over all 4n points.

## Lemma A (a maximal partial Latin square of order 2e with 2e^2 cells; source Lemma 1.1)

Let P be a maximal partial Latin square of order d = 2e on d symbols (e >= 1), with exactly 2e^2
filled cells. Then after permuting rows and columns, P consists of two full e x e blocks on the
diagonal. Their symbol sets are complementary sets of size e, each block is a Latin square on its
set, and all other cells are empty.

*Proof.* Let mu be the minimum frequency of P (rows, columns, symbols); mu <= 2e^2/d = e. Take a symbol
y of frequency mu; its cells lie in a set R of mu rows and a set K of mu columns. Every cell outside
R and outside K is filled (else y could go there). So rows outside R have at least d - mu cells and
rows in R at least mu:
2e^2 >= mu^2 + (d-mu)^2 = 2e^2 + 2(e-mu)^2. Hence mu = e, and every row in R has exactly e cells and
every row outside R exactly e. The same holds for columns. So the block outside R and K is full and
contains all cells of its rows and columns; the blocks R x (outside K) and (outside R) x K are empty;
the rows in R put their e cells in R x K, which is therefore full.

Let S be the e symbols of a column j0 outside K. For i in R the cell (i, j0) is empty, so row i
contains every symbol outside S (else that symbol could be placed). That is e symbols in e cells, so
R x K is a Latin square on the complement of S. Now fix i0 in R. For each column j outside K, the cell
(i0, j) is empty and every symbol of S is missing from row i0, so column j contains all of S. Hence the
other block is a Latin square on S. ∎

## Lemma B (source Lemma 2.2)

In a d x d array, let T be a largest set of empty cells with no two in a row or a column, t = |T|.
Relabel rows and columns so that T = {(i,i) : i <= t}. Then every cell (i, j) with i, j > t is filled,
and for each such cell r(i) + c(j) >= 2d - t. Here r(i) and c(j) are the numbers of filled cells of
the array in row i and in column j.

*Proof.* An empty (i, j) with i, j > t would extend T. For k <= t, if (i, k) and (k, j) were both
empty, replacing (k, k) by them would give a larger T. So for every k <= t at least one of them is
filled. With the d - t filled cells of row i beyond column t and the d - t of column j beyond row t,
r(i) + c(j) >= t + 2(d - t). ∎

## Theorem C (inequality (1); source Theorem 2.1)

By the symmetry of the groups, let y1 be a first symbol with f(y1) = m. Its cells hold pairs y1 z_1,
..., y1 z_m in distinct rows and columns; permute so that they are at (i, i), i <= m. Let D be the
block of rows > m and columns > m. No y1 lies in the rows or columns of D. Let T be a largest set of
empty cells of D, no two in a line, t = |T|, placed at (m+i, m+i), i <= t. For each diagonal cell
(i, i) of M, with f_r and f_c the row and column frequencies in M:

- i <= m: f_r(i) + f_c(i) >= 2m.
- (i, i) in T: every z_k with k > m occurs in row i or in column i. Otherwise y1 z_k could be placed:
  y1 is absent from both lines, and y1 z_k is unused because y1 pairs only with z_1..z_m. Hence
  f_r(i) + f_c(i) >= n - m.
- (i, i) in D beyond T: f_r(i) + f_c(i) >= 2(n-m) - t by Lemma B (counts inside D are at most counts in M).

Summing over the diagonal, 2F >= 2m^2 + t(n-m) + (n-m-t)(2(n-m)-t) = 2m^2 + (n-m)^2 + (n-m-t)^2. That is

    (1)   F >= (n-m-t)^2/2 + (n-3m)^2/6 + n^2/3.

**Remark (tightness).** If 2F equals the sum bound, every one of the n diagonal inequalities is an
equality. ∎

## Corollary D (F = ceil(n^2/3), n = 3s + r, s >= 1)

Every frequency is at least m, and m <= F/n. Evaluating (1) exactly (src\cr2_m_ineq1.py checks these):
- r = 0, F = 3s^2: both squares in (1) vanish, so m = s and t = n - m = 2s. Also m = F/n, so every
  frequency equals s.
- r = 1, F = 3s^2 + 2s + 1: the slack is 2/3, so |3s+1-3m| <= 2, i.e. m in {s, s+1}. m = s+1 is
  impossible since F/n < s+1 (n > 1). So m = s and (n-m-t)^2 <= 1, i.e. t in {2s, 2s+1}.
- r = 2, F = 3s^2 + 4s + 2: the slack is 2/3, so m in {s, s+1}. m = s+1 is impossible since
  F/n < s+1 (n > 2). So m = s and t = n - m = 2s + 2.

In every case F/n < s + 1, so each of the four groups has a point of frequency exactly s = m. The
pivot y1 can therefore be chosen in any prescribed group, in particular among the second symbols.

## Theorem E (structure; source Theorem 2.3, here for every n >= 3)

Let M be an MOPLS(n) with F = ceil(n^2/3), n = 3s + r, s >= 1. Then M is the union of three full
blocks of orders (b1, b2, b3) = (s,s,s), (s,s,s+1), (s,s+1,s+1) for r = 0, 1, 2, on pairwise disjoint
sets of rows, columns, first symbols and second symbols. Each block is a pair of orthogonal Latin squares.

*Step 1: blocks Latin in the second symbols.* Use the set-up of Theorem C with m = s. Write
Z_A = {z_1, ..., z_s} and Z_D for the other 2s + r second symbols. A cell of T is *covered* by a symbol
z if z occurs in its row or column. Every z in Z_D must cover every cell of T. An occurrence of z in A
covers no cell of T, one in the other off-diagonal regions B (rows <= s, columns > s) or C (rows > s,
columns <= s) covers at most one, and one in D covers at most two.

- **r = 0.** Here t = 2s, so T is a full transversal of D, and every frequency is s. Each z in Z_D has s
  occurrences covering 2s cells, so all of them lie in D. Hence D has at least 2s * s cells. The 2s rows of
  D carry exactly 2s^2 cells in total (frequency s each), so D has exactly these cells, and C is empty;
  by columns, B is empty. A holds the remaining s^2 cells, so A is full. Since D carries only Z_D, the
  s^2 occurrences of Z_A fill A, which is therefore Latin on Z_A. The second-symbol layer of D is a
  partial Latin square of order 2s on Z_D with 2s^2 cells. It is maximal: a symbol of Z_D addable to an
  empty cell of D would make y1 z addable in M, since B and C are empty and y1 is absent. By Lemma A
  (e = s), D is two full s x s blocks, Latin on complementary halves of Z_D.
- **r = 1.** If every z in Z_D had frequency >= s+1, then F >= s^2 + (2s+1)(s+1) > F. So some z' in Z_D
  has frequency s; its s occurrences cover at most 2s cells, so t = 2s. They all lie in D, at cells
  (p_k, q_k), k = 1..s, and cover each cell of T once. Hence the T-indices split as P = {p_k} and
  Q = {q_k}; let i0 be the remaining index of D. With t = 2s the sum bound equals 2F (6s^2+4s+2), so it
  is tight. Let Rb = Q + {i0} (rows) and Kb = P + {i0} (columns). These lines contain neither z' nor
  y1, so Rb x Kb is full, (s+1) x (s+1). Counting rows (s rows of A, s rows P, s+1 rows Rb) gives
  F >= 2s^2 + (s+1)^2 = F, so every row and column frequency is exact. Hence the rows Rb and columns
  Kb have all their cells in Rb x Kb.
  - Let S be the s+1 second symbols of a column j0 in Kb. For a row p in P the cell (p, j0) is empty,
    so row p contains every symbol of Z_D outside S. There are at least s of them and row p has s
    cells, so Z' := Z_D \ S has exactly s elements, S is a subset of Z_D, and row p = Z'.
  - For each column j in Kb, the empty cell (p, j) shows that column j contains all of S. So Rb x Kb
    is Latin on S, and each z in S occurs s+1 times there.
  - Counting second symbols, F >= s^2 + s^2 + (s+1)^2 = F, so S occurs only in Rb x Kb.
  - The lines of P x Q contain no S symbol and no y1, so P x Q is full. It holds all cells of rows P
    and columns Q, and is Latin on Z' (every row equals Z').
  - The remaining s^2 cells lie in rows and columns <= s, i.e. in A, which is full and Latin on Z_A.
- **r = 2.** Here t = 2s+2 = n - m, so T is a full transversal of D. Each z in Z_D needs at least s+1
  occurrences, so F >= s^2 + (2s+2)(s+1) = F, and every count is exact: each z in Z_D occurs s+1 times,
  all in D, covering each cell of T exactly once. The sum bound is tight, so f_r(i) + f_c(i) = 2s+2 for
  each index i of D. Since every z in Z_D occurs exactly once in row i or column i, the lines of D carry
  only Z_D cells inside D: B and C are empty, A is full and Latin on Z_A. The Z_D layer of D is a
  maximal partial Latin square of order 2s+2 with 2(s+1)^2 cells, so by Lemma A (e = s+1) it is two
  full (s+1)-blocks, Latin on complementary halves of Z_D.

In all cases the cells of M form three full blocks B_j = R_j x K_j, with disjoint row sets, disjoint
column sets and disjoint second-symbol sets, each block Latin in its own second symbols.

*Step 2: first symbols.* The hypotheses are symmetric under exchanging first and second symbols, and
Corollary D gives a second symbol of frequency s to serve as pivot. So Step 1 also yields a
decomposition of M into full blocks with disjoint line sets, each block Latin in its own first symbols.

*Step 3: the two decompositions coincide.* Join a row to a column when their cell is filled. A full
block is a complete bipartite graph, hence connected, and there are no other cells. So in either
decomposition the blocks are exactly the connected components; the two decompositions are the same.
Each block of order b is therefore Latin in first symbols on b symbols and in second symbols on b
symbols, and since M repeats no pair, it is a pair of orthogonal Latin squares of order b. ∎

## Corollary F (PROVED HERE)

There are no orthogonal Latin squares of order 2: both squares of order 2 have a constant diagonal,
so the two diagonal cells carry the same pair. There are none of order 6 either (Tarry; REPORTED).
Theorem E with F = ceil(n^2/3) needs blocks of the orders listed, and these include 2 or 6 for
n = 4 (1,1,2), 5 (1,2,2), 6 (2,2,2), 7 (2,2,3), 8 (2,3,3), 16 (5,5,6), 17 (5,6,6), 18 (6,6,6), 19 (6,6,7),
20 (6,7,7). Since F >= ceil(n^2/3) always (Theorem C), **F(n) >= ceil(n^2/3) + 1** for these n.

Cross-checks: F(4) = 8 >= 7 and F(5) = 11 >= 10 (COMPUTED). F(6) >= 14 (COMPUTED) is stronger than 13.
Upper bounds (R6 Table 1, REPORTED): 18, 19, 26 for n = 6, 7, 8; 90, 99, 114, 123, 138 for n = 16..20.
For n = 3 and 9..15 the bound ceil(n^2/3) is attained by the diagonal construction with block orders
in {1, 3, 4, 5} (DERIVED: those orthogonal pairs exist and the maximality argument works for any orders).

## Beyond +1: n = 17 at 98 cells and n = 19 at 122 cells (constraints derived, not excluded)

Exact evaluation (src\cr2_m_ineq1.py, logs in the final report):
- **n = 17, F = 98:** m <= 98/17 and (1) force m = 5 and t in {11, 12} (D is 12 x 12). This confirms the
  coordinator's arithmetic. The 12 symbols of Z_D need at least 6 occurrences each (6 cover 12 cells
  only if all lie in D), so the second-symbol frequency slack is F - (25 + 72) = 1. The diagonal
  sum-bound slack is 2 (t = 12) or 1 (t = 11).
- **n = 19, F = 122:** (1) gives m = 6 and t in {12, 13} (D is 13 x 13). t = 13 is impossible: every
  z in Z_D would need 7 occurrences, so F >= 36 + 13*7 = 127. So **t = 12**, and the sum slack is 2.
  The covering count is weak here (slack 8), so the r = 1 argument (a z' of frequency m) must be used
  instead, with slack.
- What this gives: a hypothetical MOPLS(17) with 98 cells is within one unit of the equality structure
  in its second-symbol counts, and within two units in the diagonal sums. Following Step 1 with that
  slack should force a 12 x 12 region whose Z_D layer is a maximal PLS(12) except at <= 2 cells, so
  close to two Latin squares of order 6 that are also nearly orthogonal. I did not complete this case
  analysis, so **the case is NOT excluded here**.
- The natural next step: bound the number of filled cells of a pair of orthogonal partial Latin squares
  of order 6 that is "one or two cells from" an OLS(6), and combine it with the slack accounting. The
  restricted instance (two near-blocks of order 6 inside D plus A) is small enough for SAT in principle.
  That reduction is not yet written.
