"""Summarise stage-1 pk_dts runs: python pk_dts_table.py [summary.txt]
Reads the 'summary' lines the driver collected (packing\\logs\\dts_stage1_summary.txt) and prints a markdown table.
Times are CPU seconds of the search process (the machine is shared; wall time is reported separately).
mean_moves_est = (moves of all runs, solved + censored) / successes  (MLE for an exponential time-to-solution).
"""
import sys, re, statistics, math, collections, glob, os

# one run = one log packing\logs\dts_n*_k*_M*_s*.log (aborted runs renamed *_aborted.log are skipped); last summary line wins
paths = sys.argv[1:] or [p for p in glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs", "dts_n*_k*_M*_s*.log")) if "aborted" not in p]
rows = collections.defaultdict(list)
for path in paths:
    summ = [l for l in open(path) if l.startswith("summary")]
    if not summ:
        print("(no summary yet: %s)" % path)
        continue
    d = dict(kv.split("=", 1) for kv in summ[-1].split()[1:])
    rows[(int(d["n"]), int(d["k"]), int(d["M"]))].append(d)

def f(x):
    return float(x)

print("| n,k | M | solved/runs | CPU s to 1st sol: median [min, max] | moves to sol: median [min, max] | censored runs: CPU s, moves, best cost | mean moves est. (all moves / successes) | moves/s (CPU) | evals/s (CPU) | wall s (median) | repair calls / pair attempts / successes | solutions via repair |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
summ = []
for key in sorted(rows, key=lambda t: (t[0], t[1], -t[2])):
    n, k, M = key
    rs = rows[key]
    sol = [r for r in rs if r["found"] == "1"]
    cen = [r for r in rs if r["found"] != "1"]
    secs = sorted(f(r["seconds"]) for r in sol)
    mv = sorted(int(r["moves"]) for r in sol)
    allmoves = sum(int(r["moves"]) for r in rs)
    cpu = sum(f(r["seconds"]) for r in rs)
    mps = allmoves / cpu if cpu > 0 else 0
    eps = sum(int(r["evals"]) for r in rs) / cpu if cpu > 0 else 0
    wall = statistics.median(f(r["wall"]) for r in rs)
    rc = sum(int(r["repair_calls"]) for r in rs); ra = sum(int(r["repair_attempts"]) for r in rs); rsu = sum(int(r["repair_successes"]) for r in rs)
    st = "%.1f [%.1f, %.1f]" % (statistics.median(secs), secs[0], secs[-1]) if secs else "-"
    sm = "%d [%d, %d]" % (statistics.median(mv), mv[0], mv[-1]) if mv else "-"
    cs = "; ".join("%.1f s, %d mv, best %s%s" % (f(r["seconds"]), int(r["moves"]), r["best_cost"], " (wall cap)" if r.get("walled") == "1" else "") for r in cen) or "-"
    est = allmoves / len(sol) if sol else float("nan")
    estt = (">%d (no success)" % allmoves) if not sol else "%d" % est
    print("| %d,%d | %d | %d/%d | %s | %s | %s | %s | %.0f | %.2fM | %.0f | %d / %d / %d | %d of %d |" % (
        n, k, M, len(sol), len(rs), st, sm, cs, estt, mps, eps / 1e6, wall, rc, ra, rsu, rsu, len(sol)))
    summ.append((n, k, M, len(sol), est, allmoves, mps))
print()
for n, k, M, ns, est, allm, mps in summ:
    if ns:
        print("(%d,%d) M=%d mean-moves-est %.0f  ln=%.3f  CPU-s at %.0f moves/s: %.1f" % (n, k, M, est, math.log(est), mps, est / mps))
