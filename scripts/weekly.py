#!/usr/bin/env python3
"""Generate Friday/Sunday weekly snapshots from saved readings; no fabricated values."""
import csv, json, os
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"
REPORTS=ROOT/"reports"
REPORTS.mkdir(exist_ok=True)
now=datetime.now(ZoneInfo("America/New_York"))
kind=os.environ.get("REPORT_KIND") or ("friday" if now.weekday()==4 else "sunday")
if kind not in ("friday","sunday"): raise ValueError("REPORT_KIND must be friday or sunday")
latest=json.loads((DATA/"latest.json").read_text())
rows=list(csv.DictReader((DATA/"history.csv").open(newline="")))
cutoff=now-timedelta(days=7)
groups={}
for r in rows:
    try: checked=datetime.fromisoformat(r["checked_utc"]).astimezone(ZoneInfo("America/New_York"))
    except (ValueError,KeyError): continue
    if checked<cutoff or checked>now: continue
    try: value=float(r["value"])
    except (ValueError,KeyError): continue
    groups.setdefault(r["metric"],[]).append((checked,value,r["observation_date"]))
labels={
    "fed_lower":"Fed target lower bound (%)",
    "fed_upper":"Fed target upper bound (%)",
    "silver":"Silver (USD/troy oz)",
    "sp500":"S&P 500",
    "treasury10":"10-year Treasury yield (%)",
    "vix":"VIX",
    "core_pce_yoy":"Core PCE YoY (%)",
    "core_pce_mom":"Core PCE MoM (%)",
}
lines=[]
for key,label in labels.items():
    points=sorted(groups.get(key,[]))
    metric=latest["metrics"].get(key,{})
    if not points:
        lines.append(f"| {label} | — | — | — | No observations in last 7 days |")
        continue
    first,last=points[0],points[-1]
    diff=last[1]-first[1]
    # Yield and inflation differences are percentage points; index and prices use native units.
    unit="pp" if key in ("fed_lower","fed_upper","treasury10","core_pce_yoy","core_pce_mom") else "units"
    movement="No change" if abs(diff)<1e-9 else f"{diff:+.3f} {unit}"
    warning=" (stale source)" if metric.get("stale") else ""
    lines.append(f"| {label} | {first[1]:,.3f} | {last[1]:,.3f} | {movement} | {last[2]}{warning} |")
meetings=latest.get("fomc_meetings",[])
upcoming="\\n".join(f"- {m['start']} to {m['end']}"+(" (projections indicated)" if m.get("projections") else "") for m in meetings[:3]) or "- Not available; check the official calendar."
title="Friday Market Recap" if kind=="friday" else "Sunday Weekly Review"
body=f"""# {title}

**Generated:** {now.strftime('%B %d, %Y at %I:%M %p %Z')}  
**Window:** trailing 7 days of successfully retrieved tracker readings  
**Note:** The first value is the earliest saved check within the window, not necessarily the prior Friday's official close. Market holidays and release delays affect coverage.

## Seven-day metric changes

| Metric | First saved value | Latest saved value | Change | Latest observation date |
|---|---:|---:|---|---|
{chr(10).join(lines)}

## Upcoming FOMC meetings

{upcoming}

[Official FOMC calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)

## Notes

- Core PCE is monthly; an unchanged weekly reading is normal.
- A change in a yield or inflation percentage is shown in percentage points (pp).
- Silver uses an indicative spot quote; S&P 500 and VIX readings may lag live markets.
- Values come from the repository's saved observations; missing values are not estimated.
- Friday's recap captures the market week; Sunday's review uses the most recent available readings, which may be Friday's closing observations.

[Back to dashboard](../README.md)
"""
(REPORTS/(kind+".md")).write_text(body)
print("Wrote",kind,"weekly report")
