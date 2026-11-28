"""Validation for pk_dtd.exe count (one process at a time, each run capped at 50 CPU-s / 55 s wall).
Part 1: compare against pk_dtd_brute.py on tiny cases. Part 2: known/conjectured optimal values.
Log: packing\\logs\\dtd_validate.log ; solutions at the optimum: packing\\results\\dtd_validation_solutions.jsonl
"""
import subprocess, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pk_dtd_brute

PK_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.environ.get("PK_EXE", os.path.join(PK_ROOT, "bin", "pk_dtd.exe"))
LOG = os.environ.get("PK_VLOG", os.path.join(PK_ROOT, "logs", "dtd_validate.log"))
SOL = os.path.join(PK_ROOT, "results", "dtd_validation_solutions.jsonl")


def log(s):
    print(s, flush=True)
    with open(LOG, "a") as f:
        f.write(s + "\n")


def ccount(n, k, M, out=None):
    env = dict(os.environ, PK_CPU="50", PK_WALL="55")
    if out:
        env["PK_OUT"] = out
        env["PK_MAXOUT"] = "5"
    p = subprocess.run([EXE, "count", str(n), str(k), str(M)], capture_output=True, text=True, env=env)
    m = re.search(r"solutions=(\d+) nodes=(\d+) complete=(\d) seconds=([\d.]+) nodes_per_s=(\d+)", p.stdout)
    return int(m.group(1)), int(m.group(2)), int(m.group(3)), float(m.group(4)), int(m.group(5))


def part1():
    cases = [(1, 3, range(4, 15)), (1, 4, range(8, 15)), (1, 5, range(14, 21)), (2, 2, range(5, 13)),
             (2, 3, range(10, 21)), (3, 2, range(8, 16))]
    bad = 0
    for n, k, Ms in cases:
        for M in Ms:
            b = pk_dtd_brute.count(n, k, M)
            c = ccount(n, k, M)
            ok = (b == c[0]) and c[2] == 1
            bad += not ok
            log("cross n=%d k=%d M=%d brute=%d dtd=%d nodes=%d %s" % (n, k, M, b, c[0], c[1], "OK" if ok else "MISMATCH"))
    log("part1 mismatches: %d" % bad)


def part2():
    for n, k, Ms in [(1, 5, (16, 17)), (1, 4, (10, 11)), (2, 4, (21, 22)), (3, 4, (31, 32)), (2, 5, (32, 33, 34)),
                     (3, 5, (47, 48, 49)), (4, 5, (62, 63, 64))]:
        for M in Ms:
            c = ccount(n, k, M, out=SOL)
            log("optimum n=%d k=%d M=%d solutions=%d nodes=%d complete=%d cpu=%.2f nodes_per_s=%d" % ((n, k, M) + c))
            if c[2] == 0:
                log("  (incomplete: CPU/wall cap hit)")
            if c[0] > 0 and c[2] == 1:
                break


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "12"
    if "1" in which:
        part1()
    if "2" in which:
        part2()
