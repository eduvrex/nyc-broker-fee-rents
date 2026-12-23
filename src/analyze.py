"""The statistics that SQL cannot do: 95% ranges, placebo ranks and the big-city mix."""
from math import sqrt

import numpy as np
from scipy.optimize import nnls
from scipy.stats import t as t_dist


def margin(sd, n):
    """95% margin when one treated city is compared with n others (Donald and Lang)."""
    return t_dist.ppf(0.975, n - 1) * sd * sqrt(1 + 1 / n)


def did_rows(columns, rows):
    out = []
    for row in rows:
        r = dict(zip(columns, row))
        r["margin"] = margin(r["sd"], r["cities"])
        r["low"], r["high"] = r["effect"] - r["margin"], r["effect"] + r["margin"]
        out.append(r)
    return out


def changes(con, test, group):
    return dict(con.execute(
        "SELECT r.name || ', ' || r.state, c.change FROM changes c JOIN groups g USING (region_id) "
        "JOIN regions r USING (region_id) WHERE c.test = ? AND g.group_name = ? ORDER BY r.name",
        (test, group)).fetchall())


def leave_one_out(con, test, group="nearby"):
    nyc = next(iter(changes(con, test, "nyc").values()))
    others = changes(con, test, group)
    return {drop: nyc - np.mean([v for k, v in others.items() if k != drop]) for drop in others}


def placebo_rank(con, test, group="nearby"):
    """Each comparison city takes a turn as the 'treated' one, against the rest of the group."""
    nyc = next(iter(changes(con, test, "nyc").values()))
    others = changes(con, test, group)
    effect = nyc - np.mean(list(others.values()))
    fakes = {k: v - np.mean([w for j, w in others.items() if j != k]) for k, v in others.items()}
    at_least = sum(abs(v) >= abs(effect) for v in fakes.values())
    return {"effect": effect, "fakes": fakes, "p_value": (1 + at_least) / (1 + len(fakes))}


def add_months(month, k):
    y, m = map(int, month.split("-"))
    y, m = divmod(y * 12 + m - 1 + k, 12)
    return f"{y}-{m + 1:02d}"


def synthetic(con, fit_start, law):
    """Weighted mix of large cities built to match New York before `law` (first month after it).

    The effect uses the same windows as the main test: months 3 to 14 after the start
    against the twelve months before. Every large city then takes a turn as New York.
    """
    base, post = (add_months(law, -12), add_months(law, -1)), (add_months(law, 3), add_months(law, 14))
    months = []
    m = fit_start
    while m <= post[1]:
        months.append(m)
        m = add_months(m, 1)
    n_fit = months.index(law)
    data = {}
    for name, month, rent in con.execute(
            "SELECT r.name || ', ' || r.state, x.month, x.rent FROM rents x JOIN groups g USING (region_id) "
            "JOIN regions r USING (region_id) WHERE g.group_name IN ('nyc','large_us') "
            "AND x.month BETWEEN ? AND ?", (months[0], months[-1])):
        data.setdefault(name, {})[month] = 100 * np.log(rent)
    series = {k: np.array([v[m] for m in months]) for k, v in data.items() if len(v) == len(months)}
    series = {k: v - v[:n_fit].mean() for k, v in series.items()}
    in_base = np.array([base[0] <= m <= base[1] for m in months])
    in_post = np.array([post[0] <= m <= post[1] for m in months])

    def one(target, donors):
        x = np.column_stack([series[d][:n_fit] for d in donors])
        push = 1e3  # a heavy extra row that makes the weights add up to one
        w, _ = nnls(np.vstack([x, push * np.ones(len(donors))]), np.append(series[target][:n_fit], push))
        w /= w.sum()
        gap = series[target] - np.column_stack([series[d] for d in donors]) @ w
        return gap[in_post].mean() - gap[in_base].mean(), float(np.sqrt((gap[:n_fit] ** 2).mean())), gap, w

    donors = sorted(k for k in series if k != "New York, NY")
    effect, fit_error, gap, w = one("New York, NY", donors)
    fakes = {d: one(d, [k for k in donors if k != d])[0] for d in donors}
    sizes = np.array(list(fakes.values()))
    return {"effect": effect, "fit_error": fit_error, "donors": len(donors),
            "weights": {d: float(x) for d, x in sorted(zip(donors, w), key=lambda p: -p[1]) if x > 0.005},
            "share_of_placebos_below": float((sizes < effect).mean()),
            "p_value": float((1 + (abs(sizes) >= abs(effect)).sum()) / (1 + len(sizes))),
            "placebo_95": float(np.quantile(abs(sizes), 0.95)),
            "gap": dict(zip(months, gap.tolist())), "fakes": fakes}


def percent(points):
    """Log points to percent: 2.66 points is a 2.70% rise."""
    return 100 * (np.exp(points / 100) - 1)


BIG_CITY_BAR = 1.9  # largest result the big-city check gave on fake dates before the law


def verdict(main, trend, syn, smallest_that_matters=2.0):
    """The decision rule from PLAN.md. The 2% line is applied on the same log scale."""
    line = 100 * np.log(1 + smallest_that_matters / 100)
    checks_agree = trend["effect"] > 0 and syn["effect"] > BIG_CITY_BAR and syn["share_of_placebos_below"] >= 0.90
    if main["low"] > 0 and checks_agree:
        return "Yes, but small" if main["high"] < line else "Yes"
    if main["high"] < line and main["low"] <= 0:
        return "No meaningful rise"
    return "Can't tell"
