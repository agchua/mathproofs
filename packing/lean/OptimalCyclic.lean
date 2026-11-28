/- Formalised: for each listed (v,k) the maximum size of a cyclic (v,k) packing is exactly J ((143,5): 7, (144,5): 7, (146,5): 7, (162,5): 8, (167,5): 8, (123,6): 4, (124,6): 4):
   a witness (checked by `decide +kernel` on IsCyclicPacking) plus the counting bound length*k(k-1) <= v-1,
   proved for all v, k. NOT formalised: anything about the open case (122,6), uniqueness or classification. -/
import Mathlib.Order.Interval.Finset.Nat
import Mathlib.Data.Finset.Prod
import Mathlib.Data.Finset.Card

/-- `IsCyclicPacking v k blocks`: every block has exactly `k` points, all points lie in
`0..v-1`, no block repeats a point, and all ordered differences `(x - y) mod v` of two points at
distinct positions of the same block are pairwise distinct over the whole family: if block `i`,
positions `a ≠ b` and block `j`, positions `c ≠ d` give the same difference, then `i = j`, `a = c`
and `b = d`.  (`x + v - y` has no truncated subtraction because `y < v`.)  For even `v` this also
excludes the distance `v/2`: an antipodal pair gives the same difference in both orders.  All quantifiers are
bounded, so the statement is decidable; `@[reducible]` lets `decide` find the instance. -/
@[reducible] def IsCyclicPacking (v k : Nat) (blocks : List (List Nat)) : Prop :=
  (∀ i (hi : i < blocks.length), blocks[i].length = k) ∧
  (∀ i (hi : i < blocks.length), ∀ a (ha : a < blocks[i].length), blocks[i][a] < v) ∧
  (∀ i (hi : i < blocks.length), ∀ a (ha : a < blocks[i].length), ∀ b (hb : b < blocks[i].length),
      blocks[i][a] = blocks[i][b] → a = b) ∧
  (∀ i (hi : i < blocks.length), ∀ a (ha : a < blocks[i].length), ∀ b (hb : b < blocks[i].length), a ≠ b →
    ∀ j (hj : j < blocks.length), ∀ c (hc : c < blocks[j].length), ∀ d (hd : d < blocks[j].length), c ≠ d →
      (blocks[i][a] + v - blocks[i][b]) % v = (blocks[j][c] + v - blocks[j][d]) % v →
      i = j ∧ a = c ∧ b = d)

-- `dif_pos` is deprecated in this Mathlib in favour of `dite_eq_left`; it is still a valid lemma.
set_option linter.deprecated false

namespace CyclicBound

/-- For distinct `x y < v`, the ordered difference `(x + v - y) % v` lies in `1..v-1`. -/
theorem diff_mem {v x y : Nat} (hx : x < v) (hy : y < v) (hxy : x ≠ y) :
    1 ≤ (x + v - y) % v ∧ (x + v - y) % v ≤ v - 1 := by
  have hv : 0 < v := by omega
  have hlt := Nat.mod_lt (x + v - y) hv
  by_cases h : y ≤ x
  · have e : x + v - y = (x - y) + v := by omega
    rw [e, Nat.add_mod_right, Nat.mod_eq_of_lt (by omega)]
    omega
  · rw [Nat.mod_eq_of_lt (by omega)]
    omega

/-- The ordered difference at (block index, position, position), and 0 outside the index ranges. -/
def dval (v : Nat) (blocks : List (List Nat)) (t : Nat × Nat × Nat) : Nat :=
  if h : t.1 < blocks.length then
    if ha : t.2.1 < blocks[t.1].length then
      if hb : t.2.2 < blocks[t.1].length then
        (blocks[t.1][t.2.1] + v - blocks[t.1][t.2.2]) % v
      else 0
    else 0
  else 0

end CyclicBound

