"""Checks added on December 27, 2026, after the results were known and after an outside review.

None of them is part of PLAN.md, and none changes its test, comparison group or decision rule.
run.py calls write(). Everything goes to output/after_review.csv, in percent except the slopes.
"""
import csv
from pathlib import Path

import numpy as np

import analyze
import load

OUT = Path(__file__).resolve().parent.parent / "output"
LAW = "2025-06"
BASE, POST = ("2024-06", "2025-05"), ("2025-09", "2026-08")  # the main test's windows
PRE_MONTHS = (6, 12, 18, 24, 30, 36)   # how far back before the law each trend line starts
SHARES = (("25%", 0.25), ("33%", 1 / 3), ("50%", 0.50), ("100%", 1.00))
COLUMNS = ["check", "case", "effect", "low", "high", "p_value", "rank", "units"]


def months(first, last):
    out = [first]
    while out[-1] < last:
        out.append(analyze.add_months(out[-1], 1))
    return out


def row(check, case, **values):
    return {**dict.fromkeys(COLUMNS, ""), "check": check, "case": case, **values}


def against_nearby(check, case, nyc, others, convert=analyze.percent):
    """New York against the 18 cities, with the same 95% range as the main test."""
    effect = nyc - np.mean(others)
    m = analyze.margin(np.std(others, ddof=1), len(others))
    return row(check, case, effect=convert(effect), low=convert(effect - m), high=convert(effect + m))


def trends(con):
    """Continue New York's pre-law path, and each city's, then compare what is left over.

    'level' draws a straight line through the log rent. 'growth' draws it through the
    change from a year earlier, which lets a place keep speeding up.
    """
    data = {}
    for group, rid, month, rent in con.execute(
            "SELECT group_name, region_id, month, rent FROM rents JOIN groups USING (region_id) "
            "WHERE group_name IN ('nyc','nearby')"):
        data.setdefault((group, rid), {})[month] = 100 * np.log(rent)
    nyc = next(v for k, v in data.items() if k[0] == "nyc")
    nearby = [v for k, v in data.items() if k[0] == "nearby"]
    base, post, after_law = months(*BASE), months(*POST), months(LAW, POST[1])
    out = []
    for n in PRE_MONTHS:
        pre = months(analyze.add_months(LAW, -n), analyze.add_months(LAW, -1))
        x = np.arange(n)
        first = min(pre[0], BASE[0])  # months before the line starts are counted below zero
        where = {m: i - months(first, pre[0]).index(pre[0]) for i, m in enumerate(months(first, POST[1]))}

        def level(c):
            line = np.polyfit(x, [c[m] for m in pre], 1)
            on_course = np.mean([np.polyval(line, where[m]) for m in post]) - np.mean(
                [np.polyval(line, where[m]) for m in base])
            return 12 * line[0], np.mean([c[m] for m in post]) - np.mean([c[m] for m in base]) - on_course

        def growth(c):
            line = np.polyfit(x, [c[m] - c[analyze.add_months(m, -12)] for m in pre], 1)
            path = dict(c)
            for m in after_law:
                path[m] = path[analyze.add_months(m, -12)] + np.polyval(line, where[m])
            return np.mean([c[m] - path[m] for m in post])

        name = f"{n} months before the law"
        slopes, left = zip(*(level(c) for c in nearby))
        nyc_slope, nyc_left = level(nyc)
        out.append(against_nearby("gap_slope_points_a_year", name, nyc_slope, slopes, convert=float))
        out.append(against_nearby("level_trend_continued", name, nyc_left, left))
        out.append(against_nearby("growth_trend_continued", name, growth(nyc), [growth(c) for c in nearby]))
    return out


def earlier_end(con):
    """The Council passed the law on November 13, 2024, so end the 'before' year in October 2024."""
    test = "before_ends_2024_10"
    con.execute("INSERT OR REPLACE INTO windows VALUES (?,?,?,?,?,?,?,?,?)",
                (test, "after_review", "2022-11", "2023-10", "2023-11", "2024-10", *POST, 22 / 12))
    load.run_sql(con, "04_changes.sql")
    out = []
    for r in analyze.did_rows(*load.query(con, "05_did.sql")):
        if r["test"] == test and r["group_name"] == "nearby":
            out.append(row("before_window_ends_oct_2024", r["version"],
                           **{k: analyze.percent(r[k]) for k in ("effect", "low", "high")}))
    return out


def ranks(con):
    """Where New York stands when other places are treated as if they were New York."""
    near = analyze.placebo_rank(con, "main")
    others = analyze.changes(con, "main", "nearby")
    large = analyze.changes(con, "main", "large_us")
    size = abs(near["effect"])

    def ranked(case, fakes):
        higher = sum(abs(v) >= size for v in fakes)
        return row("placebo_rank", case, effect=analyze.percent(near["effect"]),
                   p_value=(1 + higher) / (1 + len(fakes)), rank=1 + higher, units=1 + len(fakes))

    wider = list(near["fakes"].values()) + [v - np.mean(list(others.values())) for v in large.values()]
    mix = analyze.synthetic(con, "2022-06", LAW)
    higher = sum(abs(v) >= abs(mix["effect"]) for v in mix["fakes"].values())
    return [ranked("18 nearby cities", near["fakes"].values()),
            ranked("18 nearby and 58 large cities", wider),
            row("placebo_rank", "big-city mix", effect=analyze.percent(mix["effect"]), p_value=mix["p_value"],
                rank=1 + higher, units=1 + len(mix["fakes"]))]


def benchmark():
    """Citywide average rise if a share of listings added one month's rent to a one-year lease."""
    return [row("fee_fully_passed_through", label, effect=share * 100 / 12) for label, share in SHARES]


def rows(con):
    return trends(con) + earlier_end(con) + ranks(con) + benchmark()


def table(con):
    """The rows as they are written to the file."""
    return [{k: str(round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in r.items()}
            for r in rows(con)]


def write(con):
    with open(OUT / "after_review.csv", "w", newline="") as f:
        w = csv.DictWriter(f, COLUMNS)
        w.writeheader()
        w.writerows(table(con))
