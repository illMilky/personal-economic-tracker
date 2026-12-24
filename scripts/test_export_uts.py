"""Offline UTS integration tests; no network or live data writes."""
import json
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy
from unittest.mock import patch
from jsonschema import Draft202012Validator, FormatChecker
import export_uts as exporter

ROOT=Path(__file__).resolve().parents[1]
STAMP="2026-12-04T23:00:00+00:00"
class ExportTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        (self.root/"config").mkdir()
        (self.root/"data").mkdir()
        registry=json.loads((ROOT/"config/delta_registry.json").read_text())
        (self.root/"config/delta_registry.json").write_text(json.dumps(registry))
        self.registry=registry
        self.schema=json.loads((ROOT/"schemas/1.0.0.json").read_text())
        self.report={"last_checked_utc":STAMP,"fomc_meetings":[],"metrics":{},"historical_reconciliation":{"errors":{}}}
        for key in registry["metrics"]:
            self.report["metrics"][key]={"label":key,"unit":"percent","value":2,"observation_date":"2026-12-01","stale":False,"quality":{"state":"current"},"period_deltas":{"primary":{"value":1},"secondary":{"value":2}}}
        self.prior=deepcopy(self.report)
        self.prior["last_checked_utc"]="2026-12-04T22:00:00+00:00"
        self.previous={"data":self.prior,"last_successful_update":"2026-12-04T22:00:00Z"}
        p=patch.object(exporter,"ROOT",self.root)
        p.start()
        self.addCleanup(p.stop)
    def build(self,failed=False,previous=None):
        result=exporter.build(self.report,self.previous if previous is None else previous,failed)
        Draft202012Validator(self.schema,format_checker=FormatChecker()).validate(result)
        sources={s["id"] for s in result["sources"]}
        for item in result["metrics"]+result["changes"]+result["events"]+result["errors"]:
            self.assertIn(item["source_id"],sources)
        return result
    def ledger(self,*events):
        (self.root/"data/activity.jsonl").write_text("".join(json.dumps(e)+"\n" for e in events))
    def event(self,key,kind,**extra):
        return dict(metric=key,type=kind,label=key,detected_at=STAMP,observation_date="2026-11-01",previous_value=1,value=2,**extra)
    def test_schema_and_legacy(self):
        r=self.build()
        self.assertEqual(r["schema_version"],"1.0.0")
        self.assertEqual(len(r["metrics"]),len(self.registry["metrics"]))
        self.assertEqual(r["status"],"healthy")
        self.assertEqual(r["changes"],[])
    def test_presentation_passthrough(self):
        r=self.build()
        for key,m in r["data"]["economic_presentation"]["metrics"].items():
            self.assertEqual(m["display"],self.registry["metrics"][key]["display"])
            self.assertEqual(m["period_deltas"],self.report["metrics"][key]["period_deltas"])
            self.assertEqual(m["delta_unit"],self.registry["metrics"][key]["delta_unit"])
    def test_requested_comparison_periods_are_visible(self):
        exported=self.build()['data']['economic_presentation']['metrics']
        for key in ('effr','core_pce_mom'):
            self.assertEqual(exported[key]['display']['periods'],['primary','secondary'])
            self.assertEqual(set(exported[key]['period_deltas']),{'primary','secondary'})
    def test_source_attribution(self):
        self.report["metrics"]["real_policy_rate"]["source"]=exporter.FRED+"DFEDTARL"
        r=self.build()
        self.assertEqual(next(s["url"] for s in r["sources"] if s["id"]=="fred_dfedtaru"),exporter.FRED+"DFEDTARU")
    def test_event_mapping(self):
        cases=[("unemployment","new_observation","modified"),("core_pce_index","historical_revision","revised"),("gdpnow","forecast_update","modified"),("silver","quote_update","modified"),("fed_lower","first_observation","added"),("sp500","source_recovery","modified"),("vix","source_error","modified"),("payrolls","observed_revision","revised")]
        self.ledger(*(self.event(k,t) for k,t,_ in cases))
        r=self.build()
        self.assertEqual({c["record_id"]:c["kind"] for c in r["changes"]},{k:v for k,_,v in cases})
        self.assertEqual(len(r["data"]["economic_activity"]["events"]),len(cases))
    def test_duplicate_and_replay(self):
        e=self.event("unemployment","historical_revision",series="UNRATE")
        old={**e,"detected_at":"2026-12-03T23:00:00+00:00"}
        self.ledger(e,e,old)
        r=self.build()
        self.assertEqual(len(r["changes"]),1)
        self.assertEqual(r["changes"],self.build(previous=r)["changes"])
    def test_partial_failure(self):
        m=self.report["metrics"]["silver"]
        m.update(stale=True,quality={"state":"source_error"})
        self.ledger(self.event("silver","source_error"))
        r=self.build()
        self.assertEqual(r["status"],"degraded")
        self.assertIsNone(r["data"]["economic_presentation"]["metrics"]["silver"]["period_deltas"])
        self.assertEqual(r["data"]["economic_activity"]["quality_summary"]["source_error"],1)
    def test_total_failure(self):
        self.ledger(self.event("silver","quote_update"))
        r=self.build(failed=True)
        self.assertEqual(r["status"],"failed")
        self.assertEqual(r["changes"],[])
        self.assertEqual(r["last_successful_update"],self.previous["last_successful_update"])
        self.assertTrue(all(m["period_deltas"] is None for m in r["data"]["economic_presentation"]["metrics"].values()))
        self.assertEqual(r["data"]["economic_activity"]["quality_summary"],{"source_error":len(self.registry["metrics"])})
    def test_quality_and_reconciliation(self):
        self.report["metrics"]["unemployment"]["quality"]={"state":"age_warning"}
        self.report["metrics"]["gdpnow"]["quality"]={"state":"forecast_freshness_unverified"}
        self.report["historical_reconciliation"]["errors"]={"UNRATE":"test failure"}
        r=self.build()
        self.assertEqual(r["status"],"degraded")
        self.assertEqual({e["code"] for e in r["errors"]},{"age_warning","historical_reconciliation_error"})
        self.assertEqual(r["data"]["economic_activity"]["quality_summary"]["forecast_freshness_unverified"],1)
    def test_recovery(self):
        self.ledger(self.event("silver","source_recovery"))
        r=self.build()
        self.assertEqual(r["status"],"healthy")
        self.assertEqual(r["data"]["economic_activity"]["events"][0]["type"],"source_recovery")
        self.assertIsNotNone(r["data"]["economic_presentation"]["metrics"]["silver"]["period_deltas"])

if __name__=="__main__":
    unittest.main(verbosity=2)
