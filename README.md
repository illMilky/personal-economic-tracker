# Personal Economic Tracker

**Last checked:** 12/29 03:58 PM EST  
**Schedule:** 8:45 AM, 9:45 AM, 12:15 PM, 2:45 PM, 4:45 PM, and 6:45 PM Eastern daily (GitHub Actions; runs may be delayed)  
**Data policy:** Missing observations are not imputed. Forecasts are labeled. Stale and unavailable readings are identified.

## 01 — Monetary Policy

- **[Federal funds target range](https://www.federalreserve.gov/monetarypolicy/openmarket.htm): 4.00%–4.25%** — FOMC policy target.  
  Observation: 12/29 · Last decision: ↑ 25 bps · YTD: ↑ 50 bps · Next release: 1/27 (decision)
- **[FOMC meeting schedule](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)** — Upcoming policy decision meetings; see calendar below.
- **[Effective Federal Funds Rate](https://fred.stlouisfed.org/graph/fredgraph.csv?id=EFFR): 4.14%** — Actual overnight unsecured federal funds rate.  
  Observation: 12/28 · 1D: — 0 bps · 1W: — 0 bps · Target: 4.00%–4.25%
- **[Backward-looking real policy rate proxy](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFEDTARL): 0.12%** — Target midpoint minus historical headline PCE inflation (backward-looking proxy).  
  Observation: 11/1 · 1M: ↑ 0.15 pp · 3M: ↓ 0.04 pp · Next release: 1/28

## 02 — Inflation & Price Stability

- **[Fed inflation objective](https://www.federalreserve.gov/monetarypolicy.htm): 2%** — Longer-run headline PCE inflation objective.
- **[Headline PCE YoY](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPI): 3.75%** — Annual overall consumer price growth.  
  Observation: 11/1 · 1M: ↓ 0.15 pp · 3M: ↑ 0.29 pp · Next release: 1/28
- **[Headline PCE MoM](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPI): 0.06%** — Monthly overall consumer price growth.  
  Observation: 11/1 · Next release: 1/28
- **[Core PCE inflation (YoY)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE): 3.41%** — Annual inflation excluding food and energy.  
  Observation: 11/1 · 1M: ↑ 0.09 pp · 3M: ↑ 0.36 pp · Next release: 1/28
- **[Core PCE inflation (MoM)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE): 0.25%** — Monthly inflation excluding food and energy.  
  Observation: 11/1 · 1M: ↓ 0.07 pp · 3M: ↓ 0.03 pp · Next release: 1/28
- **[Headline PCE minus 2% objective](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPI): 1.75 pp** — Headline PCE minus the 2% objective.  
  Observation: 11/1 · 1M: ↓ 0.15 pp · Objective: 2% · Next release: 1/28
- **[Core PCE 3-month annualized](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE): 3.71%** — Three-month inflation compounded annually.  
  Observation: 11/1 · 1M: ↓ 0.14 pp · Next release: 1/28
- **[Core PCE 6-month annualized](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE): 2.97%** — Six-month inflation compounded annually.  
  Observation: 11/1 · 1M: ↓ 0.13 pp · Next release: 1/28
- **[5-year breakeven inflation](https://fred.stlouisfed.org/graph/fredgraph.csv?id=T5YIE): 2.17%** — Market inflation compensation over five years.  
  Observation: 12/28 · 1D: ↑ 1 bps · 1M: ↑ 1 bps

## 03 — Labor Market & Employment

- **[Unemployment rate](https://fred.stlouisfed.org/graph/fredgraph.csv?id=UNRATE): 4.00%** — Share of labor force unemployed.  
  Observation: 11/1 · 1M: ↓ 0.1 pp · 3M: ↓ 0.1 pp · Next release: 1/8
- **[Monthly payroll change](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PAYEMS): -6,000 jobs** — Net jobs added or lost in a month.  
  Observation: 11/1 · 3M average: +47,000 jobs/month · Next release: 1/8
- **[Initial jobless claims](https://fred.stlouisfed.org/graph/fredgraph.csv?id=ICSA): 181,000 claims** — New unemployment insurance claims.  
  Observation: 12/19 · 1W: — 0 claims · 4W: ↓ 10,000 claims · Next release: 12/31 (expected)
- **[Continuing jobless claims](https://fred.stlouisfed.org/graph/fredgraph.csv?id=CCSA): 1,652,000 claims** — Ongoing unemployment insurance claims.  
  Observation: 12/12 · 1W: ↓ 19,000 claims · 4W: ↓ 34,000 claims · Next release: 12/31 (expected)
- **[Sahm Rule](https://fred.stlouisfed.org/graph/fredgraph.csv?id=SAHMREALTIME): -0.03 pp** — Historical recession signal triggered at 0.50 pp.  
  Observation: 11/1 · 1M: ↓ 0.03 pp · Trigger: 0.50 pp · Next release: 1/8 (expected)
- **[JOLTS job openings](https://fred.stlouisfed.org/graph/fredgraph.csv?id=JTSJOL): 7,739 thousand jobs** — Unfilled job positions.  
  Observation: 10/1 · 1M: ↑ 214,000 jobs · 1Y: ↑ 569,000 jobs · Next release: 1/5
- **[Employment Cost Index](https://fred.stlouisfed.org/graph/fredgraph.csv?id=ECIALLCIV): 178.57 index** — Employer compensation cost index.  
  Observation: 7/1 · 1Q: ↑ 0.79% · 1Y: ↑ 3.37% · Next release: 1/29

## 04 — Economic Growth & Activity

- **[Real GDP growth (annualized)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=A191RL1Q225SBEA): 4.30%** — Official annualized quarterly real GDP growth.  
  Observation: 7/1 · 1Q: ↑ 2.1 pp · 1Y: ↑ 0.4 pp · Next release: 1/28
- **[GDPNow estimate](https://fred.stlouisfed.org/graph/fredgraph.csv?id=GDPNOW): 0.78%** — Model estimate of quarterly GDP growth.  
  Observation: 10/1 · Previous forecast: ↓ 0.69 pp · Atlanta Fed update: 12/23 · Next release: 1/4
- **[Real GDP](https://fred.stlouisfed.org/graph/fredgraph.csv?id=GDPC1): 24,663.36 billions chained dollars** — Inflation-adjusted output.  
  Observation: 7/1 · 1Q: ↑ 1.05% · 1Y: ↑ 2.28% · Next release: 1/28
- **[Retail sales](https://fred.stlouisfed.org/graph/fredgraph.csv?id=RSAFS): 748,738 million USD** — Nominal retail and food services sales.  
  Observation: 11/1 · 1M: ↑ 0.01% · 1Y: ↑ 6.25% · Next release: 1/15
- **[Industrial production](https://fred.stlouisfed.org/graph/fredgraph.csv?id=INDPRO): 102.29 index** — Manufacturing mining and utility output index.  
  Observation: 11/1 · 1M: ↓ 0.12% · 1Y: ↑ 1.84% · Next release: 1/15
- **[Housing starts (annualized)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=HOUST): 1,191 thousand units** — Annualized new residential construction starts.  
  Observation: 11/1 · 1M: ↓ 7.1% · 1Y: ↓ 9.7% · Next release: 1/20

## 05 — Financial Conditions & Economic Stress

- **[3-month Treasury yield](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS3MO): 4.46%** — Short-term government yield.  
  Observation: 12/24 · 1D: — 0 bps · 1W: ↑ 6 bps
- **[2-year Treasury yield](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2): 4.85%** — Yield sensitive to expected policy rates.  
  Observation: 12/24 · 1D: ↓ 1 bps · 1W: ↑ 4 bps
- **[10-year Treasury yield](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10): 5.04%** — Long-term government yield.  
  Observation: 12/24 · 1D: ↑ 1 bps · 1W: ↑ 5 bps
- **[10-year minus 2-year spread](https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10Y2Y): 0.19 pp** — Yield curve slope; negative means inversion.  
  Observation: 12/28 · 1W: ↑ 3 bps · Reference: 0
- **[10-year minus 3-month spread](https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10Y3M): 0.54 pp** — Yield curve slope; negative means inversion.  
  Observation: 12/28 · 1W: ↓ 3 bps · Reference: 0
- **[SOFR](https://fred.stlouisfed.org/graph/fredgraph.csv?id=SOFR): 4.22%** — Overnight Treasury-secured funding rate.  
  Observation: 12/28 · 1D: — 0 bps · vs EFFR: +8.0 bps
- **[High-yield option-adjusted spread](https://fred.stlouisfed.org/graph/fredgraph.csv?id=BAMLH0A0HYM2): 3.52 pp** — Extra yield on below-investment-grade corporate bonds.  
  Observation: 12/28 · 1D: ↓ 1 bps · 1M: ↓ 16 bps
- **[VIX index](https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS): 15.43 index points** — Expected 30-day equity volatility.  
  Observation: 12/28 · 1D: ↑ 0.61 index points · 1W: ↓ 1.57 index points
- **[National Financial Conditions Index](https://fred.stlouisfed.org/graph/fredgraph.csv?id=NFCI): -0.438 index** — Positive means tighter-than-average financial conditions.  
  Observation: 12/18 · 1W: ↓ 0.01 index units · Reference: 0 · Next release: 12/30 (expected)
- **[St. Louis Fed Financial Stress Index](https://fred.stlouisfed.org/graph/fredgraph.csv?id=STLFSI4): -0.236 index** — Positive means above-average financial stress.  
  Observation: 12/18 · 1W: ↓ 0.01 index units · Reference: 0 · Next release: 12/31 (expected)

## 06 — Financial Markets & Commodities

- **[S&P 500 index](https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500): 7,418.97 index points** — Large-cap US equity index.  
  Observation: 12/28 · 1D: ↓ 0.16% · 1W: ↑ 0.95%
- **[Silver (XAG/USD indicative spot)](https://api.gold-api.com/price/XAG): 41.14 USD/troy oz** — Indicative silver spot quote.  
  Observation: 12/29 · 1D: ↓ 3.11% · 1W: ↓ 0.73%
- **[WTI crude oil spot](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILWTICO): 86.64 USD/barrel** — Cushing WTI crude oil spot price.  
  Observation: 12/22 · 1D: ↑ 2.57% · 1W: ↑ 11.46%


## Upcoming FOMC meetings

Dates checked against the official Federal Reserve calendar.

| Meeting dates | Economic projections | Source |
|---|---|---|
| 1/26 to 1/27 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 3/16 to 3/17 | Yes | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 4/27 to 4/28 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 6/8 to 6/9 | Yes | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 7/27 to 7/28 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 9/14 to 9/15 | Yes | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 10/26 to 10/27 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 11/16 to 11/17 | Yes | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |

## FOMC decisions and announcements

**Latest target rate:** 4.00%–4.25% (as of 12/29). **Change:** Last decision: ↑ 25 bps · YTD: ↑ 50 bps.

- **[Official FOMC meeting calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)** — upcoming meeting dates, statements, minutes and projections.
- **[FOMC announcements](https://www.federalreserve.gov/newsevents/pressreleases.htm)** — verify rate decisions and vote details.
- Upcoming meeting dates are extracted from the official calendar on each run. A meeting may change; check the source for confirmation.
- Rate decisions are represented by changes in the official target-rate bounds; the official statement provides the decision text and vote breakdown.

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
