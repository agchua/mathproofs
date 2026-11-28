/- Formalised: for each listed (v,k) the maximum size of a cyclic (v,k) packing is exactly J ((154,6): 5, (166,6): 5, (167,6): 5, (168,6): 5, (169,6): 5, (170,6): 5, (171,6): 5, (172,6): 5, (173,6): 5, (174,6): 5, (175,6): 5, (176,6): 5, (177,6): 5, (178,6): 5, (179,6): 5, (180,6): 5, (242,5): 12):
   a witness (checked by `decide +kernel` on IsCyclicPacking) plus the counting bound length*k(k-1) <= v-1,
   proved for all v, k. NOT formalised: uniqueness or classification. -/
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

/-- Witness for (154,6): 5 blocks of Z_154 (pk_verify: unused distances [17]). -/
def witness_v154_k6 : List (List Nat) :=
  [[0, 2, 7, 56, 70, 104],
   [0, 16, 36, 40, 55, 81],
   [0, 3, 30, 62, 72, 83],
   [0, 8, 9, 31, 37, 75],
   [0, 18, 51, 64, 76, 111]]

theorem witness_v154_k6_ok : IsCyclicPacking 154 6 witness_v154_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (154,6) packing is exactly 5. -/
theorem optimal_cyclic_v154_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 154 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 154 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v154_k6, by decide, witness_v154_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v154_k6

/-- Witness for (166,6): 5 blocks of Z_166 (pk_verify: unused distances [9, 17, 24, 33, 35, 37, 53]). -/
def witness_v166_k6 : List (List Nat) :=
  [[0, 6, 64, 65, 68, 106],
   [0, 16, 29, 43, 48, 92],
   [0, 7, 28, 46, 80, 116],
   [0, 12, 20, 22, 67, 97],
   [0, 11, 26, 51, 82, 105]]

theorem witness_v166_k6_ok : IsCyclicPacking 166 6 witness_v166_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (166,6) packing is exactly 5. -/
theorem optimal_cyclic_v166_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 166 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 166 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v166_k6, by decide, witness_v166_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v166_k6

/-- Witness for (167,6): 5 blocks of Z_167 (pk_verify: unused distances [10, 12, 27, 42, 46, 50, 53, 74]). -/
def witness_v167_k6 : List (List Nat) :=
  [[0, 13, 47, 72, 75, 113],
   [0, 2, 7, 16, 51, 96],
   [0, 4, 22, 30, 61, 90],
   [0, 11, 17, 32, 69, 102],
   [0, 36, 55, 56, 79, 119]]

theorem witness_v167_k6_ok : IsCyclicPacking 167 6 witness_v167_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (167,6) packing is exactly 5. -/
theorem optimal_cyclic_v167_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 167 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 167 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v167_k6, by decide, witness_v167_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v167_k6

/-- Witness for (168,6): 5 blocks of Z_168 (pk_verify: unused distances [4, 7, 9, 22, 34, 49, 52, 63]). -/
def witness_v168_k6 : List (List Nat) :=
  [[0, 3, 33, 38, 51, 75],
   [0, 10, 21, 57, 80, 100],
   [0, 12, 14, 40, 81, 106],
   [0, 1, 17, 32, 61, 114],
   [0, 6, 45, 91, 110, 118]]

theorem witness_v168_k6_ok : IsCyclicPacking 168 6 witness_v168_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (168,6) packing is exactly 5. -/
theorem optimal_cyclic_v168_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 168 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 168 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v168_k6, by decide, witness_v168_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v168_k6

/-- Witness for (169,6): 5 blocks of Z_169 (pk_verify: unused distances [21, 27, 38, 45, 48, 50, 65, 81, 83]). -/
def witness_v169_k6 : List (List Nat) :=
  [[0, 5, 57, 61, 67, 74],
   [0, 9, 33, 75, 77, 105],
   [0, 15, 18, 29, 55, 78],
   [0, 1, 20, 32, 54, 90],
   [0, 25, 41, 76, 84, 123]]

theorem witness_v169_k6_ok : IsCyclicPacking 169 6 witness_v169_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (169,6) packing is exactly 5. -/
theorem optimal_cyclic_v169_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 169 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 169 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v169_k6, by decide, witness_v169_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v169_k6

/-- Witness for (170,6): 5 blocks of Z_170 (pk_verify: unused distances [10, 19, 46, 48, 54, 67, 73, 79, 81]). -/
def witness_v170_k6 : List (List Nat) :=
  [[0, 15, 23, 40, 43, 70],
   [0, 9, 13, 45, 69, 107],
   [0, 16, 37, 49, 51, 90],
   [0, 5, 6, 64, 71, 93],
   [0, 11, 42, 68, 86, 120]]

