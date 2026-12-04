"""Export native economic observations without changing collection or reports."""
import json
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "integration/latest.json"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="
CAL = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
SERIES = {"fed_lower":"DFEDTARL","fed_upper":"DFEDTARU","sp500":"SP500","treasury10":"DGS10","vix":"VIXCLS","core_pce_index":"PCEPILFE","core_pce_yoy":"PCEPILFE","core_pce_mom":"PCEPILFE"}
SERIES.update({"effr":"EFFR","headline_pce_index":"PCEPI","breakeven5":"T5YIE","unemployment":"UNRATE","payrolls":"PAYEMS","initial_claims":"ICSA","continuing_claims":"CCSA","sahm":"SAHMREALTIME","jolts":"JTSJOL","eci":"ECIALLCIV","gdp_growth":"A191RL1Q225SBEA","gdpnow":"GDPNOW","real_gdp":"GDPC1","potential_gdp":"GDPPOT","retail_sales":"RSAFS","industrial_production":"INDPRO","housing_starts":"HOUST","treasury3m":"DGS3MO","treasury2":"DGS2","spread10_2":"T10Y2Y","spread10_3m":"T10Y3M","sofr":"SOFR","credit_spread":"BAMLH0A0HYM2","nfci":"NFCI","stlfsi":"STLFSI4","wti":"DCOILWTICO","headline_pce_yoy":"PCEPI","headline_pce_mom":"PCEPI","core_pce_3m":"PCEPILFE","core_pce_6m":"PCEPILFE","fed_midpoint":"DFEDTARU","inflation_gap":"PCEPI","real_policy_rate":"DFEDTARU","payroll_growth":"PAYEMS"})
DERIVED = {"fed_midpoint": ("Federal funds target midpoint (derived)", FRED+"DFEDTARL,DFEDTARU"), "real_policy_rate": ("Real policy rate proxy (derived)", FRED+"DFEDTARL,DFEDTARU,PCEPI"), "inflation_gap": ("Headline PCE minus policy objective (derived)", FRED+"PCEPI")}
def utc(value):
    return datetime.fromisoformat(value.replace("Z","+00:00")).astimezone(timezone.utc).isoformat().replace("+00:00","Z")
