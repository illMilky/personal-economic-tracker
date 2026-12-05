# Personal Economic Tracker

**Last checked:** 12/4 08:10 PM EST  
**Schedule:** 9:30 AM, 12:00 PM, 4:00 PM, and 6:15 PM Eastern daily (GitHub Actions; runs may be delayed)  
**Data policy:** Missing observations are not imputed. Forecasts are labeled. Stale and unavailable readings are identified.

## 01 — Monetary Policy

- **[Federal funds target range](https://www.federalreserve.gov/monetarypolicy/openmarket.htm): 3.75%–4.00%** — FOMC policy target.  
  Observation: 12/4 · Last decision: — 0 bps · YTD: ↑ 25 bps
- **[FOMC meeting schedule](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)** — Upcoming policy decision meetings; see calendar below.
- **[Effective Federal Funds Rate](https://fred.stlouisfed.org/graph/fredgraph.csv?id=EFFR): 3.89%** — Actual overnight unsecured federal funds rate.  
  Observation: 12/3 · 1D: — 0 bps · Target: 3.75%–4.00%
- **[Backward-looking real policy rate proxy](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFEDTARL): 0.03%** — Target midpoint minus historical headline PCE inflation (backward-looking proxy).  
  Observation: 10/1 · 1M: ↓ 0.18 pp · 3M: ↓ 0.22 pp

## 02 — Inflation & Price Stability

- **[Fed inflation objective](https://www.federalreserve.gov/monetarypolicy.htm): 2%** — Longer-run headline PCE inflation objective.
- **[Headline PCE YoY](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPI): 3.84%** — Annual overall consumer price growth.  
  Observation: 10/1 · 1M: ↑ 0.18 pp · 3M: ↑ 0.47 pp
- **[Headline PCE MoM](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPI): 0.32%** — Monthly overall consumer price growth.  
  Observation: 10/1
- **[Core PCE inflation (YoY)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE): 3.26%** — Annual inflation excluding food and energy.  
  Observation: 10/1 · 1M: ↑ 0.12 pp · 3M: ↑ 0.27 pp
- **[Core PCE inflation (MoM)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE): 0.29%** — Monthly inflation excluding food and energy.  
  Observation: 10/1
- **[Headline PCE minus 2% objective](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPI): 1.84 pp** — Headline PCE minus the 2% objective.  
  Observation: 10/1 · 1M: ↑ 0.18 pp · Objective: 2%
- **[Core PCE 3-month annualized](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE): 3.63%** — Three-month inflation compounded annually.  
  Observation: 10/1 · 1M: ↑ 0.64 pp
- **[Core PCE 6-month annualized](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE): 2.98%** — Six-month inflation compounded annually.  
  Observation: 10/1 · 1M: ↑ 0.02 pp
- **[5-year breakeven inflation](https://fred.stlouisfed.org/graph/fredgraph.csv?id=T5YIE): 2.12%** — Market inflation compensation over five years.  
  Observation: 12/4 · 1D: ↓ 3 bps · 1M: ↓ 18 bps

## 03 — Labor Market & Employment

- **[Unemployment rate](https://fred.stlouisfed.org/graph/fredgraph.csv?id=UNRATE): 4.00%** — Share of labor force unemployed.  
  Observation: 11/1 · 1M: ↓ 0.1 pp · 3M: ↓ 0.1 pp
- **[Monthly payroll change](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PAYEMS): -6,000 jobs** — Net jobs added or lost in a month.  
  Observation: 11/1 · 3M average: +47,000 jobs/month
- **[Initial jobless claims](https://fred.stlouisfed.org/graph/fredgraph.csv?id=ICSA): 181,000 claims** — New unemployment insurance claims.  
  Observation: 11/28 · 1W: ↓ 10,000 claims · 4W: ↓ 10,000 claims
- **[Continuing jobless claims](https://fred.stlouisfed.org/graph/fredgraph.csv?id=CCSA): 1,730,000 claims** — Ongoing unemployment insurance claims.  
  Observation: 11/21 · 1W: ↑ 44,000 claims · 4W: ↑ 13,000 claims
- **[Sahm Rule](https://fred.stlouisfed.org/graph/fredgraph.csv?id=SAHMREALTIME): -0.03 pp** — Historical recession signal triggered at 0.50 pp.  
  Observation: 11/1 · 1M: ↓ 0.03 pp · Trigger: 0.50 pp
- **[JOLTS job openings](https://fred.stlouisfed.org/graph/fredgraph.csv?id=JTSJOL): 7,739 thousand jobs** — Unfilled job positions.  
  Observation: 10/1 · 1M: ↑ 214,000 jobs · 1Y: ↑ 569,000 jobs
- **[Employment Cost Index](https://fred.stlouisfed.org/graph/fredgraph.csv?id=ECIALLCIV): 178.57 index** — Employer compensation cost index.  
  Observation: 7/1 · 1Q: ↑ 0.79% · 1Y: ↑ 3.37%

## 04 — Economic Growth & Activity

- **[Real GDP growth (annualized)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=A191RL1Q225SBEA): 4.30%** — Official annualized quarterly real GDP growth.  
  Observation: 7/1 · 1Q: ↑ 2.1 pp · 1Y: ↑ 0.4 pp
- **[GDPNow estimate](https://fred.stlouisfed.org/graph/fredgraph.csv?id=GDPNOW): 3.10%** — Model estimate of quarterly GDP growth.  
  Observation: 10/1 · Previous forecast: ↑ 0.2 pp · forecast freshness unverified
- **[Real GDP](https://fred.stlouisfed.org/graph/fredgraph.csv?id=GDPC1): 24,665.20 billions chained dollars** — Inflation-adjusted output.  
  Observation: 7/1 · 1Q: ↑ 1.05% · 1Y: ↑ 2.29%
- **[Retail sales](https://fred.stlouisfed.org/graph/fredgraph.csv?id=RSAFS): 748,220 million USD** — Nominal retail and food services sales.  
  Observation: 10/1 · 1M: ↑ 0.21% · 1Y: ↑ 6.82%
- **[Industrial production](https://fred.stlouisfed.org/graph/fredgraph.csv?id=INDPRO): 102.24 index** — Manufacturing mining and utility output index.  
  Observation: 10/1 · 1M: ↓ 0.43% · 1Y: ↑ 1.66%
- **[Housing starts (annualized)](https://fred.stlouisfed.org/graph/fredgraph.csv?id=HOUST): 1,309 thousand units** — Annualized new residential construction starts.  
  Observation: 10/1 · 1M: ↑ 9.91% · 1Y: ↑ 2.83%

## 05 — Financial Conditions & Economic Stress

- **[3-month Treasury yield](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS3MO): 4.34%** — Short-term government yield.  
  Observation: 12/3 · 1D: ↑ 1 bps · 1W: — 0 bps
- **[2-year Treasury yield](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2): 4.86%** — Yield sensitive to expected policy rates.  
  Observation: 12/3 · 1D: — 0 bps · 1W: ↑ 25 bps
- **[10-year Treasury yield](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10): 5.08%** — Long-term government yield.  
  Observation: 12/3 · 1D: ↑ 1 bps · 1W: ↑ 23 bps
- **[10-year minus 2-year spread](https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10Y2Y): 0.22 pp** — Yield curve slope; negative means inversion.  
  Observation: 12/4 · 1W: ↓ 3 bps · Reference: 0
- **[10-year minus 3-month spread](https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10Y3M): 0.67 pp** — Yield curve slope; negative means inversion.  
  Observation: 12/4 · 1W: ↑ 8 bps · Reference: 0
- **[SOFR](https://fred.stlouisfed.org/graph/fredgraph.csv?id=SOFR): 3.93%** — Overnight Treasury-secured funding rate.  
  Observation: 12/3 · 1D: ↓ 6 bps · vs EFFR: +4.0 bps
- **[High-yield option-adjusted spread](https://fred.stlouisfed.org/graph/fredgraph.csv?id=BAMLH0A0HYM2): 3.48 pp** — Extra yield on below-investment-grade corporate bonds.  
  Observation: 12/3 · 1D: — 0 bps · 1M: ↑ 8 bps
- **[VIX index](https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS): 18.46 index points** — Expected 30-day equity volatility.  
  Observation: 12/3 · 1D: ↑ 0.08 index points · 1W: ↓ 8.34 index points
- **[National Financial Conditions Index](https://fred.stlouisfed.org/graph/fredgraph.csv?id=NFCI): -0.407 index** — Positive means tighter-than-average financial conditions.  
  Observation: 11/27 · 1W: ↑ 0.01 index units · Reference: 0
- **[St. Louis Fed Financial Stress Index](https://fred.stlouisfed.org/graph/fredgraph.csv?id=STLFSI4): -0.143 index** — Positive means above-average financial stress.  
  Observation: 11/27 · 1W: ↓ 0.07 index units · Reference: 0

## 06 — Financial Markets & Commodities

- **[S&P 500 index](https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500): 7,405.98 index points** — Large-cap US equity index.  
  Observation: 12/3 · 1D: ↑ 0.06% · 1W: ↑ 3.11%
- **[Silver (XAG/USD indicative spot)](https://api.gold-api.com/price/XAG): 46.35 USD/troy oz** — Indicative silver spot quote.  
  Observation: 12/5 · 1D: unavailable · 1W: unavailable · quality warning
- **[WTI crude oil spot](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILWTICO): 86.72 USD/barrel** — Cushing WTI crude oil spot price.  
  Observation: 12/1 · 1D: ↑ 4.77% · 1W: ↑ 5.45%


## Upcoming FOMC meetings

Dates checked against the official Federal Reserve calendar.

| Meeting dates | Economic projections | Source |
|---|---|---|
| 12/8 to 12/9 | Yes | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 1/26 to 1/27 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 3/16 to 3/17 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 4/27 to 4/28 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 6/8 to 6/9 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 7/27 to 7/28 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 9/14 to 9/15 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 10/26 to 10/27 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| 11/16 to 11/17 | No / not indicated | [Official calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |

## FOMC decisions and announcements

**Latest target rate:** 3.75%–4.00% (as of 12/4). **Change:** Last decision: — 0 bps · YTD: ↑ 25 bps.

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

The tracker **checks four times daily**, but publication frequency varies by series.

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
