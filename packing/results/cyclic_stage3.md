# Cyclic difference packings, stage 3: preparation for (A) wider tables and (B) perfect-type cases

Everything below was prepared and checked with short tests only (one process at a time). No long run has been started.
The run manager can use the commands at the end without changing any code.

## 1. pk_cyc changes (`src/pk_cyc.c`)
* **v limit.** v <= 257, because q = (v-1)/2 <= 128 distances must fit the 128-bit mask. Larger v is refused with a clear
  message (tested: `pk_cyc.exe 258 5 ...` prints "v=258 too large ... (need v <= 257)" and exits with 1).
* **Points.** Points are stored as bytes. This is enough for v <= 257: in the canonical form the wrap gap is the largest
  gap, so every point is at most v - v/k. k can be up to 16.
* **New arguments.** Usage: `pk_cyc.exe v k seed seconds [out.jsonl|- [cpu_seconds [max_witnesses]]]`.
  - `max_witnesses = 1` stops at the first witness. Tested on (143,5): it stopped after 1 witness at 0.20 search CPU-s,
    and the witness passes pk_verify.
  - `-` means no output file.
* **CPU limit as the stopping rule.** It works: on (142,5), which parity rules out, a 1 CPU-s limit stopped the search at
  1.02 CPU-s. The limit covers the search only; the enumeration CPU time comes on top. Use a huge wall limit, e.g. 1e9.
* **Memory.**
  - The enumeration now runs twice: the first pass counts the classes, the second fills an array of exactly that size.
  - Duplicate masks are removed in place, and the masks are then packed into the same array.
  - Per-level candidate lists start small and grow only as needed.
  - The peak, in pagefile-backed MB, is printed as `peak_MB`.
  - Measured: (143,5) 65 MB for 1.16 M classes; (122,6) 283 MB for 5.28 M classes (with the earlier list allocation;
    the current one allocates less).
* **Estimate mode.** `pk_cyc.exe est v k stride [offset]` enumerates a pseudo-random 1/stride of the pairs (a1, a2) and
  extrapolates the class count, the enumeration CPU time (two passes plus sort), the nodes and the memory.
  Accuracy check: (144,5) estimate 1.126 M vs actual 1.110 M; (122,6) estimates 5.12 M and 5.11 M vs actual 5.28 M.
  So the error is within about 3 %.
* **Regression.** `check_enum.py` still passes on (13,4), (21,5) and (31,6). The class counts for (41,5), (61,5) and
  (26,4) are unchanged.

## 2. Batch driver `src/pk_cyc_table.py`
Usage: `python src\pk_cyc_table.py k v_from v_to cpu_limit nproc outdir [--seed S] [--retry-notfound]`.

For each v it runs pk_cyc with the given CPU limit, stopping at the first witness. It verifies the witness with
`verify\pk_verify.py`, appends one record to `<outdir>\table_k<k>.jsonl` and rewrites `<outdir>\table_k<k>.md`.

Each record holds: v, J, s, found, verified, CPU s to first witness, search and enumeration CPU, nodes, classes, masks,
unused distances, blocks, deepest number of blocks reached, peak MB, seed, CPU limit and log path.

How it behaves:
* **Resumable.** v values that already have a record are skipped. `--retry-notfound` reruns "not found" records with a
  larger limit.
* **Safe to kill.** A record is written only after a run has finished and been checked. Every run's files carry a fresh
  run id. The children sit in a kill-on-close job object, so they die with the driver.
* **Wording.** A failed run is reported only as "not found within N CPU-s".

## 3. Estimates (systematic samples; `logs/pk_cyc_est.log`)
| (v,k) | est. classes ≈ masks | est. enumeration CPU s | est. peak memory |
|---|---|---|---|
| (200,5) | 4.8 M | 4 | 0.28 GB |
| (256,5) | 13.6 M | 10 | 0.74 GB |
| (152,6) | 20.6 M | 20 | 0.94 GB |
| (160,6) | 28.2 M | 30 | 1.28 GB |
| (170,6) | 39.4 M | 46 | 1.77 GB |
| (182,6) | 59.1 M | 63 | 2.6-3.0 GB |
| (128,7) | 38-45 M (two offsets) | 70-75 | 1.7-2.0 GB |
| (114,8) | 17.0 M (7.1e7 nodes) | 51 (two-pass) | 0.8 GB |
| (146,9) | 269 M (1.6e9 nodes) | 1,740 (two-pass) | 13 GB if stored, so it is not stored (streaming mode, §4) |
| (182,10) | 8.0e9 (5.1e10 nodes) | about 67,000 (two-pass); about 34,000 single-pass | streaming only |

