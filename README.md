# Personal Economic Tracker

**Last checked:** 2026-11-23 02:09 PM EST  
**Schedule:** 9:30 AM, 12:00 PM, 4:00 PM, and 6:15 PM Eastern daily (GitHub Actions; runs may be delayed)  
**Data policy:** No estimated values. Stale and unavailable readings are identified.

## Latest readings

| Metric | Latest value | Change since last successful check | Observation date |
|---|---:|---|---|
| [Federal Reserve target range](https://www.federalreserve.gov/monetarypolicy/openmarket.htm) | 3.75%–4.00% | — No change | 2026-11-23 |
| [Silver (USD/troy oz)](https://api.gold-api.com/price/XAG) | 43.22 | ↑ Increased (+1.135) | 2026-11-23 |
| [S&P 500](https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500) | 6,910.39 | ↓ Decreased (-265.44) | 2026-11-20 |
| [10-year Treasury yield (%)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10) | 5.04 | — No change | 2026-11-19 |
| [VIX](https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS) | 35.89 | ↑ Increased (+7.45) | 2026-11-20 |
| [Core PCE inflation YoY (%)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE) | 3.12 | — No change | 2026-09-01 |
| [Core PCE inflation MoM (%)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE) | 0.32 | — No change | 2026-09-01 |

## Upcoming FOMC meetings

Dates checked against the official Federal Reserve calendar.

| Meeting dates | Economic projections | Source |
|---|---|---|
| 2026-12-08 to 2026-12-09 | Yes | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-01-26 to 2027-01-27 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-03-16 to 2027-03-17 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-04-27 to 2027-04-28 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-06-08 to 2027-06-09 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-07-27 to 2027-07-28 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-09-14 to 2027-09-15 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-10-26 to 2027-10-27 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |\n| 2027-11-16 to 2027-11-17 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |

## FOMC decisions and announcements

**Latest target rate:** 3.75%–4.00% (as of 2026-11-23). **Change:** — No change.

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

The tracker **checks four times daily**, but that does not mean the underlying data is published twice daily.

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

- [Friday Market Recap](reports/friday.md) — generated Fridays at **7:00 PM Eastern**.
- [Sunday Weekly Review](reports/sunday.md) — generated Sundays at **7:00 PM Eastern**.

The report compares saved observations from the preceding seven days and includes upcoming FOMC meetings. The link will become available after the first scheduled run. Market data may not change over the weekend.

## Data and history

- [Latest machine-readable data](data/latest.json)
- [Historical readings](data/history.csv)
- [Update workflow](.github/workflows/update.yml)
- [Official FRED data portal](https://fred.stlouisfed.org/)

*Personal information dashboard, not investment advice.*
