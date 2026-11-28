#!/usr/bin/env python3
"""Tests for pk_verify.py.  Run:  python test_pk_verify.py"""

import json
import os
import random
import shutil
import subprocess
import sys
import unittest
from itertools import combinations
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import pk_verify as pv  # noqa: E402

TMP = os.path.join(HERE, "_test_tmp")


# ------------------------------------------------ brute-force third oracles

def brute_cyclic(blocks, v):
    """Third oracle: list (distance) of every pair, compare every pair of pairs."""
    q = (v - 1) // 2
    dists = []
    for B in blocks:
        for a, b in combinations(B, 2):
            d = min((a - b) % v, (b - a) % v)
            if d == 0 or 2 * d == v:
                return False, None
            dists.append(d)
    for i in range(len(dists)):
        for j in range(i + 1, len(dists)):
            if dists[i] == dists[j]:
                return False, None
    return True, [d for d in range(1, q + 1) if d not in dists]


def brute_dts(rulers):
    diffs = [b - a for R in rulers for a, b in combinations(R, 2)]
    if any(d <= 0 for d in diffs):
        return False, None, None
    for i in range(len(diffs)):
        for j in range(i + 1, len(diffs)):
            if diffs[i] == diffs[j]:
                return False, None, None
    scope = max(max(R) for R in rulers)
    return True, scope, [d for d in range(1, scope + 1) if d not in diffs]


def outcome_cyclic(blocks, v, k):
    try:
        return True, pv.verify_cyclic(blocks, v, k)[1]
    except pv.VerificationError:
        return False, None


def outcome_dts(rulers, n, k):
    try:
        return (True,) + tuple(pv.verify_dts(rulers, n, k))
    except pv.VerificationError:
        return False, None, None


# --------------------------------------------------------------- controls

class CyclicControls(unittest.TestCase):

    def test_7_3_valid(self):
        self.assertEqual(pv.verify_cyclic([[0, 1, 3]], 7, 3), (1, []))
        ok, why, un = pv.cyclic_impl_a([[0, 1, 3]], 7, 3)
        self.assertTrue(ok)
        # distances {1,2,3}
        self.assertEqual(sorted(min((a - b) % 7, (b - a) % 7)
                                for a, b in combinations([0, 1, 3], 2)), [1, 2, 3])
        self.assertEqual(pv.cyclic_bound(7, 3), 1)

    def test_7_3_invalid(self):
        with self.assertRaises(pv.VerificationError):
            pv.verify_cyclic([[0, 1, 2]], 7, 3)
        self.assertFalse(pv.cyclic_impl_a([[0, 1, 2]], 7, 3)[0])
        self.assertFalse(pv.cyclic_impl_b([[0, 1, 2]], 7, 3)[0])

    def test_antipodal_even(self):
        for blocks, v, k in ([[[0, 4]], 8, 2], [[[0, 1, 5]], 10, 3], [[[3, 10]], 14, 2],
                             [[[0, 1, 3], [2, 9, 20]], 22, 3]):
            with self.assertRaises(pv.VerificationError, msg=str((blocks, v))):
                pv.verify_cyclic(blocks, v, k)
            self.assertFalse(pv.cyclic_impl_a(blocks, v, k)[0])
            self.assertFalse(pv.cyclic_impl_b(blocks, v, k)[0])
        # same shape but odd v is fine
        self.assertEqual(pv.verify_cyclic([[0, 4]], 9, 2), (1, [1, 2, 3]))

    def test_13_4(self):
        self.assertEqual(pv.verify_cyclic([[0, 1, 3, 9]], 13, 4), (1, []))

    def test_41_5(self):
        blocks = [[0, 1, 4, 11, 29], [0, 2, 8, 17, 22]]
        self.assertEqual(pv.verify_cyclic(blocks, 41, 5), (2, []))
        self.assertEqual(pv.cyclic_bound(41, 5), 2)

    def test_empty_family(self):
        self.assertEqual(pv.verify_cyclic([], 7, 3), (0, [1, 2, 3]))
        self.assertEqual(pv.verify_cyclic([], 8, 3), (0, [1, 2, 3]))

    def test_partial_family_unused(self):
        # v=19, block {0,1,3}: distances 1,2,3 -> unused 4..9
        self.assertEqual(pv.verify_cyclic([[0, 1, 3]], 19, 3), (1, [4, 5, 6, 7, 8, 9]))
        # order of points / blocks irrelevant
        self.assertEqual(pv.verify_cyclic([[3, 0, 1]], 19, 3), (1, [4, 5, 6, 7, 8, 9]))


