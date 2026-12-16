import importlib.util, os, sys, unittest

HERE = os.path.dirname(__file__)
TOOLS = os.path.join(HERE, "..", "tools")
sys.path.insert(0, TOOLS)
import pwpage, screenshot  # noqa: E402


class ShotPlan(unittest.TestCase):
    def test_default_is_light_and_dark_at_1100(self):
        self.assertEqual(screenshot.shot_plan(),
                         [("desktop-1100-light.png", 1100, "light"), ("desktop-1100-dark.png", 1100, "dark")])

    def test_scheme_and_width_narrow_it(self):
        self.assertEqual(screenshot.shot_plan("dark", 800), [("desktop-800-dark.png", 800, "dark")])

    def test_duty_mode_shots_are_named_for_it(self):
        self.assertEqual(screenshot.shot_plan("both", 400, duty=True),
                         [("duty-400-light.png", 400, "light"), ("duty-400-dark.png", 400, "dark")])


class VenvReexec(unittest.TestCase):
    def test_reexec_only_when_venv_exists_and_not_already_on_it(self):
        venv = os.path.join(HERE, "test_screenshot.py")  # any existing file stands in for the venv python
        self.assertEqual(pwpage.reexec_target("/usr/bin/python3", venv), venv)
        self.assertIsNone(pwpage.reexec_target(venv, venv))
        self.assertIsNone(pwpage.reexec_target("/usr/bin/python3", "/nonexistent/python"))


class DemoReport(unittest.TestCase):
    def test_exercises_states_the_real_save_lacks(self):
        r = screenshot.demo_report()
        self.assertEqual(r["status"], "ok")
        self.assertTrue(any(j["complete"] for j in r["companions"]["jobs"]))
        self.assertTrue(any(t["daily_talk_needed"] for t in r["todo"]))
        self.assertTrue(any(t["name"].startswith("Villager #") for t in r["todo"]))
        self.assertTrue(any(c["name"].startswith("Companion #") for c in r["companions"]["no_job"]))
        self.assertGreater(len(r["todo"]), 15)
        self.assertEqual(r["pick_up_fish"]["lines"], [{"zone": "Valley", "fish": 20}])
        self.assertEqual([(f["name"], f["trees"], f["zones"]) for f in r["fruit"]],   # emptiest first; Strawberry is stocked
                         [("Cherry", 2, ["Peaceful Meadow (2)"]), ("Apple", 4, ["Peaceful Meadow (3)", "Dazzle Beach (1)"])])

    def test_duty_mode_shows_a_double_a_triple_and_a_quad(self):
        sizes = {a["size"] for a in screenshot.demo_report()["actions"]}
        self.assertLessEqual({"Double", "Triple", "Quad", "Single"}, sizes)

    def test_duty_mode_ranks_rotating_duties_at_par_and_an_unknown_one_last_at_zero(self):
        actions = screenshot.demo_report()["actions"]
        values = {d["text"]: d["value"] for a in actions for d in a["duties"] if d["path"] in ("Dreamlight Duties", "Mist Duties")}
        self.assertEqual(values, {"Plant 5 Vegetables": 150, "Catch 3 Fish": 250, "Duty #7": 0})
        zeros = [a["label"] for a in actions if a["value"] == 0]   # the unknown duty and, while it runs, the Event's
        self.assertIn("Duty #7", zeros)
        self.assertEqual(actions[-1]["value"], 0)

    def test_profession_cards_show_mixed_and_all_max_states(self):
        cards = screenshot.demo_report()["professions"]
        # a card with Villagers below max and some at max, and one where everyone is at max
        self.assertTrue(any(c["villagers"] and c["done"] for c in cards))
        self.assertTrue(any(not c["villagers"] and len(c["done"]) > 1 for c in cards))
        self.assertTrue(any(c["villagers"] and not c["done"] for c in cards))


