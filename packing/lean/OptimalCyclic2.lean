/- Formalised: for each listed (v,k) the maximum size of a cyclic (v,k) packing is exactly J ((122,6): 4, (152,6): 5, (153,6): 5, (155,6): 5, (156,6): 5, (157,6): 5, (158,6): 5, (159,6): 5, (160,6): 5, (161,6): 5, (162,6): 5, (163,6): 5, (164,6): 5, (165,6): 5):
   a witness (checked by `decide +kernel` on IsCyclicPacking) plus the counting bound length*k(k-1) <= v-1,
   proved for all v, k. NOT formalised: the number of (122,6) codes (330 found by two complete searches), uniqueness or classification. -/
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

/-- Witness for (122,6): 4 blocks of Z_122 (pk_verify: unused distances []). -/
def witness_v122_k6 : List (List Nat) :=
  [[0, 6, 9, 24, 28, 36],
   [0, 2, 31, 48, 71, 87],
   [0, 5, 26, 67, 68, 78],
   [0, 7, 32, 45, 65, 79]]

theorem witness_v122_k6_ok : IsCyclicPacking 122 6 witness_v122_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (122,6) packing is exactly 4. -/
theorem optimal_cyclic_v122_k6 :
    (∃ blocks : List (List Nat), blocks.length = 4 ∧ IsCyclicPacking 122 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 122 6 blocks → blocks.length ≤ 4) :=
  ⟨⟨witness_v122_k6, by decide, witness_v122_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v122_k6

/-- Witness for (152,6): 5 blocks of Z_152 (pk_verify: unused distances []). -/
def witness_v152_k6 : List (List Nat) :=
  [[0, 5, 6, 22, 52, 63],
   [0, 13, 36, 50, 69, 104],
   [0, 18, 20, 44, 71, 110],
   [0, 10, 31, 65, 74, 103],
   [0, 8, 12, 15, 40, 85]]

theorem witness_v152_k6_ok : IsCyclicPacking 152 6 witness_v152_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (152,6) packing is exactly 5. -/
theorem optimal_cyclic_v152_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 152 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 152 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v152_k6, by decide, witness_v152_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v152_k6

/-- Witness for (153,6): 5 blocks of Z_153 (pk_verify: unused distances [76]). -/
def witness_v153_k6 : List (List Nat) :=
  [[0, 9, 46, 63, 97, 112],
   [0, 2, 26, 44, 57, 71],
   [0, 8, 38, 60, 81, 100],
   [0, 6, 7, 10, 39, 74],
   [0, 20, 25, 36, 48, 95]]

theorem witness_v153_k6_ok : IsCyclicPacking 153 6 witness_v153_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (153,6) packing is exactly 5. -/
theorem optimal_cyclic_v153_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 153 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 153 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v153_k6, by decide, witness_v153_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v153_k6

/-- Witness for (155,6): 5 blocks of Z_155 (pk_verify: unused distances [20, 74]). -/
def witness_v155_k6 : List (List Nat) :=
  [[0, 7, 23, 41, 45, 66],
   [0, 5, 6, 58, 60, 68],
   [0, 14, 51, 70, 83, 98],
   [0, 17, 26, 50, 61, 90],
   [0, 3, 30, 42, 78, 109]]

theorem witness_v155_k6_ok : IsCyclicPacking 155 6 witness_v155_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (155,6) packing is exactly 5. -/
theorem optimal_cyclic_v155_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 155 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 155 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v155_k6, by decide, witness_v155_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v155_k6

/-- Witness for (156,6): 5 blocks of Z_156 (pk_verify: unused distances [16, 52]). -/
def witness_v156_k6 : List (List Nat) :=
  [[0, 10, 12, 45, 70, 109],
   [0, 6, 23, 44, 49, 73],
   [0, 1, 20, 31, 82, 85],
   [0, 13, 61, 69, 76, 103],
   [0, 9, 37, 41, 55, 77]]

theorem witness_v156_k6_ok : IsCyclicPacking 156 6 witness_v156_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (156,6) packing is exactly 5. -/
theorem optimal_cyclic_v156_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 156 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 156 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v156_k6, by decide, witness_v156_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v156_k6

/-- Witness for (157,6): 5 blocks of Z_157 (pk_verify: unused distances [39, 53, 58]). -/
def witness_v157_k6 : List (List Nat) :=
  [[0, 6, 42, 56, 57, 67],
   [0, 27, 40, 62, 70, 111],
   [0, 16, 28, 47, 54, 91],
   [0, 4, 21, 69, 93, 102],
   [0, 18, 20, 23, 52, 97]]

theorem witness_v157_k6_ok : IsCyclicPacking 157 6 witness_v157_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (157,6) packing is exactly 5. -/
theorem optimal_cyclic_v157_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 157 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 157 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v157_k6, by decide, witness_v157_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v157_k6

/-- Witness for (158,6): 5 blocks of Z_158 (pk_verify: unused distances [9, 21, 22]). -/
def witness_v158_k6 : List (List Nat) :=
  [[0, 1, 13, 42, 50, 103],
   [0, 5, 15, 31, 69, 101],
   [0, 3, 23, 27, 66, 110],
   [0, 7, 25, 65, 84, 98],
   [0, 2, 30, 36, 47, 82]]

theorem witness_v158_k6_ok : IsCyclicPacking 158 6 witness_v158_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (158,6) packing is exactly 5. -/
theorem optimal_cyclic_v158_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 158 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 158 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v158_k6, by decide, witness_v158_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v158_k6

