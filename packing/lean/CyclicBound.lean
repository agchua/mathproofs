/- The counting bound for cyclic packings, formalised: if `blocks` is a cyclic (v,k) packing in the sense of
   `IsCyclicPacking` (copied verbatim from the Thm_cyclic_*.lean files), then blocks.length * k(k-1) ≤ v - 1,
   hence blocks.length ≤ (v-1)/(k(k-1)) for k ≥ 2.  Says nothing about existence, (122,6), or classification. -/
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

#print axioms cyclic_packing_card_le
#print axioms cyclic_packing_length_le
