"""Release-aware freshness. Never replaces the tracker observation or value."""
import html
import re
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from urllib.request import Request, urlopen

BEA = "https://www.bea.gov/news/schedule/full"
BLS = "https://www.bls.gov/schedule/news_release/jolts.htm"
ATLANTA = "https://www.atlantafed.org/research-and-data/data/gdpnow"
PCE = frozenset({
    "headline_pce_index", "headline_pce_yoy", "headline_pce_mom",
    "core_pce_index", "core_pce_yoy", "core_pce_mom", "core_pce_3m",
    "core_pce_6m", "inflation_gap", "real_policy_rate",
})

# Official calendar snapshot checked 2026-12-21 (release dates in ET).
# Refresh as schedules change; after the final listed release the conservative
# calendar-age heuristic takes over. A release is not an ingestion timestamp.
CALENDARS = {
    "pce": (BEA, "08:30", (
        ("2026-10", "2026-11-25"), ("2026-11", "2026-12-23"),
        ("2026-12", "2027-01-28"), ("2027-01", "2027-02-25"),
        ("2027-02", "2027-03-31"), ("2027-03", "2027-04-29"),
        ("2027-04", "2027-05-27"), ("2027-05", "2027-06-25"),
        ("2027-06", "2027-07-29"), ("2027-07", "2027-08-25"),
        ("2027-08", "2027-09-30"), ("2027-09", "2027-10-28"),
        ("2027-10", "2027-11-24"), ("2027-11", "2027-12-22"),
    )),
    "jolts": (BLS, "10:00", (
        ("2026-10", "2026-12-01"), ("2026-11", "2027-01-05"),
        ("2026-12", "2027-02-02"), ("2027-01", "2027-03-09"),
        ("2027-02", "2027-03-30"), ("2027-03", "2027-05-04"),
        ("2027-04", "2027-06-02"), ("2027-05", "2027-06-29"),
        ("2027-06", "2027-08-03"), ("2027-07", "2027-08-31"),
        ("2027-08", "2027-10-05"), ("2027-09", "2027-11-02"),
        ("2027-10", "2027-12-01"),
    )),
}

def monthly_quality(key, observed, now):
    family = "pce" if key in PCE else "jolts" if key == "jolts" else METRIC_RELEASE_FAMILY.get(key)
    if family is None:
        return None
    source, release_time, rows = CALENDARS[family]
    schedule = [(month, datetime.fromisoformat(f"{day}T{release_time}").replace(tzinfo=now.tzinfo))
                for month, day in rows]
    if now < schedule[0][1] or now >= schedule[-1][1] + timedelta(hours=24):
        return None
    expected_month, released = [pair for pair in schedule if pair[1] <= now][-1]
    next_due = next((due for _, due in schedule if due > now), None)
    state = "current" if observed[:7] >= expected_month else (
        "within_extended_cycle" if now < released + timedelta(hours=24) else "age_warning"
    )
    return dict(state=state, method="official_release_schedule", release_calendar_source=source,
                expected_observation_period=expected_month,
                scheduled_release_at=released.isoformat(),
                next_scheduled_release_at=next_due.isoformat() if next_due else None,
                age_warning_after_days=None)

def parse_gdpnow(page):
    # The publisher's headline card groups value, target quarter, update date and
    # next update. Reject missing/ambiguous fields rather than interpreting Q4's start.
    match = re.search(r'<p[^>]+class=["\']data-value["\'][^>]*>\s*([+-]?\d+(?:\.\d+)?)\s*%+\s*</p>\s*((?:<p>.*?</p>\s*){3})', page, re.I|re.S)
    if not match:
        return None
    headline = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", match[2])).split())
    info = re.fullmatch(
        r"(?:First|Second|Third|Fourth)-Quarter GDPNow Estimate for (\d{4}):Q([1-4]) "
        r"Updated:\s*([A-Za-z]+ \d{1,2}, \d{4}) Next update:\s*([A-Za-z]+ \d{1,2}, \d{4})", headline, re.I,
    )
    if not info:
        return None
    year, quarter, updated, next_update = info.groups()
    start = date(int(year), (int(quarter)-1)*3+1, 1)
    return (start, Decimal(match[1]), datetime.strptime(updated, "%B %d, %Y").date(),
            datetime.strptime(next_update, "%B %d, %Y").date())

def read_gdpnow():
    try:
        req = Request(ATLANTA, headers={"User-Agent": "PersonalEconomicTracker/1.0", "Accept": "text/html"})
        with urlopen(req, timeout=8) as response:
            return parse_gdpnow(response.read(4_000_000).decode("utf-8"))
    except (OSError, ValueError):
        return None

