"""Independent short check of pk_cyc witnesses (fallback; the project checker is verify/pk_verify.py).

usage: python check_witness.py file.jsonl [...]
Checks per line: every block is a k-subset of Z_v; all circular distances over all pairs inside blocks are distinct;
v/2 never occurs for even v; number of blocks == p = q // C(k,2); 'unused' == exactly the distances 1..q not covered.
"""
import itertools
import json
import sys


def check(rec):
    v, k, blocks = rec["v"], rec["k"], rec["blocks"]
    q = (v - 1) // 2
    p = q // (k * (k - 1) // 2)
    if len(blocks) != p:
        return f"expected {p} blocks, got {len(blocks)}"
    used = []
    for b in blocks:
        if len(b) != k or len(set(x % v for x in b)) != k or any(not (0 <= x < v) for x in b):
            return f"bad block {b}"
        for x, y in itertools.combinations(b, 2):
            d = (x - y) % v
            d = min(d, v - d)
            if 2 * d == v:
                return f"distance v/2 in {b}"
            used.append(d)
    if len(used) != len(set(used)):
        return "repeated distance"
    if not all(1 <= d <= q for d in used):
        return "distance out of range"
    unused = sorted(set(range(1, q + 1)) - set(used))
    if unused != sorted(rec.get("unused", [])):
        return f"unused mismatch: actual {unused}, listed {rec.get('unused')}"
    return None


def main():
    bad = 0
    for path in sys.argv[1:]:
        with open(path) as f:
            lines = [json.loads(s) for s in f if s.strip()]
        keys = set()
        for i, rec in enumerate(lines):
            err = check(rec)
            keys.add(tuple(sorted(tuple(sorted(b)) for b in rec["blocks"])))
            if err:
                bad += 1
                print(f"{path} line {i + 1}: FAIL {err}")
        print(f"{path}: {len(lines)} lines, {len(keys)} distinct block sets, {'all OK' if not bad else 'FAILURES'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
