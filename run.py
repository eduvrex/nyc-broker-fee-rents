"""Rebuild the whole study: python3 run.py

python3 run.py --blind  runs the same code with every rent after May 2025 removed.
"""
import csv, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
import analyze
import load

OUT = Path(__file__).resolve().parent / "output"


def write_csv(name, columns, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(columns)
        w.writerows([[round(v, 4) if isinstance(v, float) else v for v in row] for row in rows])


def main(blind):
    OUT.mkdir(exist_ok=True)
    con = load.build(blind)
    nearby = list(analyze.changes(con, "fake_2024_03", "nearby"))
    print(f"Nearby group: {len(nearby)} cities")
    did = analyze.did_rows(*load.query(con, "05_did.sql"))
    for r in did:
        if r["group_name"] == "nearby" or r["test"] == "main":
            print(f"{r['test']:15s} {r['version']:15s} {r['group_name']:26s} n={r['cities']:2d} "
                  f"effect {r['effect']:+.2f} ({r['low']:+.2f} to {r['high']:+.2f})")
    if blind:
        for law in ("2023-12", "2024-03"):
            s = analyze.synthetic(con, "2022-06", law)
            print(f"big-city mix, fake start {law}: {s['effect']:+.2f}, fit error {s['fit_error']:.2f}, "
                  f"95% of placebos within {s['placebo_95']:.1f}, p={s['p_value']:.2f}", s["weights"])
        p = analyze.placebo_rank(con, "fake_2024_03")
        print("nearby placebo p-value, fake start 2024-03:", round(p["p_value"], 2))
        print("BLIND RUN: no rent after May 2025 was loaded; nothing was written.")
        return
    raise SystemExit("The full run is switched off until the comparison group in PLAN.md is confirmed.")


if __name__ == "__main__":
    main("--blind" in sys.argv[1:])
