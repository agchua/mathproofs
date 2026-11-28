"""Collect pk_cyc logs into the stage-1 table (markdown rows printed to stdout)."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
cases = [(41, 5), (61, 5), (141, 5), (143, 5), (144, 5), (146, 5), (162, 5), (167, 5), (122, 6), (123, 6), (124, 6)]
if len(sys.argv) > 1:
    cases = [tuple(map(int, a.split(","))) for a in sys.argv[1:]]

print("| (v,k) | p | s | classes | masks | enum wall / cpu s | witnesses | first witness: search wall s / cpu s | "
      "search wall s / cpu s | nodes | nodes/s wall | nodes/cpu-s | restarts | max-blocks histogram (blocks:restarts) |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for v, k in cases:
    log = ROOT / "logs" / f"cyc_v{v}_k{k}.log"
    if not log.exists():
        print(f"| ({v},{k}) | not run |")
        continue
    t = log.read_text(errors="replace")
    hdr = re.search(r"p=(\d+) s=(\d+)", t)
    en = re.search(r"classes (\d+) distinct_masks (\d+) enum_seconds ([\d.]+)(?: enum_cpu ([\d.]+))?", t)
    dn = re.search(r"done: restarts (\d+) nodes (\d+) seconds ([\d.]+) search_seconds ([\d.]+) nodes_per_sec (\d+)"
                   r"(?: search_cpu ([\d.]+) nodes_per_cpu_sec (\d+))? witnesses (\d+) first_witness_s ([-\d.]+)"
                   r"(?: first_witness_cpu ([-\d.]+))?(.*)", t)
    hi = re.search(r"max-blocks histogram over restarts:(.*)", t)
    if not (hdr and en):
        print(f"| ({v},{k}) | (no enumeration line yet) |")
        continue
    p, s = hdr.groups()
    cl, ms, ew, ec = en.groups()
    if not dn:
        w = len(re.findall(r"^WITNESS", t, re.M))
        print(f"| ({v},{k}) | {p} | {s} | {cl} | {ms} | {ew} / {ec} | {w} (unfinished) | | | | | | | |")
        continue
    rs, nd, tot, ss, nps, scpu, npc, nw, fw, fwc, tail = dn.groups()
    h = " ".join(x for x in hi.group(1).split() if not x.endswith(":0")) if hi else ""
    first = f"{fw} / {fwc}" if nw != "0" else "-"
    ex = " (tree exhausted)" if "EXHAUSTED" in (tail or "") else ""
    print(f"| ({v},{k}) | {p} | {s} | {cl} | {ms} | {ew} / {ec} | {nw}{ex} | {first} | {ss} / {scpu} | {nd} | {nps} | {npc} | {rs} | {h} |")