def forecast_quality(metric, today, published):
    if not published:
        return None
    start, quoted, updated, next_update = published
    if not (updated <= today and updated < next_update and today <= next_update + timedelta(days=1)):
        return None
    same_quarter = metric["observation_date"] == start.isoformat()
    same_quote = Decimal(str(metric["value"])).quantize(quoted, rounding=ROUND_HALF_UP) == quoted
    # Give FRED one calendar day after an update to mirror the publisher.
    state = ("current" if today <= next_update else "within_extended_cycle") if same_quarter and same_quote else (
        "age_warning" if today > updated + timedelta(days=1) else "forecast_freshness_unverified"
    )
    return dict(state=state, method="publisher_headline_comparison", forecast_source=ATLANTA,
                publisher_updated_date=updated.isoformat(), next_publisher_update_date=next_update.isoformat(),
                publisher_forecast_quarter=f"{start.year}:Q{(start.month-1)//3+1}")

# Retrieval policy registry: conservative daily reconciliation until a verified
# release calendar is available. The retrieval module uses this registry to gate same-day reuse.
FRED_RETRIEVAL_POLICY = {
    **dict.fromkeys(("DFEDTARL", "DFEDTARU"), "policy"),
    **dict.fromkeys(("SP500", "DGS10", "VIXCLS", "EFFR", "T5YIE",
                     "DGS3MO", "DGS2", "T10Y2Y", "T10Y3M", "SOFR",
                     "BAMLH0A0HYM2", "DCOILWTICO"), "daily"),
    **dict.fromkeys(("ICSA", "CCSA", "NFCI", "STLFSI4"), "weekly"),
    **dict.fromkeys(("PCEPILFE", "PCEPI", "UNRATE", "PAYEMS",
                     "SAHMREALTIME", "JTSJOL", "RSAFS", "INDPRO", "HOUST"), "monthly"),
    **dict.fromkeys(("ECIALLCIV", "A191RL1Q225SBEA", "GDPC1", "GDPPOT"), "quarterly"),
    "GDPNOW": "nowcast",
}
FRED_RELEASE_FAMILY = {"PCEPILFE": "pce", "PCEPI": "pce", "JTSJOL": "jolts"}

def retrieval_policy(series):
    """Describe policy without inventing dates for unverified calendars."""
    frequency = FRED_RETRIEVAL_POLICY.get(series, "unknown")
    family = FRED_RELEASE_FAMILY.get(series)
    return {
        "frequency": frequency,
        "minimum_checks_per_day": 1,
        "calendar_family": family,
        "calendar_verified": family in CALENDARS,
        "fallback": "all_slots" if frequency in ("daily", "policy", "nowcast", "unknown") or family is None else "daily_reconciliation",
    }

# Publisher schedules checked 2026-12-22; observation periods are month starts.
CALENDARS.update({
    "employment": ("https://www.bls.gov/schedule/news_release/empsit.htm", "08:30", (
        ("2026-11", "2026-12-04"),
        ("2026-12", "2027-01-08"),
        ("2027-01", "2027-02-05"),
        ("2027-02", "2027-03-05"),
        ("2027-03", "2027-04-02"),
        ("2027-04", "2027-05-07"),
        ("2027-05", "2027-06-04"),
        ("2027-06", "2027-07-02"),
        ("2027-07", "2027-08-06"),
        ("2027-08", "2027-09-03"),
        ("2027-09", "2027-10-08"),
        ("2027-10", "2027-11-05"),
        ("2027-11", "2027-12-03"),
    )),
    "retail": ("https://www.census.gov/retail/release_schedule.html", "08:30", (
        ("2026-11", "2026-12-16"),
        ("2026-12", "2027-01-15"),
        ("2027-01", "2027-02-17"),
        ("2027-02", "2027-03-16"),
        ("2027-03", "2027-04-16"),
        ("2027-04", "2027-05-14"),
        ("2027-05", "2027-06-16"),
        ("2027-06", "2027-07-16"),
        ("2027-07", "2027-08-16"),
        ("2027-08", "2027-09-16"),
        ("2027-09", "2027-10-15"),
        ("2027-10", "2027-11-16"),
        ("2027-11", "2027-12-15"),
    )),
    "industrial": ("https://www.federalreserve.gov/releases/G17/default.htm", "09:15", (
        ("2026-11", "2026-12-16"),
        ("2026-12", "2027-01-15"),
        ("2027-01", "2027-02-17"),
        ("2027-02", "2027-03-15"),
        ("2027-03", "2027-04-15"),
        ("2027-04", "2027-05-17"),
        ("2027-05", "2027-06-16"),
        ("2027-06", "2027-07-16"),
        ("2027-07", "2027-08-17"),
        ("2027-08", "2027-09-16"),
        ("2027-09", "2027-10-18"),
        ("2027-10", "2027-11-17"),
        ("2027-11", "2027-12-16"),
    )),
    "eci": ("https://www.bls.gov/schedule/news_release/eci.htm", "08:30", (
        ("2026-07", "2026-10-30"), ("2026-10", "2027-01-29"),
        ("2027-01", "2027-04-30"), ("2027-04", "2027-07-30"),
        ("2027-07", "2027-10-29"),
    )),
})
METRIC_RELEASE_FAMILY = {
    "unemployment": "employment", "payrolls": "employment",
    "payroll_growth": "employment", "retail_sales": "retail",
    "industrial_production": "industrial", "eci": "eci",
}
FRED_RELEASE_FAMILY.update({
    "UNRATE": "employment", "PAYEMS": "employment", "RSAFS": "retail",
    "INDPRO": "industrial", "ECIALLCIV": "eci",
})


