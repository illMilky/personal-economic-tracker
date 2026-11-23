#!/usr/bin/env python3
"""Personal economic tracker. Standard library only; never invents missing values."""
import csv, io, json, os, re, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"
DATA.mkdir(exist_ok=True)
LATEST=DATA/"latest.json"
HISTORY=DATA/"history.csv"
NOW=datetime.now(timezone.utc)
ET=NOW.astimezone(ZoneInfo("America/New_York"))
HEADERS={"User-Agent":"PersonalEconomicTracker/1.0 (GitHub Actions; public economic data)","Accept":"text/csv,text/plain,*/*"}

def fetch(url):
    req=urllib.request.Request(url,headers=HEADERS)
    with urllib.request.urlopen(req,timeout=25) as response:
        return response.read().decode("utf-8-sig")

def fred(series):
    url="https://fred.stlouisfed.org/graph/fredgraph.csv?id="+series
    rows=list(csv.DictReader(io.StringIO(fetch(url))))
    valid=[(r.get("observation_date") or r.get("DATE"),r.get(series)) for r in rows]
    valid=[(d,float(v)) for d,v in valid if d and v not in (None,"",".")]
    if not valid: raise ValueError("No numeric FRED observations")
    return valid[-1][1],valid[-1][0],url

def silver_spot():
    """Public indicative silver spot quote; no API key required."""
    url="https://api.gold-api.com/price/XAG"
    data=json.loads(fetch(url))
    value=float(data["price"])
    if not 0 < value < 10000: raise ValueError("Invalid silver quote")
    timestamp=data.get("updatedAt") or data.get("updated_at") or NOW.isoformat()
    return value,str(timestamp)[:10],url

def stooq(symbol):
    url="https://stooq.com/q/d/l/?s="+symbol+"&i=d"
    rows=list(csv.DictReader(io.StringIO(fetch(url))))
    valid=[r for r in rows if r.get("Date") and r.get("Close") and r["Close"]!="N/D"]
    if not valid: raise ValueError("No Stooq daily close")
    last=valid[-1]
    return float(last["Close"]),last["Date"],url

# FRED's upper and lower target bounds are shown together, never as a fabricated midpoint.
SOURCES=[
    ("fed_lower","Fed target lower bound","percent",lambda:fred("DFEDTARL")),
    ("fed_upper","Fed target upper bound","percent",lambda:fred("DFEDTARU")),
    ("silver","Silver (XAG/USD indicative spot)","USD/troy oz",silver_spot),
    ("sp500","S&P 500 index","index points",lambda:fred("SP500")),
    ("treasury10","10-year Treasury yield","percent",lambda:fred("DGS10")),
    ("vix","VIX index","index points",lambda:fred("VIXCLS")),
    ("core_pce_index","Core PCE price index","index",lambda:fred("PCEPILFE")),
]
previous=json.loads(LATEST.read_text()) if LATEST.exists() else {}
old=previous.get("metrics",{})
metrics={}
for key,label,unit,loader in SOURCES:
    try:
        value,obs,source=loader()
        prior=old.get(key,{})
        old_value=prior.get("value")
        old_obs=prior.get("observation_date")
        # The change is between successful retrievals; do not mistake a refresh for a new observation.
        delta=round(value-old_value,5) if isinstance(old_value,(float,int)) else None
        status="new" if old_value is None else ("unchanged" if delta==0 else "increased" if delta>0 else "decreased")
        metrics[key]={"label":label,"value":value,"unit":unit,"observation_date":obs,"source":source,"status":status,"delta":delta,"retrieved_at":NOW.isoformat(),"stale":False}
    except Exception as exc:
        prior=old.get(key)
        if prior:
            metrics[key]={**prior,"status":"source error","delta":None,"stale":True,"error":str(exc)[:160]}
        else:
            metrics[key]={"label":label,"value":None,"unit":unit,"observation_date":None,"status":"unavailable","delta":None,"stale":True,"error":str(exc)[:160]}

# Compute Core PCE YoY and MoM from the actual monthly index observations.
try:
    url="https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE"
    rows=list(csv.DictReader(io.StringIO(fetch(url))))
    vals=[(r.get("observation_date") or r.get("DATE"),float(r["PCEPILFE"])) for r in rows if r.get("PCEPILFE") not in (None,"",".")]
    if len(vals)<13: raise ValueError("Insufficient history")
    date,latest=vals[-1]
    for key,label,base in [("core_pce_yoy","Core PCE inflation (YoY)",vals[-13][1]),("core_pce_mom","Core PCE inflation (MoM)",vals[-2][1])]:
        value=round((latest/base-1)*100,3)
        prior=old.get(key,{})
        old_value=prior.get("value")
        delta=round(value-old_value,3) if isinstance(old_value,(int,float)) else None
        metrics[key]={"label":label,"value":value,"unit":"percent","observation_date":date,"source":url,"status":"new" if delta is None else "unchanged" if delta==0 else "increased" if delta>0 else "decreased","delta":delta,"retrieved_at":NOW.isoformat(),"stale":False}
