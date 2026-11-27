-- cr2 track dcs: third, independent check of finished covering-scheme witnesses (core Lean only, no Mathlib).
-- A scheme over Z_q: for all columns i < j and every g < q some row r has (A[r][i] - A[r][j]) mod q = g.
-- The arrays are copied from dcs\out\*.txt (they already passed cr2_d_dca.exe check and cr2_d_verify.py).

def entry (A : List (List Nat)) (r j : Nat) : Nat := (A.getD r []).getD j 0

def pairCovers (q : Nat) (A : List (List Nat)) (i j : Nat) : Bool :=
  (List.range q).all fun g => (List.range A.length).any fun r => (entry A r i + q - entry A r j) % q == g

def isScheme (q N k : Nat) (A : List (List Nat)) : Bool :=
  A.length == N && A.all (fun row => row.length == k && row.all (fun x => decide (x < q))) &&
  (List.range k).all fun i => (List.range k).all fun j => decide (j ≤ i) || pairCovers q A i j

-- q = 8, 9 rows, 5 columns: clique route (out\cr2_d_q8_N9_k5.txt)
def A8a : List (List Nat) :=
  [[0,0,0,0,0],[0,0,1,3,4],[0,1,0,7,6],[0,2,5,1,3],[0,3,7,4,1],[0,4,6,6,2],[0,5,2,5,7],[0,6,4,2,5],[0,7,3,4,2]]
-- q = 8, 9 rows, 5 columns: SAT route (out\cr2_d_q8_N9_k5_sat_s1.txt)
def A8b : List (List Nat) :=
  [[0,0,0,0,0],[0,0,4,4,5],[0,1,6,7,4],[0,2,5,3,1],[0,3,2,5,7],[0,4,3,7,2],[0,5,3,2,6],[0,6,7,1,0],[0,7,1,6,3]]
-- q = 10, 11 rows, 5 columns: clique route (out\cr2_d_q10_N11_k5.txt)
def A10 : List (List Nat) :=
  [[0,0,0,0,0],[0,0,1,5,6],[0,1,0,8,5],[0,2,4,4,0],[0,3,7,9,8],[0,4,9,5,3],[0,5,8,3,7],[0,6,3,6,1],[0,7,2,1,4],
   [0,8,6,7,9],[0,9,5,2,2]]
-- q = 6, 8 rows, 5 columns: SAT route (out\cr2_d_q6_N8_k5_sat_s1.txt)
def A6 : List (List Nat) :=
  [[0,0,0,0,0],[0,0,4,2,3],[0,1,3,4,1],[0,2,3,5,4],[0,2,1,0,0],[0,3,5,1,2],[0,4,0,3,5],[0,5,2,0,4]]
-- q = 4, 5 rows, 5 columns: clique route (out\cr2_d_q4_N5_k5.txt)
def A4 : List (List Nat) :=
  [[0,0,0,0,0],[0,0,1,2,3],[0,1,3,1,2],[0,2,0,3,1],[0,3,2,2,1]]

-- q = 9, 10 rows, 5 columns: clique route (out\odd\cr2_d_q9_N10_k5.txt)
def A9 : List (List Nat) :=
  [[0,0,0,0,0],[0,0,1,6,8],[0,1,0,2,8],[0,2,4,7,6],[0,3,6,1,2],[0,4,8,7,5],[0,5,3,4,7],[0,6,2,8,3],[0,7,7,5,1],
   [0,8,5,3,4]]

-- negative control: changing one entry of A8a must break it
def A8bad : List (List Nat) :=
  [[0,0,0,0,0],[0,0,1,3,4],[0,1,0,7,6],[0,2,5,1,3],[0,3,7,4,1],[0,4,6,6,2],[0,5,2,5,7],[0,6,4,2,5],[0,7,3,4,3]]

theorem a8a_ok : isScheme 8 9 5 A8a = true := by decide
theorem a8b_ok : isScheme 8 9 5 A8b = true := by decide
theorem a10_ok : isScheme 10 11 5 A10 = true := by decide
theorem a6_ok : isScheme 6 8 5 A6 = true := by decide
theorem a4_ok : isScheme 4 5 5 A4 = true := by decide
theorem a9_ok : isScheme 9 10 5 A9 = true := by decide
theorem a8bad_fails : isScheme 8 9 5 A8bad = false := by decide

#eval [isScheme 8 9 5 A8a, isScheme 8 9 5 A8b, isScheme 10 11 5 A10, isScheme 6 8 5 A6, isScheme 4 5 5 A4, isScheme 9 10 5 A9, isScheme 8 9 5 A8bad]
