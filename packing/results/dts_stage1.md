# DTS stage 1, (n,k) = (7,5): PARTIAL results

**Status: partial.** At about 21:34 the coordinator stopped all runs (the machine is shared by three sessions and below-normal jobs were nearly stalled). The data below come from runs that finished, or that hit a wall-clock cap, before that point. None of the planned M = 114, 113, 112 or 111 runs were made. (8,5) was dropped by the coordinator.

## Program
`packing\src\pk_dts.c` → `packing\bin\pk_dts.exe n k M seed cpu_seconds [out.jsonl]`

- **Search.** This is the specified method. Each step it picks a random conflicting difference, evaluates moving either non-zero endpoint mark to every free position in 1..M (O(k) delta from cnt[]), and takes the best non-tabu move. Tabu means ruler r may not return a mark to the position it just left for 10 + rand(0..10) steps. There is aspiration on run-best, ties are broken at random, and 2% of steps are random-walk moves. After 200k steps without improving the run-best cost it restarts from a fresh random state. Knobs (env): PK_T0, PK_T1, PK_WP, PK_STALL, PK_REP. **No tuning was done**: there was no CPU to do it with.
- **Exact repair** at cost ≤ 3. It tries every ruler pair whose removal leaves the other 5 rulers conflict-free; this includes the pair the spec names. For each pair it builds the free set, runs a DFS over all rulers that fit (first gap < last gap), and looks for a disjoint pair of u64[4] masks.
- **Clock.** The time limit and the reported `seconds` are **process CPU seconds** (kernel32 GetProcessTimes), as the coordinator asked. Wall time is reported separately, and env PK_WALL is a wall-clock safety cap. Wall times here measure other people's load (one run got 0.6 CPU-s in 130 s), so they are not used.
- **Output.** The program stops at the first solution. It appends JSON with rulers reflected to first gap < last gap and sorted by length, plus `seed`, `seconds` (CPU), `moves` (applied moves), `evals`, `wall_seconds`. At exit it always prints a `summary` line: moves, moves/s, evals/s, best cost, restarts, repair calls/attempts/successes.
- **Determinism.** A run is fully determined by its seed. M=120 seed 1 reproduced 118,734 moves exactly in two separate runs. A run that was cut short can therefore be continued by rerunning it with the same seed and a larger limit.
- **Throughput** per CPU-second: 0.1–0.13 M moves/s and 19–26 M move evaluations/s at M ≤ 120. The figure is lower at M = 122–124 because repair calls dominate there.

## Measurements (all CPU seconds; moves = applied moves)

| M | solved/runs | moves to 1st solution (per seed) | CPU s to 1st solution | censored runs (CPU s, moves, best cost) | est. mean moves = all moves / successes | repair calls / pair attempts / successes |
|---|---|---|---|---|---|---|
| 124 | 2/2 | s1 4,747; s2 9,141 (median 6,944) | 0.11, 0.22 | – | 6.9e3 | 181 / 538 / 2 |
| 122 | 1/1 | s1 132,249 | 1.83 | – | 1.3e5 | 688 / 2,278 / 1 |
| 120 | 1/3 | s1 118,734 | 0.97 | s2 11.3 s, 1,241,856, best 1; s3 0.9 s, 89,344, best 2 | 1.45e6 | 1,698 / 5,019 / 1 |
| 118 | 0/2 | – | – | s1 15.4 s, 1,995,264, best 2; s2 33.9 s, 4,541,184, best 2 | > 6.5e6 | 1,373 / 3,871 / 0 |
| 116 | 0/1 | – | – | s1 8.6 s, 873,472, best 3 | > 8.7e5 | 20 / 55 / 0 |
| 114, 113, 112, 111 | not run | | | | | |

M = 124, 122 and 118 are not on the requested list. I added them because no requested level below 120 produced a success, and a slope needs successes. All censored runs above stopped at the driver's wall-clock share, not at their 60 CPU-s limit. Runs killed during driver restarts are in `logs\*_aborted.log` and are excluded from the table: the 120 s1–s3 runs of the first 3-process batch, 116 s2 and 118 s3.

**Every solution found came from the exact repair, not from the tabu search reaching cost 0 (4 of 4).** At M ≤ 120, though, a repair attempt finds on average only about 2 fitting rulers (9,863 rulers over 4,393 attempts at M=120 s2), and those are essentially the two removed rulers themselves. With a 2-ruler removal the free set is only about 15 + (M − 105) differences larger than the 30 it must hold, so the repair neighbourhood is tiny near the record.

## Reading of the trend (honest, very noisy)
Fitting ln(est. mean moves) at M = 124, 122, 120 (8.8, 11.8, 14.2) gives about **1.3 per unit of scope, a factor of about 3.8× per unit**. The step-by-step factors were 4.4× (124→122) and 3.3× (122→120). Each level has only 1–2 successes, so each estimate is uncertain by a factor of several. The censored runs at 118 (> 6.5e6 moves, against the 2e7 predicted) and 116 do not contradict the fit.

