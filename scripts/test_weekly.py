import unittest
import json
from datetime import datetime
from copy import deepcopy
from pathlib import Path
from weekly import render, GROUPS

ROOT=Path(__file__).resolve().parents[1]
class ReportTests(unittest.TestCase):
    def setUp(self):
        self.registry=json.loads((ROOT/"config/delta_registry.json").read_text())["metrics"]
        self.now=datetime.fromisoformat("2026-12-04T23:00:00+00:00")
        # Offline fixture: never let a live source outage break the refresh gate.
        self.latest={"last_checked_eastern":"2026-12-04 06:00 PM EST","metrics":{
            key:dict(label=key,source="https://example.com/data",unit="index",
                     value=100,observation_date="2026-12-04",stale=False,
                     period_deltas={}) for key in self.registry
        }}
    def report(self,events=()):
        return render(self.latest,self.registry,events,self.now)
    def test_sections(self):
        report=self.report()
        for heading,_ in GROUPS:
            self.assertIn("## "+heading,report)
        for heading in ("Executive summary","Historical and observed revisions","Data quality","Upcoming confirmed FOMC meetings"):
            self.assertIn("## "+heading,report)
    def test_revision_and_duplicate(self):
        event=dict(metric="unemployment",label="Test revision",type="historical_revision",detected_at=self.now.isoformat(),observation_date="2026-01-01",previous_value=4,value=4.1,unit="percent")
        report=self.report([event,event])
        self.assertEqual(report.count("Test revision"),1)
    def test_stale(self):
        self.latest["metrics"]["silver"]["stale"]=True
        row=next(line for line in self.report().splitlines() if "| [silver]" in line)
        self.assertIn("Stale; comparisons withheld",row)
    def test_missing_comparison(self):
        self.latest["metrics"]["sp500"]["period_deltas"]={}
        row=next(line for line in self.report().splitlines() if "| [sp500]" in line)
        self.assertIn("previous available day: Unavailable",row)
    def test_forecast(self):
        event=dict(metric="gdpnow",label="Test forecast",type="forecast_update",detected_at=self.now.isoformat(),observation_date="2026-10-01",previous_value=2,value=3,unit="percent")
        self.assertIn("Forecast update: Test forecast",self.report([event]))
if __name__=="__main__":
    unittest.main(verbosity=2)
