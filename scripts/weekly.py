#!/usr/bin/env python3
"""Sunday economic briefing using stored observations and detected activity."""
import json
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"
GROUPS=[["01 — Monetary Policy",[["effr","Actual overnight unsecured federal funds rate."],["fed_midpoint","Center of the target range."],["real_policy_rate","Target midpoint minus historical headline PCE inflation (backward-looking proxy)."]]],["02 — Inflation & Price Stability",[["headline_pce_yoy","Annual overall consumer price growth."],["headline_pce_mom","Monthly overall consumer price growth."],["core_pce_yoy","Annual inflation excluding food and energy."],["core_pce_mom","Monthly inflation excluding food and energy."],["inflation_gap","Headline PCE minus the 2% objective."],["core_pce_3m","Three-month inflation compounded annually."],["core_pce_6m","Six-month inflation compounded annually."],["breakeven5","Market inflation compensation over five years."]]],["03 — Labor Market & Employment",[["unemployment","Share of labor force unemployed."],["payrolls","Total nonfarm employment."],["payroll_growth","Net jobs added or lost in a month."],["initial_claims","New unemployment insurance claims."],["continuing_claims","Ongoing unemployment insurance claims."],["sahm","Historical recession signal triggered at 0.50 pp."],["jolts","Unfilled job positions."],["eci","Employer compensation cost index."]]],["04 — Economic Growth & Activity",[["gdp_growth","Official annualized quarterly real GDP growth."],["gdpnow","Model estimate of quarterly GDP growth."],["real_gdp","Inflation-adjusted output."],["retail_sales","Nominal retail and food services sales."],["industrial_production","Manufacturing mining and utility output index."],["housing_starts","Annualized new residential construction starts."]]],["05 — Financial Conditions & Economic Stress",[["treasury3m","Short-term government yield."],["treasury2","Yield sensitive to expected policy rates."],["treasury10","Long-term government yield."],["spread10_2","Yield curve slope; negative means inversion."],["spread10_3m","Yield curve slope; negative means inversion."],["sofr","Overnight Treasury-secured funding rate."],["credit_spread","Extra yield on below-investment-grade corporate bonds."],["vix","Expected 30-day equity volatility."],["nfci","Positive means tighter-than-average financial conditions."],["stlfsi","Positive means above-average financial stress."]]],["06 — Financial Markets & Commodities",[["sp500","Large-cap US equity index."],["silver","Indicative silver spot quote."],["wti","Cushing WTI crude oil spot price."]]]]
def render(latest, registry, ledger, now):
    cutoff=now-timedelta(days=7)
    metrics=latest["metrics"]
    events=[]
    seen=set()
    for e in ledger:
        stamp=datetime.fromisoformat(e["detected_at"])
        token=json.dumps(e,sort_keys=True)
        if cutoff<stamp<=now and token not in seen:
            seen.add(token)
            events.append(e)
    events.sort(key=lambda e:e["detected_at"])
    def number(v):
        return "Unavailable" if v is None else f"{v:,.3f}".rstrip("0").rstrip(".") if v!=0 else "0"
    def delta(d):
        if not d or d.get("value") is None: return "Unavailable"
        return f"{d['value']:+,.3f}".rstrip("0").rstrip(".")+" "+d["unit"].replace("percent_change","%").replace("_"," ")+f" (baseline {d.get('baseline_date') or 'unknown'})"
    labels={"new_observation":"New observation","observed_revision":"Revision","historical_revision":"Historical revision","forecast_update":"Forecast update","historical_forecast_update":"Historical forecast update","first_observation":"First tracked observation"}
    meaningful=[e for e in events if e["type"] in labels and (registry.get(e["metric"],{}).get("frequency")!="daily" or "revision" in e["type"])]
    lines=["# Sunday Economic Review","",f"**Generated:** {now:%B %d, %Y %I:%M %p %Z}",f"**Detection window:** {cutoff:%Y-%m-%d %H:%M %Z} to {now:%Y-%m-%d %H:%M %Z}",f"**Latest tracker check:** {latest['last_checked_eastern']}","","## Executive summary","",f"- {len(meaningful)} tracked non-daily developments or revisions detected (including supporting series).",f"- {sum(e['type']=='source_error' for e in events)} source failure events; {sum(e['type']=='source_recovery' for e in events)} recovery events.","- Market comparisons below use the engine's observation-based periods, not changes between refreshes.",""]
    if not meaningful: lines.append("No qualifying developments recorded in the available activity ledger during this window.")
    for heading,entries in GROUPS:
        lines.extend(["","## "+heading,""])
        if heading.startswith("01"):
            lo,hi=metrics["fed_lower"],metrics["fed_upper"]
            mid=metrics["fed_midpoint"]
            stale=any(m.get("stale") for m in (lo,hi,mid))
            lines.append(f"**Target range:** {number(lo.get('value'))}%–{number(hi.get('value'))}%"+(" (stale)" if stale else ""))
            if not stale:
                lines.append("Last decision: "+delta(mid.get("period_deltas",{}).get("primary"))+"; YTD: "+delta(mid.get("period_deltas",{}).get("secondary")))
        lines.extend(["","| Metric | Latest reading | Observation | Comparisons |","|---|---:|---|---|"])
        for key,_ in entries:
            m=metrics[key]; rule=registry[key]
            if rule["display"]["classification"]=="supporting": continue
            parts=[]
            if not m.get("stale"):
                for p in rule["display"]["periods"]:
                    d=m.get("period_deltas",{}).get(p)
                    parts.append(rule[p].replace("_"," ")+": "+delta(d))
                if key=="payroll_growth" and m.get("three_month_average_jobs") is not None: parts.append("3M average: "+number(m["three_month_average_jobs"])+" jobs/month")
            else: parts=["Stale; comparisons withheld"]
            lines.append(f"| [{m['label']}]({m['source']}) | {number(m.get('value'))} {m['unit']} | {m.get('observation_date') or '—'} | {'; '.join(parts) or '—'} |")
        keys={k for k,_ in entries}
        if heading.startswith("01"): keys.update(("fed_lower","fed_upper"))
        developments=[e for e in meaningful if e["metric"] in keys and "revision" not in e["type"]]
        if developments:
            lines.extend(["","**Detected developments**",""])
            for e in developments:
                lines.append(f"- {labels[e['type']]}: {e['label']} — {number(e.get('previous_value'))} → {number(e.get('value'))} {e.get('unit','')} (period {e.get('observation_date')}; detected {e['detected_at']}).")
    lines.extend(["","## Historical and observed revisions",""])
    revisions=[e for e in events if e["type"] in ("historical_revision","observed_revision")]
    for e in revisions:
        lines.append(f"- {e['label']} ({e.get('observation_date')}): {number(e.get('previous_value'))} → {number(e.get('value'))} {e.get('unit','')}; detected {e['detected_at']}.")
    if not revisions: lines.append("No revisions detected in the available ledger.")
    lines.extend(["","## Upcoming confirmed FOMC meetings",""])
    if latest.get("fomc_calendar_error"): lines.append("Calendar refresh failed; retained dates may be stale.")
    for m in latest.get("fomc_meetings",[])[:3]:
        lines.append(f"- {m['start']} to {m['end']}"+(" — projections indicated" if m.get("projections") else ""))
    if not latest.get("fomc_meetings"): lines.append("No dates available.")
    lines.extend(["","[Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)","","## Data quality",""])
    for state,count in latest.get("quality_summary",{}).items(): lines.append(f"- {state.replace('_',' ')}: {count}")
    for key,m in metrics.items():
        state=m.get("quality",{}).get("state")
        if state in ("source_error","quality_warning","age_warning"): lines.append(f"- {m['label']}: {state.replace('_',' ')}")
    for series,error in latest.get("historical_reconciliation",{}).get("errors",{}).items(): lines.append(f"- Reconciliation warning: {series}: {error}")
    lines.extend(["","## Methodology","","- Detection timestamps are tracker retrieval times, not official publication timestamps. Ledger coverage begins when activity tracking was enabled.","- Weekly comparisons are anchored to each series' latest observation and available baseline, not a guaranteed Friday-to-Friday close. Other comparisons retain their labeled economic periods.","- GDPNow is a forecast; its observation date identifies the target quarter. Silver is indicative.","- Freshness is a calendar-age heuristic. No verified release calendar beyond FOMC is integrated.","","[Back to dashboard](../README.md)",""])
    return "\n".join(lines)
def main():
    latest=json.loads((DATA/"latest.json").read_text())
    registry=json.loads((ROOT/"config/delta_registry.json").read_text())["metrics"]
    path=DATA/"activity.jsonl"
    ledger=[json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []
    reports=ROOT/"reports"
    reports.mkdir(exist_ok=True)
    (reports/"sunday.md").write_text(render(latest,registry,ledger,datetime.now(ZoneInfo("America/New_York"))))
if __name__=="__main__":
    main()
