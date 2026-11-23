# Personal Economic Tracker

**Status: Setup complete — awaiting first data refresh.**

This private repository tracks seven items: the Federal Reserve target rate, FOMC meetings, silver price, S&P 500, 10-year Treasury yield, VIX, and Core PCE inflation.

## Start the tracker

1. Open the [Update economic tracker workflow](https://github.com/illMilky/personal-economic-tracker/actions/workflows/update.yml).
2. Select **Run workflow** and confirm.
3. When the run finishes, return to this README for the latest data.

The workflow is also scheduled twice daily at **13:15 and 23:15 UTC** (Eastern local time varies with daylight saving). Scheduled runs can be delayed.

## Sources

- [Federal Reserve target rate and FOMC calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)
- [FRED economic data](https://fred.stlouisfed.org/)
- [Stooq silver daily price](https://stooq.com/q/?s=xagusd)

The dashboard will show numeric changes, observation dates, source links, and warnings for failed fetches. No values are fabricated. FOMC meeting dates and announcements link to the official live calendar.

## Repository files

- [Updater script](scripts/update.py)
- [Scheduled GitHub Actions workflow](.github/workflows/update.yml)

After the first successful run, the report and historical files will appear here.