open CyclicBound in
/-- Counting bound: the (block, ordered pair of distinct positions) triples, of which there are
`length * k * (k-1)`, map injectively (fourth clause) into the differences `1..v-1`. -/
theorem cyclic_packing_card_le {v k : Nat} {blocks : List (List Nat)}
    (h : IsCyclicPacking v k blocks) (hv : 0 < v) :
    blocks.length * (k * (k - 1)) ≤ v - 1 := by
  obtain ⟨h1, h2, h3, h4⟩ := h
  let T : Finset (Nat × Nat × Nat) := Finset.range blocks.length ×ˢ (Finset.range k).offDiag
  have memT : ∀ t, t ∈ T ↔ t.1 < blocks.length ∧ t.2.1 < k ∧ t.2.2 < k ∧ t.2.1 ≠ t.2.2 := by
    intro t
    simp only [T, Finset.mem_product, Finset.mem_range, Finset.mem_offDiag]
  have hT : T.card = blocks.length * (k * (k - 1)) := by
    simp only [T, Finset.card_product, Finset.offDiag_card, Finset.card_range, Nat.mul_sub_one]
  have hmaps : Set.MapsTo (dval v blocks) T (Finset.Icc 1 (v - 1)) := by
    intro t ht
    obtain ⟨hi, ha, hb, hab⟩ := (memT t).1 ht
    have hlen := h1 t.1 hi
    have ha' : t.2.1 < blocks[t.1].length := by omega
    have hb' : t.2.2 < blocks[t.1].length := by omega
    have hne : blocks[t.1][t.2.1] ≠ blocks[t.1][t.2.2] := fun e => hab (h3 t.1 hi _ ha' _ hb' e)
    have hm := diff_mem (h2 t.1 hi _ ha') (h2 t.1 hi _ hb') hne
    simp only [Finset.coe_Icc, Set.mem_Icc, dval, dif_pos hi, dif_pos ha', dif_pos hb']
    exact hm
  have hinj : Set.InjOn (dval v blocks) T := by
    intro t ht s hs hts
    obtain ⟨hi, ha, hb, hab⟩ := (memT t).1 ht
    obtain ⟨hj, hc, hd, hcd⟩ := (memT s).1 hs
    have hlt := h1 t.1 hi
    have hls := h1 s.1 hj
    have ha' : t.2.1 < blocks[t.1].length := by omega
    have hb' : t.2.2 < blocks[t.1].length := by omega
    have hc' : s.2.1 < blocks[s.1].length := by omega
    have hd' : s.2.2 < blocks[s.1].length := by omega
    simp only [dval, dif_pos hi, dif_pos ha', dif_pos hb', dif_pos hj, dif_pos hc', dif_pos hd'] at hts
    obtain ⟨e1, e2, e3⟩ := h4 t.1 hi t.2.1 ha' t.2.2 hb' hab s.1 hj s.2.1 hc' s.2.2 hd' hcd hts
    exact Prod.ext e1 (Prod.ext e2 e3)
  have hcard := Finset.card_le_card_of_injOn (dval v blocks) hmaps hinj
  rw [hT, Nat.card_Icc] at hcard
  omega

/-- Corollary (k ≥ 2): at most `(v-1) / (k(k-1))` blocks. -/
theorem cyclic_packing_length_le {v k : Nat} {blocks : List (List Nat)}
    (h : IsCyclicPacking v k blocks) (hv : 0 < v) (hk : 2 ≤ k) :
    blocks.length ≤ (v - 1) / (k * (k - 1)) :=
  (Nat.le_div_iff_mul_le (Nat.mul_pos (by omega) (by omega))).2 (cyclic_packing_card_le h hv)

/-- Witness for (143,5): 7 blocks of Z_143 (pk_verify: unused distances [8]). -/
def witness_v143_k5 : List (List Nat) :=
  [[0, 10, 16, 39, 53],
   [0, 25, 28, 49, 82],
   [0, 4, 40, 62, 88],
   [0, 31, 32, 44, 78],
   [0, 7, 18, 45, 87],
   [0, 2, 19, 70, 79],
   [0, 15, 20, 50, 91]]

theorem witness_v143_k5_ok : IsCyclicPacking 143 5 witness_v143_k5 := by decide +kernel

/-- The maximum number of blocks of a cyclic (143,5) packing is exactly 7. -/
theorem optimal_cyclic_v143_k5 :
    (∃ blocks : List (List Nat), blocks.length = 7 ∧ IsCyclicPacking 143 5 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 143 5 blocks → blocks.length ≤ 7) :=
  ⟨⟨witness_v143_k5, by decide, witness_v143_k5_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v143_k5

/-- Witness for (144,5): 7 blocks of Z_144 (pk_verify: unused distances [70]). -/
def witness_v144_k5 : List (List Nat) :=
  [[0, 14, 20, 27, 46],
   [0, 5, 40, 49, 94],
   [0, 21, 25, 37, 59],
   [0, 24, 47, 57, 86],
   [0, 2, 17, 65, 68],
   [0, 8, 36, 77, 88],
   [0, 18, 60, 61, 91]]

theorem witness_v144_k5_ok : IsCyclicPacking 144 5 witness_v144_k5 := by decide +kernel

/-- The maximum number of blocks of a cyclic (144,5) packing is exactly 7. -/
theorem optimal_cyclic_v144_k5 :
    (∃ blocks : List (List Nat), blocks.length = 7 ∧ IsCyclicPacking 144 5 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 144 5 blocks → blocks.length ≤ 7) :=
  ⟨⟨witness_v144_k5, by decide, witness_v144_k5_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v144_k5