/-- Witness for (159,6): 5 blocks of Z_159 (pk_verify: unused distances [9, 21, 29, 56]). -/
def witness_v159_k6 : List (List Nat) :=
  [[0, 20, 22, 33, 34, 59],
   [0, 4, 51, 61, 68, 109],
   [0, 5, 28, 70, 97, 115],
   [0, 15, 46, 78, 86, 121],
   [0, 3, 19, 55, 79, 85]]

theorem witness_v159_k6_ok : IsCyclicPacking 159 6 witness_v159_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (159,6) packing is exactly 5. -/
theorem optimal_cyclic_v159_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 159 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 159 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v159_k6, by decide, witness_v159_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v159_k6

/-- Witness for (160,6): 5 blocks of Z_160 (pk_verify: unused distances [27, 33, 41, 77]). -/
def witness_v160_k6 : List (List Nat) :=
  [[0, 5, 40, 52, 54, 98],
   [0, 3, 31, 37, 56, 94],
   [0, 23, 36, 68, 84, 110],
   [0, 10, 17, 18, 39, 82],
   [0, 4, 15, 24, 75, 105]]

theorem witness_v160_k6_ok : IsCyclicPacking 160 6 witness_v160_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (160,6) packing is exactly 5. -/
theorem optimal_cyclic_v160_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 160 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 160 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v160_k6, by decide, witness_v160_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v160_k6

/-- Witness for (161,6): 5 blocks of Z_161 (pk_verify: unused distances [19, 20, 26, 42, 76]). -/
def witness_v161_k6 : List (List Nat) :=
  [[0, 5, 18, 32, 40, 55],
   [0, 2, 38, 41, 69, 112],
   [0, 11, 12, 56, 89, 113],
   [0, 7, 61, 65, 86, 95],
   [0, 10, 16, 63, 80, 109]]

theorem witness_v161_k6_ok : IsCyclicPacking 161 6 witness_v161_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (161,6) packing is exactly 5. -/
theorem optimal_cyclic_v161_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 161 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 161 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v161_k6, by decide, witness_v161_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v161_k6

/-- Witness for (162,6): 5 blocks of Z_162 (pk_verify: unused distances [16, 36, 39, 67, 73]). -/
def witness_v162_k6 : List (List Nat) :=
  [[0, 5, 35, 58, 62, 75],
   [0, 2, 21, 24, 66, 76],
   [0, 7, 48, 54, 85, 113],
   [0, 1, 15, 33, 44, 94],
   [0, 8, 20, 46, 71, 80]]

theorem witness_v162_k6_ok : IsCyclicPacking 162 6 witness_v162_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (162,6) packing is exactly 5. -/
theorem optimal_cyclic_v162_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 162 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 162 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v162_k6, by decide, witness_v162_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v162_k6

/-- Witness for (163,6): 5 blocks of Z_163 (pk_verify: unused distances [8, 21, 45, 46, 62, 64]). -/
def witness_v163_k6 : List (List Nat) :=
  [[0, 2, 5, 39, 71, 112],
   [0, 14, 31, 49, 61, 103],
   [0, 1, 10, 23, 29, 88],
   [0, 4, 15, 40, 67, 83],
   [0, 7, 33, 57, 77, 115]]

theorem witness_v163_k6_ok : IsCyclicPacking 163 6 witness_v163_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (163,6) packing is exactly 5. -/
theorem optimal_cyclic_v163_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 163 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 163 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v163_k6, by decide, witness_v163_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v163_k6

/-- Witness for (164,6): 5 blocks of Z_164 (pk_verify: unused distances [8, 10, 21, 23, 30, 41]). -/
def witness_v164_k6 : List (List Nat) :=
  [[0, 2, 16, 56, 60, 69],
   [0, 1, 27, 62, 91, 119],
   [0, 5, 24, 39, 75, 117],
   [0, 7, 32, 38, 50, 87],
   [0, 3, 20, 68, 79, 101]]

theorem witness_v164_k6_ok : IsCyclicPacking 164 6 witness_v164_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (164,6) packing is exactly 5. -/
theorem optimal_cyclic_v164_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 164 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 164 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v164_k6, by decide, witness_v164_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v164_k6

/-- Witness for (165,6): 5 blocks of Z_165 (pk_verify: unused distances [5, 13, 28, 29, 59, 62, 66]). -/
def witness_v165_k6 : List (List Nat) :=
  [[0, 9, 24, 25, 73, 96],
   [0, 2, 37, 43, 55, 88],
   [0, 4, 26, 58, 89, 123],
   [0, 11, 14, 21, 61, 81],
   [0, 30, 38, 57, 74, 113]]

theorem witness_v165_k6_ok : IsCyclicPacking 165 6 witness_v165_k6 := by decide +kernel

/-- The maximum number of blocks of a cyclic (165,6) packing is exactly 5. -/
theorem optimal_cyclic_v165_k6 :
    (∃ blocks : List (List Nat), blocks.length = 5 ∧ IsCyclicPacking 165 6 blocks) ∧
    (∀ blocks : List (List Nat), IsCyclicPacking 165 6 blocks → blocks.length ≤ 5) :=
  ⟨⟨witness_v165_k6, by decide, witness_v165_k6_ok⟩,
   fun blocks h => Nat.le_trans (cyclic_packing_length_le h (by decide) (by decide)) (by decide)⟩

#print axioms optimal_cyclic_v165_k6
