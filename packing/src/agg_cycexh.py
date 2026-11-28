"""Aggregate pk_cyc_exh (122,6) slice logs.

usage: python agg_cycexh.py m [--partial] [--prefix pk_cycexh_v128k7]   (default prefix pk_cycexh = the (122,6) run)
Reads packing\\logs\\pk_cycexh_s<i>of<m>.log for i = 0..m-1. Every canonical type-5 first block j (0 <= j < Nc) must
have a "B" line in the log of slice j mod m (duplicate lines from restarts must agree). Prints the weighted totals:
sum of orbit sizes (must equal N5), (type-5, type-9) disjoint pairs, perfect families; the FAMILY lines; the CPU cost
per first block; and, for incomplete slices, the restart command. --partial: report what is there without requiring
full coverage (used for the timed sample).
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    m = int(sys.argv[1])
    prefix = sys.argv[sys.argv.index("--prefix") + 1] if "--prefix" in sys.argv else "pk_cycexh"
    partial = "--partial" in sys.argv
    hdr = None
    rows = {}
    fams = []
    conflicts = 0
    missing_logs = []
    for i in range(m):
        p = ROOT / "logs" / f"{prefix}_s{i}of{m}.log"
        if not p.exists():
            missing_logs.append(i)
            continue
        for line in p.read_text(errors="replace").splitlines():
            if line.startswith("# header"):
                h = dict(kv.split("=", 1) for kv in line.split()[2:] if "=" in kv)
                key = (h["Nc"], h.get("N5", h.get("NA")), h.get("N8", h.get("NB")), h.get("N9", "0"), h["orbsum"], h.get("v", "122"), h.get("k", "6"))
                if hdr is None:
                    hdr = key
                elif key != hdr:
                    print(f"HEADER MISMATCH in slice {i}: {key} vs {hdr}")
                    conflicts += 1
            elif line.startswith("B "):
                f = line.split()
                try:
                    j, orb, n9, n8, F, ms = int(f[1]), int(f[4]), int(f[6]), int(f[8]), int(f[10]), float(f[12])
                except (IndexError, ValueError):
                    print(f"slice {i}: skipping malformed line (killed mid-write?): {line!r}")
                    continue
                if j % m != i:
                    print(f"index {j} in wrong slice {i}")
                    conflicts += 1
                val = (f[2], orb, n9, n8, F)
                if j in rows and rows[j][0] != val:
                    print(f"CONFLICT at j={j}: {rows[j][0]} vs {val}")
                    conflicts += 1
                rows[j] = (val, ms)
            elif line.startswith("FAMILY") and line not in fams:  # a restarted slice may repeat a FAMILY line
                fams.append(line)
    if hdr is None:
        print("no logs found")
        return 1
    Nc, N5, N8, N9, orbsum, hv, hk = map(int, hdr)
    print(f"Nc={Nc} N5={N5} N8={N8} N9={N9} orbsum(header)={orbsum}; logs missing for {len(missing_logs)} slices {missing_logs[:10]}")
    need = set(range(Nc))
    have = set(rows)
    miss = sorted(need - have)
    worb = sum(v[0][1] for v in rows.values())
    wpairs = sum(v[0][1] * v[0][2] for v in rows.values())
    wfam = sum(v[0][1] * v[0][4] for v in rows.values())
    cpu = [v[1] for v in rows.values()]
    print(f"first blocks done {len(have)} of {Nc}; missing {len(miss)}")
    if cpu:
        mean = sum(cpu) / len(cpu)
        print(f"cpu per first block: mean {mean:.1f} ms, min {min(cpu):.1f}, max {max(cpu):.1f}; "
              f"extrapolated total {mean * Nc / 1000:.0f} cpu-s ({mean * Nc / 1000 / 3600:.2f} cpu-h)")
    for i in range(m):
        mi = [j for j in miss if j % m == i]
        if mi and i not in missing_logs:
            print(f"  slice {i}: {len(mi)} missing, first {mi[0]} -> restart: same command as slice {i} with start index {mi[0]}")
    print(f"weighted totals over done blocks: orbit sum {worb}, (5,9) disjoint pairs {wpairs}, perfect families {wfam}")
    print(f"FAMILY lines: {len(fams)}")
    for fl in fams[:50]:
        print("  " + fl)
    complete = not miss and not conflicts and worb == N5
    if fams:
        js = ROOT / "results" / f"cyc_v{hv}_k{hk}.jsonl"
        r = subprocess.run([sys.executable, str(ROOT / "verify" / "pk_verify.py"), "cyclic", str(js)], capture_output=True, text=True)
        print("pk_verify:", r.stdout.splitlines()[0] if r.stdout else r.stderr.strip())
    if complete:
        print(f"COMPLETE: first-block type count {N5} = orbit sum {worb}; weighted scan/pair sum {wpairs}; perfect ({hv},{hk}) families {wfam}")
    elif not partial:
        print("INCOMPLETE" + (f" ({conflicts} conflicts)" if conflicts else ""))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