class DtsControls(unittest.TestCase):

    def test_1_4_valid(self):
        self.assertEqual(pv.verify_dts([[0, 1, 4, 9, 11]], 1, 4), (11, [6]))

    def test_repeat(self):
        with self.assertRaises(pv.VerificationError):
            pv.verify_dts([[0, 1, 2]], 1, 2)
        self.assertFalse(pv.dts_impl_a([[0, 1, 2]], 1, 2)[0])
        self.assertFalse(pv.dts_impl_b([[0, 1, 2]], 1, 2)[0])

    def test_two_rulers(self):
        # (2,2)-DTS {0,1,4},{0,2,7}: diffs 1,4,3,2,7,5 -> scope 7, unused [6]
        self.assertEqual(pv.verify_dts([[0, 1, 4], [0, 2, 7]], 2, 2), (7, [6]))
        with self.assertRaises(pv.VerificationError):  # 3 repeated
            pv.verify_dts([[0, 1, 4], [0, 3, 7]], 2, 2)


class Validation(unittest.TestCase):

    def bad_cyclic(self, blocks, v, k):
        with self.assertRaises(pv.InputError, msg=repr((blocks, v, k))):
            pv.verify_cyclic(blocks, v, k)

    def bad_dts(self, rulers, n, k):
        with self.assertRaises(pv.InputError, msg=repr((rulers, n, k))):
            pv.verify_dts(rulers, n, k)

    def test_cyclic_inputs(self):
        self.bad_cyclic([[0, 1, 3]], 7.0, 3)
        self.bad_cyclic([[0, 1, 3]], True, 3)
        self.bad_cyclic([[0, 1, 3]], 7, 3.0)
        self.bad_cyclic([[0, 1, 3]], 7, True)
        self.bad_cyclic([[0, 1.0, 3]], 7, 3)
        self.bad_cyclic([[0, True, 3]], 7, 3)
        self.bad_cyclic([[False, 1, 3]], 7, 3)
        self.bad_cyclic([[0, "1", 3]], 7, 3)
        self.bad_cyclic([[0, None, 3]], 7, 3)
        self.bad_cyclic([[0, 1, 7]], 7, 3)      # out of range
        self.bad_cyclic([[-1, 1, 3]], 7, 3)     # negative
        self.bad_cyclic([[0, 1]], 7, 3)         # wrong size
        self.bad_cyclic([[0, 1, 3, 5]], 7, 3)   # wrong size
        self.bad_cyclic([[0, 1, 1]], 7, 3)      # duplicate point
        self.bad_cyclic([{0, 1, 3}], 7, 3)      # set container
        self.bad_cyclic({(0, 1, 3)}, 7, 3)
        self.bad_cyclic("013", 7, 3)
        self.bad_cyclic([[0, 1, 3]], 1, 3)      # v too small
        self.bad_cyclic([[0]], 7, 1)            # k too small
        self.bad_cyclic(None, 7, 3)
        # tuples are fine
        self.assertEqual(pv.verify_cyclic(((0, 1, 3),), 7, 3), (1, []))

    def test_dts_inputs(self):
        self.bad_dts([[0, 1, 4, 9, 11]], 1.0, 4)
        self.bad_dts([[0, 1, 4, 9, 11]], True, 4)
        self.bad_dts([[0, 1, 4, 9, 11]], 1, 4.0)
        self.bad_dts([[0, 1, 4, 9, 11.0]], 1, 4)
        self.bad_dts([[0, True, 4, 9, 11]], 1, 4)
        self.bad_dts([[False, 1, 4, 9, 11]], 1, 4)
        self.bad_dts([[1, 2, 5, 10, 12]], 1, 4)  # not starting at 0
        self.bad_dts([[0, 4, 1, 9, 11]], 1, 4)   # not increasing
        self.bad_dts([[0, 1, 1, 9, 11]], 1, 4)   # repeated mark
        self.bad_dts([[0, 1, 4, 9]], 1, 4)       # wrong size
        self.bad_dts([[0, 1, 4, 9, 11]], 2, 4)   # wrong n
        self.bad_dts([], 0, 4)                   # n too small
        self.bad_dts([{0, 1, 4, 9, 11}], 1, 4)   # set container
        self.bad_dts([[0, -1, 4, 9, 11]], 1, 4)


# -------------------------------------------------- randomized cross-checks

def random_valid_family(rng, v, k, max_blocks):
    """Greedy random valid family, using its own little distance bookkeeping."""
    used = set()
    blocks = []
    for _ in range(40 * max_blocks):
        if len(blocks) >= max_blocks:
            break
        B = rng.sample(range(v), k)
        ds = [min((a - b) % v, (b - a) % v) for a, b in combinations(B, 2)]
        if len(set(ds)) != len(ds) or any(2 * d == v for d in ds) or used & set(ds):
            continue
        used |= set(ds)
        blocks.append(B)
    return blocks


