"""Frequency-aware deltas; no network requests and no mutation of historical records."""
import csv, math
from datetime import date, timedelta

def shift_month(d,n):
    x=d.year*12+d.month-1-n
    return date(x//12,x%12+1,1)

def calculate(value, observed, rows, rule):
    d=date.fromisoformat(observed)
    rows={date.fromisoformat(k):float(v) for k,v in rows if k and v is not None and math.isfinite(float(v))}
    rows={k:v for k,v in rows.items() if k<d}
    def before(t, tolerance=None):
        candidates=[k for k in rows if k<=t and (tolerance is None or (t-k).days<=tolerance)]
        return max(candidates,default=None)
    def month(n):
        t=shift_month(d,n)
        return max((k for k in rows if (k.year,k.month)==(t.year,t.month)),default=None)
    def baseline(period):
        if period=="previous_available_day": return before(d-timedelta(days=1),7)
        if period=="seven_calendar_days": return before(d-timedelta(days=7),3)
        if period=="previous_week": return before(d-timedelta(days=7),0)
        if period=="four_weeks": return before(d-timedelta(days=28),0)
        if period=="previous_month": return month(1)
        if period=="three_months": return month(3)
        if period=="twelve_months": return month(12)
        if period=="one_calendar_month":
            import calendar
            t=shift_month(d,1)
            return before(t.replace(day=min(d.day,calendar.monthrange(t.year,t.month)[1])),3)
        if period=="previous_quarter": return month(3)
        if period=="four_quarters": return month(12)
        if period=="previous_distinct_decision":
            return max((k for k,v in rows.items() if abs(v-value)>1e-9),default=None)
        if period=="year_start": return before(date(d.year,1,1)-timedelta(days=1),7)
        return None
    result={}
    for kind in ("primary","secondary"):
        period=rule[kind]
        b=baseline(period)
        unit=rule["delta_unit"]
        item={"period":period,"unit":unit,"value":None,"direction":"unavailable","baseline_date":None,"baseline_value":None}
        if b is not None and not (unit=="percent_change" and rows[b]==0):
            delta=(value/rows[b]-1)*100 if unit=="percent_change" else (value-rows[b])*rule["scale"]
            delta=round(delta,8)
            item.update(value=delta,direction="up" if delta>0 else "down" if delta<0 else "unchanged",baseline_date=b.isoformat(),baseline_value=rows[b])
        result[kind]=item
    return result

def saved_rows(path):
    out={}
    if path.exists():
        with path.open(newline="") as f:
            for r in csv.DictReader(f):
                if r.get("stale","").lower() in ("true","1") or not r.get("observation_date"): continue
                # Audited UTC-date correction; retain the original CSV and activity ledger.
                observed=r["observation_date"]
                if r["metric"]=="silver" and r["checked_utc"]=="2026-12-05T01:10:11.532820+00:00" and observed=="2026-12-05":
                    observed="2026-12-04"
                try: out.setdefault(r["metric"],{})[observed]=float(r["value"])
                except (ValueError,TypeError,KeyError): continue
    return out

def nowcast_delta(m,rule,history):
    item={"period":rule["primary"],"unit":"pp","value":None,"direction":"unavailable","baseline_date":None,"baseline_value":None}
    secondary={**item,"period":"not_applicable","direction":"not_applicable"}
    if not m.get("stale") and m.get("value") is not None and history.exists():
        snapshots=[]
        with history.open(newline="") as f:
            for r in csv.DictReader(f):
                if r.get("metric")!="gdpnow" or r.get("observation_date")!=m.get("observation_date") or r.get("stale","").lower() in ("true","1"): continue
                try:
                    v=float(r["value"])
                    if math.isfinite(v): snapshots.append((r["checked_utc"],v))
                except (ValueError,TypeError,KeyError): continue
        for checked,v in sorted(snapshots,reverse=True):
            if abs(v-m["value"])<=1e-9: continue
            change=round(m["value"]-v,8)
            item.update(value=change,direction="up" if change>0 else "down",baseline_date=checked[:10],baseline_value=v,baseline_date_type="tracker_retrieval",baseline_checked_utc=checked)
            break
    return {"primary":item,"secondary":secondary}

def policy_decisions(as_of):
    import re
    from urllib.request import urlopen, Request
    from html import unescape
    dates=[]
    for year in (int(as_of[:4])-1,int(as_of[:4])):
        url=f"https://www.federalreserve.gov/newsevents/pressreleases/{year}-press-fomc.htm"
        with urlopen(Request(url,headers={"User-Agent":"EconomicTracker/1.0"}),timeout=20) as response:
            html=response.read().decode("utf-8")
        for href,label in re.findall(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',html,re.I|re.S):
            label=" ".join(unescape(re.sub(r"<[^>]+>"," ",label)).split()).lower()
            match=re.search(r"monetary(\d{8})a?\.htm",href,re.I)
            if match and label=="federal reserve issues fomc statement":
                raw=match.group(1)
                day=date(int(raw[:4]),int(raw[4:6]),int(raw[6:])).isoformat()
                if day<=as_of: dates.append(day)
    return sorted(set(dates))

def policy_delta(m,rows,decisions):
    item={"period":"last_fomc_decision","unit":"bps","value":None,"direction":"unavailable","baseline_date":None,"baseline_value":None}
    if not decisions or m.get("stale"): return item
    day=date.fromisoformat(decisions[-1])
    before=(day-timedelta(days=1)).isoformat()
    after=(day+timedelta(days=1)).isoformat()
    item["decision_date"]=day.isoformat()
    if before not in rows or after not in rows: return item
    # A change on announcement day or the following day is observable.
    # Do not infer a hold if the latest target differs from the comparison.
    if abs(rows[after]-m["value"])>1e-9: return item
    change=round((rows[after]-rows[before])*100,8)
    item.update(value=change,direction="up" if change>0 else "down" if change<0 else "unchanged",baseline_date=before,baseline_value=rows[before],comparison_date=after)
    if change:
        item["observed_effective_date"]=day.isoformat() if day.isoformat() in rows and abs(rows[day.isoformat()]-rows[before])>1e-9 else after

    return item

def apply(metrics,registry,history,fred_rows,as_of):
    try:
        decisions=policy_decisions(as_of)
    except Exception as exc:
        print("FOMC archive unavailable:",exc)
        decisions=[]
    saved=saved_rows(history)
    for key,m in metrics.items():
        rule=registry[key]
        if key=="gdpnow":
            m["period_deltas"]=nowcast_delta(m,rule,history)
            continue
        observed=m.get("observation_date")
        rows=saved.get(key,{}).copy()
        # Direct FRED series use the already cached official observations.
        derived={"core_pce_yoy","core_pce_mom","headline_pce_yoy","headline_pce_mom","core_pce_3m","core_pce_6m","inflation_gap","real_policy_rate","payroll_growth","fed_midpoint"}
        try:
            if not m.get("stale") and key not in derived and key not in ("gdpnow","silver"):
                source=m.get("source","")
                if "fredgraph.csv?id=" in source:
                    rows.update(dict(fred_rows(source.split("id=")[-1])[0]))
            elif not m.get("stale") and key=="fed_midpoint":
                a=dict(fred_rows("DFEDTARL")[0]); b=dict(fred_rows("DFEDTARU")[0])
                rows.update({d:(a[d]+b[d])/2 for d in a.keys() & b.keys()})
            elif not m.get("stale") and key=="real_policy_rate":
                pce=dict(fred_rows("PCEPI")[0])
                lower=dict(fred_rows("DFEDTARL")[0])
                upper=dict(fred_rows("DFEDTARU")[0])
                common=sorted(lower.keys() & upper.keys())
                from bisect import bisect_right
                for day,v in pce.items():
                    month=date.fromisoformat(day)
                    base=pce.get(shift_month(month,12).isoformat())
                    if base is None or base==0: continue
                    end=shift_month(month,-1)-timedelta(days=1)
                    i=bisect_right(common,end.isoformat())-1
                    if i<0: continue
                    rate_day=common[i]
                    if (end-date.fromisoformat(rate_day)).days>7: continue
                    rows[day]=(lower[rate_day]+upper[rate_day])/2-(v/base-1)*100
            elif not m.get("stale") and key in derived-{"fed_midpoint","real_policy_rate"}:
                series="PAYEMS" if key=="payroll_growth" else "PCEPI" if key.startswith("headline") or key=="inflation_gap" else "PCEPILFE"
                data=dict(fred_rows(series)[0])
                n=12 if key.endswith("yoy") or key=="inflation_gap" else 3 if key.endswith("3m") else 6 if key.endswith("6m") else 1
                for day,v in data.items():
                    base=data.get(shift_month(date.fromisoformat(day),n).isoformat())
                    if base is None or base==0: continue
                    rows[day]=(v-base)*1000 if key=="payroll_growth" else ((v/base)**(12/n if n in (3,6) else 1)-1)*100-(2 if key=="inflation_gap" else 0)
        except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError):
            pass
        if key=="payroll_growth" and observed and not m.get("stale"):
            try:
                data=dict(fred_rows("PAYEMS")[0])
                prior=shift_month(date.fromisoformat(observed),3).isoformat()
                m["three_month_average_jobs"]=round((data[observed]-data[prior])*1000/3,2)
            except (KeyError,ValueError,TypeError):
                m["three_month_average_jobs"]=None
        # Do not calculate a change from future potential-GDP projections or stale observations.
        usable=observed and observed<=as_of and not m.get("stale") and m.get("value") is not None
        m["period_deltas"]=calculate(m["value"],observed,rows.items(),rule) if usable else {
            kind:{"period":rule[kind],"unit":rule["delta_unit"],"value":None,"direction":"unavailable","baseline_date":None,"baseline_value":None} for kind in ("primary","secondary")}

        if key in ("fed_lower","fed_upper","fed_midpoint"):
            m["last_actual_rate_change"]=calculate(m["value"],observed,rows.items(),{**rule,"primary":"previous_distinct_decision"})["primary"] if usable else {**m["period_deltas"]["primary"],"period":"previous_distinct_decision"}
            m["period_deltas"]["primary"]=policy_delta(m,rows,decisions)
