#!/usr/bin/env python3
"""Personal economic tracker. Standard library only; never invents missing values."""
import csv, io, json, os, re, time, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path
from html.parser import HTMLParser
from datetime import date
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
    req=urllib.request.Request(url,headers={**HEADERS,"Cache-Control":"no-cache","Pragma":"no-cache"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req,timeout=25) as response:
                return response.read().decode("utf-8-sig")
        except urllib.error.HTTPError as exc:
            if attempt==2 or exc.code not in (408,429,500,502,503,504): raise
        except (urllib.error.URLError, TimeoutError):
            if attempt==2: raise
        time.sleep(2**attempt)

from fred_client import observations
from retrieval import FredRun

fred_run = FredRun(DATA/"fred_retrieval_cache.json", NOW,
                   lambda series: observations(series, fetch),
                   force=os.environ.get("EVENT_NAME") in ("workflow_dispatch", "push"))

def fred_rows(series):
    return fred_run.get(series)

def fred(series):
    valid,url=fred_rows(series)
    return valid[-1][1],valid[-1][0],url

def potential_gdp():
    _, observed, _ = fred("GDPC1")
    rows, url = fred_rows("GDPPOT")
    matches = [v for d, v in rows if d == observed]
    if not matches:
        raise ValueError("No potential GDP observation matching real GDP quarter")
    return matches[-1], observed, url

def silver_spot():
    """Public indicative silver spot quote; no API key required."""
    url="https://api.gold-api.com/price/XAG"
    data=json.loads(fetch(url))
    value=float(data["price"])
    if not 0 < value < 10000: raise ValueError("Invalid silver quote")
    timestamp=data.get("updatedAt") or data.get("updated_at")
    if not timestamp: raise ValueError("Silver source timestamp unavailable")
    observed=datetime.fromisoformat(str(timestamp).replace("Z","+00:00"))
    if observed.tzinfo is None:
        observed=observed.replace(tzinfo=timezone.utc)
    return value,observed.astimezone(ZoneInfo("America/New_York")).date().isoformat(),url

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
SOURCES += [
    ("effr","Effective Federal Funds Rate","percent",lambda:fred("EFFR")),
    ("headline_pce_index","Headline PCE price index","index",lambda:fred("PCEPI")),
    ("breakeven5","5-year breakeven inflation","percent",lambda:fred("T5YIE")),
    ("unemployment","Unemployment rate","percent",lambda:fred("UNRATE")),
    ("payrolls","Nonfarm payrolls","thousand jobs",lambda:fred("PAYEMS")),
    ("initial_claims","Initial jobless claims","claims",lambda:fred("ICSA")),
    ("continuing_claims","Continuing jobless claims","claims",lambda:fred("CCSA")),
    ("sahm","Sahm Rule","percentage points",lambda:fred("SAHMREALTIME")),
    ("jolts","JOLTS job openings","thousand jobs",lambda:fred("JTSJOL")),
    ("eci","Employment Cost Index","index",lambda:fred("ECIALLCIV")),
    ("gdp_growth","Real GDP growth (annualized)","percent",lambda:fred("A191RL1Q225SBEA")),
    ("gdpnow","GDPNow estimate","percent",lambda:fred("GDPNOW")),
    ("real_gdp","Real GDP","billions chained dollars",lambda:fred("GDPC1")),
    ("potential_gdp","Potential real GDP","billions chained dollars",potential_gdp),
    ("retail_sales","Retail sales","million USD",lambda:fred("RSAFS")),
    ("industrial_production","Industrial production","index",lambda:fred("INDPRO")),
    ("housing_starts","Housing starts (annualized)","thousand units",lambda:fred("HOUST")),
    ("treasury3m","3-month Treasury yield","percent",lambda:fred("DGS3MO")),
    ("treasury2","2-year Treasury yield","percent",lambda:fred("DGS2")),
    ("spread10_2","10-year minus 2-year spread","percentage points",lambda:fred("T10Y2Y")),
    ("spread10_3m","10-year minus 3-month spread","percentage points",lambda:fred("T10Y3M")),
    ("sofr","SOFR","percent",lambda:fred("SOFR")),
    ("credit_spread","High-yield option-adjusted spread","percentage points",lambda:fred("BAMLH0A0HYM2")),
    ("nfci","National Financial Conditions Index","index",lambda:fred("NFCI")),
    ("stlfsi","St. Louis Fed Financial Stress Index","index",lambda:fred("STLFSI4")),
    ("wti","WTI crude oil spot","USD/barrel",lambda:fred("DCOILWTICO")),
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
    vals,url=fred_rows("PCEPILFE")
    if len(vals)<13: raise ValueError("Insufficient history")
    pce_date,latest=vals[-1]
    for key,label,base in [("core_pce_yoy","Core PCE inflation (YoY)",vals[-13][1]),("core_pce_mom","Core PCE inflation (MoM)",vals[-2][1])]:
        value= (latest/base-1)*100
        prior=old.get(key,{})
        old_value=prior.get("value")
        delta=round(value-old_value,3) if isinstance(old_value,(int,float)) else None
        metrics[key]={"label":label,"value":value,"unit":"percent","observation_date":pce_date,"source":url,"status":"new" if delta is None else "unchanged" if delta==0 else "increased" if delta>0 else "decreased","delta":delta,"retrieved_at":NOW.isoformat(),"stale":False}
except Exception as exc:
    for key,label in [("core_pce_yoy","Core PCE inflation (YoY)"),("core_pce_mom","Core PCE inflation (MoM)")]:
        metrics[key]={**old.get(key,{"label":label,"value":None,"unit":"percent","observation_date":None}),"status":"source error","stale":True,"delta":None,"error":str(exc)[:160]}


# Expanded calculations. Preserve prior verified values on independent failures.
def derived(key,label,unit,loader):
    try:
        value,obs,source=loader()
        prior=old.get(key,{})
        delta=round(value-prior["value"],6) if isinstance(prior.get("value"),(int,float)) else None
        metrics[key]={"label":label,"unit":unit,"value":value,"observation_date":obs,"source":source,"delta":delta,"status":"new" if delta is None else "unchanged" if delta==0 else "increased" if delta>0 else "decreased","retrieved_at":NOW.isoformat(),"stale":False}
    except Exception as exc:
        metrics[key]={**old.get(key,{"label":label,"unit":unit,"value":None,"observation_date":None}),"status":"source error","stale":True,"delta":None,"error":str(exc)[:160]}

def inflation(series,months,power=1):
    vals,url=fred_rows(series)
    d,v=vals[-1]
    y,m=map(int,d[:7].split("-"))
    n=y*12+m-1-months
    base_date=f"{n//12:04d}-{n%12+1:02d}"
    base=next(v for day,v in vals if day.startswith(base_date))
    return ((v/base)**power-1)*100,d,url

def current(key):
    m=metrics[key]
    if m.get("stale") or m.get("value") is None: raise ValueError("Input unavailable: "+key)
    return m["value"],m["observation_date"],m["source"]

def midpoint():
    a,d,u=current("fed_lower")
    b,e,w=current("fed_upper")
    if d!=e: raise ValueError("Target bounds have different dates")
    return (a+b)/2,d,u

def difference(a,b):
    x,d,u=current(a)
    y,e,w=current(b)
    return x-y,min(d,e),u

def real_policy_month_end():
    from calendar import monthrange
    inflation_value,obs,_=current("headline_pce_yoy")
    y,m=map(int,obs[:7].split("-"))
    end=f"{y:04d}-{m:02d}-{monthrange(y,m)[1]:02d}"
    lower,url=fred_rows("DFEDTARL")
    upper,_=fred_rows("DFEDTARU")
    a,b=dict(lower),dict(upper)
    day=max(d for d in a.keys() & b.keys() if d<=end)
    from datetime import date
    if (date.fromisoformat(end)-date.fromisoformat(day)).days>7: raise ValueError("Month-end target unavailable")
    return (a[day]+b[day])/2-inflation_value,obs,url

def payroll_growth():
    vals,url=fred_rows("PAYEMS")
    return round((vals[-1][1]-vals[-2][1])*1000),vals[-1][0],url

def output_gap():
    a,url=fred_rows("GDPC1")
    b,_=fred_rows("GDPPOT")
    common=sorted(set(dict(a)) & set(dict(b)))
    d=common[-1]
    return (dict(a)[d]/dict(b)[d]-1)*100,d,url

for key,label,series,months,power in [
    ("headline_pce_yoy","Headline PCE YoY","PCEPI",12,1),
    ("headline_pce_mom","Headline PCE MoM","PCEPI",1,1),
    ("core_pce_3m","Core PCE 3-month annualized","PCEPILFE",3,4),
    ("core_pce_6m","Core PCE 6-month annualized","PCEPILFE",6,2)]:
    derived(key,label,"percent",lambda s=series,m=months,p=power:inflation(s,m,p))
derived("fed_midpoint","Federal funds target midpoint","percent",midpoint)
derived("inflation_gap","Headline PCE minus 2% objective","percentage points",lambda:(current("headline_pce_yoy")[0]-2,current("headline_pce_yoy")[1],current("headline_pce_yoy")[2]))
derived("real_policy_rate","Backward-looking real policy rate proxy","percent",real_policy_month_end)
derived("payroll_growth","Monthly payroll change","jobs",payroll_growth)
# Output gap deliberately deferred until compatible chained-dollar bases are verified.

class CalendarText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts=[]
    def handle_data(self,data):
        value=data.strip()
        if value: self.parts.append(value)

CALENDAR_URL="https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
MONTHS={name:i for i,name in enumerate(("January","February","March","April","May","June","July","August","September","October","November","December"),1)}
def fomc_calendar():
    parser=CalendarText()
    parser.feed(fetch(CALENDAR_URL))
    tokens=parser.parts
    meetings=[]
    for year in (ET.year,ET.year+1):
        heading=f"{year} FOMC Meetings"
        try: start=next(i for i,v in enumerate(tokens) if v==heading)
        except StopIteration: continue
        stop=next((i for i in range(start+1,len(tokens)) if re.fullmatch(r"20\d{2} FOMC Meetings",tokens[i])),len(tokens))
        block=tokens[start+1:stop]
        for i,token in enumerate(block):
            if token not in MONTHS: continue
            # The official calendar displays a month followed by a day range, e.g. 8-9*.
            candidates=block[i+1:i+4]
            day_text=next((x for x in candidates if re.fullmatch(r"\d{1,2}-\d{1,2}\*?",x)),None)
            if not day_text: continue
            days=day_text.rstrip("*").split("-")
            try:
                end=date(year,MONTHS[token],int(days[1]))
                begin=date(year,MONTHS[token],int(days[0]))
            except ValueError: continue
            if end<ET.date(): continue
            meetings.append({"start":begin.isoformat(),"end":end.isoformat(),"projections":day_text.endswith("*"),"source":CALENDAR_URL})
    return sorted(meetings,key=lambda x:x["start"])[:12]

try:
    meetings=fomc_calendar()
    if not meetings: raise ValueError("No upcoming meetings parsed from official calendar")
    calendar_error=None
except Exception as exc:
    meetings=previous.get("fomc_meetings",[])
    calendar_error=str(exc)[:160]

from deltas import apply as apply_period_deltas
registry=json.loads((ROOT/"config/delta_registry.json").read_text())["metrics"]
apply_period_deltas(metrics,registry,HISTORY,fred_rows,ET.date().isoformat())

# A metric calculated from cached inputs must retain the actual retrieval time.
# Derived metrics with multiple inputs use their oldest input timestamp.
dependencies = {
    "potential_gdp": ("GDPC1", "GDPPOT"),
    "fed_midpoint": ("DFEDTARL", "DFEDTARU"),
    "real_policy_rate": ("PCEPI", "DFEDTARL", "DFEDTARU"),
}
for key, m in metrics.items():
    if m.get("stale"):
        continue
    source = m.get("source", "")
    if "fredgraph.csv?id=" in source:
        inputs = dependencies.get(key, (source.split("id=")[-1],))
        stamps = [fred_run.times[s] for s in inputs if s in fred_run.times]
        if stamps:
            m["retrieved_at"] = min(stamps, key=datetime.fromisoformat)

cached_series = fred_run.cached

# Activity describes observed changes, not official release timestamps.
for key,m in metrics.items():
    prior=old.get(key,{})
    value=m.get("value")
    prev=prior.get("value")
    obs=m.get("observation_date")
    prev_obs=prior.get("observation_date")
    changed=isinstance(value,(int,float)) and isinstance(prev,(int,float)) and abs(value-prev)>1e-9
    if m.get("stale") or value is None: kind="source_error"
    elif prev is None or not prev_obs: kind="first_observation"
    elif not obs: kind="invalid_observation"
    elif obs>prev_obs: kind="new_observation"
    elif obs<prev_obs: kind="observation_regression"
    elif changed and key=="gdpnow": kind="forecast_update"
    elif changed and key=="silver": kind="quote_update"
    elif changed: kind="observed_revision"
    elif prior.get("stale"): kind="source_recovery"
    else: kind="unchanged"
    m["activity"]={"type":kind,"detected_at":NOW.isoformat(),"observation_date":obs,"previous_observation_date":prev_obs,"previous_value":prev,"value_change":round(value-prev,10) if changed and not m.get("stale") else None}
    if kind=="unchanged":
        m["last_activity"]=prior.get("last_activity")
    elif kind!="source_error":
        m["last_activity"]=m["activity"].copy()
    else:
        m["last_activity"]=prior.get("last_activity")

# Append only observed events; retain original snapshots in history.csv.
ledger=DATA/"activity.jsonl"
events=[]
for key,m in metrics.items():
    activity=m["activity"]
    kind=activity["type"]
    if kind=="unchanged": continue
    prior=old.get(key,{})
    if kind=="source_error" and prior.get("stale"): continue
    event={"metric":key,"label":m.get("label"),"unit":m.get("unit"),"source":m.get("source"),"value":m.get("value"),**activity}
    event["value_is_stale"]=bool(m.get("stale"))
    events.append(event)
# Reconcile raw FRED observations, including periods older than the latest.
# Retain dates absent from a later response; absence alone is not a revision.
baseline_path=DATA/"fred_observations.json"
baseline=json.loads(baseline_path.read_text()) if baseline_path.exists() else {}
reconciliation={"baseline_series":0,"checked_series":0,"historical_revisions":0,"errors":{}}
for key,_,_,_ in SOURCES:
    m=metrics[key]
    source=m.get("source","")
    if m.get("stale") or not source.startswith("https://fred.stlouisfed.org/graph/fredgraph.csv?id="): continue
    series=source.split("id=")[-1]
    try:
        if series in cached_series: continue
        rows,_=fred_rows(series)
        incoming={d:v for d,v in rows if d<=ET.date().isoformat()}
        if not incoming: raise ValueError("No eligible observations")
        previous_rows=baseline.get(series,{}).get("observations",{})
        reconciliation["checked_series"]+=1
        if not previous_rows: reconciliation["baseline_series"]+=1
        for day,value in sorted(incoming.items()):
            if day not in previous_rows or value==previous_rows[day]: continue
            # Latest same-period changes are already recorded by the activity classifier.
            if day==m.get("observation_date") and m["activity"]["type"] in ("observed_revision","forecast_update"): continue
            kind="historical_forecast_update" if key=="gdpnow" else "historical_revision"
            events.append({"metric":key,"series":series,"label":m["label"],"unit":m["unit"],"source":source,"type":kind,"detected_at":NOW.isoformat(),"observation_date":day,"previous_observation_date":day,"previous_value":previous_rows[day],"value":value,"value_change":value-previous_rows[day],"value_is_stale":False})
            reconciliation["historical_revisions"]+=1
        baseline[series]={"checked_at":NOW.isoformat(),"observations":{**previous_rows,**incoming}}
    except Exception as exc:
        reconciliation["errors"][series]=str(exc)[:160]
baseline_path.write_text(json.dumps(baseline,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n")
with ledger.open("a",encoding="utf-8") as stream:
    for event in events:
        stream.write(json.dumps(event,ensure_ascii=False,allow_nan=False)+"\n")

# Compare against release schedules where verified; otherwise flag by observation age.
import math
from release_freshness import monthly_quality, read_gdpnow, forecast_quality, next_release, release_text
freshness_limits={"daily":(3,7),"policy":(3,7),"weekly":(10,21),"monthly":(45,75),"quarterly":(120,180)}
quality_summary={}
for key,m in metrics.items():
    frequency=registry[key]["frequency"]
    flags=[]
    age=None
    retrieval_age=None
    try:
        age=(ET.date()-date.fromisoformat(m["observation_date"])).days
        if frequency!="nowcast" and age<0: flags.append("future_observation")
    except (ValueError,TypeError,KeyError): flags.append("missing_or_invalid_date")
    value=m.get("value")
    if not isinstance(value,(int,float)) or not math.isfinite(value): flags.append("missing_or_invalid_value")
    if m["activity"]["type"]=="observation_regression": flags.append("observation_regression")
    try:
        retrieval_age=max(0,int((NOW-datetime.fromisoformat(m["retrieved_at"])).total_seconds()))
    except (ValueError,TypeError,KeyError): pass
    if m.get("stale"): state="source_error"
    elif flags: state="quality_warning"
    elif frequency=="nowcast": state="forecast_freshness_unverified"
    else:
        normal,limit=freshness_limits[frequency]
        state="current" if age<=normal else "within_extended_cycle" if age<=limit else "age_warning"
    m["quality"]={"state":state,"frequency":frequency,"observation_age_days":age,"retrieval_age_seconds":retrieval_age,"flags":flags,"age_warning_after_days":freshness_limits.get(frequency,(None,None))[1],"method":"calendar_age_heuristic"}
    if not m.get("stale") and not flags:
        official=(forecast_quality(m, ET.date(), read_gdpnow()) if key=="gdpnow" else
                  monthly_quality(key, m["observation_date"], ET))
        if official:
            m["quality"].update(official)
            state=official["state"]
    quality_summary[state]=quality_summary.get(state,0)+1

payload={"quality_summary":quality_summary,"fred_retrieval":fred_run.save(),"historical_reconciliation":reconciliation,"fomc_meetings":meetings,"fomc_calendar_error":calendar_error,"last_checked_utc":NOW.isoformat(),"last_checked_eastern":ET.strftime("%Y-%m-%d %I:%M %p %Z"),"metrics":metrics}
for key, metric in metrics.items():
    release = next_release(key, metric, ET, meetings, calendar_error)
    if release is not None:
        metric["quality"]["next_release"] = release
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
def delta_text(d):
    if not d: return "Unavailable"
    labels={"last_fomc_decision":"Last decision","year_start":"YTD","previous_available_day":"1D","seven_calendar_days":"1W","previous_week":"1W","four_weeks":"4W","previous_month":"1M","three_months":"3M","twelve_months":"1Y","one_calendar_month":"1M","previous_quarter":"1Q","four_quarters":"1Y","previous_update_same_target_quarter":"Previous forecast","previous_distinct_decision":"Last actual change"}
    label=labels.get(d.get("period"),d.get("period","Comparison"))
    v=d.get("value")
    if v is None: return label+": unavailable"
    unit={"percent_change":"%","pp":" pp","bps":" bps","jobs":" jobs","index_units":" index units","index_points":" points","absolute":""}.get(d.get("unit")," "+str(d.get("unit","")))
    arrow="↑" if v>0 else "↓" if v<0 else "—"
    number=f"{abs(v):,.2f}".rstrip("0").rstrip(".")
    return f"{label}: {arrow} {number}{unit}"
def change(key):
    m=metrics[key]
    if m.get("stale"): return "⚠ Source unavailable / last known value"
    rule=registry[key]["display"]
    deltas=m.get("period_deltas",{})
    parts=[delta_text(deltas.get(p)) for p in rule["periods"]]
    context=rule.get("context","")
    if key=="payroll_growth" and m.get("three_month_average_jobs") is not None:
        parts.append(f"3M average: {m['three_month_average_jobs']:+,.0f} jobs/month")
    if key=="sahm": parts.append("Trigger: 0.50 pp")
    if key=="inflation_gap": parts.append("Objective: 2%")
    if key in ("spread10_2","spread10_3m","nfci","stlfsi"): parts.append("Reference: 0")
    if key=="effr" and not any(metrics[k].get("stale") for k in ("fed_lower","fed_upper")): parts.append("Target: "+fed)
    if key=="sofr" and m.get("observation_date")==metrics["effr"].get("observation_date") and not metrics["effr"].get("stale") and metrics["effr"].get("value") is not None and m.get("value") is not None: parts.append(f"vs EFFR: {(m['value']-metrics['effr']['value'])*100:+.1f} bps")
    quality=m.get("quality",{})
    state=quality.get("state")
    if quality.get("publisher_updated_date") and state in ("current","within_extended_cycle"):
        parts.append("Atlanta Fed update: "+quality["publisher_updated_date"])
    if state in ("age_warning","quality_warning","forecast_freshness_unverified"): parts.append(state.replace("_"," "))
    return " · ".join(parts)
def line(label,key,digits=2):
    m=metrics[key]
    source=m.get("source")
    name=f"[{label}]({source})" if source else label
    date=m.get("observation_date") or "—"
    return f"| {name} | {fmt(key,digits)} | {change(key)} | {date} |"
fed=f"{fmt('fed_lower')}%–{fmt('fed_upper')}%" if metrics["fed_lower"].get("value") is not None and metrics["fed_upper"].get("value") is not None else "Unavailable"
fed_status="⚠ Source unavailable" if any(metrics[k].get("stale") for k in ("fed_lower","fed_upper","fed_midpoint")) else " · ".join(delta_text(metrics["fed_midpoint"].get("period_deltas",{}).get(p)) for p in ("primary","secondary"))
fed_date=metrics["fed_upper"].get("observation_date") or "—"
meeting_rows="\n".join(f"| {m['start']} to {m['end']} | {'Yes' if m['projections'] else 'No / not indicated'} | [Official calendar]({CALENDAR_URL}) |" for m in meetings)
if not meeting_rows: meeting_rows="| Unavailable | — | [Official calendar]("+CALENDAR_URL+") |"
calendar_warning="**Calendar refresh failed; dates may be stale.**" if calendar_error else "Dates checked against the official Federal Reserve calendar."
GROUPS=[["01 — Monetary Policy",[["effr","Actual overnight unsecured federal funds rate."],["fed_midpoint","Center of the target range."],["real_policy_rate","Target midpoint minus historical headline PCE inflation (backward-looking proxy)."]]],["02 — Inflation & Price Stability",[["headline_pce_yoy","Annual overall consumer price growth."],["headline_pce_mom","Monthly overall consumer price growth."],["core_pce_yoy","Annual inflation excluding food and energy."],["core_pce_mom","Monthly inflation excluding food and energy."],["inflation_gap","Headline PCE minus the 2% objective."],["core_pce_3m","Three-month inflation compounded annually."],["core_pce_6m","Six-month inflation compounded annually."],["breakeven5","Market inflation compensation over five years."]]],["03 — Labor Market & Employment",[["unemployment","Share of labor force unemployed."],["payrolls","Total nonfarm employment."],["payroll_growth","Net jobs added or lost in a month."],["initial_claims","New unemployment insurance claims."],["continuing_claims","Ongoing unemployment insurance claims."],["sahm","Historical recession signal triggered at 0.50 pp."],["jolts","Unfilled job positions."],["eci","Employer compensation cost index."]]],["04 — Economic Growth & Activity",[["gdp_growth","Official annualized quarterly real GDP growth."],["gdpnow","Model estimate of quarterly GDP growth."],["real_gdp","Inflation-adjusted output."],["retail_sales","Nominal retail and food services sales."],["industrial_production","Manufacturing mining and utility output index."],["housing_starts","Annualized new residential construction starts."]]],["05 — Financial Conditions & Economic Stress",[["treasury3m","Short-term government yield."],["treasury2","Yield sensitive to expected policy rates."],["treasury10","Long-term government yield."],["spread10_2","Yield curve slope; negative means inversion."],["spread10_3m","Yield curve slope; negative means inversion."],["sofr","Overnight Treasury-secured funding rate."],["credit_spread","Extra yield on below-investment-grade corporate bonds."],["vix","Expected 30-day equity volatility."],["nfci","Positive means tighter-than-average financial conditions."],["stlfsi","Positive means above-average financial stress."]]],["06 — Financial Markets & Commodities",[["sp500","Large-cap US equity index."],["silver","Indicative silver spot quote."],["wti","Cushing WTI crude oil spot price."]]]]
def render_sections():
    out=[]
    for heading, entries in GROUPS:
        out.extend(["## "+heading,""])
        if heading.startswith("01"):
            out.append(f"- **[Federal funds target range](https://www.federalreserve.gov/monetarypolicy/openmarket.htm): {fed}** — FOMC policy target.  \n  Observation: {fed_date} · {fed_status} · {release_text(metrics['fed_midpoint'])}")
            out.append("- **[FOMC meeting schedule]("+CALENDAR_URL+")** — Upcoming policy decision meetings; see calendar below.")
        if heading.startswith("02"):
            out.append("- **[Fed inflation objective](https://www.federalreserve.gov/monetarypolicy.htm): 2%** — Longer-run headline PCE inflation objective.")
        for key,desc in entries:
            if registry[key]["display"]["classification"]=="supporting": continue
            m=metrics[key]
            unit=m.get("unit","")
            suffix="%" if unit=="percent" else " pp" if unit=="percentage points" else " "+unit
            digits=0 if unit in ("jobs","claims","thousand jobs","million USD","thousand units") else 3 if key in ("nfci","stlfsi","fed_midpoint") else 2
            value=m.get("value")
            reading="Unavailable" if value is None else f"{value:,.{digits}f}"+suffix
            label=m["label"]
            name=f"[{label}]({m['source']})" if m.get("source") else label
            out.append(f"- **{name}: {reading}** — {desc}  \n  Observation: {m.get('observation_date') or '—'}{(' · '+change(key)) if change(key) else ''}{(' · '+release_text(m)) if release_text(m) else ''}")
        out.append("")
    return "\n".join(out)
report=f"""# Personal Economic Tracker

**Last checked:** {payload['last_checked_eastern']}  
**Schedule:** 8:45 AM, 9:45 AM, 12:15 PM, 2:45 PM, 4:45 PM, and 6:45 PM Eastern daily (GitHub Actions; runs may be delayed)  
**Data policy:** Missing observations are not imputed. Forecasts are labeled. Stale and unavailable readings are identified.

{render_sections()}

## Upcoming FOMC meetings

{calendar_warning}

| Meeting dates | Economic projections | Source |
|---|---|---|
{meeting_rows}

## FOMC decisions and announcements

**Latest target rate:** {fed} (as of {fed_date}). **Change:** {fed_status}.

- **[Official FOMC meeting calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)** — upcoming meeting dates, statements, minutes and projections.
- **[FOMC announcements](https://www.federalreserve.gov/newsevents/pressreleases.htm)** — verify rate decisions and vote details.
- Upcoming meeting dates are extracted from the official calendar on each run. A meeting may change; check the source for confirmation.\n- Rate decisions are represented by changes in the official target-rate bounds; the official statement provides the decision text and vote breakdown.

## How to interpret changes

- ↑ / ↓ indicates movement over the labeled economic comparison period, not since the last refresh.
- — indicates zero movement over that period. Unavailable comparisons are not estimated.
- ⚠️ means the latest fetch failed; any displayed value is **stale**.
- Observation date is when the underlying data applies, **not** the time this script checked.
- FRED's S&P 500 series may lag live market prices; silver is an indicative spot quote, not a guaranteed executable price.
- The Federal Reserve target range uses official upper/lower target bounds from FRED.
- Core PCE YoY and MoM are computed from the monthly PCEPILFE price index, not from a live quote.

## Official data publication frequency

The tracker runs six times daily. Verified slower FRED series may reuse a successful same-day response outside release windows; release days, overdue observations, manual updates and Sundays fetch live. Other series continue to be checked every slot.

| Metric | How often new data is published | Important detail |
|---|---|---|
| Federal Reserve target rate | **After FOMC policy decisions, when the rate changes** | Normally reviewed at eight scheduled meetings per year; unscheduled decisions are possible. The FRED target-bound series is daily, but values usually stay unchanged between decisions. |
| FOMC meeting calendar | **As needed** | The Fed publishes its meeting schedule in advance and may revise it. Decisions/statements are generally published after each scheduled meeting; minutes usually follow about three weeks later. |
| Silver price | **Frequently during market trading** | This tracker uses an indicative spot-price API, not an official government release. Quote refresh frequency depends on the provider and market activity. |
| S&P 500 | **Every U.S. stock-market trading day** | The index changes throughout the trading session; this tracker uses FRED's daily series, which may lag live quotes. |
| 10-year U.S. Treasury yield | **Each U.S. government securities business day** | The U.S. Treasury publishes daily par-yield estimates; the FRED DGS10 series may appear after publication. |
| VIX volatility index | **Every U.S. options-market trading day** | VIX updates intraday; this tracker uses FRED's daily closing series. |
| Core PCE inflation | **Monthly** | BEA generally publishes the PCE price index in its monthly Personal Income and Outlays report. YoY and MoM changes here are calculated from that index. |

**Note:** An unchanged value is not a failed update. Always check the **observation date** to distinguish a newly published reading from a successful check of older data.

## Weekly market summaries

- [Sunday Weekly Review](reports/sunday.md) — generated Sundays at **7:00 PM Eastern**.

The report compares saved observations from the preceding seven days and includes upcoming FOMC meetings. The link will become available after the first scheduled run. Market data may not change over the weekend.

## Data and history

- [Latest machine-readable data](data/latest.json)
- [Historical readings](data/history.csv)
- [Activity and revision ledger](data/activity.jsonl)
- [Standardized UTS export](integration/latest.json)
- [Update workflow](.github/workflows/update.yml)
- [Official FRED data portal](https://fred.stlouisfed.org/)

*Personal information dashboard, not investment advice.*
"""
# Display dates as M/D only; retain ISO dates in machine-readable records.
report=re.sub(r"(?<![\w/])20\d{2}-(\d{2})-(\d{2})(?![\w/])",lambda m:f"{int(m[1])}/{int(m[2])}",report)
(ROOT/"README.md").write_text(report)
print("FRED retrieval:", json.dumps(payload["fred_retrieval"]))
print("Updated",len(metrics),"series;",sum(not x.get("stale") for x in metrics.values()),"successful")