theorem witness_v170_k6_ok : IsCyclicPacking 170 6 witness_v170_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (170,6) packing is exactly 5. -/
theorem optimal_cyclic_v170_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 170 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 170 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v170_k6, by decide, witness_v170_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v170_k6

/-- Witness for (171,6): 5 blocks of Z_171 (pk_verify: unused distances [9, 11, 20, 28, 32, 35, 50, 54, 64, 76]). -/
def witness_v171_k6 : List (List Nat) :=
  [[0, 24, 38, 43, 55, 101],
   [0, 6, 45, 67, 68, 97],
   [0, 8, 18, 34, 59, 106],
   [0, 13, 15, 57, 84, 105],
   [0, 3, 36, 40, 89, 96]]

theorem witness_v171_k6_ok : IsCyclicPacking 171 6 witness_v171_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (171,6) packing is exactly 5. -/
theorem optimal_cyclic_v171_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 171 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 171 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v171_k6, by decide, witness_v171_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v171_k6

/-- Witness for (172,6): 5 blocks of Z_172 (pk_verify: unused distances [8, 13, 19, 22, 25, 43, 51, 58, 69, 73]). -/
def witness_v172_k6 : List (List Nat) :=
  [[0, 2, 6, 39, 42, 74],
   [0, 1, 16, 64, 81, 95],
   [0, 12, 23, 30, 57, 83],
   [0, 9, 55, 84, 105, 125],
   [0, 5, 49, 59, 87, 111]]

theorem witness_v172_k6_ok : IsCyclicPacking 172 6 witness_v172_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (172,6) packing is exactly 5. -/
theorem optimal_cyclic_v172_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 172 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 172 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v172_k6, by decide, witness_v172_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v172_k6

/-- Witness for (173,6): 5 blocks of Z_173 (pk_verify: unused distances [10, 21, 26, 34, 37, 38, 45, 48, 50, 61, 72]). -/
def witness_v173_k6 : List (List Nat) :=
  [[0, 6, 7, 23, 47, 66],
   [0, 4, 58, 97, 102, 110],
   [0, 28, 57, 90, 92, 122],
   [0, 25, 36, 56, 78, 124],
   [0, 9, 12, 27, 82, 96]]

theorem witness_v173_k6_ok : IsCyclicPacking 173 6 witness_v173_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (173,6) packing is exactly 5. -/
theorem optimal_cyclic_v173_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 173 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 173 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v173_k6, by decide, witness_v173_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v173_k6

/-- Witness for (174,6): 5 blocks of Z_174 (pk_verify: unused distances [6, 18, 20, 26, 38, 42, 47, 54, 66, 67, 68]). -/
def witness_v174_k6 : List (List Nat) :=
  [[0, 1, 41, 53, 98, 102],
   [0, 3, 32, 34, 59, 96],
   [0, 7, 16, 30, 51, 90],
   [0, 5, 15, 48, 70, 94],
   [0, 13, 63, 71, 82, 99]]

theorem witness_v174_k6_ok : IsCyclicPacking 174 6 witness_v174_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (174,6) packing is exactly 5. -/
theorem optimal_cyclic_v174_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 174 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 174 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v174_k6, by decide, witness_v174_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v174_k6

/-- Witness for (175,6): 5 blocks of Z_175 (pk_verify: unused distances [8, 28, 37, 39, 41, 42, 51, 58, 62, 65, 66, 75]). -/
def witness_v175_k6 : List (List Nat) :=
  [[0, 18, 23, 40, 52, 72],
   [0, 30, 55, 61, 68, 111],
   [0, 11, 57, 59, 78, 104],
   [0, 10, 14, 83, 84, 99],
   [0, 3, 27, 36, 80, 115]]

theorem witness_v175_k6_ok : IsCyclicPacking 175 6 witness_v175_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (175,6) packing is exactly 5. -/
theorem optimal_cyclic_v175_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 175 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 175 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v175_k6, by decide, witness_v175_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v175_k6

/-- Witness for (176,6): 5 blocks of Z_176 (pk_verify: unused distances [12, 21, 34, 39, 43, 48, 55, 69, 75, 76, 78, 83]). -/
def witness_v176_k6 : List (List Nat) :=
  [[0, 1, 30, 32, 57, 65],
   [0, 9, 19, 47, 70, 114],
   [0, 15, 52, 68, 74, 94],
   [0, 13, 18, 54, 58, 104],
   [0, 3, 14, 63, 80, 87]]