except Exception as exc:
    for key,label in [("core_pce_yoy","Core PCE inflation (YoY)"),("core_pce_mom","Core PCE inflation (MoM)")]:
        metrics[key]={**old.get(key,{"label":label,"value":None,"unit":"percent","observation_date":None}),"status":"source error","stale":True,"delta":None,"error":str(exc)[:160]}

payload={"last_checked_utc":NOW.isoformat(),"last_checked_eastern":ET.strftime("%Y-%m-%d %I:%M %p %Z"),"metrics":metrics}
LATEST.write_text(json.dumps(payload,indent=2)+"\n")
new_file=not HISTORY.exists()
with HISTORY.open("a",newline="") as f:
    writer=csv.writer(f)
    if new_file: writer.writerow(["checked_utc","metric","value","observation_date","status","stale"])
    for key,m in metrics.items():
        if m.get("value") is not None and not m.get("stale"):
            writer.writerow([NOW.isoformat(),key,m["value"],m["observation_date"],m["status"],False])

def fmt(key,digits=2):
    m=metrics[key]
    v=m.get("value")
    if v is None: return "Unavailable"
    return f"{v:,.{digits}f}"
def change(key):
    m=metrics[key]
    if m.get("stale"): return "⚠️ Source unavailable / last known value"
    return {"new":"🆕 First reading","unchanged":"— No change","increased":"↑ Increased","decreased":"↓ Decreased"}.get(m["status"],"Unknown")+(f" ({m['delta']:+g})" if m.get("delta") not in (None,0) else "")
def line(label,key,digits=2):
    m=metrics[key]
    source=m.get("source")
    name=f"[{label}]({source})" if source else label
    date=m.get("observation_date") or "—"
    return f"| {name} | {fmt(key,digits)} | {change(key)} | {date} |"
fed=f"{fmt('fed_lower')}%–{fmt('fed_upper')}%" if metrics["fed_lower"].get("value") is not None and metrics["fed_upper"].get("value") is not None else "Unavailable"
fed_status="— No change" if metrics["fed_lower"]["status"]=="unchanged" and metrics["fed_upper"]["status"]=="unchanged" else f"Lower: {change('fed_lower')}; Upper: {change('fed_upper')}"
fed_date=metrics["fed_upper"].get("observation_date") or "—"
report=f"""# Personal Economic Tracker

**Last checked:** {payload['last_checked_eastern']}  
**Schedule:** Twice daily (GitHub Actions; runs may be delayed)  
**Data policy:** No estimated values. Stale and unavailable readings are identified.

## Latest readings

| Metric | Latest value | Change since last successful check | Observation date |
|---|---:|---|---|
| [Federal Reserve target range](https://www.federalreserve.gov/monetarypolicy/openmarket.htm) | {fed} | {fed_status} | {fed_date} |
{line('Silver (USD/troy oz)','silver')}
{line('S&P 500','sp500')}
{line('10-year Treasury yield (%)','treasury10')}
{line('VIX','vix')}
{line('Core PCE inflation YoY (%)','core_pce_yoy')}
{line('Core PCE inflation MoM (%)','core_pce_mom')}

## FOMC meetings and decisions

- **[Official FOMC meeting calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)** — upcoming meeting dates, statements, minutes and projections.
- **[FOMC announcements](https://www.federalreserve.gov/newsevents/pressreleases.htm)** — verify rate decisions and vote details.
- Meeting dates are linked to the official live calendar rather than guessed or copied from an outdated schedule.

## How to interpret changes

- ↑ / ↓ means the retrieved numeric value changed since the last successful check.
- — means the numeric value did not change.
- ⚠️ means the latest fetch failed; any displayed value is **stale**.
- Observation date is when the underlying data applies, **not** the time this script checked.
- FRED's S&P 500 series may lag live market prices; silver is a daily closing quote, not a live spot feed.
- The Federal Reserve target range uses official upper/lower target bounds from FRED.
- Core PCE YoY and MoM are computed from the monthly PCEPILFE price index, not from a live quote.

## Data and history

- [Latest machine-readable data](data/latest.json)
- [Historical readings](data/history.csv)
- [Update workflow](.github/workflows/update.yml)
- [Official FRED data portal](https://fred.stlouisfed.org/)

*Personal information dashboard, not investment advice.*
"""
(ROOT/"README.md").write_text(report)
print("Updated",len(metrics),"series;",sum(not x.get("stale") for x in metrics.values()),"successful")
