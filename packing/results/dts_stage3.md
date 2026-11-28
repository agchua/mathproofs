# DTS stage 3: complete repair around a known solution (`pk_dtd repair`)

**Status:** the repair mode and its driver are validated with short runs only. The real experiment, the record at M = 111, has **not** been run.

## Programs
- `packing\bin\pk_dtd.exe repair n k M <fixed.json> r [count|first]`, built from `packing\src\pk_dtd.c`.
  - It reads the fixed rulers from `{"rulers":[[...],...]}`, marks their differences as used, and runs the complete top-down search for r new rulers (n = fixed + r) with scope ≤ M and holes = M − n·k(k+1)/2.
  - A fixed ruler longer than M makes the choice infeasible. It is reported as `infeasible=1` and gets 0 nodes.
  - It prints `summary repair ... completions= nodes= complete= seconds=` (CPU seconds). The first 3 completed sets also go to stdout as `SOLUTION` lines, and every completed set is written to PK_OUT as a normal solution line.
  - Limits come from the environment: PK_CPU (CPU seconds) and PK_WALL (wall seconds).
  - The completeness argument is unchanged, because the fixed differences are just pre-settled values (see the header of `pk_dtd.c`).
- `packing\src\pk_dtd_repair_all.py SOLFILE n k M r --out RESULTS.jsonl [--cpu 60] [--start i] [--stop j] [--procs P] [--mode count|first] [--skip-done] [--solutions FILE] [--wall S]`
  - It loops over `itertools.combinations(range(n), r)` in order and writes one JSON line per choice: removed indices and rulers, completions, nodes, cpu, complete, infeasible.
  - Resume with `--start <index>` or `--skip-done`.
  - SOLFILE may be a .jsonl, a single solution .json, or `lit\dts_incumbents.json`; the first entry with matching n,k is used.

## Validation (short runs, one process at a time)
| test | choices | result |
|---|---|---|
| (7,5) own scope-120 solution (`results\dts_n7_k5.jsonl` line 1), M = 120, r = 1 | 7 | completions = 1 for all 7 (exactly the removed ruler), ≤ 518 nodes each |
| same, r = 2 | 21 | completions = 1 for all 21, ≤ 56,690 nodes and 0.016 CPU-s each, all complete |
| (2,5) at M = 34, r = 1, both known optimal solutions | 4 | completions = 1 each, which matches the 2 known solutions (they share no ruler) |
| cost probe, (7,5) M = 120, r = 3, choice 0 | 1 | 1 completion (the original), 10.5M nodes, 2.6 CPU-s, complete |
| cost probe, (7,5) M = 120, r = 4, choice 0 | 1 | **incomplete** at the wall cap: 28.4 CPU-s, 82.9M nodes |

All 32 written completions pass `pk_verify.py dts` (`logs\dtd_repair_val_solutions.jsonl`). The per-choice results are in `logs\dtd_repair_val_*.jsonl`.

**Cost expectations at M = 111.**
- There are only 6 holes, against 15 at M = 120, so the trees should be much smaller than in the probes above. Expect r = 2 and r = 3 choices to finish within seconds.
- r = 4 may hit the 60 s per-choice limit. That would show up as `complete = 0`, and a choice like that proves nothing.
- The record's length-112 ruler `[0,11,58,75,98,112]` (index 0 in the file) must be among the removed rulers at M = 111. Choices that keep it are infeasible and cost nothing.
- Feasible choices: r = 2: 6 of 21; r = 3: 15 of 35; r = 4: 20 of 35.

## Commands for the real experiment (do not start before "go"; at most 2 processes)
```
cd C:\Users\User\mamser\packing\logs
$d="C:\Users\User\mamser\packing\src\pk_dtd_repair_all.py"; $rec="C:\Users\User\mamser\packing\lit\dts_incumbents.json"
$sol="C:\Users\User\mamser\packing\results\dtd_repair_rec111_solutions.jsonl"
python $d $rec 7 5 111 2 --cpu 60 --procs 2 --mode count --out C:\Users\User\mamser\packing\results\dtd_repair_rec111_r2.jsonl --solutions $sol
python $d $rec 7 5 111 3 --cpu 60 --procs 2 --mode count --out C:\Users\User\mamser\packing\results\dtd_repair_rec111_r3.jsonl --solutions $sol
python $d $rec 7 5 111 4 --cpu 60 --procs 2 --mode count --out C:\Users\User\mamser\packing\results\dtd_repair_rec111_r4.jsonl --solutions $sol
# resume after an interruption: add --skip-done (or --start <next choice index>) to the same command
```
Reading the output:
- Any line with `"completions" >= 1` is a set of 7 rulers with scope ≤ 111, which would be **a new record**.
- `complete = 1, completions = 0` proves that no completion exists for that choice of kept rulers.
- `complete = 0` means the choice timed out, and nothing is proved for it.

## If a completion appears: verification
1. Independent checker. It must PASS with scope ≤ 111:
   `python C:\Users\User\mamser\packing\verify\pk_verify.py dts C:\Users\User\mamser\packing\results\dtd_repair_rec111_solutions.jsonl`
2. Put the solution line in its own witness file:
   `python -c "l=open(r'C:\Users\User\mamser\packing\results\dtd_repair_rec111_solutions.jsonl').readline(); open(r'C:\Users\User\mamser\packing\results\dts_n7_k5_scope111.json','w').write(l)"`
3. Lean certificate. It is kernel-checked by `decide`; `--axioms` prints the axioms used:
   `python C:\Users\User\mamser\packing\verify\pk_lean_cert.py C:\Users\User\mamser\packing\results\dts_n7_k5_scope111.json --check --axioms`
4. Check by hand that all 7 rulers have 6 marks and that the maximum mark is ≤ 111. pk_verify reports the scope and the list of unused differences.
