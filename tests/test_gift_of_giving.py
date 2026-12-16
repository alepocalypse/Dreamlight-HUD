import unittest
from datetime import datetime, timezone

from ddvhud.report import build_report


class GiftOfGiving(unittest.TestCase):
    def setUp(self):
        self.slot = {"MissionId": 2070001718, "State": "MissionSlotState_Available"}
        self.objects = [{"ItemID": 31400150}, {"ItemID": 31400156}, {"ItemID": 31400104}]
        self.profile = {"World": {
            "MissionSlots": {"1": {"Slots": [self.slot]}},
            "GridCollection": {"Grids": [{"ID": 42, "Objects": self.objects}]},
            "Villages": [{"Areas": {"4": {"GridIDs": [42]}}}],
        }}

    def events(self, day=16):
        return build_report(self.profile, datetime(2026, 12, day, 20, tzinfo=timezone.utc))["event_duties"]

    def test_live_slot_and_packages_even_without_achievements(self):
        self.assertEqual(self.events()[0]["notes"], ["Generosity (Mickey Mouse) — available",
                                                    "Hidden packages in Sunlit Plateau (2)"])
        self.objects.pop(0)
        self.slot["State"] = "MissionSlotState_OnGoing"
        self.assertEqual(self.events()[0]["notes"], ["Generosity (Mickey Mouse) — in progress",
                                                    "Hidden packages in Sunlit Plateau (1)"])
        self.slot["State"] = "MissionSlotState_Completed"
        self.objects.pop(0)
        self.assertEqual(self.events()[0]["notes"], ["Generosity (Mickey Mouse) — completed"])

    def test_reset_alone_does_not_change_slot_and_missing_data_is_not_zero(self):
        before = self.events()[0]["notes"]
        self.profile["LastDailyReset"] = "2026-12-17T05:00:00Z"
        self.assertEqual(self.events(17)[0]["notes"], before)
        self.slot.update(MissionId=2070001719, State="MissionSlotState_Available")
        self.objects.clear()
        self.assertEqual(self.events(17)[0]["notes"], ["Nourishment (Daisy Duck) — available"])
        self.slot.clear()
        self.assertEqual(self.events(17), [])

    def test_window(self):
        self.assertEqual(self.events(15), [])
        self.assertEqual(self.events(31), [])
