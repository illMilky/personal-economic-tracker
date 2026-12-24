import unittest
from datetime import datetime
from zoneinfo import ZoneInfo
from release_freshness import next_release, release_text
NOW = datetime(2026,12,24,15,0,tzinfo=ZoneInfo("America/New_York"))

def metric(frequency, observed, **quality):
    return {"observation_date": observed, "quality": {"frequency": frequency, **quality}}

class NextReleaseTests(unittest.TestCase):
    def test_calendar(self):
        self.assertEqual(next_release("core_pce_yoy", metric("monthly","2026-11-01"),NOW),{"date":"2027-01-28","kind":"scheduled"})
        self.assertEqual(next_release("sahm",metric("monthly","2026-11-01"),NOW),{"date":"2027-01-08","kind":"expected"})
        self.assertEqual(next_release("gdpnow",metric("nowcast","2026-10-01",next_publisher_update_date="2027-01-04"),NOW)["date"],"2027-01-04")
    def test_weekly_and_policy(self):
        self.assertEqual(next_release("initial_claims",metric("weekly","2026-12-19"),NOW),{"date":"2026-12-31","kind":"expected"})
        self.assertEqual(next_release("continuing_claims",metric("weekly","2026-12-12"),NOW)["date"],"2026-12-31")
        self.assertEqual(next_release("fed_midpoint",metric("policy","2026-12-24"),NOW,[{"end":"2027-01-27"}])["kind"],"policy")
    def test_missing_and_daily(self):
        self.assertIsNone(next_release("vix",metric("daily","2026-12-23"),NOW))
        self.assertIsNone(next_release("potential_gdp",metric("quarterly","2026-07-01"),NOW)["date"])
        self.assertIsNone(next_release("initial_claims",metric("weekly","2026-12-01"),NOW)["date"])
        self.assertIsNone(next_release("fed_midpoint",metric("policy","2026-12-24"),NOW,[{"end":"2027-01-27"}],"failed")["date"])
        self.assertEqual(release_text(metric("quarterly",None,next_release={"date":None,"kind":"unannounced"})),"Next release: not announced")

if __name__ == "__main__":
    unittest.main(verbosity=2)
