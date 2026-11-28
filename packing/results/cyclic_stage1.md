# Cyclic difference packings: stage 1 (pk_cyc)

Date 2026-11-26, Windows laptop with 4 cores / 8 threads, shared by three sessions. pk_cyc runs below normal priority,
so wall-clock time measures the machine load, not the program. **CPU seconds and node counts are the numbers to use.**
At 21:15-21:25 a run got about 0.3-1 % of one CPU (enumerating (141,5) took 139 s wall for 0.94 s CPU). Later the share rose to 20-60 %.

## Program
`src/pk_cyc.c` does what the brief describes: it enumerates every base block, keeping one per translation/reflection
class (the wrap gap is the largest gap and the first gap is smaller than the last listed gap), and drops duplicate masks.
The search is a randomised DFS on the lowest uncovered distance, with per-level filtered candidate lists, a restart every
2,000,000 nodes and a shuffle inside each lowest-bit group. It stops at the time/CPU limit or after 20 distinct witnesses.
It differs from the brief in these ways:
* The "d unused" option goes at a random position among a node's options, not always last. Without this, a restart
  could never try declaring distance 1 unused.
* After each witness the run restarts with a new shuffle instead of continuing the DFS, so that the 20 witnesses are
  more varied.
* Usage `pk_cyc.exe v k seed seconds [out.jsonl [cpu_seconds]]`. The wall limit `seconds` counts from program start, but
  the search always gets at least seconds/5. The optional 6th argument is a CPU-seconds limit for the search phase.
  Every target run used a 300 CPU-s cap, except the (122,5) calibration, which used 120.
* `seconds` in the JSON lines is wall-clock search time (after the enumeration). On this machine it means little.
* `q <= 127` is allowed (the mask is 128 bits), which is needed for (167,5) with q = 83.
* `seconds = 0` enumerates only. With a jsonl file argument it also checks that every listed block's canonical gap form
  is an enumerated class and that its mask is an enumerated mask.
* At exit with no witness it prints the first deepest partial packing it found and that packing's uncovered distances
  (diagnostics only).
* Extra prototypes declared in pk_cyc.c (not in pk.h): `strstr` (ucrt) and `GetProcessTimes` (kernel32).

Enumeration self-check (`src/check_enum.py`, brute force with explicit orbit canonicalisation over all 2v maps x -> ±x+t):
class counts (13,4)=2, (21,5)=1, (41,5)=2024, (31,6)=5, (61,5)=19866. All equal pk_cyc's counts. Every orbit has size 2v,
and for v <= 41 the total number of valid k-subsets equals classes·2v. The (61,5) literature control was found by the
check mode. The other literature controls passed `verify/pk_verify.py` (16/16), but they were not run through check mode
(that would have needed CPU time that went to the target runs).

## Results

| (v,k) | p | s | classes | masks | enum wall / cpu s | witnesses | first witness: search wall s / cpu s | search wall s / cpu s | nodes | nodes/s wall | nodes/cpu-s | restarts | max-blocks histogram (blocks:restarts) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| (41,5) | 2 | 0 | 2024 | 2024 | 0.000 / 0.000 | 2 | 0.02 / 0.00 | 64.12 / 0.92 | 301822 | 4707 | 327400 | 921 | 2:921 |
| (61,5) | 3 | 0 | 19866 | 19866 | 0.016 / 0.016 | 20 | 0.03 / 0.03 | 6.06 / 0.17 | 125854 | 20761 | 732241 | 27 | 3:27 |
| (143,5) | 7 | 1 | 1155545 | 1155545 | 61.281 / 1.062 | 20 | 0.08 / 0.08 | 123.45 / 6.36 | 20071752 | 162586 | 3156246 | 24 | 6:4 7:20 |
| (144,5) | 7 | 1 | 1109610 | 1109580 | 148.406 / 1.031 | 20 | 1.97 / 0.77 | 44.64 / 9.27 | 27500477 | 616036 | 2968011 | 27 | 6:7 7:20 |
| (146,5) | 7 | 2 | 1174824 | 1174824 | 1.141 / 0.953 | 20 | 0.08 / 0.09 | 2.08 / 1.61 | 4871440 | 2344293 | 3026914 | 20 | 7:20 |
| (167,5) | 8 | 3 | 2287895 | 2287895 | 23.187 / 2.094 | 20 | 0.08 / 0.09 | 51.95 / 1.84 | 6314048 | 121534 | 3424568 | 21 | 7:1 8:20 |
| (123,6) | 4 | 1 | 6471912 | 6471072 | 15.234 / 6.688 | 1 | 103.30 / 4.17 | 1254.80 / 274.36 | 44009472 | 35073 | 160408 | 23 | 3:22 4:1 |
| (124,6) | 4 | 1 | 5916429 | 5915570 | 16.500 / 5.344 | 4 | 105.53 / 47.08 | 1209.48 / 288.52 | 47232000 | 39051 | 163707 | 26 | 3:22 4:4 |
| (122,5) calibration | 6 | 0 | 517116 | 517116 | 87.016 / 0.422 | 17 | 0.05 / 0.02 | 338.41 / 4.08 | 7399424 | 21866 | 1814418 | 18 | 5:1 6:17 |
| **(162,5)** | 8 | 0 | 1875456 | 1875420 | 340.844 / 1.422 | **17** | 219.88 / 13.30 | 773.42 / 105.80 | 213894144 | 276556 | 2021743 | 115 | 7:98 8:17 |
| (122,6) | 4 | 0 | 5277452 | 5276632 | 895.860 / 4.906 | 0 | - | 617.00 / 95.67 | 6074368 | 9845 | 63492 | 4 | 3:4 |

