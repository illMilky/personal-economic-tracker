"""Regression coverage for frequency-aware FRED retrieval."""
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from retrieval import FredRun, PUBLIC, can_reuse
from release_freshness import FRED_RETRIEVAL_POLICY, FRED_RELEASE_FAMILY, monthly_quality

ET = ZoneInfo("America/New_York")
def at(value):
    return datetime.fromisoformat(value).replace(tzinfo=ET)

def entry(series="PCEPI", checked="2026-12-22T08:45", obs="2026-10-01"):
    return {"retrieved_at": at(checked).isoformat(), "rows": [[obs, 123.4]],
            "url": PUBLIC+series}

class RetrievalTests(unittest.TestCase):
    def test_gate(self):
        now = at("2026-12-22T12:15")
        self.assertTrue(can_reuse("PCEPI", entry(), now))
        for series in ("SP500","ICSA","GDPPOT","SAHMREALTIME","GDPNOW","UNKNOWN"):
            self.assertFalse(can_reuse(series, entry(series), now))
        self.assertFalse(can_reuse("PCEPI", entry(obs="2026-09-01"), now))
        self.assertFalse(can_reuse("PCEPI", entry(checked="2026-12-21T18:45"), now))
        self.assertFalse(can_reuse("PCEPI", entry(checked="2026-12-22T18:45"), now))
        self.assertFalse(can_reuse("PCEPI", entry(), now, True))
        self.assertFalse(can_reuse("PCEPI", entry(checked="2026-12-23T08:45",obs="2026-11-01"), at("2026-12-23T12:15")))
        self.assertFalse(can_reuse("PCEPI", entry(checked="2026-12-24T08:45",obs="2026-11-01"), at("2026-12-24T12:15")))
        self.assertFalse(can_reuse("PCEPI", entry(checked="2026-12-27T08:45",obs="2026-11-01"), at("2026-12-27T12:15")))
        self.assertFalse(can_reuse("PCEPI", entry(checked="2028-01-01T08:45",obs="2027-11-01"), at("2028-01-01T12:15")))
        self.assertFalse(can_reuse("PCEPI", {**entry(),"rows":[["2026-10-01",float("nan")]]}, now))
    def test_gdp_revision_and_housing(self):
        self.assertFalse(can_reuse("GDPC1",entry("GDPC1","2026-12-23T08:45","2026-07-01"),at("2026-12-23T12:15")))
        self.assertEqual(monthly_quality("housing_starts","2026-10-01",at("2026-12-22T12:15"))["state"],"age_warning")
        self.assertEqual(monthly_quality("real_gdp","2026-07-01",at("2026-12-22T12:15"))["state"],"current")
        self.assertEqual(len(FRED_RETRIEVAL_POLICY),32)
        self.assertTrue(set(FRED_RELEASE_FAMILY) <= set(FRED_RETRIEVAL_POLICY))
    def test_persist_and_failure(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"cache.json"
            calls=[]
            def load(series):
                calls.append(series)
                return [("2026-10-01",123.4)],PUBLIC+series
            first=FredRun(path,at("2026-12-22T08:45"),load)
            first.get("PCEPI"); first.get("PCEPI"); first.get("SP500")
            first.save()
            later=FredRun(path,at("2026-12-22T12:15"),load)
            self.assertEqual(later.get("PCEPI"),first.get("PCEPI"))
            later.get("SP500")
            self.assertEqual(later.times["PCEPI"],first.times["PCEPI"])
            self.assertEqual(calls,["PCEPI","SP500","SP500"])
            self.assertEqual(later.save()["cached_series"],["PCEPI"])
            def broken(series):
                calls.append(series)
                raise RuntimeError("source error")
            forced=FredRun(path,at("2026-12-22T14:45"),broken,True)
            for _ in range(2):
                with self.assertRaises(RuntimeError):
                    forced.get("PCEPI")
            forced.save()
            self.assertNotIn("PCEPI",json.loads(path.read_text()))
            self.assertEqual(calls.count("PCEPI"),2)
            recovery=FredRun(path,at("2026-12-22T16:45"),load)
            recovery.get("PCEPI")
            self.assertEqual(recovery.cached,set())
            self.assertEqual(calls.count("PCEPI"),3)

if __name__ == "__main__":
    unittest.main(verbosity=2)
