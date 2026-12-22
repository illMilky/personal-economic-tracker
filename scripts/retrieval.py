"""Exact same-day response cache; never substitutes merged revision history."""
import json
import math
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from release_freshness import CALENDARS, FRED_RELEASE_FAMILY

EASTERN = ZoneInfo("America/New_York")
PUBLIC = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="

def can_reuse(series, entry, now, force=False):
    """Only reuse verified, caught-up, non-release-day observations."""
    if force or now.weekday() == 6 or series not in FRED_RELEASE_FAMILY:
        return False
    try:
        checked = datetime.fromisoformat(entry["retrieved_at"])
        if checked.tzinfo is None:
            return False
        checked = checked.astimezone(EASTERN)
        if checked.date() != now.date() or checked > now:
            return False
        _, time, schedule = CALENDARS[FRED_RELEASE_FAMILY[series]]
        releases = [(period, datetime.fromisoformat(day+"T"+time).replace(tzinfo=EASTERN))
                    for period, day in schedule]
        if now < releases[0][1] or now >= releases[-1][1]:
            return False
        # Revisions can arrive after the official release. Keep every slot live
        # on the release day and the following day, even if the period is unchanged.
        if any(0 <= (now.date()-due.date()).days <= 1 for _, due in releases):
            return False
        expected = [period for period, due in releases if due <= now][-1]
        rows = entry["rows"]
        if not rows or entry["url"] != PUBLIC+series:
            return False
        dates = [day for day, value in rows if date.fromisoformat(day) and
                 isinstance(value, (float, int)) and math.isfinite(value)]
        return (len(dates) == len(rows) and dates == sorted(set(dates))
                and expected <= dates[-1][:7] and dates[-1] <= now.date().isoformat())
    except (KeyError, TypeError, ValueError, IndexError, AttributeError):
        return False

class FredRun:
    def __init__(self, path, now, loader, force=False):
        self.path = Path(path)
        self.now = now.astimezone(EASTERN)
        self.loader = loader
        self.force = force
        self.results = {}
        self.times = {}
        self.cached = set()
        self.live = set()
        self.failed = set()
        try:
            self.entries = json.loads(self.path.read_text())
            if not isinstance(self.entries, dict):
                self.entries = {}
        except (OSError, ValueError):
            self.entries = {}

    def get(self, series):
        if series not in self.results:
            entry = self.entries.get(series, {})
            try:
                if can_reuse(series, entry, self.now, self.force):
                    self.cached.add(series)
                    self.times[series] = entry["retrieved_at"]
                    result = ([tuple(row) for row in entry["rows"]], entry["url"])
                else:
                    result = self.loader(series)
                    self.live.add(series)
                    self.times[series] = self.now.astimezone(ZoneInfo("UTC")).isoformat()
                    if series in FRED_RELEASE_FAMILY:
                        self.entries[series] = dict(retrieved_at=self.times[series],
                                                    rows=result[0], url=result[1])
                self.results[series] = (result, None)
            except Exception as error:
                self.entries.pop(series, None)  # Never mask failure with earlier success.
                self.failed.add(series)
                self.results[series] = (None, error)
        result, error = self.results[series]
        if error is not None:
            raise error
        return result

    def save(self):
        self.path.write_text(json.dumps(self.entries, sort_keys=True,
                                        separators=(",", ":"), allow_nan=False)+"\n")
        return {"live_series": sorted(self.live), "cached_series": sorted(self.cached),
                "failed_series": sorted(self.failed)}
