# DTS stage 2: top-down exact search `pk_dtd` (short tests only)

These are short tests only. Every run was one process, under one minute of wall time, made while the CPU was held by another session (below-normal processes got roughly 5–40% of a core). All times are **process CPU seconds** (GetProcessTimes).

## Program
- `packing\src\pk_dtd.c` → `packing\bin\pk_dtd.exe`. The completeness argument is written at the top of the file.
- Branching is on the largest unsettled value D: (a) hole, (b) new ruler {0, D}, (c) inner mark at L_i − D or D. The first inner mark of a ruler may only go at L_i − D. `used` is a u128 bitset, which limits M to 127.
- One extra pruning rule, which is sound: an incomplete ruler with 2D ≤ L_i is dead.
- A second sound prune, a Hall-type count of the values still free for far distances (PK_HALL, default on), was added after the find runs below. It removes almost nothing: the node count for (3,5) at M = 48 went from 1,250,801 to 1,250,657. It is harmless.
- `find`: randomised DFS with a restart after PK_BUDGET nodes (default 1e6). It prints nodes, nodes per CPU-second, restarts, and a histogram of the smallest D reached in each restart.
- `count`: complete search. `slice i m` keeps only every m-th node (in DFS order) at depth PK_SLICED (default 6).
- `PK_HOLEP` sets the find-mode option order. The default, −1, is the specified uniform shuffle. A value p shuffles only the non-hole options and tries "hole" first with probability p/1000.
- Brute force: `packing\src\pk_dtd_brute.py`, which enumerates rulers directly with itertools and counts disjoint n-sets. Driver: `packing\src\pk_dtd_validate.py`.

## Validation
**Cross-check against the brute force.** 52 cases, **all exact matches**, run with the Hall prune both off and on. Counts are unordered sets of rulers, each ruler up to reflection.

| case | M range | counts (dtd = brute) |
|---|---|---|
| (1,3) | 4–14 | 0,0,1,4,8,17,25,40,57,81,105 |
| (1,4) | 8–14 | 0,0,0,2,9,23,44 |
| (1,5) | 14–20 | 0,0,0,4,8,28,63 |
| (2,2) | 5–12 | 0,0,3,10,25,51,96,157 |
| (2,3) | 10–20 | 0,0,0,2,8,41,132,402,843,1876,3491 |
| (3,2) | 8–15 | 0,0,12,42,124,325,730,1500 |

**Optimal values from `count`.** "0 below" is the count at M = m−1, "≥1 at" the count at M = m. Node counts are with the Hall prune off.

| (n,k) | 0 below (nodes) | ≥1 at (solutions, nodes) | result |
|---|---|---|---|
| (1,5) | M=16 (26) | M=17 (4, 87) | m = 17 ✓ |
| (1,4) | M=10 (4) | M=11 (2, 18) | m = 11 ✓ |
| (2,4) | M=21 (297) | M=22 (1, 1,554) | m = 22 ✓ |
| (3,4) | M=31 (7,766) | M=32 (4, 67,975) | m = 32 ✓ |
| (2,5) | M=32 (2,852), M=33 (13,933) | M=34 (2, 53,654) | **m(2,5) = 34**, verified |
| (3,5) | M=47 (156,854), M=48 (1,250,801) | M=49 (3, 7,657,491) | **m(3,5) = 49**, verified |
| (4,5) | M=62: incomplete, >10.5M nodes in 2.75 CPU-s | not reached | **open**: the 1-minute wall cap was hit at about 5% of a core |

All 16 solutions written at these optima pass the checker (`packing\results\dtd_validation_solutions.jsonl`, 16/16 PASS).

**Speed:** 3.5–4.8 M nodes per CPU-second in count mode on large trees, and 1.9–2.4 M/s in find mode.

**(5,5) at M = 78.** The complete-search cost grows by about 90× from (2,5)@33 (1.4e4 nodes) to (3,5)@48 (1.25e6 nodes). If that ratio grows to 90–250× per added ruler, (4,5)@63 costs about 1e8–3e8 nodes and (5,5)@78 about 1e10–8e10 nodes. At about 4e6 nodes/s that is **roughly 1–6 CPU-hours**, so it looks feasible, and sliced runs would spread it across cores. This rests on two data points; a measured (4,5)@63 would pin it down. I tried to sample one slice of (4,5)@63 (`count 4 5 63 slice 0 64`), but the run was starved: it got 0.33 CPU-s (1.05M nodes, incomplete) in a minute of wall time. The (5,5)@78 search itself has not been run.