/-- Witness for (146,5): 7 blocks of Z_146 (pk_verify: unused distances [24, 56]). -/
def witness_v146_k5 : List (List Nat) :=
  [[0, 2, 11, 41, 49],
   [0, 13, 20, 57, 79],
   [0, 5, 6, 58, 68],
   [0, 18, 35, 69, 100],
   [0, 16, 28, 43, 76],
   [0, 14, 50, 54, 75],
   [0, 19, 42, 45, 74]]

theorem witness_v146_k5_ok : IsCyclicPacking 146 5 witness_v146_k5 := by decide +kernel

/-- The maximum number of blocks of a cyclic (146,5) packing is exactly 7. -/
theorem optimal_cyclic_v146_k5 :
    (∃ blocks : List (List Nat), blocks.length = 7 ∧ IsCyclicPacking 146 5 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 146 5 blocks → blocks.length ≤ 7) :=
  ⟨⟨witness_v146_k5, by decide, witness_v146_k5_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v146_k5

/-- Witness for (162,5): 8 blocks of Z_162 (pk_verify: unused distances []). -/
def witness_v162_k5 : List (List Nat) :=
  [[0, 15, 21, 26, 59],
   [0, 8, 36, 66, 98],
   [0, 29, 42, 54, 89],
   [0, 19, 46, 56, 107],
   [0, 1, 17, 40, 93],
   [0, 2, 20, 24, 87],
   [0, 7, 48, 57, 91],
   [0, 3, 52, 83, 97]]

theorem witness_v162_k5_ok : IsCyclicPacking 162 5 witness_v162_k5 := by decide +kernel

/-- The maximum number of blocks of a cyclic (162,5) packing is exactly 8. -/
theorem optimal_cyclic_v162_k5 :
    (∃ blocks : List (List Nat), blocks.length = 8 ∧ IsCyclicPacking 162 5 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 162 5 blocks → blocks.length ≤ 8) :=
  ⟨⟨witness_v162_k5, by decide, witness_v162_k5_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v162_k5

/-- Witness for (167,5): 8 blocks of Z_167 (pk_verify: unused distances [30, 44, 83]). -/
def witness_v167_k5 : List (List Nat) :=
  [[0, 1, 8, 13, 23],
   [0, 21, 25, 39, 66],
   [0, 9, 20, 67, 116],
   [0, 28, 57, 90, 127],
   [0, 2, 56, 91, 94],
   [0, 19, 43, 74, 106],
   [0, 17, 65, 81, 115],
   [0, 6, 42, 88, 114]]

theorem witness_v167_k5_ok : IsCyclicPacking 167 5 witness_v167_k5 := by decide +kernel

/-- The maximum number of blocks of a cyclic (167,5) packing is exactly 8. -/
theorem optimal_cyclic_v167_k5 :
    (∃ blocks : List (List Nat), blocks.length = 8 ∧ IsCyclicPacking 167 5 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 167 5 blocks → blocks.length ≤ 8) :=
  ⟨⟨witness_v167_k5, by decide, witness_v167_k5_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v167_k5

/-- Witness for (123,6): 4 blocks of Z_123 (pk_verify: unused distances [28]). -/
def witness_v123_k6 : List (List Nat) :=
  [[0, 2, 3, 14, 50, 85],
   [0, 20, 26, 39, 69, 92],
   [0, 4, 9, 25, 33, 67],
   [0, 15, 22, 32, 59, 77]]

theorem witness_v123_k6_ok : IsCyclicPacking 123 6 witness_v123_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (123,6) packing is exactly 4. -/
theorem optimal_cyclic_v123_k6 :
    (∃ blocks : List (List Nat), blocks.length = 4 ∧ IsCyclicPacking 123 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 123 6 blocks → blocks.length ≤ 4) :=
  ⟨⟨witness_v123_k6, by decide, witness_v123_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v123_k6

/-- Witness for (124,6): 4 blocks of Z_124 (pk_verify: unused distances [36]). -/
def witness_v124_k6 : List (List Nat) :=
  [[0, 5, 19, 22, 45, 75],
   [0, 15, 44, 48, 50, 82],
   [0, 13, 20, 31, 41, 78],
   [0, 1, 9, 25, 52, 64]]

theorem witness_v124_k6_ok : IsCyclicPacking 124 6 witness_v124_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (124,6) packing is exactly 4. -/
theorem optimal_cyclic_v124_k6 :
    (∃ blocks : List (List Nat), blocks.length = 4 ∧ IsCyclicPacking 124 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 124 6 blocks → blocks.length ≤ 4) :=
  ⟨⟨witness_v124_k6, by decide, witness_v124_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v124_k6
