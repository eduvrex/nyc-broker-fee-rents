# Did New York's broker fee law raise rents?

On June 11, 2025, New York City's FARE Act stopped landlords' brokers from charging their fee to tenants. This study asks whether asking rents rose because of it.

**Answer: can't tell for certain, though the evidence leans toward a rise.** New York asking rents rose 2.7% more than in 18 nearby cities without the law. The 95% range is -0.2% to +5.7%, which just includes zero.

Read the one-page memo: [MEMO.md](MEMO.md) or [MEMO.pdf](MEMO.pdf).

## How it works

1. [PLAN.md](PLAN.md) set the comparison cities, the test and the rule for each answer. It was committed before any rent after May 2025 was looked at, and the git history shows the order.
2. The Zillow files go into a small SQLite database. All the data work is in the [sql](sql) folder.
3. The main test is a difference-in-differences: New York's before-and-after change minus the average change of the nearby cities.
4. With one treated city and 18 others, each city counts as a single observation. The 95% range comes from how much the 18 differ from each other.
5. The same test is run on fake start dates, other comparison groups and other time windows. Everything is in [output/all_tests.csv](output/all_tests.csv), including results that do not help the story.

## Run it again

You need Python 3.11 or later.

```bash
python3 -m pip install -r requirements.txt
```

```bash
python3 run.py
```

```bash
python3 -m unittest discover tests
```

The first command installs the packages. The second rebuilds the database, every table and the chart in a few seconds. The third checks the method and confirms that the numbers in the memo match the output. `python3 run.py --blind` runs the method with all rents after May 2025 removed.

Zillow revises past months when it updates its files, so the exact version used here is saved in `data/raw`, and the code checks that it has not changed. To rebuild the PDF, run `python3 src/memo_pdf.py`, which also needs the `markdown` package and Google Chrome on a Mac.

## What is where

| File | What it does |
|---|---|
| `sql/01_tables.sql` | Tables, and the dates of every test |
| `sql/02_groups.sql` | Which places are compared |
| `sql/03_coverage.sql` | Which ZIP codes Zillow covers |
| `sql/04_changes.sql`, `sql/05_did.sql` | The before-and-after changes and the main test |
| `sql/06_monthly_gap.sql` | Yearly growth by month, used in the chart |
| `sql/07_boroughs.sql` | ZIP codes by borough |
| `sql/08_tableau.sql` | The table for Tableau; steps are in [TABLEAU.md](TABLEAU.md) |
| `src/analyze.py` | 95% ranges, placebo tests, the big-city mix and the decision rule |

In `all_tests.csv`, changes are in log points, which are close to percent. The memo converts them.

## Limits

- Zillow's index is smoothed over three months. June to August 2025 is left out of the test for that reason.
- It covers listed, mid-priced homes. It leaves out lease renewals and can miss apartments that are never widely advertised.
- The method cannot separate the law from anything else that changed only in New York at the same time.
- The test can only spot fairly large effects. A true rise of 1% would look like "can't tell".

## Sources

| Source | Used for | How it was read |
|---|---|---|
| [Zillow housing data](https://www.zillow.com/research/data/) | Rent index (ZORI), files updated December 16, 2026 | Downloaded |
| [Zillow method page](https://www.zillow.com/research/methodology-zori-repeat-rent/) | How the index is built and smoothed | Search excerpt |
| [New York City consumer agency](https://www.nyc.gov/site/dca/about/FAQ-Broker-Fees.page) and [City Council](https://council.nyc.gov/press/2024/12/14/2770/) | What the law does and its dates | Search excerpt |
| [Massachusetts Attorney General](https://www.mass.gov/news/ags-office-releases-advisory-on-new-law-banning-forced-renter-paid-broker-fees) | Why Boston is left out | Search excerpt |
| [StreetEasy, six months after](https://streeteasy.com/blog/fare-act-six-months-market-impacts/) | The +1.1% estimate and its method | Search excerpt; the figure is also in [CRE Daily](https://www.credaily.com/briefs/nyc-housing-shortage-keeps-pressure-on-rents-despite-fare-act/), read in full |
| [The Real Deal, June 10, 2025](https://therealdeal.com/new-york/2025/06/10/judge-says-nyc-fare-act-can-go-live/) | The Real Estate Board's view | Search excerpt |
| [RentReboot, August 17, 2026](https://rentreboot.com/analysis/fare-act-one-year-data-report-2026) | Fee and no-fee apartments compared | Read in full |

"Search excerpt" means the site blocked automated reading. Open those pages and check the wording before quoting them.