Extrapolating from M = 120 (1.45e6 moves) at 3.3–3.8× per unit:
- **M = 112** (equal to the record): about 1e10–6e10 moves, or 1e5–6e5 CPU-s at about 1.1e5 moves/s. That is roughly 25–160 CPU-hours.
- **M = 111** (new record): about 5e10–2.4e11 moves, or 4e5–2e6 CPU-s. That is roughly **120–600 CPU-hours**, and probably more, because these curves usually steepen near the optimum.

So this search, as it stands, will not reach 112 or 111 on this laptop. Getting there needs a gain of 3–4 orders of magnitude, from the algorithm rather than from tuning. One obvious candidate is a much larger exact repair, such as removing 3 rulers and finding a disjoint triple, or an exhaustive completion from good partial states. This is a suggestion for stage 2 and has not been tested.

## Verification
- `python C:\Users\User\mamser\packing\verify\pk_verify.py dts C:\Users\User\mamser\packing\results\dts_n7_k5.jsonl` → **4/4 PASS**: scope 120 (s1), 124 (s1, s2), 122 (s1). A separate check confirmed that the claimed scope equals the maximum mark, that every ruler has first gap < last gap, and that the rulers are sorted by length.
- Published incumbents: the entries of `packing\lit\dts_incumbents.json` were copied unchanged into `packing\logs\dts_incumbents_extracted.jsonl`, because the checker reads one object per line. Running the checker on them gives **10/10 PASS**. That includes (7,5) scope 112, which has 7 unused differences: 74, 76, 77, 78, 84, 85, 96. It also includes (8,5) scope 128.

## Files
- Source: `packing\src\pk_dts.c`, driver `packing\src\pk_dts_run.py`, table `packing\src\pk_dts_table.py`
- Solutions: `packing\results\dts_n7_k5.jsonl`
- Per-run logs: `packing\logs\dts_n7_k5_M{M}_s{seed}.log` (the last `summary` line is the record), driver log `packing\logs\dts_stage1_driver.log`

## Remaining commands (ready to run, one process at a time)
Build (only if the source changed):
```
powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\User\mamser\packing\tools\cc.ps1 C:\Users\User\mamser\packing\src\pk_dts.c
```
Remaining coordinator list, all at once through the driver. It runs one process at a time; END/START are HH:MM wall deadlines (set END to the end of this session's compute turn and START a few minutes before it), and the driver shares the remaining wall time among the jobs in proportion to their CPU limits:
```
cd C:\Users\User\mamser\packing\logs
python C:\Users\User\mamser\packing\src\pk_dts_run.py END START 7,5,116,1-3,60 7,5,114,3,60 7,5,113,3,60 7,5,112,2,300 7,5,111,1,100000,300
```
Rerunning 116 s1 with the same seed continues the cut-short run, because it replays the same 873k moves first. Optional extra runs to firm up the slope, which reruns the cut-short runs to their full 60 CPU-s:
```
python C:\Users\User\mamser\packing\src\pk_dts_run.py END START 7,5,120,2-5,60 7,5,118,1-3,60 7,5,122,2-3,60
```
Equivalent single runs, in PowerShell:
```
$o="C:\Users\User\mamser\packing\results\dts_n7_k5.jsonl"; $b="C:\Users\User\mamser\packing\bin\pk_dts.exe"; $l="C:\Users\User\mamser\packing\logs"
& $b 7 5 116 1 60 $o > $l\dts_n7_k5_M116_s1.log
& $b 7 5 116 2 60 $o > $l\dts_n7_k5_M116_s2.log
& $b 7 5 116 3 60 $o > $l\dts_n7_k5_M116_s3.log
& $b 7 5 114 1 60 $o > $l\dts_n7_k5_M114_s1.log
& $b 7 5 114 2 60 $o > $l\dts_n7_k5_M114_s2.log
& $b 7 5 114 3 60 $o > $l\dts_n7_k5_M114_s3.log
& $b 7 5 113 1 60 $o > $l\dts_n7_k5_M113_s1.log
& $b 7 5 113 2 60 $o > $l\dts_n7_k5_M113_s2.log
& $b 7 5 113 3 60 $o > $l\dts_n7_k5_M113_s3.log
& $b 7 5 112 1 300 $o > $l\dts_n7_k5_M112_s1.log
& $b 7 5 112 2 300 $o > $l\dts_n7_k5_M112_s2.log
& $b 7 5 111 1 <remaining CPU seconds> $o > $l\dts_n7_k5_M111_s1.log
```
Afterwards:
```
python C:\Users\User\mamser\packing\src\pk_dts_table.py
python C:\Users\User\mamser\packing\verify\pk_verify.py dts C:\Users\User\mamser\packing\results\dts_n7_k5.jsonl
```
