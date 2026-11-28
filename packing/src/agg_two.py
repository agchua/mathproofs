"""Aggregate pk_cyc_exh `two` (p = 2 perfect families, streaming) slice logs.

usage: python agg_two.py v k m
Reads packing\\logs\\pk_cycexh_two_v<v>k<k>_s<i>of<m>.log, i = 0..m-1. A slice counts only if its log has a "# done"
line (a killed slice is simply rerun: `bin\\pk_cyc_exh.exe two v k i m`; delete or keep its partial log, partial runs
are ignored). Families are identified by their distance-1 mask, so a family seen twice counts once.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    v, k, m = map(int, sys.argv[1:4])
    tot = {"classes": 0, "with_d1": 0, "queries": 0, "realise_nodes": 0}
    types = {}
    cpu = 0.0
    fams = {}
    missing = []
    for i in range(m):
        p = ROOT / "logs" / f"pk_cycexh_two_v{v}k{k}_s{i}of{m}.log"
        done = None
        if p.exists():
            lines = p.read_text(errors="replace").splitlines()
            run_fams = []
            for line in lines:
                if line.startswith("# start"):
                    run_fams = []
                elif line.startswith("FAMILY"):
                    run_fams.append(line)
                elif line.startswith("# done"):
                    done = (line, list(run_fams))
        if not done:
            missing.append(i)
            continue
        line, fl = done
        kv = dict(x.split("=", 1) for x in line.split()[2:] if "=" in x)
        for key in tot:
            tot[key] += int(kv[key])
        cpu += float(kv["cpu"])
        for t in kv["types"].strip(",").split(","):
            if t:
                a, b = t.split(":")
                types[int(a)] = types.get(int(a), 0) + int(b)
        for f in fl:
            fams[f.split()[1]] = f
    print(f"(v,k)=({v},{k}) slices done {m - len(missing)}/{m}; classes {tot['classes']} (per parity type: "
          f"{dict(sorted(types.items()))}); classes with distance 1: {tot['with_d1']}; complement tests: {tot['queries']}; "
          f"realisation nodes {tot['realise_nodes']}; cpu {cpu:.1f} s")
    for i in missing:
        print(f"  missing slice {i}: bin\\pk_cyc_exh.exe two {v} {k} {i} {m}")
    print(f"perfect families (distinct): {len(fams)}")
    for f in list(fams.values())[:20]:
        print("  " + f)
    if fams:
        js = ROOT / "results" / f"cyc_v{v}_k{k}.jsonl"
        r = subprocess.run([sys.executable, str(ROOT / "verify" / "pk_verify.py"), "cyclic", str(js)], capture_output=True, text=True)
        print("pk_verify:", r.stdout.splitlines()[0] if r.stdout else r.stderr.strip())
    if not missing:
        print(f"COMPLETE: ({v},{k}) has {len(fams)} perfect families")
    return 0 if not missing else 2


if __name__ == "__main__":
    sys.exit(main())
