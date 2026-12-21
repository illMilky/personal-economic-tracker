"""FRED transport: official authenticated API when configured, public CSV otherwise."""
import csv
import io
import json
import math
import os
from datetime import date
from urllib.parse import urlencode
from urllib.error import HTTPError

def observations(series, fetch):
    public_url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=" + series
    key = os.environ.get("FRED_API_KEY", "").strip()
    def validate(rows):
        result = []
        for day, value in rows:
            if value in (None, "", "."):
                continue
            date.fromisoformat(day)
            number = float(value)
            if not math.isfinite(number):
                raise ValueError("Non-finite FRED observation")
            result.append((day, number))
        if not result or len({day for day, _ in result}) != len(result):
            raise ValueError("Missing or duplicate FRED observations")
        return sorted(result)
    if key:
        api_url = "https://api.stlouisfed.org/fred/series/observations?" + urlencode({
            "series_id": series, "api_key": key, "file_type": "json",
            "sort_order": "asc", "limit": 100000})
        try:
            payload = json.loads(fetch(api_url))
            rows = payload["observations"]
            if payload["count"] != len(rows):
                raise ValueError("Incomplete FRED history")
            return validate((r["date"], r["value"]) for r in rows), public_url
        except Exception as exc:
            # Never include a credential-bearing URL or upstream error body.
            status = f"HTTP {exc.code}" if isinstance(exc, HTTPError) else type(exc).__name__
            raise RuntimeError(f"FRED authenticated API failed ({status})") from None
    try:
        rows = csv.DictReader(io.StringIO(fetch(public_url)))
        return validate((r.get("observation_date") or r.get("DATE"), r.get(series)) for r in rows), public_url
    except HTTPError as exc:
        if exc.code == 403:
            raise RuntimeError("FRED public CSV returned HTTP 403; configure FRED_API_KEY") from None
        raise