* **Memory per class.** About 46-56 bytes for k = 6 and about 55 for k = 5.
* **Largest k = 6 v under 3 GB.** About v = 180 (estimated 2.6-2.8 GB). v = 182 is borderline; check `peak_MB` in the
  first record.
* **Suggested per-v CPU limits.**
  - k = 5: 300 CPU-s. All stage-1 k = 5 witnesses took at most 13 CPU-s, the perfect (162,5) included.
  - k = 6: 1200 CPU-s. (123,6) and (124,6) needed 4-47 CPU-s, and larger mask sets slow every node.

## 4. Perfect-type cases (B)
### Parity check (`src/parity_types.py`)
The script lists every parity-admissible multiset of block types. For 4 | v it also checks a 2-adic refinement: for each
2-adic valuation class j < t (where v = 2^t·m), the blocks must exactly cover the distances in that class.

Validation of the refinement:
* It rules out (92,6), matching the known nonexistence.
* Small cases agree with complete counts. (8,3), (32,3) and (56,3) are admissible and have 1, 121 and 405,960 families.
  (20,3), (44,3), (62,5) and (86,7) are ruled out and have 0.

| target | q, blocks | odd distances | admissible type multisets | verdict |
|---|---|---|---|---|
| (114,8) | 56, 2 | 28 | {12,16} only (matches your arithmetic) | admissible |
| (146,9) | 72, 2 | 36 | {18,18} only (matches) | admissible |
| (128,7) | 63, 3 | 32 | {10,10,12} only (matches); the 2-adic refinement (v = 2^7) is also feasible | admissible |
| (152,6) | 75, 5 | 38 | {5,8,8,8,9} only; the refinement (v = 8·19) is feasible | admissible |
| (182,6) | 90, 6 | 45 | {0,9,9,9,9,9}, {5,5,8,9,9,9}, {5,8,8,8,8,8} | admissible |
| (242,5) | 120, 12 | 60 | {0,0,6^10}, {0,4^3,6^8}, {4^6,6^6} | admissible |
| (182,10) | 90, 2 | 45 | {21,24} only | admissible (estimate only) |
| (86,7) | 42, 2 | 21 | none, because the types are even and 21 is odd (matches) | **ruled out** |
| (202,5) | 100, 10 | 50 | {0,4,4,6^7}, {4^5,6^5} | dropped: already covered by a known family |

### Complete searches (`bin/pk_cyc_exh.exe`)
Every complete search prints the number of masks (or classes) per parity type, the number of families and the CPU seconds.
Every family found is appended to `results\cyc_v<v>_k<k>.jsonl`, and the aggregators run pk_verify on that file.

* **`count v k`.** Handles k up to 16. The last block is now found by a hash lookup of the complement, so p = 2 cases
  cost O(masks).
  - Re-validated after the change: (26,4) = 1, (42,5) = 0, (50,4) = 420, (41,5) = 2, (61,5) = 52.
  - For (114,8) it needs about 2.5 GB (masks, lists and a 128-bit hash). The `two` mode below is preferred.
* **`two v k i m` (p = 2, streaming, no mask storage).**
  - How it works: it enumerates the classes in slice i of m. Slices are a pseudo-random split of the pairs (a1, a2). For
    every mask that contains distance 1 and whose complement has an admissible parity type, it runs a small backtracking
    search (canonical gap form only) to test whether the complement is realised by some k-set.
  - A killed slice is simply rerun. Aggregate with `python src\agg_two.py v k m`.
  - Cross-checked against `count` on (26,4) = 1, (41,5) = 2, (42,5) = 0, (61,6) = 0, (62,6) = 0, (85,7) = 0 and (86,7) = 0.
  - Note: it reports classes per type rather than distinct masks; duplicate masks are rare (about 0.02 %).
* **`pair v k A B i m` and `pairtest v k A B nplant nsample seed` (p = 3, unique-type first block).**
  - How it works: the type-A block is taken canonical under the multipliers. The canonical order puts first the image
    whose lowest missing distance is largest. Then it searches all pairs of type-B masks that exactly cover the rest:
    it scans only the masks containing the lowest remaining distance and looks the complement up in a hash.
  - Validated on (92,6) with types {5,9,9}:
    - type closure: 0 failures;
    - orbit sum: 106,612 = N5;
    - 4 planted instances: fast search and brute force both give 1;
    - 6 sampled first blocks and their images: 0 = 0;
    - the complete run over all 4,846 canonical first blocks gives **0 families**, as known. It took 0.5 CPU-s.
  - Aggregate with `python src\agg_cycexh.py m --prefix pk_cycexh_v128k7`.
