"""Offline tests execute the production activity/reconciliation/quality block."""
import unittest, tempfile, json
from pathlib import Path
from datetime import datetime, date, timezone
from copy import deepcopy
from unittest.mock import patch
from zoneinfo import ZoneInfo
from release_freshness import monthly_quality, parse_gdpnow, forecast_quality

SOURCE="https://fred.stlouisfed.org/graph/fredgraph.csv?id=TEST"
NOW=datetime(2026,12,4,tzinfo=timezone.utc)
CODE=(Path(__file__).resolve().parent/"update.py").read_text()
BLOCK=compile(CODE[CODE.index("# Activity describes"):CODE.index('payload={"quality_summary"')],"update.py:activity","exec")

def metric(value=100,day="2026-11-01",stale=False):
    return dict(value=value,observation_date=day,stale=stale,source=SOURCE,label="Test",unit="index",retrieved_at=NOW.isoformat())

class ActivityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.data=Path(self.tmp.name)
    def run_case(self,prior,current,key="test",rows=None,frequency="monthly",cached=False):
        env=dict(cached_series={"TEST"} if cached else set(),DATA=self.data,NOW=NOW,ET=NOW,date=date,datetime=datetime,json=json,old={key:deepcopy(prior)},metrics={key:deepcopy(current)},SOURCES=[(key,"Test","index",None)],registry={key:{"frequency":frequency}},fred_rows=lambda series:(rows if rows is not None else [("2026-10-01",90),("2026-11-01",100)],SOURCE))
        with patch('release_freshness.read_gdpnow', return_value=None):
            exec(BLOCK,env)
        return env["metrics"][key],env["events"],env["reconciliation"]
    def test_new_same_value(self):
        m,e,_=self.run_case(metric(),metric(day="2026-12-01"))
        self.assertEqual(m["activity"]["type"],"new_observation")
        self.assertEqual(len(e),1)
    def test_revision(self):
        m,e,_=self.run_case(metric(),metric(101))
        self.assertEqual(m["activity"]["type"],"observed_revision")
        self.assertEqual(e[0]["previous_value"],100)
    def test_forecast_and_quote(self):
        for key,kind in [("gdpnow","forecast_update"),("silver","quote_update")]:
            m,_,_=self.run_case(metric(),metric(101),key)
            self.assertEqual(m["activity"]["type"],kind)
    def test_failure_recovery(self):
        m,e,_=self.run_case(metric(),metric(stale=True))
        self.assertEqual(m["quality"]["state"],"source_error")
        self.assertEqual(len(e),1)
        _,e,_=self.run_case(m,metric(stale=True))
        self.assertEqual(e,[])
        m,e,_=self.run_case(m,metric())
        self.assertEqual(m["activity"]["type"],"source_recovery")
        self.assertEqual(len(e),1)
    def test_historical_revision_and_duplicate(self):
        m,e,r=self.run_case(metric(),metric())
        self.assertEqual(r["baseline_series"],1)
        self.assertEqual(e,[])
        rows=[("2026-10-01",91),("2026-11-01",100)]
        m,e,r=self.run_case(m,metric(),rows=rows)
        self.assertEqual(r["historical_revisions"],1)
        self.assertEqual((e[0]["previous_value"],e[0]["value"]),(90,91))
        _,e,r=self.run_case(m,metric(),rows=rows)
        self.assertEqual(e,[])
        self.assertEqual(r["historical_revisions"],0)
    def test_cached_reconciliation_preserves_baseline(self):
        self.run_case(metric(),metric())
        baseline=self.data/"fred_observations.json"
        prior=baseline.read_text()
        _,events,summary=self.run_case(metric(),metric(),cached=True)
        self.assertEqual(summary["checked_series"],0)
        self.assertEqual(events,[])
        self.assertEqual(baseline.read_text(),prior)
    def test_latest_revision_not_duplicated(self):
        self.run_case(metric(),metric())
        _,e,_=self.run_case(metric(),metric(101),rows=[("2026-10-01",90),("2026-11-01",101)])
        self.assertEqual(len(e),1)
    def test_freshness(self):
        for day,state in [("2026-11-01","current"),("2026-10-01","within_extended_cycle"),("2026-09-01","age_warning"),("2027-01-01","quality_warning")]:
            m,_,_=self.run_case(metric(day=day),metric(day=day))
            self.assertEqual(m["quality"]["state"],state)
    def test_regression_and_missing_date(self):
        m,_,_=self.run_case(metric(),metric(day="2026-10-01"))
        self.assertEqual(m["quality"]["state"],"quality_warning")
        m,_,_=self.run_case(metric(),metric(day=None))
        self.assertEqual(m["quality"]["state"],"quality_warning")
    def test_last_activity_persists(self):
        m,_,_=self.run_case(metric(),metric(101))
        n,e,_=self.run_case(m,metric(101))
        self.assertEqual(n["last_activity"],m["last_activity"])
        self.assertEqual(e,[])

class ReleaseTests(unittest.TestCase):
    def test_release_windows_and_expiry(self):
        def eastern(day):
            return datetime.fromisoformat(day).replace(tzinfo=ZoneInfo("America/New_York"))
        now = eastern("2026-12-21T11:27")
        self.assertEqual(monthly_quality("core_pce_index","2026-10-01",now)["state"],"current")
        self.assertEqual(monthly_quality("real_policy_rate","2026-10-01",now)["expected_observation_period"],"2026-10")
        self.assertEqual(monthly_quality("jolts","2026-10-01",now)["next_scheduled_release_at"],"2027-01-05T10:00:00-05:00")
        self.assertEqual(monthly_quality("jolts","2026-09-01",now)["state"],"age_warning")
        self.assertEqual(monthly_quality("core_pce_index","2026-10-01",eastern("2026-12-23T08:30"))["state"],"within_extended_cycle")
        self.assertEqual(monthly_quality("core_pce_index","2026-10-01",eastern("2026-12-24T08:30"))["state"],"age_warning")
        self.assertEqual(monthly_quality("core_pce_index","2026-11-01",eastern("2026-12-24T08:30"))["state"],"current")
        self.assertIsNone(monthly_quality("cpi","2026-10-01",now))
        self.assertIsNone(monthly_quality("jolts","2026-10-01",eastern("2028-01-01T00:00")))

    def test_forecast_date_and_rounded_value(self):
        card='<p class="data-value">1.5%%</p><p><strong>Fourth-Quarter GDPNow Estimate for 2026:Q4</strong></p><p><strong>Updated:</strong> December 17, 2026</p><p><strong>Next update:</strong> December 23, 2026</p>'
        parsed=parse_gdpnow(card)
        latest={"observation_date":"2026-10-01","value":1.4654}
        now=date(2026,12,21)
        item=forecast_quality(latest, now, parsed)
        self.assertEqual(item["state"],"current")
        self.assertEqual(item["publisher_updated_date"],"2026-12-17")
        self.assertEqual(forecast_quality({**latest,"value":2.9}, now, parsed)["state"],"age_warning")
        self.assertIsNone(forecast_quality(latest, date(2026,12,25), parsed))
        self.assertIsNone(parse_gdpnow("<p>Not a GDPNow card</p>"))

if __name__=="__main__":
    unittest.main(verbosity=2)

