#!/usr/bin/env python3
"""z61_aggregate.py -- combine the slice logs of `pk_z61 spec i N` and verify every solution.

    python z61_aggregate.py N        (N = number of slices; 1 for the single-process run)

Reads  packing\\logs\\pk_z61_v122_k6_s<i>of<N>.log  and  packing\\results\\z61_v122_k6_s<i>of<N>.jsonl.
Prints N5/N8/N9, the step-2 checks, the four totals (C-orbit weighted, and mask weighted = /2),
CPU seconds, and verifies each perfect family with pk_verify.py (4 blocks, nothing unused).
"""
import json
import os
import re
import sys

import pk_verify as pv

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def main():
    n = int(sys.argv[1])
    tot = {"W1": 0, "W2": 0, "W3": 0, "W4": 0, "U1": 0, "U2": 0, "U3": 0, "U4": 0, "tests": 0}
    cpu = 0.0
    complete = True
    header = []
    for i in range(n):
        path = os.path.join(ROOT, "logs", f"pk_z61_v122_k6_s{i}of{n}.log")
        text = open(path, encoding="utf-8").read()
        if i == 0:
            header = [ln for ln in text.splitlines()
                      if ln.startswith(("N5=", "multiplier", "valid C", "C -> mask"))]
        if not re.search(r"^DONE slice", text, re.M):
            complete = False
            last = [ln for ln in text.splitlines() if ln.startswith("progress")]
            print(f"slice {i}: NOT DONE; last progress: {last[-1] if last else 'none'}")
            continue
        m = re.search(r"TOTALS_C_WEIGHTED W1=(\d+) W2=(\d+) W3=(\d+) W4=(\d+)", text)
        for key, val in zip(("W1", "W2", "W3", "W4"), m.groups()):
            tot[key] += int(val)
        m = re.search(r"TOTALS_UNWEIGHTED U1=(\d+) U2=(\d+) U3=(\d+) U4=(\d+) tests=(\d+) cpu=([\d.]+)s", text)
        for key, val in zip(("U1", "U2", "U3", "U4", "tests"), m.groups()[:5]):
            tot[key] += int(val)
        cpu += float(m.group(6))
        if "closure_failures=0" not in text:
            print(f"slice {i}: WARNING multiplier closure failures")
    for ln in header:
        print(ln)
    print(f"all slices complete: {complete}; total cpu {cpu:.1f} s")
    print(f"C-orbit weighted: W1={tot['W1']} W2={tot['W2']} W3={tot['W3']} W4={tot['W4']}")
    print(f"mask weighted (/2): (i)={tot['W1'] / 2:g} (ii)={tot['W2'] / 2:g} (iii)={tot['W3'] / 2:g} (iv)={tot['W4'] / 2:g}")
    print(f"unweighted over canonical first blocks: U1={tot['U1']} U2={tot['U2']} U3={tot['U3']} U4={tot['U4']} "
          f"mask tests={tot['tests']}")
    nsol = 0
    for i in range(n):
        path = os.path.join(ROOT, "results", f"z61_v122_k6_s{i}of{n}.jsonl")
        if not os.path.exists(path):
            continue
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            obj = json.loads(line)
            try:
                nb, unused = pv.verify_cyclic(obj["blocks"], 122, 6)
                ok = nb == 4 and unused == []
            except (pv.InputError, pv.VerificationError) as e:
                ok = False
                print(f"  pk_verify rejected: {e}")
            nsol += 1
            print(f"solution {nsol}: {'VERIFIED perfect' if ok else 'NOT PERFECT'} {obj['blocks']}")
    print(f"perfect families found (canonical first blocks only): {nsol}")


if __name__ == "__main__":
    main()
