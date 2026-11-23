# Personal Economic Tracker

**Last checked:** 2026-11-22 10:03 PM EST  
**Schedule:** 9:30 AM, 12:00 PM, 4:00 PM, and 6:15 PM Eastern daily (GitHub Actions; runs may be delayed)  
**Data policy:** No estimated values. Stale and unavailable readings are identified.

## Latest readings

| Metric | Latest value | Change since last successful check | Observation date |
|---|---:|---|---|
| [Federal Reserve target range](https://www.federalreserve.gov/monetarypolicy/openmarket.htm) | 3.75%–4.00% | — No change | 2026-11-22 |
| [Silver (USD/troy oz)](https://api.gold-api.com/price/XAG) | 41.53 | ↓ Decreased (-0.057) | 2026-11-23 |
| [S&P 500](https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500) | 7,175.83 | — No change | 2026-11-19 |
| [10-year Treasury yield (%)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10) | 5.04 | — No change | 2026-11-19 |
| [VIX](https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS) | 28.44 | — No change | 2026-11-19 |
| [Core PCE inflation YoY (%)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE) | 3.12 | — No change | 2026-09-01 |
| [Core PCE inflation MoM (%)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE) | 0.32 | — No change | 2026-09-01 |

## Upcoming FOMC meetings

Dates checked against the official Federal Reserve calendar.

| Meeting dates | Economic projections | Source |
|---|---|---|
| 2026-12-08 to 2026-12-09 | Yes | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-01-26 to 2027-01-27 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-03-16 to 2027-03-17 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-04-27 to 2027-04-28 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-06-08 to 2027-06-09 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-07-27 to 2027-07-28 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-09-14 to 2027-09-15 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-10-26 to 2027-10-27 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-11-16 to 2027-11-17 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |

## FOMC decisions and announcements

**Latest target rate:** 3.75%–4.00% (as of 2026-11-22). **Change:** — No change.

- **[Official FOMC meeting calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)** — upcoming meeting dates, statements, minutes and projections.
- **[FOMC announcements](https://www.federalreserve.gov/newsevents/pressreleases.htm)** — verify rate decisions and vote details.
- Upcoming meeting dates are extracted from the official calendar on each run. A meeting may change; check the source for confirmation.
- Rate decisions are represented by changes in the official target-rate bounds; the official statement provides the decision text and vote breakdown.

## How to interpret changes

- ↑ / ↓ means the retrieved numeric value changed since the last successful check.
- — means the numeric value did not change.
- ⚠️ means the latest fetch failed; any displayed value is **stale**.
- Observation date is when the underlying data applies, **not** the time this script checked.
- FRED's S&P 500 series may lag live market prices; silver is an indicative spot quote, not a guaranteed executable price.
- The Federal Reserve target range uses official upper/lower target bounds from FRED.
- Core PCE YoY and MoM are computed from the monthly PCEPILFE price index, not from a live quote.

## Official data publication frequency

The tracker **checks four times daily**, but the underlying sources update on their own schedules.

| Metric | Typical publication frequency |
|---|---|
| Federal Reserve target rate | Reviewed at eight scheduled FOMC meetings annually; changes only when the Fed decides, including possible unscheduled decisions |
| FOMC meeting calendar | Published in advance and revised as needed; policy statements after meetings, minutes usually about three weeks later |
| Silver price | Indicative market quotes refresh during trading; frequency depends on the API provider, not an official government schedule |
| S&P 500 | Every U.S. stock-market trading day; index updates intraday, FRED daily readings may lag |
| 10-year Treasury yield | Each U.S. government securities business day |
| VIX | Every U.S. options-market trading day; FRED provides daily closing observations |
| Core PCE inflation | Monthly, in BEA's Personal Income and Outlays release |

**Important:** A successful scheduled check does not mean the underlying observation changed. Use the observation date to see when the data applies.

## Weekly market summaries

- [Friday Market Recap](reports/friday.md) — generated Fridays at **7:00 PM Eastern**.
- [Sunday Weekly Review](reports/sunday.md) — generated Sundays at **7:00 PM Eastern**.

Both reports compare saved observations from the preceding seven days and include upcoming FOMC meetings. The links will become available after their first scheduled runs. Market data may not change over the weekend.

## Data and history

- [Latest machine-readable data](data/latest.json)
- [Historical readings](data/history.csv)
- [Update workflow](.github/workflows/update.yml)
- [Official FRED data portal](https://fred.stlouisfed.org/)

*Personal information dashboard, not investment advice.*
