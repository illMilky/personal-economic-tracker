# Personal Economic Tracker

**Last checked:** 2026-11-22 09:56 PM EST  
**Schedule:** Twice daily (GitHub Actions; runs may be delayed)  
**Data policy:** No estimated values. Stale and unavailable readings are identified.

## Latest readings

| Metric | Latest value | Change since last successful check | Observation date |
|---|---:|---|---|
| [Federal Reserve target range](https://www.federalreserve.gov/monetarypolicy/openmarket.htm) | 3.75%–4.00% | Lower: 🆕 First reading; Upper: 🆕 First reading | 2026-11-22 |
| Silver (USD/troy oz) | Unavailable | ⚠️ Source unavailable / last known value | — |
| [S&P 500](https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500) | 7,175.83 | 🆕 First reading | 2026-11-19 |
| [10-year Treasury yield (%)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10) | 5.04 | 🆕 First reading | 2026-11-19 |
| [VIX](https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS) | 28.44 | 🆕 First reading | 2026-11-19 |
| [Core PCE inflation YoY (%)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE) | 3.12 | 🆕 First reading | 2026-09-01 |
| [Core PCE inflation MoM (%)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE) | 0.32 | 🆕 First reading | 2026-09-01 |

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
