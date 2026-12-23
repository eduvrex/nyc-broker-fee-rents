# Plan: did the FARE Act raise asking rents in New York City?

Written before looking at any rent figure dated after May 2025. The git history shows this file was committed before any result.

**Status: final. Eduardo confirmed the comparison group on December 22, 2026, before the full run was switched on.** He chose it over two alternatives: only the 7 nearby cities closest to Manhattan, or the 58 large U.S. cities as the main group.

## The question

From June 11, 2025, New York City's FARE Act (Local Law 119 of 2024) stopped landlords' brokers from charging their fee to tenants. If landlords now pay the fee, they may add it to the rent. Did asking rents in the city rise because of the law?

| Date | What happened |
|---|---|
| November 13, 2024 | City Council passed the bill |
| December 14, 2024 | Council announced it had become law without the mayor's signature |
| June 11, 2025 | The ban took effect |

## What was already known when this was written

- StreetEasy, a listings company, reported modest effects after six months. The Real Estate Board of New York blamed the law for higher rents. Only those one-line summaries were known; neither report had been opened.
- Zillow rent values up to May 2025 were studied to choose the method. For later months, the only thing checked was whether a value exists.

## Data

Zillow Observed Rent Index (ZORI), all homes, smoothed, not seasonally adjusted. The files were last updated on December 16, 2026 and run from January 2015 to November 2026. ZORI follows **asking** rents on listings. It does not measure what sitting tenants pay.

Zillow smooths the index with a three-month moving average. The September 2025 figure is therefore the first one treated as fully after the law (July, August and September). June, July and August 2025 mix rents from before and after, so they are left out of the main test.

New York City is covered in every month used here. At ZIP level, 109 of the 152 New York City ZIP codes in the file have a complete record since June 2023, but coverage is uneven: 42 in Manhattan, 32 in Brooklyn, 21 in Queens, 10 in the Bronx and 4 on Staten Island.

## Comparison group

**Main group: 18 nearby cities.** The rule: every place in Zillow's New York metro area outside the five boroughs that has an unbroken rent record since January 2018, except East Hampton and Southampton, which are summer vacation markets.

Newark, Jersey City, Yonkers, Edison, New Rochelle, East Orange, Union City, North Bergen, Hoboken, Bayonne, West New York, Bloomfield, East Brunswick, Morristown, Hackensack, Montclair, Fort Lee and Long Beach.

Why this group:

1. They share New York's job market, seasons and commuters, but the law does not apply to them.
2. A rule picks the cities, so nobody can say they were hand-picked to get an answer.
3. They moved like New York in the last year and a half before the law. From May 2024 to May 2025 yearly rent growth was 3.4% to 4.4% in New York and 3.2% to 4.4% in the nearby cities, against about 2% in the big U.S. cities.

It has two weaknesses. First, the match was worse earlier. In November 2023 New York rents were growing 2.9% a year and the nearby cities 5.0%, and by early 2025 New York was slightly ahead. If New York was already speeding up compared with its neighbors, that could look like an effect of the law, so a trend-adjusted check is part of the rule below. Second, renters can move between New York and Jersey City. If the law pushed people across the river, rents there would rise too, and this comparison would understate the effect.

**Second group: large U.S. cities.** The 58 largest cities in Zillow's ranking apart from New York and Boston. They are too far away for renters to switch, so they cover the second weakness above. They grew more slowly than New York before the law, so a plain average would be unfair. Instead a weighted mix of them is built to match New York's path from June 2022 to May 2025 (the "synthetic control" method). On two fake start dates before the law, December 2023 and March 2024, this check still gave +1.7 and +1.9 points. It leans upward for New York, so a result of that size is not evidence about the law.

**Left out: Boston.** Massachusetts brought in its own broker fee law on August 1, 2025, so Boston was also treated.

## Main test

For each city:

> change = average log rent, September 2025 to August 2026, minus average log rent, June 2024 to May 2025

Both windows are twelve months and contain each calendar month once, so the seasons cancel out. The estimated effect is New York's change minus the average change of the 18 nearby cities (a difference-in-differences). Each city counts once.

