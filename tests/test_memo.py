"""Every percentage and dollar figure in the memo and README must come from the output or a named source."""
import csv, json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import after_review
import load
from analyze import percent


def after_review_rows():
    return list(csv.DictReader((ROOT / "output" / "after_review.csv").read_text().splitlines()))


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


class Memo(unittest.TestCase):
    def test_after_review_file_matches_the_code(self):
        load.DB = load.DB.with_name("test.db")
        con = load.build(blind=False)
        try:
            self.assertEqual(after_review.table(con), after_review_rows())
        finally:
            con.close()
            load.DB.unlink()

    def test_after_review_numbers(self):
        """Each number from after_review.csv sits in the right sentence or table row."""
        rows = after_review_rows()
        memo, readme = ((ROOT / n).read_text() for n in ("MEMO.md", "README.md"))
        get = lambda check: {x["case"]: x for x in rows if x["check"] == check}
        signed = lambda v: f"{float(v):+.1f}%"
        span = lambda x: f"{signed(x['effect'])} (range {signed(x['low'])} to {signed(x['high'])})"

        level, growth = get("level_trend_continued"), get("growth_trend_continued")
        for case in level:
            self.assertIn(f"| {case.replace(' the law', '')} | {signed(level[case]['effect'])} | "
                          f"{signed(growth[case]['effect'])} |", readme)
        both = [*level.values(), *growth.values()]
        self.assertTrue(all(float(x["low"]) < 0 < float(x["high"]) for x in both))
        ends = [float(x["effect"]) for x in both]
        self.assertIn(f"anywhere from {min(ends):.1f}% to {max(ends):+.1f}%", memo)

        early = get("before_window_ends_oct_2024")
        self.assertIn(span(early["plain"]), memo)
        self.assertIn(span(early["plain"]), readme)
        self.assertIn(span(early["trend_adjusted"]), readme)

        rank = get("placebo_rank")
        for case, x in rank.items():
            place, p = f"{ordinal(int(x['rank']))} of {x['units']}", f"p = {float(x['p_value']):.2f}"
            self.assertIn(place, readme)
            self.assertIn(p, readme)
            self.assertIn(p, memo)
            if case != "big-city mix":
                self.assertIn(f"{place} ({p})", memo)

        results = json.loads((ROOT / "output" / "results.json").read_text())["main_percent"]
        for share, x in get("fee_fully_passed_through").items():
            rise = f"{float(x['effect']):.1f}%"
            inside = "Yes" if results["low"] <= float(x["effect"]) <= results["high"] else "No"
            self.assertIn(f"| {share} | {rise} | {inside} |", readme)
            self.assertIn(f"{share} of them gives {rise}" if share == "25%" else f"{share} gives {rise}", memo)

        gap = {x["month"]: float(x["gap_nearby"]) for x in csv.DictReader(
            (ROOT / "output" / "monthly_gap.csv").read_text().splitlines()) if x["gap_nearby"]}
        for body in (memo, readme):
            self.assertIn(f"{abs(gap['2023-11']):.1f} points behind", body)
            self.assertIn(f"{gap['2025-05']:.1f} points ahead", body)

    def test_numbers(self):
        r = json.loads((ROOT / "output" / "results.json").read_text())
        tests = list(csv.DictReader((ROOT / "output" / "all_tests.csv").read_text().splitlines()))
        fakes = [percent(float(t["effect"])) for t in tests
                 if t["test"].startswith("fake") and t["group_name"] == "nearby" and t["version"] == "plain"]
        self.assertEqual(len(fakes), 7)
        dropped = [percent(v) for v in r["leave_one_out"].values()]
        near7 = next(t for t in tests if (t["test"], t["version"], t["group_name"])
                     == ("main", "plain", "closest_to_manhattan"))
        main, trend = r["main_percent"], r["trend_adjusted"]
        ours = [main["effect"], main["low"], main["high"], percent(r["main"]["nyc_change"]),
                percent(r["main"]["comparison_change"]), *(percent(trend[k]) for k in ("effect", "low", "high")),
                percent(r["big_city_mix"]["effect"]), *(percent(float(near7[k])) for k in ("effect", "low", "high")),
                min(fakes), max(fakes), min(dropped), max(dropped)]
        # Not from this study: the 95% range, one month's rent (1/12), StreetEasy's 1.1%, RentReboot's 8.0% and
        # 3.7%, and the README's example of a 1% rise.
        allowed = {f"{abs(v):.1f}" for v in ours} | {"95", f"{100 / 12:.1f}", "1.1", "8.0", "3.7", "1"}
        later = after_review_rows()
        allowed |= {f"{abs(float(x[k])):.1f}" for x in later for k in ("effect", "low", "high")
                    if x[k] and x["check"] != "gap_slope_points_a_year"}
        # The listing shares in the fee table, and RentReboot's 4,763 of 14,764 matched apartments.
        allowed |= {x["case"].rstrip("%") for x in later if x["check"] == "fee_fully_passed_through"}
        allowed.add(f"{100 * 4763 / 14764:.0f}")
        text = {name: (ROOT / name).read_text() for name in ("MEMO.md", "README.md")}
        for name, body in text.items():
            for number in re.findall(r"(\d+(?:\.\d+)?)%", body):
                self.assertIn(number, allowed, f"{name}: {number}% is not in the output")
        for v in ours:  # and nothing the memo should report has gone missing or changed sign
            shown = f"{abs(v):.1f}%"
            self.assertIn(shown, text["MEMO.md"])
            if v < 0:
                self.assertIn("-" + shown, text["MEMO.md"])
        self.assertEqual(re.findall(r"\$(\d+)", text["MEMO.md"]), [f"{r['main_dollars']['effect']:.0f}"])
        self.assertEqual(r["verdict"], "Can't tell")
        for body in text.values():
            self.assertIn("Answer: can't tell", body)

    def test_fall_2026_gap(self):
        rows = csv.DictReader((ROOT / "output" / "monthly_gap.csv").read_text().splitlines())
        fall = [float(x["gap_nearby"]) for x in rows if x["month"] in ("2026-09", "2026-10", "2026-11")]
        self.assertEqual({round(g) for g in fall}, {2})


if __name__ == "__main__":
    unittest.main()