## find, (7,5), seed 1, specified defaults (uniform order, budget 1e6, no Hall prune)
| M | result | CPU s | nodes | restarts | smallest D reached per restart |
|---|---|---|---|---|---|
| 124 | not found (wall cap) | 7.7 | 18.9M | 19 | 49–65 |
| 120 | not found (wall cap) | 25.2 | 58.7M | 59 | 48–72 |
| 118 | not found (wall cap) | 5.6 | 12.6M | 13 | 43–67 |
| 116 | not found (wall cap) | 2.2 | 4.0M | 4 | 61–63 |

I tried one ordering variant at M = 124 (PK_HOLEP=0, i.e. holes last; PK_BUDGET=1e5; Hall on). It was starved to 0.19 CPU-s: 5 restarts, 0.5M nodes, smallest D 53–62, no solution. That is too little to judge the variant.

In my early builds the CPU/wall check ran only every 2^20 nodes. Under starvation, the variant run above therefore overran its 50 s wall cap to 67.7 s. The check now runs every 2^16 nodes, and the current `bin\pk_dtd.exe` is built from the final source. Find-mode JSON output has not been through the checker yet, because no find run succeeded. It uses the same formatter as count mode, whose output passed 16/16.

**Reading.** As specified, randomised top-down DFS is weaker than the stage-1 local search at these sizes. Local search found M = 124 in 0.1 CPU-s and M = 120 in 1.0 CPU-s, while find solved nothing in 7–25 CPU-s. Each restart's dive gets stuck at D ≈ 45–65, with about 60 values still to be settled. The method's value here is as an exact engine: proving m(3,5) = 49 takes seconds. For (7,5) it is better used as a complete or sliced search, or with stronger value ordering, than as blind restarts.

## Longer runs, ready to start on "go" (one process at a time unless told otherwise)
```
cd C:\Users\User\mamser\packing\logs
$b="C:\Users\User\mamser\packing\bin\pk_dtd.exe"; $o="C:\Users\User\mamser\packing\results\dtd_n7_k5.jsonl"
# requested find runs (specified defaults; PK_HALL=0 reproduces the code used for the table above)
$env:PK_HALL="0"; $env:PK_HOLEP="-1"; $env:PK_BUDGET="1000000"
& $b find 7 5 114 1 3600 $o > dtd_find_n7_k5_M114_s1.log
& $b find 7 5 113 1 3600 $o > dtd_find_n7_k5_M113_s1.log
& $b find 7 5 112 1 3600 $o > dtd_find_n7_k5_M112_s1.log
& $b find 7 5 111 1 3600 $o > dtd_find_n7_k5_M111_s1.log
# recommended first: is find any good at all? (comparison with local search at 124/120)
& $b find 7 5 124 1 600 $o > dtd_find_n7_k5_M124_s1_long.log
& $b find 7 5 120 1 600 $o > dtd_find_n7_k5_M120_s1_long.log
# complete search to settle m(4,5) (0 solutions at 62, 63 expected; >=1 at 64), then the (5,5)@78 estimate
Remove-Item Env:PK_HALL, Env:PK_HOLEP, Env:PK_BUDGET
& $b count 4 5 62 > dtd_count_n4_k5_M62.log
& $b count 4 5 63 > dtd_count_n4_k5_M63.log
& $b count 4 5 64 > dtd_count_n4_k5_M64.log
# (5,5) at M=78, sliced (64 slices at depth 6; run slices 0..63, sum the solutions= and nodes= fields):
0..63 | ForEach-Object { & $b count 5 5 78 slice $_ 64 > "dtd_count_n5_k5_M78_slice$_.log" }
# verify anything found
python C:\Users\User\mamser\packing\verify\pk_verify.py dts C:\Users\User\mamser\packing\results\dtd_n7_k5.jsonl
```
