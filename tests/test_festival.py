import unittest
from datetime import datetime, timezone

from ddvhud.report import build_report


def festival(mask, day=16, hour=0, minute=0):
    events = {"WinterFloatingFestival2026": {"CompletedPuzzleMask": mask, "CompletedPuzzleMaskSeen": 4095},
              "HauntedFloatingFestival2026": {"CompletedPuzzleMask": 4095}}
    return build_report({"FloatingFestival": {"Events": events}},
                        datetime(2026, 12, day, hour, minute, tzinfo=timezone.utc))["winter_festival"]


class Festival(unittest.TestCase):
    def test_only_winter_completions_count(self):
        for mask, solved in [(0, []), (1 << 17 | 129, [1, 8]), (4095, list(range(1, 13)))]:
            rows = festival(mask, 24)["puzzles"]
            self.assertEqual([i for i, p in enumerate(rows, 1) if p["done"]], solved)
            self.assertEqual(rows[0]["reward"], "Taupe Winter Hat")

    def test_schedule(self):
        self.assertIsNone(festival(0, 8))
        for day, count in [(9, 7), (16, 9), (23, 12)]:
            self.assertEqual(sum(not p["opens"] for p in festival(0, day)["puzzles"]), count)
        self.assertEqual(festival(0, 31, 23, 58)["days_left"], 1)
        self.assertIsNone(festival(0, 31, 23, 59))

    def test_missing_or_malformed(self):
        self.assertIsNone(build_report({}, datetime(2026, 12, 16, tzinfo=timezone.utc))["winter_festival"])
        for mask in (None, -1, "1", True):
            self.assertIsNone(festival(mask))