The (41,5) and (61,5) rows come from an earlier build, in which "first witness cpu" is total process CPU.
Not run: (141,5), because its first attempt ran out of wall time while enumerating and the coordinator then dropped
sanity runs. (126,6) was dropped from the targets because the literature already has a code for it, and (167,5) was added.
None of the wall-clock limits reached the 300 CPU-s cap. All runs ended at the wall limit or after 20 witnesses.

Even-v parity types (number of odd distances in a mask: number of masks):
(144,5) 0:40098 4:342696 6:726786; (146,5) 0:49896 4:374976 6:749952; (162,5) 0:83952 4:598104 6:1193364;
(124,6) 0:32614 5:906276 8:2993160 9:1983520; (122,6) 0:41006 5:913836 8:2646930 9:1674860.
The two (162,5) witnesses checked first have per-block odd counts [0,4,6,6,6,6,6,6] and [4,4,4,4,6,6,6,6]. These are
the two possible solutions of the parity count for 40 odd distances in 8 blocks.

Nodes = DFS calls (a block placement or a "d unused" declaration). Node rates are lower for k = 6 and for larger mask
sets because each placement near the root filters millions of masks (for k = 6 about 6·10^6 masks of 16 bytes).
Every witness line in `results/cyc_v<v>_k<k>.jsonl` passed both `verify/pk_verify.py cyclic` and `src/check_witness.py`.

**What the failures look like.** The only target without a witness is (122,6), and it got just 96 CPU-s, which was 4
restarts at 63k nodes/CPU-s. All 4 restarts reached 3 of 4 blocks. The first 3-block state it found left 15 distances
uncovered, 5 of them odd: {4,8,12,13,18,22,25,26,32,34,37,45,48,49,58}. With s = 0 the fourth block has to match the
remaining 15 distances exactly. That is the same last-block bottleneck seen in (123,6) and (124,6). In those two runs,
22 of 23 and 22 of 26 restarts also stopped at 3/4, and a witness cost about 70-270 CPU-s, so 96 CPU-s on (122,6) says
nothing yet about existence. In the k = 5 runs, failed restarts always reached p-1 blocks: (143,5) 4 times at 6/7, (144,5)
7 at 6/7, (167,5) 1 at 7/8, (122,5) 1 at 5/6, (162,5) 98 at 7/8. One witness costs about 0.05-0.5 CPU-s at s >= 1, about
0.25 CPU-s for (122,5), and about 6 CPU-s for the perfect (162,5) (17 witnesses in 106 CPU-s, first at 13.3 CPU-s).
Unrequested consistency check, from testing the diagnostics: a 0.3 CPU-s run on (62,5) searched the whole tree with no
witness. That fits the v = 2 mod 4 parity rule, since (62-2)/4 = 15 is odd.

## Reproduce
```
powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\User\mamser\packing\tools\cc.ps1 C:\Users\User\mamser\packing\src\pk_cyc.c
python C:\Users\User\mamser\packing\src\check_enum.py
cd C:\Users\User\mamser\packing
bin\pk_cyc.exe 143 5 11 900 results\cyc_v143_k5.jsonl 300      (seeds: 143:11 144:12 146:13 167:14 123,6:15 124,6:16 162:17 122,6:18 122,5:19; 41:1 61:2)
python verify\pk_verify.py cyclic results\cyc_v143_k5.jsonl
```
A run with the same seed repeats the same restart sequence, but a time or CPU cutoff lands at a different place.
`src/run_slot.ps1` is the queue driver that was used. The (143..167, k=5) and (123,6), (124,6) runs used
`bin/pk_cyc_build1.exe`, which has the same search but lacks the deepest-partial printout that the current `bin/pk_cyc.exe` adds.
