# pk_z61: complete search for a perfect (122,6) cyclic packing in Z_2 x Z_61

Source `packing\verify\pk_z61.c`, binary `packing\bin\pk_z61.exe`. Written without reading `packing\src`.

## Representation
x in Z_122 maps to (x mod 2, x mod 61), and a block maps to (A, C): A holds the residues of its even points, C those of its odd points.
- Pure class d (1..30) is a difference (0, +-d) inside A or inside C. It is stored in bit d-1.
- Mixed class d (1..30) is a difference (1, +-d) between A and C. It is stored in bit 29+d.
- The mixed difference (1, 0) is distance 61, which is forbidden, so A and C are disjoint.

Each class is exactly one circular distance of Z_122 in 1..60. Even distances are pure and odd distances are mixed.

## Lemma (type profile)
A block with |A| = a and |C| = 6-a has a(6-a) mixed classes, a value in {0,5,8,9}. A perfect family has 4 blocks and covers all 30 mixed classes, so the four values sum to 30.
- With no 9: 8a+5b = 30 with a+b <= 4 has no solution.
- With two or more 9s: the remainder would be 12 or 3, and neither is a sum of two values from {0,5,8}, nor is 3 a value.
- With exactly one 9: the other three values sum to 21, and the only way is 8+8+5.

So the multiset is exactly {5,8,8,9}: one block of type (1,5), two of type (2,4) and one of type (3,3), up to swapping A and C. A and C are swapped by translating by 61. `pk_profiles.py` reaches the same result independently from odd-distance parity.

## Search
1. Enumerate the blocks of types (5,1), (4,2) and (3,3) with 0 in A, adding points one at a time and cutting a branch at the first repeated class. Deduplicate the masks with a hash table, giving N5, N8, N9. The swapped types give the same masks.
2. First blocks have A = {0} and C a 5-subset of 1..60. C is canonical iff it is lexicographically least among the sets c^-1·C for c in C. Each canonical C gets weight 60/|Stab(C)|.
   - The weights must sum to the number of valid C.
   - Every C-mask must lie in the type-5 mask set.
   - The map C -> mask must be exactly 2-to-1, with fibres {C, -C}, and have N5 distinct images.
   - Closure under multipliers is machine-checked with u = 2, a primitive root mod 61. Since the sets are finite and u is injective, this implies closure under every unit.
3. For each canonical C, let m5 be its mask. Keep the type-9 masks disjoint from m5, and bucket the type-8 masks disjoint from m5 by their lowest bit. For each type-9 mask, let R = FULL \ (m5 | m9) and b = lowbit(R). Scan bucket b for masks m inside R, and test R^m against the type-8 hash.
   - A mask inside R that contains b has lowest bit b, so these are exactly the masks the brief describes.
   - Each family with this type-5 mask is counted once.

## Totals
W1..W4 are weighted by the C-orbit size. Every C-orbit contains -C, so the mask-orbit size is w/2 and the mask-weighted totals are W/2. Total (i) must equal N5.

Total (iii) depends on the bit order, so it is not invariant under multipliers. It is comparable only when the other implementation uses the same bit order (pure d -> bit d-1, mixed d -> bit 29+d) and the same canonical first blocks. Totals (i), (ii) and (iv) are invariant.

## Validation done so far (short runs only)
- `generic` mode, an exact cover over all distinct masks, compared with `z61_crosscheck.py`, which is pure Python working directly with Z_v distance bitmasks:

  | (v,k) | distinct masks | perfect families |
  |---|---|---|
  | (26,4) | 93 | 1 |
  | (42,5) | 1661 | 0 |
  | (50,4) | 1410 | 420 |

  Both implementations agree on every number, and the solutions pass pk_verify.
- (122,5): 517116 masks, closure 0 failures. All 6 blocks of the literature code are in the set, pairwise disjoint and perfect. This was run with the first enumerator. The rewritten enumerator reproduced the type (5,0) and (4,1) counts before the run was stopped.
- (122,6) step 1, type 5: N5 = 913836 from 9138360 blocks, exactly 10 per mask, closure 0 failures.

## Not yet run
- Steps 1 to 3 for types 8 and 9, the step-2 checks, and the full search. These wait for the CPU turn.
- (82,5) generic count: too slow without symmetry (more than 3 min).
- (122,5) find-first.
