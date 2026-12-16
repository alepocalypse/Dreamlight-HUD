import unittest

from ddvhud import catalog
from ddvhud.cookbook_data import RECIPE_MEALS
from ddvhud.duty_requirements import food_for
from ddvhud.recipes import RECIPES
from ddvhud.slot_duties import slot_reward
from ddvhud.spawns import spawn_for
from ddvhud.stock_data import FRUIT_TREES


class DecemberUpdate(unittest.TestCase):
    def test_stitchmas_cookies_in_the_cookbook(self):
        name = catalog.item_name(RECIPE_MEALS[2050000750])
        self.assertEqual(name, "Stitchmas Chili Cookies")
        self.assertEqual(RECIPES[name], "Wheat, Coconut, Vanilla, Chili Pepper, Sugarcane")

    def test_shade_toucan_and_its_food(self):
        critter = catalog.critter(120100112)
        self.assertEqual((critter.name, critter.needed), ("Shade Toucan", 1))
        self.assertEqual(catalog.companion(critter.companion).job, "Flower pick-up")
        lychee, count = FRUIT_TREES[30400282]
        self.assertEqual((catalog.item_name(lychee), count), (food_for("Toucans"), 2))
        self.assertEqual(spawn_for(lychee), {"how": "Foraging", "where": "Shipwreck Shores"})

    def test_keepsake_sea_uses_dreamlight_rewards(self):
        self.assertEqual(slot_reward(2110000033, "1540000209"), {"currency": "Dreamlight", "amount": 100})
