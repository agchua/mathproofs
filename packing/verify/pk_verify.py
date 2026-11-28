#!/usr/bin/env python3
"""pk_verify.py -- independent referee for cyclic packings and difference triangle sets.

Deliberately simple and self-contained (standard library only, nothing from packing/src).

Cyclic packing (v, k): blocks are k-subsets of Z_v.  Valid iff every unordered
circular distance min((a-b) mod v, (b-a) mod v) over pairs inside blocks occurs at
most once, and the distance v/2 (even v) never occurs.  Equivalently: all ordered
differences (a-b) mod v, a != b in the same block, are distinct.
q = (v-1)//2; counting bound = q // C(k,2).

DTS (n, k): n rulers, each k+1 strictly increasing integers starting at 0; all
positive within-ruler differences distinct over the whole set.  Scope = largest mark.

Library use:
    verify_cyclic(blocks, v, k) -> (number_of_blocks, unused)   unused = sorted list in 1..q
    verify_dts(rulers, n, k)    -> (scope, unused)              unused = sorted list in 1..scope
Both raise InputError (malformed input), VerificationError (well-formed but not a
valid packing / DTS) or ImplementationMismatch (the two internal implementations
disagree -- a bug in this file; should never happen).

CLI:
    python pk_verify.py cyclic <file.json|file.jsonl>
    python pk_verify.py dts    <file.json|file.jsonl>
Exit code 0 iff every object passes (and there is at least one object).
"""

import json
import sys
from math import comb

__all__ = [
    "InputError", "VerificationError", "ImplementationMismatch",
    "verify_cyclic", "verify_dts", "cyclic_bound",
    "cyclic_impl_a", "cyclic_impl_b", "dts_impl_a", "dts_impl_b",
]


class InputError(ValueError):
    """Input is malformed (wrong types, ranges, sizes, duplicate points ...)."""


class VerificationError(ValueError):
    """Input is well-formed but is not a valid packing / DTS."""


class ImplementationMismatch(RuntimeError):
    """The two independent implementations disagree (bug in this module)."""


# ---------------------------------------------------------------- validation

def _is_int(x):
    # bool is a subclass of int: reject it explicitly.  Floats, strings, numpy
    # scalars etc. are rejected because they are not instances of int.
    return isinstance(x, int) and not isinstance(x, bool)


def _is_seq(x):
    # Only lists and tuples: a set would silently merge duplicate points.
    return isinstance(x, (list, tuple))


def _check_int(name, x, lo=None):
    if not _is_int(x):
        raise InputError(f"{name} must be an int, got {type(x).__name__} {x!r}")
    if lo is not None and x < lo:
        raise InputError(f"{name} must be >= {lo}, got {x}")


def _validate_cyclic(blocks, v, k):
    _check_int("v", v, 2)
    _check_int("k", k, 2)
    if not _is_seq(blocks):
        raise InputError(f"blocks must be a list, got {type(blocks).__name__}")
    for bi, B in enumerate(blocks):
        if not _is_seq(B):
            raise InputError(f"block {bi} must be a list, got {type(B).__name__}")
        if len(B) != k:
            raise InputError(f"block {bi} has {len(B)} points, expected k={k}")
        for x in B:
            if not _is_int(x):
                raise InputError(f"block {bi}: point {x!r} is not an int ({type(x).__name__})")
            if not (0 <= x < v):
                raise InputError(f"block {bi}: point {x} not in range 0..{v - 1}")
        if len(set(B)) != k:
            raise InputError(f"block {bi} has duplicate points: {list(B)}")


def _validate_dts(rulers, n, k):
    _check_int("n", n, 1)
    _check_int("k", k, 1)
    if not _is_seq(rulers):
        raise InputError(f"rulers must be a list, got {type(rulers).__name__}")
    if len(rulers) != n:
        raise InputError(f"expected n={n} rulers, got {len(rulers)}")
    for ri, R in enumerate(rulers):
        if not _is_seq(R):
            raise InputError(f"ruler {ri} must be a list, got {type(R).__name__}")
        if len(R) != k + 1:
            raise InputError(f"ruler {ri} has {len(R)} marks, expected k+1={k + 1}")
        for x in R:
            if not _is_int(x):
                raise InputError(f"ruler {ri}: mark {x!r} is not an int ({type(x).__name__})")
        if R[0] != 0:
            raise InputError(f"ruler {ri} does not start at 0: {list(R)}")
        for i in range(1, len(R)):
            if not R[i - 1] < R[i]:
                raise InputError(f"ruler {ri} is not strictly increasing: {list(R)}")


