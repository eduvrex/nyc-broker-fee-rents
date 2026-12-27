# Did New York's broker fee law raise rents?

On June 11, 2025, New York City's FARE Act stopped landlords' brokers from charging their fee to tenants. This study asks whether asking rents rose because of it. If landlords added that cost to the rent, New York's rents should have risen more than its neighbors'. I picked this law because I had seen an article about it.

**New York asking rents rose 2.7% more than rents in 18 nearby cities. How much of that came from the law isn't settled.**

**Answer: can't tell.** The 95% range is -0.2% to +5.7%, which includes zero. New York was also gaining on those cities before the law: its yearly rent growth went from 2.2 points behind them in November 2023 to 0.4 points ahead in May 2025.

Read the one-page memo: [MEMO.md](MEMO.md) or [MEMO.pdf](MEMO.pdf).

## Who did what

I made this with Claude, an AI assistant. I picked the law. Before any rent after May 2025 was looked at, I chose the 18 nearby cities over two alternatives: the 7 closest to Manhattan, or 58 large U.S. cities. The choice matters, because the 7-city version would have given a range above zero. Claude proposed the statistics, wrote the code and drafted the memo.

## How it works

1. [PLAN.md](PLAN.md) set the comparison cities, the test and the rule for each answer. It was committed before any rent after May 2025 was looked at, and the git history shows the order.
2. The Zillow files go into a small SQLite database. All the data work is in the [sql](sql) folder.
3. The main test is a difference-in-differences: New York's before-and-after change minus the average change of the nearby cities.
4. With one treated city and 18 others, each city counts as a single observation. The 95% range comes from how much the 18 differ from each other.
5. The same test is run on fake start dates, other comparison groups and other time windows. Everything is in [output/all_tests.csv](output/all_tests.csv), including results that do not help the story.

## Checks added after an outside review

These were added on December 27, 2026, after the results were known. They are not part of the plan and do not change the answer. All are in [output/after_review.csv](output/after_review.csv), made by [src/after_review.py](src/after_review.py).

**The trend before the law.** A straight line was drawn through New York's and each city's rents before the law and continued forward. One version draws it through the rent level. The other draws it through yearly growth, which lets a place keep speeding up.

| Line starts | Level continued | Yearly growth continued |
|---|---|---|
| 6 months before | -2.0% | +2.8% |
| 12 months before | +4.2% | +0.4% |
| 18 months before | +1.6% | -0.6% |
| 24 months before | +2.9% | -0.4% |
| 30 months before | +3.0% | +0.7% |
| 36 months before | +3.8% | +4.7% |

Each figure is what is left of New York's extra rise. All twelve 95% ranges include zero. The trend could explain none of the 2.7% or all of it, and the pre-law data cannot say which. The plan's own trend-adjusted check gives +2.2%.

**Ending the "before" year early.** The City Council passed the law on November 13, 2024. With a "before" year of November 2023 to October 2024, the estimate is +3.1% (range -0.2% to +6.5%). With the trend adjustment it is +4.8% (range -1.9% to +12.0%).

**Treating other places as New York.** Against the 18 cities, New York's gap ranks 2nd of 19 (p = 0.11). Adding the 58 large cities as stand-ins, it ranks 27th of 77 (p = 0.35). Those cities are far apart, so this is a rough comparison. In the big-city mix it ranks 16th of 59 (two-sided p = 0.27).

**What the 95% range assumes.** It treats New York's own ups and downs as one more draw with the same spread as the 18 cities'. New York is far bigger than any of them, so its index may be steadier (the range is then too wide), or it may have shocks of its own that no small city shares (too narrow).

**A one-month fee passed through in full.** This is simple arithmetic for a one-year lease, against the main range of -0.2% to +5.7%.

| Share of listings that had charged a fee | Citywide rise | Inside the range? |
|---|---|---|
| 25% | 2.1% | Yes |
| 33% | 2.8% | Yes |
| 50% | 4.2% | Yes |
| 100% | 8.3% | No |

Zero is inside the range too. For scale, [RentReboot](https://rentreboot.com/analysis/fare-act-one-year-data-report-2026) reports that 4,763 of the 14,764 apartments it matched (32%) had carried a tenant-paid fee. That is a matched sample, not a count of all listings.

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
| `src/after_review.py` | The checks added after the outside review |

In `all_tests.csv`, changes are in log points, which are close to percent. The memo converts them.

## Limits

- Zillow's index is smoothed over three months. June to August 2025 is left out of the test for that reason.
- It covers listed, mid-priced homes. It leaves out lease renewals and can miss apartments that are never widely advertised.
- The method cannot separate the law from anything else that changed only in New York at the same time.
- New York and the 18 cities share one housing market. Renters move between them, so the law can move rents on both sides. If it pushed renters out of the city, the comparison would understate the effect.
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
| [RentReboot, August 17, 2026](https://rentreboot.com/analysis/fare-act-one-year-data-report-2026) | Fee and no-fee apartments compared, and how many had carried a fee | Read in full |

"Search excerpt" means the site blocked automated reading, so those pages were not read in full. Check their wording before relying on it.
