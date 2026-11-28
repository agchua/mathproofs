-- Controls for IsCyclicPacking (same definition as in the Thm_cyclic_*.lean files), all by `decide +kernel`.
-- Expected result of `lean.exe <this file>`: no output, exit code 0.

@[reducible] def IsCyclicPacking (v k : Nat) (blocks : List (List Nat)) : Prop :=
  (∀ i (hi : i < blocks.length), blocks[i].length = k) ∧
  (∀ i (hi : i < blocks.length), ∀ a (ha : a < blocks[i].length), blocks[i][a] < v) ∧
  (∀ i (hi : i < blocks.length), ∀ a (ha : a < blocks[i].length), ∀ b (hb : b < blocks[i].length),
      blocks[i][a] = blocks[i][b] → a = b) ∧
  (∀ i (hi : i < blocks.length), ∀ a (ha : a < blocks[i].length), ∀ b (hb : b < blocks[i].length), a ≠ b →
    ∀ j (hj : j < blocks.length), ∀ c (hc : c < blocks[j].length), ∀ d (hd : d < blocks[j].length), c ≠ d →
      (blocks[i][a] + v - blocks[i][b]) % v = (blocks[j][c] + v - blocks[j][d]) % v →
      i = j ∧ a = c ∧ b = d)

theorem pos_7_3 : IsCyclicPacking 7 3 [[0, 1, 3]] := by decide +kernel
theorem pos_41_5 : IsCyclicPacking 41 5 [[0, 1, 4, 11, 29], [0, 2, 8, 17, 22]] := by decide +kernel
theorem neg_repeat : ¬ IsCyclicPacking 7 3 [[0, 1, 2]] := by decide +kernel          -- difference 1 twice
theorem neg_antipodal : ¬ IsCyclicPacking 8 2 [[0, 4]] := by decide +kernel          -- distance v/2
theorem neg_dup : ¬ IsCyclicPacking 7 3 [[0, 1, 1]] := by decide +kernel             -- repeated point
theorem neg_range : ¬ IsCyclicPacking 7 3 [[0, 1, 7]] := by decide +kernel           -- point out of range
theorem neg_size : ¬ IsCyclicPacking 7 3 [[0, 1]] := by decide +kernel               -- wrong block size
-- the (143,5) witness with one point changed (53 -> 54): distance 54 then occurs twice
theorem neg_tampered : ¬ IsCyclicPacking 143 5
    [[0, 10, 16, 39, 54], [0, 25, 28, 49, 82], [0, 4, 40, 62, 88], [0, 31, 32, 44, 78],
     [0, 7, 18, 45, 87], [0, 2, 19, 70, 79], [0, 15, 20, 50, 91]] := by decide +kernel