# Official BEA GDP estimates include revisions of the same reference quarter.
# Census housing dates use the New Residential Construction column.
CALENDARS.update({
    "gdp": (BEA, "08:30", (
        ("2026-07", "2026-10-29"), ("2026-07", "2026-11-25"),
        ("2026-07", "2026-12-23"), ("2026-10", "2027-01-28"),
        ("2026-10", "2027-02-25"), ("2026-10", "2027-03-31"),
        ("2027-01", "2027-04-29"), ("2027-01", "2027-05-27"),
        ("2027-01", "2027-06-25"), ("2027-04", "2027-07-29"),
        ("2027-04", "2027-08-25"), ("2027-04", "2027-09-30"),
        ("2027-07", "2027-10-28"), ("2027-07", "2027-11-24"),
        ("2027-07", "2027-12-22"),
    )),
    "housing": ("https://www.census.gov/construction/soc/schedule.html", "08:30", (
        ("2026-11", "2026-12-17"), ("2026-12", "2027-01-20"),
        ("2027-01", "2027-02-18"), ("2027-02", "2027-03-17"),
        ("2027-03", "2027-04-20"), ("2027-04", "2027-05-18"),
        ("2027-05", "2027-06-17"), ("2027-06", "2027-07-20"),
        ("2027-07", "2027-08-17"), ("2027-08", "2027-09-21"),
        ("2027-09", "2027-10-19"), ("2027-10", "2027-11-17"),
        ("2027-11", "2027-12-16"),
    )),
})
METRIC_RELEASE_FAMILY.update({"gdp_growth": "gdp", "real_gdp": "gdp", "housing_starts": "housing"})
FRED_RELEASE_FAMILY.update({"A191RL1Q225SBEA": "gdp", "GDPC1": "gdp", "HOUST": "housing"})

# Publication hints are informational only; they never alter freshness or values.
def next_release(key, metric, now, meetings=(), calendar_error=None):
    quality = metric.get("quality", {})
    frequency = quality.get("frequency")
    if frequency == "daily":
        return None
    today = now.date().isoformat()
    def hint(day, kind):
        return {"date": day, "kind": kind}
    # Reuse the verified publisher calendar even if the latest metric is stale.
    official = monthly_quality(key, metric.get("observation_date") or "0000-00", now)
    scheduled = quality.get("next_scheduled_release_at") or (official or {}).get("next_scheduled_release_at")
    if scheduled and scheduled[:10] >= today:
        return hint(scheduled[:10], "scheduled")
    publisher = quality.get("next_publisher_update_date")
    if publisher and publisher >= today:
        return hint(publisher, "scheduled")
    if frequency == "policy" and not calendar_error:
        upcoming = sorted(m["end"] for m in meetings if m.get("end", "") >= today)
        if upcoming:
            return hint(upcoming[0], "policy")
    if key == "sahm":
        employment = monthly_quality("unemployment", "0000-00", now) or {}
        due = employment.get("next_scheduled_release_at")
        if due and due[:10] >= today:
            return hint(due[:10], "expected")
    lag = {"initial_claims": 12, "continuing_claims": 19, "nfci": 12, "stlfsi": 13}.get(key)
    if frequency == "weekly" and lag:
        try:
            expected = (date.fromisoformat(metric["observation_date"]) + timedelta(days=lag)).isoformat()
            if expected >= today:
                return hint(expected, "expected")
        except (KeyError, TypeError, ValueError):
            pass
    return hint(None, "unannounced")

def release_text(metric):
    release = metric.get("quality", {}).get("next_release")
    if not release:
        return ""
    if not release.get("date"):
        return "Next release: not announced"
    qualifiers = {"expected": " (expected)", "policy": " (decision)"}
    return "Next release: " + release["date"] + qualifiers.get(release["kind"], "")
