/-
PkCert.lean -- kernel-checkable certificates for cyclic packings and difference
triangle sets.  Core Lean 4 only: no imports, no Mathlib, no lake project.

Check with (no output and exit code 0 means every theorem below was accepted):
  & "C:\Users\User\.elan\toolchains\leanprover--lean4---v4.37.0-rc1\bin\lean.exe" "C:\Users\User\mamser\packing\lean\PkCert.lean"

The checkers are plain structurally recursive Bool functions on lists of Nat, so the
kernel can evaluate them; Nat arithmetic/comparisons on literals use the kernel's
built-in GMP acceleration (Nat.add, Nat.sub, Nat.mul, Nat.mod, Nat.beq, Nat.ble).

Definitions mirrored (see packing\verify\pk_verify.py):
* cyclic packing (v,k): blocks are k-subsets of Z_v (points 0..v-1); valid iff every
  unordered circular distance min((a-b) mod v, (b-a) mod v) over pairs inside blocks
  occurs at most once, never equals 0 (that would be a repeated point) and is never v/2.
* (n,k)-DTS with given scope: n rulers, each k+1 strictly increasing naturals starting
  at 0, every mark <= scope and some mark = scope (so scope = largest mark), and all
  positive within-ruler differences distinct over the whole set.

pk_lean_cert.py copies the text between the BEGIN/END CHECKERS markers verbatim.
-/

-- BEGIN CHECKERS
namespace PkCert

/-- `x` occurs in the list (Nat equality via `Nat.beq`). -/
def memB (x : Nat) : List Nat → Bool
  | [] => false
  | y :: ys => Nat.beq x y || memB x ys

/-- No value occurs twice in the list. -/
def nodupB : List Nat → Bool
  | [] => true
  | x :: xs => !(memB x xs) && nodupB xs

/-- All pairs `(x, y)` with `x` at an earlier position than `y`. -/
def pairs : List Nat → List (Nat × Nat)
  | [] => []
  | x :: xs => xs.map (fun y => (x, y)) ++ pairs xs

/-- Circular distance `min ((a-b) mod v) ((b-a) mod v)`, for `a b < v`
    (then `a + v - b` and `b + v - a` involve no truncated subtraction). -/
def cdist (v a b : Nat) : Nat :=
  let x := (a + v - b) % v
  let y := (b + v - a) % v
  bif Nat.ble x y then x else y

/-- Distances of all pairs inside one block. -/
def blockDists (v : Nat) (B : List Nat) : List Nat :=
  (pairs B).map (fun p => cdist v p.1 p.2)

/-- Distances of all pairs inside all blocks, concatenated. -/
def allDists (v : Nat) : List (List Nat) → List Nat
  | [] => []
  | B :: Bs => blockDists v B ++ allDists v Bs

/-- Every block has exactly `k` points, all in `0..v-1`. -/
def blocksWellFormed (v k : Nat) : List (List Nat) → Bool
  | [] => true
  | B :: Bs => Nat.beq B.length k && B.all (fun a => Nat.blt a v) && blocksWellFormed v k Bs

/-- Cyclic packing check. -/
def cyclicOK (v k : Nat) (blocks : List (List Nat)) : Bool :=
  Nat.ble 2 v && Nat.ble 2 k &&
  blocksWellFormed v k blocks &&
  (allDists v blocks).all (fun d => !(Nat.beq d 0) && !(Nat.beq (2 * d) v)) &&
  nodupB (allDists v blocks)

/-- `x < y₁ < y₂ < ...` for the list `y₁ :: y₂ :: ...`. -/
def incFrom : Nat → List Nat → Bool
  | _, [] => true
  | x, y :: ys => Nat.blt x y && incFrom y ys

/-- Starts with 0 and is strictly increasing. -/
def rulerShape : List Nat → Bool
  | [] => false
  | x :: xs => Nat.beq x 0 && incFrom x xs

/-- Positive differences `y - x` over all earlier/later pairs of one ruler. -/
def rulerDiffs (R : List Nat) : List Nat :=
  (pairs R).map (fun p => p.2 - p.1)

/-- Differences of all rulers, concatenated. -/
def allRulerDiffs : List (List Nat) → List Nat
  | [] => []
  | R :: Rs => rulerDiffs R ++ allRulerDiffs Rs

/-- Every ruler has `k+1` marks, starts at 0, is strictly increasing, all marks `≤ scope`. -/
def rulersWellFormed (k scope : Nat) : List (List Nat) → Bool
  | [] => true
  | R :: Rs => Nat.beq R.length (k + 1) && rulerShape R &&
      R.all (fun x => Nat.ble x scope) && rulersWellFormed k scope Rs

/-- Some ruler contains the mark `scope`. -/
def someRulerHas (scope : Nat) : List (List Nat) → Bool
  | [] => false
  | R :: Rs => memB scope R || someRulerHas scope Rs

/-- (n,k)-difference triangle set with the given scope (= largest mark). -/
def dtsOK (n k scope : Nat) (rulers : List (List Nat)) : Bool :=
  Nat.ble 1 n && Nat.ble 1 k &&
  Nat.beq rulers.length n &&
  rulersWellFormed k scope rulers &&
  someRulerHas scope rulers &&
  nodupB (allRulerDiffs rulers)

end PkCert
-- END CHECKERS

open PkCert

/-! Controls (all kernel-checked by `decide`). -/

theorem cyclic_7_3 : cyclicOK 7 3 [[0, 1, 3]] = true := by decide
theorem cyclic_13_4 : cyclicOK 13 4 [[0, 1, 3, 9]] = true := by decide
theorem cyclic_41_5 : cyclicOK 41 5 [[0, 1, 4, 11, 29], [0, 2, 8, 17, 22]] = true := by decide
theorem dts_1_4 : dtsOK 1 4 11 [[0, 1, 4, 9, 11]] = true := by decide

/-! Negative controls: the checkers reject bad inputs. -/

theorem cyclic_7_3_bad : cyclicOK 7 3 [[0, 1, 2]] = false := by decide       -- distance 1 twice
theorem cyclic_8_2_antipodal : cyclicOK 8 2 [[0, 4]] = false := by decide   -- v/2
theorem cyclic_dup_point : cyclicOK 7 3 [[0, 1, 1]] = false := by decide    -- repeated point
theorem cyclic_range : cyclicOK 7 3 [[0, 1, 7]] = false := by decide        -- point out of range
theorem cyclic_size : cyclicOK 7 3 [[0, 1]] = false := by decide            -- wrong block size
theorem dts_bad : dtsOK 1 2 2 [[0, 1, 2]] = false := by decide              -- difference 1 twice
theorem dts_wrong_scope : dtsOK 1 4 12 [[0, 1, 4, 9, 11]] = false := by decide
theorem dts_not_zero : dtsOK 1 2 5 [[1, 2, 5]] = false := by decide
theorem dts_not_inc : dtsOK 1 2 5 [[0, 5, 2]] = false := by decide