**How sure it is.** There is one treated city and few comparison cities, so ordinary regression errors would look far too precise. Each city's change is treated as a single observation. The 95% range comes from how much the 18 changes differ from each other, using a t distribution with 17 degrees of freedom (the Donald and Lang approach). As a cross-check, each nearby city takes a turn as the "treated" one, and New York is ranked among them.

**What it can detect.** This is what the same test gives on pre-law data, when no law had started:

| Fake start | Cities with data | "Effect" (points) | Margin (points) |
|---|---|---|---|
| June 2017 | 11 | -3.8 | ±5.3 |
| June 2018 | 15 | -2.0 | ±4.4 |
| December 2018 | 17 | -0.9 | ±3.6 |
| June 2023 | 18 | -1.7 | ±3.6 |
| September 2023 | 18 | -1.2 | ±3.5 |
| December 2023 | 18 | -0.4 | ±3.5 |
| March 2024 | 18 | +0.2 | ±3.1 |

No fake result is larger than its margin, but the margins are wide: about 3 to 3.6 points in recent years. A true effect of 1% or 2% would probably come out as "can't tell". That is known now, not an excuse added later.

## What counts as an answer

A 2% rise is used as the smallest one that matters. In May 2025 that was about $73 a month on an index rent of $3,634.

| Answer | Rule |
|---|---|
| **Yes** | The main 95% range is entirely above zero, **and** the trend-adjusted estimate is positive, **and** the big-city check is above +1.9 points and larger than at least 90% of its placebo results |
| **Yes, but small** | As above, and the main range is also entirely below 2% |
| **No meaningful rise** | The main 95% range is entirely below 2% and includes zero or is below it |
| **Can't tell** | Anything else, including the checks disagreeing |

If the answer is "can't tell", the memo must still say how large a rise the data rules out.

For scale: a fee of one month's rent, fully added to a one-year lease, would raise the rent by 8.3%. Spread over two years it would be about 4.2%.

## Extra checks, all reported whatever they show

1. **Trends before the law:** the monthly gap between New York and the comparison group.
2. **Trend-adjusted estimate:** for each city, subtract the change it was already on course for. That is its growth from the June 2023 to May 2024 average to the June 2024 to May 2025 average, times 1.25, because the main windows are 15 months apart instead of 12.
3. **Fake start dates:** the seven in the table above. They avoid the 2020 to 2022 pandemic swing as far as the data allows and end before the law.
4. **Other comparison groups:** without Jersey City and Hoboken (both banned rent-setting software in mid-2025, which could lower their rents); only the cities closest to Manhattan (Jersey City, Hoboken, Union City, West New York, North Bergen, Fort Lee and Bayonne); the large cities as a plain average; dropping each nearby city in turn.
5. **Earlier baseline:** December 2023 to November 2024, in case landlords raised rents after the Council vote and before the ban.
6. **Later window after the law:** December 2025 to November 2026, the last twelve months in the data.
7. **ZIP codes by borough:** Manhattan, Brooklyn, Queens and the Bronx against nearby ZIP codes. Descriptive only; it does not change the answer.

## Known limits

- ZORI covers listed homes in the middle of the market. It does not track lease renewals, and it can miss apartments that are never widely advertised.
- It measures the rent, not the tenant's total cost. A tenant who pays a higher rent but no fee can still be better off.
- Other things changed in New York over the same months. This method cannot separate them from the law if they did not also affect the comparison cities.

## Changes to this plan

Any change made after this point is listed here with its date and reason.

Both entries were made on December 22, 2026, after the first full run. Neither changes the test, the comparison group or the decision rule.

- **Correction.** The comparison group section says yearly rent growth from May 2024 to May 2025 was 3.4% to 4.4% in New York and 3.2% to 4.4% nearby. Those figures came from looking at every third month. Using every month, it was 3.1% to 4.5% in both. The point stands: the two moved alike in that year.
- **Units.** The plan's effects are in log points. The memo turns them into ordinary percentages (for example, 2.66 points is 2.7%).
