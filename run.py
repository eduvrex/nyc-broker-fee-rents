"""Rebuild the whole study: python3 run.py

python3 run.py --blind  runs the same code with every rent after May 2025 removed.
"""
import csv, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
import after_review
import analyze
import chart
import load

OUT = Path(__file__).resolve().parent / "output"
LAW = "2025-06"


def write_csv(name, columns, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(columns)
        w.writerows([[round(v, 4) if isinstance(v, float) else v for v in row] for row in rows])


def pick(did, test, group="nearby", version="plain"):
    return next(r for r in did if (r["test"], r["group_name"], r["version"]) == (test, group, version))


def blind_report(con, did):
    for r in did:
        if r["group_name"] == "nearby":
            print(f"{r['test']:15s} n={r['cities']:2d} effect {r['effect']:+.2f} ({r['low']:+.2f} to {r['high']:+.2f})")
    for law in ("2023-12", "2024-03"):
        s = analyze.synthetic(con, "2022-06", law)
        print(f"big-city mix, fake start {law}: {s['effect']:+.2f}, 95% of placebos within {s['placebo_95']:.1f}")
    print("BLIND RUN: no rent after May 2025 was loaded; nothing was written.")


def main(blind):
    con = load.build(blind)
    did = analyze.did_rows(*load.query(con, "05_did.sql"))
    if blind:
        return blind_report(con, did)
    OUT.mkdir(exist_ok=True)

    main_test = pick(did, "main")
    trend = pick(did, "main", version="trend_adjusted")
    mix = analyze.synthetic(con, "2022-06", LAW)
    after = con.execute("SELECT AVG(rent) FROM rents JOIN groups USING (region_id) JOIN windows ON test = 'main' "
                        "WHERE group_name = 'nyc' AND month BETWEEN post_start AND post_end").fetchone()[0]
    in_percent = {k: analyze.percent(main_test[k]) for k in ("effect", "low", "high")}
    results = {
        "verdict": analyze.verdict(main_test, trend, mix),
        "main": main_test,
        "main_percent": in_percent,
        "main_dollars": {k: after - after / (1 + v / 100) for k, v in in_percent.items()},
        "nyc_average_rent_after": after,
        "trend_adjusted": trend,
        "nearby_placebo": analyze.placebo_rank(con, "main"),
        "leave_one_out": analyze.leave_one_out(con, "main"),
        "big_city_mix": mix,
        "city_changes": {**analyze.changes(con, "main", "nyc"), **analyze.changes(con, "main", "nearby")},
        "nyc_rent": dict(con.execute(
            "SELECT month, rent FROM rents JOIN groups USING (region_id) "
            "WHERE group_name = 'nyc' AND month >= '2024-06' ORDER BY month").fetchall()),
    }
    (OUT / "results.json").write_text(json.dumps(results, indent=1))

    columns = ["test", "version", "group_name", "cities", "nyc_change", "comparison_change",
               "effect", "margin", "low", "high"]
    write_csv("all_tests.csv", columns, [[r[c] for c in columns] for r in did])
    for sql, name in (("03_coverage.sql", "coverage.csv"), ("06_monthly_gap.sql", "monthly_gap.csv"),
                      ("07_boroughs.sql", "boroughs.csv"), ("08_tableau.sql", "tableau_rents.csv")):
        write_csv(name, *load.query(con, sql))

    chart.draw()
    after_review.write(con)

    print("Answer by the rule in PLAN.md:", results["verdict"])
    for r in did:
        if not r["test"].startswith("fake") or r["group_name"] == "nearby":
            print(f"{r['test']:15s} {r['version']:15s} {r['group_name']:26s} n={r['cities']:2d} "
                  f"effect {r['effect']:+.2f} ({r['low']:+.2f} to {r['high']:+.2f})")
    print(f"big-city mix: {mix['effect']:+.2f}, fit error {mix['fit_error']:.2f}, larger than "
          f"{mix['share_of_placebos_below']:.0%} of placebos, 95% of placebos within {mix['placebo_95']:.1f}")


if __name__ == "__main__":
    main("--blind" in sys.argv[1:])
