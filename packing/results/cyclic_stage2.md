# Cyclic difference packings: stage 2, complete search for (122,6) over Z_122

Program: `src/pk_cyc_exh.c` → `bin/pk_cyc_exh.exe`. I wrote it without reading `verify/pk_z61.c`. It works with
distance masks over Z_122 (bits 0..q-1 = distances 1..q) and uses the same base-block enumeration as stage 1's
`pk_cyc.c`, which `src/check_enum.py` validated by brute force. Aggregation script: `src/agg_cycexh.py`.
The only extra prototypes it declares are `strstr` and `GetProcessTimes`.

## 1. Validation of the plain complete count (`count v k`)
The count is deterministic and does no symmetry reduction. It counts each unordered set of p pairwise disjoint distinct
masks exactly once, using a lowest-uncovered-distance DFS. The same run also checks that the mask set is closed under the
multipliers. It then recounts through the multiplier reduction: summing orbit size × completions over the canonical masks
of each parity type must reproduce the plain count's per-type member tally (for odd v, p × families).

| (v,k) | masks | perfect families (this program) | other implementation | multiplier closure | reduced recount |
|---|---|---|---|---|---|
| (26,4) | 93 | 1 | 1 (93 masks) | 0 failures | MATCH (types 0/3/4: 0/2/0) |
| (42,5) | 1661 | 0 | 0 (1661 masks) | 0 failures | MATCH |
| (50,4) | 1410 | 420 | 420 (1410 masks) | 0 failures | MATCH (types 0/3/4: 180/960/540, sum 1680 = 4·420) |
| (41,5) | 2024 | 2 | – | 0 failures | MATCH (4 = 2·2) |
| (61,5) | 19866 | 52 | – | 0 failures | MATCH (156 = 3·52) |

All three reference values match exactly. The (41,5) count agrees with stage 1, whose random search found exactly these
2 families. Log: `logs/pk_cycexh_validate.log`.

## 2. (122,6) reduction and its machine checks (`v122test 6 12 1`, log `logs/pk_cycexh_v122test.log`)
* Masks: 5,276,632, from 5,277,452 classes. The type counts (number of odd distances) are
  **N0 = 41,006, N5 = 913,836, N8 = 2,646,930, N9 = 1,674,860**, and no other type occurs.
  The parity lemma therefore forces the multiset {5,8,8,9}, with exactly one type-5 block.
* The 30 multipliers (u ∈ Z_122*, u ~ -u) were applied to all 5,276,632 masks: there were **0 failures**. Every image is
  an enumerated mask of the same type, which also cross-checks that the enumeration is complete. This took 36 CPU-s.
* Canonical type-5 first blocks (the smallest of the 30 images): **Nc = 30,462**. There are 30,461 orbits of size 30 and
  one orbit of size 6, so the orbit sum is **913,836 = N5**.
* Fast completion per first block: take one type-9 mask disjoint from the first block. Then for every type-8 mask that
  contains the lowest remaining distance, a hash lookup checks whether the rest is also a type-8 mask. A generic DFS over
  all masks (any type) was used as an independent check on the same instances:
  - 6 planted instances (a random disjoint 9/8/8 triple; complete its complement): fast = generic = 1 in all 6.
  - 12 sampled canonical first blocks: fast = generic = 0 in all 12. A random multiplier image of each block also gives 0,
    and the same n9 and n8.
* Weighted totals: (i) N5 = 913,836 (checked). (ii) the number of disjoint (type-5, type-9) pairs and (iv) the number of
  perfect families come only from the full run. So far 31 sample blocks have been done, giving a weighted pair sum of
  9,151,350 and 0 families.
* Every FAMILY found is logged, appended to `results/cyc_v122_k6.jsonl` (no such file exists yet), and the aggregator runs
  `verify/pk_verify.py cyclic` on that file.

## 3. Cost
Timed sample: `v122 0 1000` ran every 1000th canonical first block, 31 blocks spread over the whole index range.
The search took 1.16 CPU-s, i.e. **37 ms per first block**. Individual blocks took 16-62 ms; per-block times are only
resolved to the 15.6 ms timer tick, but the slice total is exact. In v122test, interleaved with the generic checks, the
fast path measured 57 ms per block, and the generic DFS 406 ms.
**Extrapolated total: 30,462 × 37 ms ≈ 1,140 CPU-s (upper estimate ≈ 1,740 CPU-s at 57 ms), i.e. 19-29 CPU-minutes.**
On top of that, each slice spends about 7 CPU-s on enumeration and canonicalisation. Peak memory is about 0.5 GB per
process. With 6 slices that is about 3-5 CPU-minutes each. Under the load of this evening, wall time can be 10-100× longer.

Note: the `v122test` validation run needed 98 s wall, more than the one-minute guideline, mostly for the closure check.
It does not need to be repeated.

## 4. Commands
Build and validate (already done):
```
cd C:\Users\User\mamser\packing
powershell -NoProfile -ExecutionPolicy Bypass -File tools\cc.ps1 src\pk_cyc_exh.c
bin\pk_cyc_exh.exe count 26 4      (also: 42 5, 50 4, 41 5, 61 5)
bin\pk_cyc_exh.exe v122test 6 12 1
```
Full run in 6 slices. Each slice is one below-normal process, so the run manager can start them in any order and
respect the process limit:
```
cd C:\Users\User\mamser\packing
bin\pk_cyc_exh.exe v122 0 6 > logs\pk_cycexh_s0of6.out
bin\pk_cyc_exh.exe v122 1 6 > logs\pk_cycexh_s1of6.out
bin\pk_cyc_exh.exe v122 2 6 > logs\pk_cycexh_s2of6.out
bin\pk_cyc_exh.exe v122 3 6 > logs\pk_cycexh_s3of6.out
bin\pk_cyc_exh.exe v122 4 6 > logs\pk_cycexh_s4of6.out
bin\pk_cyc_exh.exe v122 5 6 > logs\pk_cycexh_s5of6.out
```
Slice i handles the canonical indices j ≡ i (mod 6) and appends one `B j ...` line per first block to
`logs\pk_cycexh_s<i>of6.log`. If a slice is killed, restart it from the next index:
`bin\pk_cyc_exh.exe v122 <i> 6 <last logged j + 1>`. The aggregator prints this exact command for every incomplete slice
and ignores the duplicate lines that a restart produces.

Aggregation (requires full coverage, then prints N5 = orbit sum, the (5,9) pairs, the perfect families and the
pk_verify result):
```
python src\agg_cycexh.py 6
```
It prints `COMPLETE: ... perfect (122,6) families <n>` only if all 30,462 first blocks are present and consistent and
the orbit sum equals N5.