class RandomCrossChecks(unittest.TestCase):

    def test_cyclic_random(self):
        rng = random.Random(20261126)
        n_valid = n_invalid = 0
        for trial in range(4000):
            v = rng.randint(3, 130)
            k = rng.randint(2, min(6, v))
            mode = trial % 4
            if mode == 0:      # pure random family
                blocks = [rng.sample(range(v), k) for _ in range(rng.randint(0, 4))]
            elif mode == 1:    # greedy valid
                blocks = random_valid_family(rng, v, k, rng.randint(1, 8))
            elif mode == 2:    # greedy valid, then mutate one point
                blocks = random_valid_family(rng, v, k, rng.randint(1, 8))
                if blocks:
                    bi = rng.randrange(len(blocks))
                    B = list(blocks[bi])
                    choices = [x for x in range(v) if x not in B]
                    if choices:
                        B[rng.randrange(k)] = rng.choice(choices)
                    blocks[bi] = B
            else:              # greedy valid plus an antipodal or random extra block
                blocks = random_valid_family(rng, v, k, rng.randint(0, 5))
                if v % 2 == 0 and k >= 2 and rng.random() < 0.5:
                    a = rng.randrange(v)
                    rest = [x for x in range(v) if x not in (a, (a + v // 2) % v)]
                    blocks.append([a, (a + v // 2) % v] + rng.sample(rest, k - 2))
                else:
                    blocks.append(rng.sample(range(v), k))
            ok_a, _, un_a = pv.cyclic_impl_a(blocks, v, k)
            ok_b, _, un_b = pv.cyclic_impl_b(blocks, v, k)
            ok_c, un_c = brute_cyclic(blocks, v)
            self.assertEqual((ok_a, un_a), (ok_b, un_b), msg=repr((blocks, v, k)))
            self.assertEqual((ok_a, un_a), (ok_c, un_c), msg=repr((blocks, v, k)))
            self.assertEqual(outcome_cyclic(blocks, v, k), (ok_c, un_c))
            if ok_a:
                n_valid += 1
                self.assertEqual((v - 1) // 2 - len(un_a), len(blocks) * comb(k, 2))
            else:
                n_invalid += 1
        self.assertGreater(n_valid, 800)
        self.assertGreater(n_invalid, 800)
        print(f"\n  cyclic random: {n_valid} valid, {n_invalid} invalid families agree")

    def test_dts_random(self):
        rng = random.Random(4242)
        n_valid = n_invalid = 0
        for trial in range(4000):
            n = rng.randint(1, 3)
            k = rng.randint(1, 4)
            M = rng.randint(k, 40)
            rulers = []
            used = set()
            greedy = trial % 2 == 1
            tries = 0
            while len(rulers) < n:
                R = [0] + sorted(rng.sample(range(1, M + 1), k))
                ds = {b - a for a, b in combinations(R, 2)}
                tries += 1
                if greedy and tries < 200 and (len(ds) < comb(k + 1, 2) or ds & used):
                    continue
                used |= ds
                rulers.append(R)
            ok_a, _, sc_a, un_a = pv.dts_impl_a(rulers, n, k)
            ok_b, _, sc_b, un_b = pv.dts_impl_b(rulers, n, k)
            ok_c, sc_c, un_c = brute_dts(rulers)
            self.assertEqual((ok_a, sc_a, un_a), (ok_b, sc_b, un_b), msg=repr(rulers))
            self.assertEqual((ok_a, sc_a, un_a), (ok_c, sc_c, un_c), msg=repr(rulers))
            self.assertEqual(outcome_dts(rulers, n, k), (ok_c, sc_c, un_c))
            n_valid += ok_a
            n_invalid += not ok_a
        self.assertGreater(n_valid, 800)
        self.assertGreater(n_invalid, 800)
        print(f"\n  dts random: {n_valid} valid, {n_invalid} invalid sets agree")


# ------------------------------------------------- pk_profiles enumerators

class ProfileEnumerators(unittest.TestCase):

    def test_multisets_vs_brute(self):
        from itertools import combinations_with_replacement
        import pk_profiles as pp
        rng = random.Random(7)
        for _ in range(300):
            vals = sorted(set(rng.sample(range(0, 16), rng.randint(1, 6))))
            p = rng.randint(1, 6)
            target = rng.randint(0, 60)
            brute = sorted(t for t in combinations_with_replacement(vals, p) if sum(t) == target)
            self.assertEqual(sorted(pp.multisets(vals, p, target)), brute)

    def test_partitions_vs_brute(self):
        from itertools import product
        import pk_profiles as pp
        for n in range(1, 8):
            for max_part in range(1, 8):
                for max_parts in range(1, 8):
                    brute = set()
                    for r in range(1, max_parts + 1):
                        for t in product(range(1, max_part + 1), repeat=r):
                            if sum(t) == n:
                                brute.add(tuple(sorted(t, reverse=True)))
                    self.assertEqual(sorted(pp.partitions(n, max_part, max_parts)), sorted(brute))

    def test_divisor_counts_direct(self):
        # per-block count of distances divisible by d equals sum C(r_i,2) on random blocks
        rng = random.Random(11)
        for _ in range(2000):
            v = rng.randint(4, 200)
            divs = [d for d in range(2, v) if v % d == 0]
            if not divs:
                continue
            d = rng.choice(divs)
            k = rng.randint(2, min(6, v))
            B = rng.sample(range(v), k)
            direct = sum(1 for a, b in combinations(B, 2) if min((a - b) % v, (b - a) % v) % d == 0)
            r = [sum(1 for x in B if x % d == c) for c in range(d)]
            self.assertEqual(direct, sum(comb(x, 2) for x in r))
            if v % 2 == 0:
                odd = sum(1 for a, b in combinations(B, 2) if min((a - b) % v, (b - a) % v) % 2 == 1)
                ev = sum(1 for x in B if x % 2 == 0)
                self.assertEqual(odd, ev * (k - ev))

    def test_expectations(self):
        import pk_profiles as pp
        profs = [pp.profile(v, k, "t") for v, k in pp.TARGETS + pp.CONTROLS]
        for claim, ok, detail in pp.expectation_checks(profs):
            self.assertTrue(ok, f"{claim}: {detail}")


# ------------------------------------------------------------------- CLI

class Cli(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        os.makedirs(TMP, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TMP, ignore_errors=True)

    def run_cli(self, kind, name, text):
        path = os.path.join(TMP, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        r = subprocess.run([sys.executable, os.path.join(HERE, "pk_verify.py"), kind, path],
                           capture_output=True, text=True)
        return r.returncode, r.stdout.splitlines()

    def test_cyclic_json_pass(self):
        rc, out = self.run_cli("cyclic", "a.json", json.dumps(
            {"v": 41, "k": 5, "blocks": [[0, 1, 4, 11, 29], [0, 2, 8, 17, 22]], "note": "x"}))
        self.assertEqual(rc, 0)
        self.assertEqual(len(out), 1)
        self.assertTrue(out[0].startswith("PASS"), out)
        self.assertIn("blocks=2 bound=2 unused=[]", out[0])

    def test_cyclic_jsonl_mixed(self):
        lines = [json.dumps({"v": 7, "k": 3, "blocks": [[0, 1, 3]]}),
                 "",
                 json.dumps({"v": 7, "k": 3, "blocks": [[0, 1, 2]]}),
                 json.dumps({"v": 8, "k": 2, "blocks": [[0, 4]]}),
                 '{"v": 7, "k": 3, "blocks": [[0, 1.0, 3]]}',
                 '{"v": 7, "k": 3, "blocks": [[0, true, 3]]}',
                 '{"v": 7, "k": 3}',
                 "not json",
                 json.dumps({"v": 19, "k": 3, "blocks": [[0, 1, 3]]})]
        rc, out = self.run_cli("cyclic", "b.jsonl", "\n".join(lines) + "\n")
        self.assertEqual(rc, 1)
        self.assertEqual([s.split()[0] for s in out],
                         ["PASS", "FAIL", "FAIL", "FAIL", "FAIL", "FAIL", "FAIL", "PASS"])
        self.assertIn("blocks=1 bound=1 unused=[]", out[0])
        self.assertIn("blocks=1 bound=3 unused=[4, 5, 6, 7, 8, 9]", out[7])

    def test_dts_cli(self):
        rc, out = self.run_cli("dts", "c.json", json.dumps({"n": 1, "k": 4, "rulers": [[0, 1, 4, 9, 11]]}))
        self.assertEqual(rc, 0)
        self.assertIn("scope=11 unused=[6]", out[0])
        rc, out = self.run_cli("dts", "d.jsonl", json.dumps({"n": 1, "k": 2, "rulers": [[0, 1, 2]]}))
        self.assertEqual(rc, 1)
        self.assertTrue(out[0].startswith("FAIL"))

    def test_empty_file_fails(self):
        rc, out = self.run_cli("cyclic", "e.jsonl", "\n")
        self.assertEqual(rc, 1)

    def test_bom_and_dup_keys(self):
        rc, out = self.run_cli("cyclic", "f.json", "﻿" + json.dumps({"v": 7, "k": 3, "blocks": [[0, 1, 3]]}))
        self.assertEqual(rc, 0, out)
        rc, out = self.run_cli("cyclic", "g.json", '{"v": 7, "k": 3, "blocks": [[0,1,2]], "blocks": [[0,1,3]]}')
        self.assertEqual(rc, 1, out)
        rc, out = self.run_cli("cyclic", "h.json", '{"v": NaN, "k": 3, "blocks": [[0,1,3]]}')
        self.assertEqual(rc, 1, out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
