# Combinatorial packing study — methods

Written 26 November 2026 by the packing session. Results are in [RESULTS.md](RESULTS.md); the state of running work is in `STATUS.md` once the first overnight run has written it. This file explains how the work is done, for anyone picking it up.

## What is being studied

1. **Cyclic difference packings** (optical orthogonal codes with λ = 1). Choose k-subsets ("blocks") of Z_v so that all ordered differences inside blocks are distinct. At most J(v,k) = ⌊(v−1)/(k(k−1))⌋ blocks fit. A January 2026 paper listed eight (v,k) pairs for which nobody had found J blocks. Seven now have one; (122,6) is still open.
2. **Difference triangle sets.** n rulers with k+1 marks each, all differences distinct; minimise the largest mark ("scope"). The target was scope 111 for (n,k) = (7,5), one below the published record. Not achieved; see below.

## The working loop

1. **Audit the brief before computing.** The brief was machine-written. An agent read the cited papers and reported what they actually say, with every claim tagged "read in source", "abstract only" or "could not verify" (`lit\`). This changed the target list: one case was already solved elsewhere and one open case was missing.
2. **Build the referee first.** `verify\pk_verify.py` was written by a different agent from the search code and has two independent implementations that must agree, plus negative controls. A search program is never trusted to check its own output.
3. **Search**, in C (`src\`), measuring CPU seconds and node counts rather than wall-clock time, because the machine is shared.
4. **Check every witness several ways:** the referee, a separate one-line check of the ordered differences, and Lean (next section).
5. **Record** witnesses as JSON lines with seed and node count (`results\`), and state plainly what is and is not established.

## Cyclic packings: how the search works

- **Representation.** The unordered circular distances 1..⌊(v−1)/2⌋ are the bits of a 128-bit mask. A block is valid if its C(k,2) distances are distinct (and none is v/2); a family is valid when its masks are disjoint. Only the masks matter for existence.
- **Enumeration.** Every valid block is generated once up to translation and reflection: in a valid block the k cyclic gaps are all different, so the largest gap is put last and the first gap is required to be smaller than the last listed one. The count is cross-checked against a brute-force Python enumeration on small cases. This gives 1–2 million masks for k = 5 and 5–6 million for k = 6.
- **Branching.** Always branch on the smallest distance not yet covered: either a block whose smallest distance is that one, or (while the budget allows) leave it unused. This is complete, because everything smaller is already settled. Candidate lists are filtered level by level, so deep levels only scan masks that are still compatible.
- **Random restarts.** The order inside each group is shuffled and the search restarts after a node budget.
- **What it cost.** First witness after 0.1–0.8 CPU-seconds for k = 5 with one to three unused distances, 13 CPU-seconds for the perfect case (162,5), and 4–47 CPU-seconds for k = 6. The earlier paper's fixed-order backtracking was stopped after several days. The likely reason for the difference: every block's cyclic gaps sum to v, so every block needs some small distances, and a fixed lexicographic order spends them early and then exhausts enormous subtrees with no completion. Restarts sample many different starts instead. This explanation is our reasoning, not something we tested.

## The remaining case (122,6): complete search

A random search that finds nothing proves nothing, so this case gets a complete search, written twice.

- **Parity lemma.** A block with a even points has a(6−a) odd distances: 0, 5, 8 or 9. Four blocks must cover all 30 odd distances, which forces {5, 8, 8, 9}. So every perfect family has exactly one block of the "5" type.
- **Symmetry.** Multiplying every block by a unit of Z_122 maps solutions to solutions (30 maps up to sign). Only families whose "5"-type block is the smallest in its orbit are searched; orbit sizes are recorded and must add up to the total count.
- **Two independent programs.** One works in Z_2 × Z_61 (`verify\pk_z61.c`), the other with distance masks over Z_122 (`src\pk_cyc_exh.c`); neither author read the other's code. They must agree on the number of type-5 masks, the number of compatible type-5/type-9 pairs, and the number of perfect families. A "no perfect code" answer is only reported if they agree. Before the full runs they already agree on the number of type-5 masks (913,836) and on the complete counts for three small cases: (26,4) has 1 perfect family, (42,5) has none, (50,4) has 420.

## Difference triangle sets: what was tried

- **Local search** (move one mark, minimise repeated differences, exact repair of two rulers): solves scope 124–120, nothing at 118 or below. Extrapolated cost for the existing record of 112 is tens to hundreds of CPU-hours.
- **Top-down complete search** (`src\pk_dtd.c`): branch on the largest unsettled value, which must be a hole, a new ruler's length, or the distance from a new mark to the far end of its ruler. It is complete and visits each solution once; its counts match brute force on 52 small cases and it reproduces the known optima for (1,4), (2,4), (3,4), (1,5), and finds 34 and 49 for (2,5) and (3,5). As a way of *finding* large sets it is poor: nothing even at scope 124.
- **Exact repair around the published record** (fix some rulers, search completely for replacements at scope 111): built and validated, queued. We expect no completion.

The record stands. The exact engine may still be useful for small exact values.

## Lean

Each new cyclic code has two core-Lean files (`lean\`), neither using Mathlib:

- `Cert_cyclic_*.lean`: a Boolean checker evaluated by `decide`.
- `Thm_cyclic_*.lean`: `∃ blocks, blocks.length = J ∧ IsCyclicPacking v k blocks`, where `IsCyclicPacking` says each block has k distinct points below v and equal ordered differences mod v force the same block and the same ordered pair. Proved by `decide +kernel` on the statement itself; `#print axioms` reports none.

The upper bound J(v,k) is not formalised. Only existence is.

## Tools and constraints

- The only C compiler here is the clang bundled with the Lean toolchain. It has no libc headers: sources include `tools\pk.h`, which declares what is needed, and are built with `tools\cc.ps1`.
- The laptop is shared by four sessions. Long jobs run at below-normal priority and only during this session's compute turn; see `..\LEAN_COORDINATION.md`. `RUNBOOK.md` is the script a run manager follows during a turn.
- Python 3.14 has numpy and scipy only. Nothing is installed or downloaded.

## Reproduce one result

From `C:\Users\User\mamser\packing`:

```powershell
python verify\pk_verify.py cyclic results\cyc_v162_k5.jsonl
```

```powershell
& "C:\Users\User\.elan\toolchains\leanprover--lean4---v4.37.0-rc1\bin\lean.exe" lean\Thm_cyclic_v162_k5.lean
```

```powershell
bin\pk_cyc.exe 162 5 17 1200 results\rerun_v162_k5.jsonl 300
```

The arguments of the last command are v, k, seed, wall-clock limit, output file, CPU-second limit.

## Where things are

| Folder | Contents |
|---|---|
| `lit\` | literature audits and copied control data |
| `src\`, `bin\` | search programs and their builds |
| `verify\` | the referee, necessary-condition profiles, Lean generator, the Z_2 × Z_61 program |
| `results\` | witness files and per-stage reports |
| `lean\` | certificates and theorems |
| `logs\` | run logs |