* **(128,7) in pair mode, not run here** because one run is over a minute.
  - Expected size: about 41 M masks, of which about 22 M are type 12, giving about 700 k canonical first blocks.
  - Memory: about 1.8 GB.
  - Setup: about 2 CPU-min.
  - Search: an estimated 2-4 ms per first block, so roughly 0.5-1 CPU-h in total.
  - Run `pairtest` first as a check; it takes about 3 CPU-min.

### Timed samples for the two-block cases (`logs/pk_cycexh_two_samples.log`)
* **Faster realisation check.** It now searches only the canonical gap form. That made (85,7) 3.8× faster
  (157.6 → 41.8 CPU-s), and all seven cross-check counts stayed the same.
* **(114,8)**, slice 0 of 64:
  - 265,447 classes (× 64 = 17.0 M, as estimated); classes per type 7:861, 12:55,795, 15:135,839, 16:72,952.
  - 54,245 complement tests, 3.9e7 realisation nodes, 16.8 CPU-s.
  - **Full complete search: about 1,100 CPU-s (18 CPU-min).**
* **(146,9) and (182,10)**: slice 0 of 4096 or 65536 was empty. These k have only a few hundred canonical (a1, a2) pairs,
  so use m = 64 slices; the slices will be uneven.
  - (146,9) extrapolation: 269 M classes, about 870 CPU-s single-pass enumeration, and about 5e7 complement tests at
    roughly 1e3-1e4 nodes each. That gives **about 1-5 CPU-h** in total; measure on the first slices.
  - (182,10): 8e9 classes and about 34,000 CPU-s of enumeration alone. With the tests, roughly 50-100 CPU-h.
    **Estimate only.**
* **Table driver test.** k = 5, v = 142..144, 5 CPU-s limit:
  - 142: "not found within 5 CPU-s" (correct; parity rules it out).
  - 143 and 144: found and pk_verify PASS.
  - A second call skipped all three values (resume works).
  - The test folder was deleted afterwards.

## 5. Commands (run from C:\Users\User\mamser\packing; at most 2 pk processes at once unless the manager allows more)
### A: tables (cheapest first)
```
python src\pk_cyc_table.py 5 182 257 300 2 results\ext
python src\pk_cyc_table.py 6 152 180 1200 2 results\ext
python src\pk_cyc_table.py 6 181 186 1200 1 results\ext        (memory 2.7-3 GB each: one process only; check peak_MB)
python src\pk_cyc_table.py 6 152 186 3600 2 results\ext --retry-notfound     (optional second pass)
```
### B: perfect-type (cheapest first; the two-block complete searches first)
```
REM (114,8) complete, p = 2: 16 slices of about 70 CPU-s, then aggregate
for /L %i in (0,1,15) do bin\pk_cyc_exh.exe two 114 8 %i 16
python src\agg_two.py 114 8 16
REM (146,9) complete, p = 2: 64 (uneven) slices, about 1-5 CPU-h in total, then aggregate
for /L %i in (0,1,63) do bin\pk_cyc_exh.exe two 146 9 %i 64
python src\agg_two.py 146 9 64
REM (128,7) complete, unique type-12 first block: check, 6 slices, aggregate
bin\pk_cyc_exh.exe pairtest 128 7 12 10 4 8 1
for /L %i in (0,1,5) do bin\pk_cyc_exh.exe pair 128 7 12 10 %i 6
python src\agg_cycexh.py 6 --prefix pk_cycexh_v128k7
REM random searches (pk_cyc), first witness or CPU limit, distinct seeds, one file per seed
bin\pk_cyc.exe 152 6 301 1000000000 results\cyc_v152_k6_s301.jsonl 7200 1
bin\pk_cyc.exe 152 6 302 1000000000 results\cyc_v152_k6_s302.jsonl 7200 1
bin\pk_cyc.exe 242 5 401 1000000000 results\cyc_v242_k5_s401.jsonl 7200 1
bin\pk_cyc.exe 242 5 402 1000000000 results\cyc_v242_k5_s402.jsonl 7200 1
bin\pk_cyc.exe 182 6 501 1000000000 results\cyc_v182_k6_s501.jsonl 7200 1   (2.6-3 GB: one at a time)
python verify\pk_verify.py cyclic <each witness file>
REM (182,10): estimate only, about 9-19 CPU-h of enumeration alone with `two`; not scheduled
```
In a .bat file, write `%%i` instead of `%i`. Several slice loops can run as separate processes, e.g. even and odd slices.
