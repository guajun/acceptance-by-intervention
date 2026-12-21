import unittest
from collections import Counter
from itertools import combinations

import blind
import lamps
import snapshots as z
import study


class LampTest(unittest.TestCase):
    def test_pairs_match_collision_formula(self):
        self.assertEqual(len(lamps.SWAPS), 1128)
        for frames in lamps.patterns().values():
            codes = Counter(tuple(i in f for f in frames) for i in lamps.PINS)
            collisions = sum(n * (n - 1) // 2 for n in codes.values())
            self.assertEqual(len(lamps.trial(frames)["same_as_good"]), collisions)

    def test_known_pair_versus_unknown_pair(self):
        data = dict(lamps.cases())
        for name, misses, catches in (("spot-3-7", 1035, True), ("odd-even", 552, False),
                                      ("two-bits", 264, False), ("bits-0-2", 264, True)):
            missed = data[name]["same_as_good"]
            self.assertEqual(len(missed), misses)
            self.assertEqual((3, 7) not in missed, catches)
        bits = lamps.patterns()["six-bits"]
        self.assertEqual(min(len(lamps.trial(pair)["same_as_good"])
                             for pair in combinations(bits, 2)), 264)

    def test_missing_frame(self):
        frames = lamps.patterns()
        self.assertEqual(len(lamps.trial(frames["six-bits"], 0)["same_as_good"]), 23)
        for t in range(7):
            result = lamps.trial(frames["parity"], t)
            self.assertEqual(result["same_as_good"], [])
            self.assertEqual(result["good_if_guarded"], "pass")

    def test_blind_material(self):
        trials = blind.deck(444)
        self.assertEqual(trials, blind.deck(444))
        strata = Counter((pair is None, lost) for pair, lost in trials)
        self.assertEqual(strata, {(True, True): 2, (False, True): 2,
                                  (False, False): 4, (True, False): 4})
        for pair, lost in trials:
            lines = list(blind.card((pair, lost), "parity"))
            self.assertEqual(len(lines), 14)
            self.assertEqual(sum("[missing]" in row for row in lines), int(lost))
            differs = any(a[8:] != b[8:] for a, b in zip(lines[::2], lines[1::2])
                          if "[missing]" not in b)
            self.assertEqual(differs, pair is not None)


class SnapshotTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(z.cases())

    def group(self, reader):
        return [r for r in self.rows if r["reader"] == reader]

    def test_labels_against_literal_manifest(self):
        expected = [("a", "edit"), ("b", "keep"), ("c", "new")]
        for r in self.group("clear"):
            self.assertEqual(sorted(r["after_clear"]) == expected, r["truth"] == "good")
        unchanged = [r for r in self.group("clear") if r["truth"] == "bad"
                     and sorted(r["before_clear"]) == sorted(z.OLD)]
        self.assertEqual(len(unchanged), 5)

    def test_same_count_different_blind_spots(self):
        def passes(rule):
            return {r["policy"] for r in self.group("clear")
                    if r["truth"] == "bad" and r["verdicts"][rule] == "pass"}

        self.assertEqual(passes("count"), {"stale", "no-edit", "swap-ac", "corrupt-b"})
        self.assertEqual(passes("a+c") - passes("a+d"), {"no-delete"})
        self.assertEqual(passes("a+d") - passes("a+c"), {"no-add"})
        self.assertFalse(passes("exact"))

    def test_bad_observer(self):
        hidden = self.group("hide-c")
        self.assertEqual(study.score(hidden, "exact", "good"), ["2/2", "0/2", "0/2"])
        self.assertEqual(study.score(hidden, "guarded", "good"), ["0/2", "2/2", "0/2"])
        self.assertEqual(study.score(hidden, "guarded", "bad"), ["0/7", "7/7", "0/7"])
        targeted = self.group("target-only-d")
        self.assertEqual(study.score(targeted, "guarded", "bad"), ["1/7", "0/7", "0/7"])
        self.assertEqual(study.score(targeted, "audit", "bad"), ["0/7", "2/7", "0/7"])
        conflicts = {r["policy"] for r in targeted if r["verdicts"]["audit"] == "unknown"}
        self.assertEqual(conflicts, {"no-delete", "stale"})

    def test_limits(self):
        self.assertEqual(z.check(None, "audit", ran=False), "not-run")
        self.assertEqual(z.check(None, "exact"), "unknown")
        self.assertEqual(z.check((), "exact"), "fail")
        self.assertEqual(z.check(z.NOW, "guarded"), "unknown")
        # Both views could point at the same wrong archive and still agree.
        target = z.read(z.export("no-delete", z.NOW))
        output = z.read(z.export("copy", z.NOW))
        self.assertNotEqual(target, output)
        self.assertEqual(z.check(output, "audit", z.controls("clear"), ["a", "b", "c"]), "pass")


if __name__ == "__main__":
    unittest.main()