def build(report, previous, failed=False, native_previous=None):
    now = utc(datetime.now(timezone.utc).isoformat())
    stamp = utc(report["last_checked_utc"])
    sources = {"fomc":dict(id="fomc",name="Federal Reserve FOMC calendar",url=CAL)}
    metrics, changes, errors = [], [], []
    old = {m["id"]:m for m in previous.get("metrics",[])}
    prior_native = (native_previous or previous.get("data",{})).get("metrics",{})
    same = previous.get("data",{}).get("last_checked_utc") == report["last_checked_utc"]
    for key,m in report["metrics"].items():
        sid = "silver_spot" if key=="silver" else "fred_"+SERIES[key].lower()
        url = m.get("source") or ("https://api.gold-api.com/price/XAG" if key=="silver" else FRED+SERIES[key])
        sources[sid] = dict(id=sid,name="Gold API indicative silver quote" if key=="silver" else "FRED "+SERIES[key],url=url if key=="silver" else FRED+SERIES[key])
        if key in DERIVED:
            name, url = DERIVED[key]
            sid = "derived_"+key
            sources[sid] = dict(id=sid,name=name,url=url)
        value = m.get("value")
        stale = failed or m.get("stale",False)
        prior = old.get(key,{}).get("previous_value") if same else prior_native.get(key,{}).get("value")
        delta = None if stale or prior is None or value is None else round(value-prior,5)
        metrics.append(dict(id=key,label=m["label"],value=value,unit=m["unit"],previous_value=prior,delta=delta,observation_date=m.get("observation_date"),source_id=sid,status=("missing" if value is None else "stale") if stale else "current"))
        if stale:
            errors.append(dict(code="source_unavailable",message="Metric refresh unsuccessful: "+key,source_id=sid,occurred_at=now))
    # Export only ledger events from this observation check; stable IDs on replay.
    activity_events = []
    ledger = ROOT/"data/activity.jsonl"
    metric_sources = {m["id"]:m["source_id"] for m in metrics}
    kinds = {"first_observation":"added","new_observation":"modified","observed_revision":"revised","historical_revision":"revised","forecast_update":"modified","historical_forecast_update":"modified","quote_update":"modified","source_error":"modified","source_recovery":"modified","observation_regression":"modified","invalid_observation":"modified"}
    seen = set()
    if ledger.exists() and not failed:
        with ledger.open(encoding="utf-8") as stream:
            for line in stream:
                if not line.strip(): continue
                event = json.loads(line)
                if utc(event["detected_at"]) != stamp: continue
                key, kind = event["metric"], event["type"]
                if key not in metric_sources or kind not in kinds: continue
                eid = "economic:"+hashlib.sha256(json.dumps(event,sort_keys=True).encode()).hexdigest()[:32]
                if eid in seen: continue
                seen.add(eid)
                sid = metric_sources[key]
                if event.get("series"):
                    sid = "fred_"+event["series"].lower()
                    sources[sid] = dict(id=sid,name="FRED "+event["series"],url=FRED+event["series"])
                activity_events.append({**event,"id":eid,"source_id":sid})
                changes.append(dict(id=eid,title=event["label"]+" — "+kind.replace("_"," "),kind=kinds[kind],detected_at=stamp,source_id=sid,record_id=key))
    for key,m in report["metrics"].items():
        quality = m.get("quality") or {}
        if not failed and not m.get("stale") and quality.get("state") in ("quality_warning","age_warning"):
            errors.append(dict(code=quality["state"],message="Metric quality warning: "+key,source_id=metric_sources[key],occurred_at=stamp))
    if not failed:
        for series,message in report.get("historical_reconciliation",{}).get("errors",{}).items():
            sid = "fred_"+series.lower()
            sources[sid] = dict(id=sid,name="FRED "+series,url=FRED+series)
            errors.append(dict(code="historical_reconciliation_error",message=series+": "+message,source_id=sid,occurred_at=stamp))
    calendar_failed = failed or bool(report.get("fomc_calendar_error"))
    if calendar_failed:
        errors.append(dict(code="calendar_unavailable",message="FOMC calendar refresh unsuccessful; retained dates may be stale.",source_id="fomc",occurred_at=now))
    events = [dict(id="fomc:"+m["start"],title="FOMC meeting"+(" (economic projections)" if m.get("projections") else ""),start=m["start"],end=m["end"],category="fomc_meeting",source_id="fomc",url=m["source"]) for m in report["fomc_meetings"]]
    if not calendar_failed and not same and (native_previous or previous.get("data")):
        before = {m["start"]:m for m in (native_previous or previous["data"]).get("fomc_meetings",[])}
        after = {m["start"]:m for m in report["fomc_meetings"]}
        for day,m in after.items():
            if before.get(day)!=m:
                changes.append(dict(id="fomc:"+day+":"+stamp,title="FOMC calendar entry "+("added" if day not in before else "changed"),kind="added" if day not in before else "modified",detected_at=stamp,source_id="fomc",record_id="fomc:"+day))
        for day,m in before.items():
            if day not in after and m["end"]>=stamp[:10]:
                changes.append(dict(id="fomc:"+day+":"+stamp,title="Future FOMC calendar entry removed",kind="removed",detected_at=stamp,source_id="fomc",record_id="fomc:"+day))
    status = "failed" if failed or (calendar_failed and all(m["status"]!="current" for m in metrics)) else "degraded" if errors else "healthy"
    last_success = stamp if status=="healthy" else previous.get("last_successful_update")
    if last_success is None and native_previous and not native_previous.get("fomc_calendar_error") and native_previous.get("metrics") and all(not m.get("stale") for m in native_previous["metrics"].values()):
        last_success = utc(native_previous["last_checked_utc"])
    # Tracker-specific extension: retain the universal 1.0.0 envelope.
    registry = json.loads((ROOT/"config/delta_registry.json").read_text())
    presentation = {}
    for key, m in report["metrics"].items():
        rule = registry["metrics"][key]
        presentation[key] = {"frequency":rule["frequency"],"display":rule["display"],"delta_unit":rule["delta_unit"],"period_deltas":None if failed or m.get("stale") else m.get("period_deltas"),"last_actual_rate_change":None if failed or m.get("stale") else m.get("last_actual_rate_change"),"three_month_average_jobs":None if failed or m.get("stale") else m.get("three_month_average_jobs")}
    quality_records = {}
    for key,m in report["metrics"].items():
        quality = dict(m.get("quality") or {})
        if failed:
            quality["state"] = "source_error"
        quality_records[key] = {"quality":quality,"activity":None if failed else m.get("activity"),"last_activity":m.get("last_activity")}
    quality_counts = {}
    for record in quality_records.values():
        state = record["quality"].get("state","unknown")
        quality_counts[state] = quality_counts.get(state,0)+1
    report = {**report,"economic_activity":{"version":1,"scope":"latest_observation_check","detected_at":stamp,"refresh_failed":failed,"events":activity_events,"metrics":quality_records,"quality_summary":quality_counts,"historical_reconciliation":None if failed else report.get("historical_reconciliation")},"economic_presentation":{"version":1,"registry_version":registry["version"],"metrics":presentation,"legacy_delta_semantics":"change_since_previous_retrieval"}}
    return dict(schema_version="1.0.0",tracker_id="personal-economic",tracker_name="Personal Economic Tracker",last_checked_at=now,last_successful_update=last_success,status=status,sources=list(sources.values()),metrics=metrics,changes=changes,events=events,data=report,errors=errors)
def main():
    previous = json.loads(TARGET.read_text()) if TARGET.exists() else {}
    report = json.loads((ROOT/"data/latest.json").read_text())
    prior_path = Path(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1]!="--failed" else None
    prior = json.loads(prior_path.read_text()) if prior_path and prior_path.exists() else None
    failed = "--failed" in sys.argv
    if failed and prior:
        report = prior
    result = build(report,previous,failed,prior)
    schema = json.loads((ROOT/"schemas/1.0.0.json").read_text())
    Draft202012Validator(schema,format_checker=FormatChecker()).validate(result)
    TARGET.parent.mkdir(exist_ok=True)
    temp = TARGET.with_suffix(".tmp")
    temp.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    temp.replace(TARGET)
if __name__=="__main__":
    main()
