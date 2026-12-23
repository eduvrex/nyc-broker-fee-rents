"""Every percentage and dollar figure in the memo and README must come from the output or a named source."""
import csv, json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from analyze import percent


class Memo(unittest.TestCase):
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