theorem witness_v176_k6_ok : IsCyclicPacking 176 6 witness_v176_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (176,6) packing is exactly 5. -/
theorem optimal_cyclic_v176_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 176 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 176 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v176_k6, by decide, witness_v176_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v176_k6

/-- Witness for (177,6): 5 blocks of Z_177 (pk_verify: unused distances [8, 15, 23, 37, 38, 46, 48, 58, 60, 75, 84, 86, 87]). -/
def witness_v177_k6 : List (List Nat) :=
  [[0, 3, 30, 43, 55, 59],
   [0, 33, 42, 53, 74, 110],
   [0, 18, 28, 62, 79, 101],
   [0, 31, 66, 80, 85, 130],
   [0, 1, 7, 70, 72, 96]]

theorem witness_v177_k6_ok : IsCyclicPacking 177 6 witness_v177_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (177,6) packing is exactly 5. -/
theorem optimal_cyclic_v177_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 177 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 177 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v177_k6, by decide, witness_v177_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v177_k6

/-- Witness for (178,6): 5 blocks of Z_178 (pk_verify: unused distances [5, 6, 7, 20, 26, 32, 44, 45, 60, 70, 71, 75, 76]). -/
def witness_v178_k6 : List (List Nat) :=
  [[0, 8, 10, 63, 64, 82],
   [0, 14, 50, 80, 97, 119],
   [0, 25, 41, 62, 65, 93],
   [0, 9, 38, 51, 86, 129],
   [0, 4, 15, 27, 61, 94]]

theorem witness_v178_k6_ok : IsCyclicPacking 178 6 witness_v178_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (178,6) packing is exactly 5. -/
theorem optimal_cyclic_v178_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 178 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 178 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v178_k6, by decide, witness_v178_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v178_k6

/-- Witness for (179,6): 5 blocks of Z_179 (pk_verify: unused distances [6, 14, 16, 17, 26, 35, 52, 56, 60, 61, 65, 68, 80, 89]). -/
def witness_v179_k6 : List (List Nat) :=
  [[0, 7, 28, 46, 66, 78],
   [0, 25, 62, 95, 98, 125],
   [0, 8, 19, 42, 83, 93],
   [0, 29, 72, 76, 77, 121],
   [0, 2, 15, 24, 55, 112]]

theorem witness_v179_k6_ok : IsCyclicPacking 179 6 witness_v179_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (179,6) packing is exactly 5. -/
theorem optimal_cyclic_v179_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 179 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 179 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v179_k6, by decide, witness_v179_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v179_k6

/-- Witness for (180,6): 5 blocks of Z_180 (pk_verify: unused distances [11, 27, 32, 35, 36, 53, 61, 68, 74, 75, 77, 78, 87, 89]). -/
def witness_v180_k6 : List (List Nat) :=
  [[0, 4, 7, 22, 24, 50],
   [0, 5, 6, 44, 54, 116],
   [0, 14, 65, 73, 98, 128],
   [0, 13, 34, 71, 94, 113],
   [0, 9, 40, 56, 85, 97]]

theorem witness_v180_k6_ok : IsCyclicPacking 180 6 witness_v180_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (180,6) packing is exactly 5. -/
theorem optimal_cyclic_v180_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 180 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 180 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v180_k6, by decide, witness_v180_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v180_k6

/-- Witness for (242,5): 12 blocks of Z_242 (pk_verify: unused distances []). -/
def witness_v242_k5 : List (List Nat) :=
  [[0, 19, 22, 43, 78],
   [0, 54, 65, 80, 154],
   [0, 5, 25, 92, 161],
   [0, 34, 71, 72, 135],
   [0, 18, 49, 95, 152],
   [0, 16, 61, 68, 109],
   [0, 4, 62, 102, 132],
   [0, 32, 42, 55, 115],
   [0, 50, 97, 125, 176],
   [0, 14, 99, 105, 138],
   [0, 12, 94, 96, 123],
   [0, 9, 17, 53, 129]]

theorem witness_v242_k5_ok : IsCyclicPacking 242 5 witness_v242_k5 := by decide +kernel

/-- The maximum number of blocks of a cyclic (242,5) packing is exactly 12. -/
theorem optimal_cyclic_v242_k5 :
    (∃ blocks : List (List Nat), blocks.length = 12 ∧ IsCyclicPacking 242 5 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 242 5 blocks → blocks.length ≤ 12) :=
  ⟨⟨witness_v242_k5, by decide, witness_v242_k5_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v242_k5
