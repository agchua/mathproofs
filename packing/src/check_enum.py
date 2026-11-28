"""Brute-force check of the pk_cyc.exe base-block enumeration.

For each (v,k): enumerate every k-subset of Z_v containing 0 (every translation class has such a member),
test validity directly (all C(k,2) circular distances distinct, distance v/2 never used for even v),
and count classes under the full group of v translations and the reflection x -> -x, by explicitly
applying all 2v group elements (orbit enumeration, no gap trick). Also checks every orbit has size 2v
and, for small v, that the total number of valid k-subsets of Z_v equals classes * 2v.
Then runs pk_cyc.exe in enumeration-only mode and compares its class count.

usage: python check_enum.py [v,k ...]     default: 13,4 21,5 41,5 31,6 61,5
"""
import itertools
import re
import subprocess
import sys
import time
from pathlib import Path

EXE = str(Path(__file__).resolve().parent.parent / "bin" / "pk_cyc.exe")


def valid(block, v):
    seen = set()
    for a, b in itertools.combinations(block, 2):
        d = (a - b) % v
        d = min(d, v - d)
        if 2 * d == v or d in seen:
            return False
        seen.add(d)
    return True


def classes(v, k):
    seen = set()
    n_classes = 0
    n_valid0 = 0
    for rest in itertools.combinations(range(1, v), k - 1):
        block = (0,) + rest
        if not valid(block, v):
            continue
        n_valid0 += 1
        if block in seen:
            continue
        orbit = set()
        for t in range(v):
            for sgn in (1, -1):
                orbit.add(tuple(sorted((sgn * x + t) % v for x in block)))
        assert len(orbit) == 2 * v, (v, k, block, len(orbit))
        n_classes += 1
        seen.update(img for img in orbit if img[0] == 0)
    return n_classes, n_valid0


def total_valid(v, k):
    return sum(1 for b in itertools.combinations(range(v), k) if valid(b, v))


def exe_classes(v, k):
    out = subprocess.run([EXE, str(v), str(k), "1", "0"], capture_output=True, text=True).stdout
    m = re.search(r"classes (\d+) distinct_masks (\d+)", out)
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


def main():
    cases = [tuple(map(int, a.split(","))) for a in sys.argv[1:]] or [(13, 4), (21, 5), (41, 5), (31, 6), (61, 5)]
    ok_all = True
    for v, k in cases:
        t0 = time.time()
        nc, n0 = classes(v, k)
        # each class has 2v distinct members, k*2 of them contain 0 (orbit-counting cross-check)
        assert n0 == nc * 2 * k, (v, k, n0, nc)
        extra = ""
        if v <= 41:
            tv = total_valid(v, k)
            assert tv == nc * 2 * v, (v, k, tv, nc)
            extra = f" total_valid_subsets={tv}=classes*2v"
        ec, em = exe_classes(v, k)
        ok = ec == nc
        ok_all &= ok
        print(f"(v,k)=({v},{k}) python_classes={nc} exe_classes={ec} exe_masks={em} {'OK' if ok else 'MISMATCH'}"
              f"{extra} ({time.time() - t0:.1f}s)", flush=True)
    print("ALL OK" if ok_all else "SOME MISMATCH")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