# ------------------------------------------------------- cyclic: two methods

def cyclic_bound(v, k):
    """Counting bound floor(q / C(k,2)) with q = floor((v-1)/2)."""
    return ((v - 1) // 2) // comb(k, 2)


def cyclic_impl_a(blocks, v, k):
    """(a) unordered circular distances.  Returns (ok, reason, unused-or-None)."""
    seen = set()
    for bi, B in enumerate(blocks):
        for i in range(len(B)):
            for j in range(i + 1, len(B)):
                x = (B[i] - B[j]) % v
                y = (B[j] - B[i]) % v
                d = min(x, y)
                if d == 0:
                    return False, f"block {bi}: repeated point {B[i]}", None
                if 2 * d == v:
                    return False, f"block {bi}: antipodal pair {B[i]},{B[j]} (distance v/2={d})", None
                if d in seen:
                    return False, f"distance {d} occurs twice (second time in block {bi}: {B[i]},{B[j]})", None
                seen.add(d)
    q = (v - 1) // 2
    unused = [d for d in range(1, q + 1) if d not in seen]
    return True, "", unused


def cyclic_impl_b(blocks, v, k):
    """(b) ordered differences mod v over all ordered pairs, all distinct.

    Works by positions (i != j), so a repeated point shows up as difference 0.
    No special case for v/2: an antipodal pair gives v/2 twice (both orders).
    """
    count = [0] * v
    for B in blocks:
        for i in range(len(B)):
            for j in range(len(B)):
                if i != j:
                    count[(B[i] - B[j]) % v] += 1
    if count[0] != 0:
        return False, "difference 0 occurs (repeated point)", None
    for x in range(v):
        if count[x] > 1:
            return False, f"ordered difference {x} occurs {count[x]} times", None
    q = (v - 1) // 2
    unused = [x for x in range(1, q + 1) if count[x] == 0 and count[v - x] == 0]
    return True, "", unused


def verify_cyclic(blocks, v, k):
    """Return (number_of_blocks, sorted unused distances in 1..q). Raises on failure."""
    _validate_cyclic(blocks, v, k)
    ok_a, why_a, un_a = cyclic_impl_a(blocks, v, k)
    ok_b, why_b, un_b = cyclic_impl_b(blocks, v, k)
    if ok_a != ok_b or un_a != un_b:
        raise ImplementationMismatch(
            f"cyclic v={v} k={k}: (a) ok={ok_a} {why_a!r} unused={un_a}; "
            f"(b) ok={ok_b} {why_b!r} unused={un_b}")
    if not ok_a:
        raise VerificationError(why_a)
    q = (v - 1) // 2
    if q - len(un_a) != len(blocks) * comb(k, 2):  # pure bookkeeping check
        raise ImplementationMismatch("covered-distance count does not match blocks*C(k,2)")
    return len(blocks), un_a


# ---------------------------------------------------------- DTS: two methods

def dts_impl_a(rulers, n, k):
    """(a) set-based.  Returns (ok, reason, scope, unused-or-None)."""
    seen = set()
    for ri, R in enumerate(rulers):
        for i in range(len(R)):
            for j in range(i + 1, len(R)):
                d = R[j] - R[i]
                if d <= 0:
                    return False, f"ruler {ri}: non-positive difference {d}", None, None
                if d in seen:
                    return False, f"difference {d} occurs twice (second time in ruler {ri}: {R[j]}-{R[i]})", None, None
                seen.add(d)
    scope = max(max(R) for R in rulers)
    unused = [d for d in range(1, scope + 1) if d not in seen]
    return True, "", scope, unused


def dts_impl_b(rulers, n, k):
    """(b) collect all differences, sort, compare neighbours; gaps by a merge walk."""
    diffs = []
    for R in rulers:
        for j in range(len(R)):
            for i in range(j):
                diffs.append(R[j] - R[i])
    diffs.sort()
    if diffs and diffs[0] <= 0:
        return False, f"non-positive difference {diffs[0]}", None, None
    for t in range(1, len(diffs)):
        if diffs[t] == diffs[t - 1]:
            return False, f"difference {diffs[t]} occurs at least twice", None, None
    scope = 0
    for R in rulers:
        if R[-1] > scope:
            scope = R[-1]
    if diffs and diffs[-1] != scope:  # every ruler starts at 0, so max difference = scope
        return False, f"largest difference {diffs[-1]} != scope {scope}", None, None
    unused = []
    expected = 1
    for d in diffs:
        while expected < d:
            unused.append(expected)
            expected += 1
        expected = d + 1
    while expected <= scope:
        unused.append(expected)
        expected += 1
    return True, "", scope, unused


def verify_dts(rulers, n, k):
    """Return (scope, sorted unused differences in 1..scope). Raises on failure."""
    _validate_dts(rulers, n, k)
    ok_a, why_a, sc_a, un_a = dts_impl_a(rulers, n, k)
    ok_b, why_b, sc_b, un_b = dts_impl_b(rulers, n, k)
    if ok_a != ok_b or sc_a != sc_b or un_a != un_b:
        raise ImplementationMismatch(
            f"dts n={n} k={k}: (a) ok={ok_a} {why_a!r} scope={sc_a} unused={un_a}; "
            f"(b) ok={ok_b} {why_b!r} scope={sc_b} unused={un_b}")
    if not ok_a:
        raise VerificationError(why_a)
    if sc_a - len(un_a) != n * comb(k + 1, 2):  # bookkeeping check
        raise ImplementationMismatch("covered-difference count does not match n*C(k+1,2)")
    return sc_a, un_a


# ---------------------------------------------------------------------- CLI

def _no_dup_keys(pairs):
    d = {}
    for key, val in pairs:
        if key in d:
            raise ValueError(f"duplicate JSON key {key!r}")
        d[key] = val
    return d


def _bad_constant(name):
    raise ValueError(f"non-finite number {name} not allowed")


def _parse_json(text):
    return json.loads(text, object_pairs_hook=_no_dup_keys, parse_constant=_bad_constant)


def _load_objects(path):
    """Yield (label, object-or-exception)."""
    with open(path, "r", encoding="utf-8-sig") as f:
        text = f.read()
    low = path.lower()
    if low.endswith(".jsonl"):
        for lineno, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            try:
                yield f"line {lineno}", _parse_json(line)
            except ValueError as e:
                yield f"line {lineno}", e
    elif low.endswith(".json"):
        try:
            yield "object", _parse_json(text)
        except ValueError as e:
            yield "object", e
    else:
        raise SystemExit(f"error: file must end in .json or .jsonl: {path}")


def _check_one(kind, obj):
    """Return (passed, line_text)."""
    if not isinstance(obj, dict):
        return False, f"not a JSON object ({type(obj).__name__})"
    if kind == "cyclic":
        for key in ("v", "k", "blocks"):
            if key not in obj:
                return False, f"missing key {key!r}"
        v, k, blocks = obj["v"], obj["k"], obj["blocks"]
        try:
            nb, unused = verify_cyclic(blocks, v, k)
        except (InputError, VerificationError, ImplementationMismatch) as e:
            return False, f"v={v} k={k}: {type(e).__name__}: {e}"
        bound = cyclic_bound(v, k)
        return True, f"v={v} k={k} blocks={nb} bound={bound} unused={unused}"
    else:
        for key in ("n", "k", "rulers"):
            if key not in obj:
                return False, f"missing key {key!r}"
        n, k, rulers = obj["n"], obj["k"], obj["rulers"]
        try:
            scope, unused = verify_dts(rulers, n, k)
        except (InputError, VerificationError, ImplementationMismatch) as e:
            return False, f"n={n} k={k}: {type(e).__name__}: {e}"
        return True, f"n={n} k={k} scope={scope} unused={unused}"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2 or argv[0] not in ("cyclic", "dts"):
        print("usage: python pk_verify.py cyclic|dts <file.json|file.jsonl>", file=sys.stderr)
        return 2
    kind, path = argv
    n_obj = n_fail = 0
    for label, obj in _load_objects(path):
        n_obj += 1
        if isinstance(obj, Exception):
            ok, msg = False, f"JSON parse error: {obj}"
        else:
            ok, msg = _check_one(kind, obj)
        if not ok:
            n_fail += 1
        print(f"{'PASS' if ok else 'FAIL'} {kind} [{label}] {msg}")
    if n_obj == 0:
        print(f"FAIL {kind} no objects in {path}")
        return 1
    print(f"{n_obj - n_fail}/{n_obj} passed", file=sys.stderr)
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