@unittest.skipUnless(os.path.exists(pwpage.VENV_PYTHON) and importlib.util.find_spec("playwright"),
                     "needs the project venv with Playwright (run with .venv/bin/python)")
class BrowserRun(unittest.TestCase):
    def test_festival_can_be_hidden_without_any_other_active_lists(self):
        from datetime import datetime, timezone
        from ddvhud.festival import winter_festival
        report = screenshot.demo_report()
        report.update(event_duties=[], plan=[], winter_festival=winter_festival(
            1, datetime(2026, 12, 16, tzinfo=timezone.utc)))
        with pwpage.app_page(width=800, scheme="dark", report=report) as (page, errors):
            self.assertIn("1/12 solved", page.inner_text("#festival"))
            self.assertEqual(page.locator("#festival .locked").count(), 3)
            toggle = page.get_by_label("Winter Floating Festival")
            toggle.uncheck()
            self.assertFalse(page.locator("#festival").is_visible())
            toggle.check()
            self.assertTrue(page.locator("#festival").is_visible())
            self.assertEqual(errors, [])

    def test_demo_renders_footer_without_errors(self):
        with pwpage.app_page(width=800, demo=True) as (page, errors):
            self.assertIn("Decode OK", page.inner_text("#meta"))
            self.assertEqual(errors, [])
            self.assertFalse(page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))

    def untick_event(self, page):
        """The demo's Trick-or-Treat Event duties are listed only while the Event runs (the demo is built at the real
        time); take them out so the rest of the page is the same all year."""
        box = page.get_by_label("Trick-or-Treat Event")
        if box.count():
            self.assertIn("Sugar Rush", page.inner_text("#actions"))
            self.assertIn("Trick-or-Treat Event · ", page.inner_text("#pathinfo"))
            box.uncheck()
            self.assertNotIn("Sugar Rush", page.inner_text("#actions"))

    def test_duty_mode_renders_badged_cards_and_remembers_its_own_list_choice(self):
        with pwpage.app_page(width=400, demo=True, path="/duty") as (page, errors):
            self.untick_event(page)
            self.assertEqual(page.eval_on_selector_all(".acard .badge", "els => els.map(e => e.textContent)"),
                             ["Quad", "Triple", "Double"])
            self.assertEqual(page.inner_text("#unclaimed"), "2 done, claim in game")
            self.assertIn("Haunting Elegance", page.inner_text("#actions"))
            page.get_by_label("Haunting Elegance").uncheck()
            self.assertNotIn("Haunting Elegance", page.inner_text("#actions"))
            self.assertEqual(page.evaluate("JSON.parse(localStorage.getItem('ddv-dutymode-off')).includes('Haunting Elegance')"), True)
            self.assertIsNone(page.evaluate("localStorage.getItem('ddv-duty-off')"))
            self.assertEqual(errors, [])
            self.assertFalse(page.evaluate("document.documentElement.scrollWidth > window.innerWidth"))

    def test_duty_mode_shows_only_game_rewards_and_re_ranks_when_a_list_is_unticked(self):
        cards = "els => els.map(c => (c.querySelector('h3') || c.querySelector('li > span')).firstChild.textContent)"
        with pwpage.app_page(width=400, demo=True, path="/duty") as (page, errors):
            self.untick_event(page)
            self.assertEqual(page.eval_on_selector_all(".acard", cards)[:3],
                             ["Catch fish at Dazzle Beach", "Catch 3 Fish", "Mine blue gems"])
            self.assertNotIn("≈", page.inner_text("body"))
            page.get_by_label("Haunting Elegance").uncheck()
            self.assertEqual(page.eval_on_selector_all(".acard", cards), [
                "Catch fish at Dazzle Beach", "Catch 3 Fish", "Mine blue gems", "Hang out with a mermaid princess",
                "Plant 5 Vegetables", "Buy something from Scrooge McDuck's Store", "Feed Sea Turtles their favorite food",
                "Duty #7"])
            self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
