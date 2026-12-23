"""Checks on the method, using only rents from before the law.  Run: python3 -m unittest discover tests"""
import math, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import analyze
import load


def did(con, test, group="nearby", version="plain"):
    rows = analyze.did_rows(*load.query(con, "05_did.sql"))
    return next(r for r in rows if (r["test"], r["group_name"], r["version"]) == (test, group, version))


class Method(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        load.DB = load.DB.with_name("test.db")
        cls.con = load.build(blind=True)

    @classmethod
    def tearDownClass(cls):
        cls.con.close()
        load.DB.unlink()

    def test_blind_run_holds_no_later_rent(self):
        self.assertEqual(self.con.execute("SELECT MAX(month) FROM rents").fetchone()[0], "2025-05")

    def test_groups_follow_the_plan(self):
        n = dict(self.con.execute("SELECT group_name, COUNT(*) FROM groups GROUP BY 1").fetchall())
        self.assertEqual((n["nyc"], n["nearby"], n["large_us"]), (1, 18, 58))
        names = {r[0] for r in self.con.execute(
            "SELECT name FROM regions JOIN groups USING (region_id) WHERE group_name IN ('nearby','large_us')")}
        self.assertFalse(names & {"New York", "Boston", "East Hampton", "Southampton"})

    def test_planted_rise_is_found(self):
        """Raise New York rents by 5% from March 2024; both methods should move by exactly ln(1.05)."""
        before, mix = did(self.con, "fake_2024_03"), analyze.synthetic(self.con, "2022-06", "2024-03")
        self.con.execute("UPDATE rents SET rent = rent * 1.05 WHERE month >= '2024-03' AND region_id IN "
                         "(SELECT region_id FROM groups WHERE group_name = 'nyc')")
        load.run_sql(self.con, "04_changes.sql")
        after, mix_after = did(self.con, "fake_2024_03"), analyze.synthetic(self.con, "2022-06", "2024-03")
        self.con.execute("UPDATE rents SET rent = rent / 1.05 WHERE month >= '2024-03' AND region_id IN "
                         "(SELECT region_id FROM groups WHERE group_name = 'nyc')")
        load.run_sql(self.con, "04_changes.sql")
        self.assertAlmostEqual(after["effect"] - before["effect"], 100 * math.log(1.05), places=6)
        self.assertAlmostEqual(mix_after["effect"] - mix["effect"], 100 * math.log(1.05), places=6)

    def test_margin_by_hand(self):
        # 18 cities, spread 2.0: 2.1098 * 2 * sqrt(1 + 1/18)
        self.assertAlmostEqual(analyze.margin(2.0, 18), 4.3353, places=3)

    def test_decision_rule(self):
        def v(low, high, trend=1.0, mix=3.0, below=0.95):
            return analyze.verdict({"low": low, "high": high}, {"effect": trend},
                                   {"effect": mix, "share_of_placebos_below": below})
        self.assertEqual(v(0.5, 5), "Yes")
        self.assertEqual(v(0.5, 1.5), "Yes, but small")
        self.assertEqual(v(-3, 1), "No meaningful rise")
        self.assertEqual(v(-1, 5), "Can't tell")
        self.assertEqual(v(0.5, 5, trend=-1), "Can't tell")
        self.assertEqual(v(0.5, 5, mix=1.5), "Can't tell")
        self.assertEqual(v(0.5, 5, below=0.8), "Can't tell")


if __name__ == "__main__":
    unittest.main()
