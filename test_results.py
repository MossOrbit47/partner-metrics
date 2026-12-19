"""Run with python test_results.py from a checkout or the offline kit."""
import csv
import unittest
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

metrics = read("metrics.csv")
changes = read("changes.csv")

class Results(unittest.TestCase):
    def test_coverage(self):
        self.assertEqual(len({r["url"] for r in read("sources.csv")}), 18)
        for dataset, year_key, start in [(metrics, "year", 2019), (changes, "end_year", 2020)]:
            keys = {(r["country"], int(r[year_key]), r["case"]) for r in dataset}
            self.assertEqual(len(keys), len(dataset))
            self.assertEqual(keys, {(c, y, k) for c in ("FRA","DEU","ITA")
                             for y in range(start, 2025)
                             for k in ("world","filtered","normalized","omit_leader")})

    def test_direction(self):
        for row in changes:
            values = [D(row[k]) for k in ("delta_cr1_pp","delta_cr3_pp","delta_hhi")]
            self.assertEqual(int(row["mixed_signs"]), int(min(values) < 0 < max(values)))
        for k, n in {"world":4,"filtered":3,"normalized":4,"omit_leader":6}.items():
            self.assertEqual(sum(int(r["mixed_signs"]) for r in changes if r["case"] == k), n)

    def test_france(self):
        for y, expected in [("2023",[31.20,52.70,1411.59]),("2024",[31.42,51.56,1393.79])]:
            r = next(a for a in metrics if a["country"]=="FRA" and a["year"]==y and a["case"]=="world")
            for key, value in zip(("cr1_pct","cr3_pct","hhi"), expected):
                self.assertAlmostEqual(float(r[key]),value,delta=.005)

    @unittest.skipUnless((ROOT/"data/imports.csv").exists(), "Download WITS data for independent replication")
    def test_source_rows(self):
        rows = read("data/imports.csv")
        self.assertEqual(len(rows),2220)
        for r in metrics:
            g = {a["partner"]:D(a["thousand_usd"]) for a in rows if
                 a["year"]==r["year"] and a["country"]==r["country"]}
            world = g.pop("World")
            self.assertLessEqual(abs(sum(g.values())-world),D("0.005")*(len(g)+1))
            if r["case"]=="filtered":
                g = {p:v for p,v in g.items() if p not in {"Other Asia, nes","Unspecified"}}
            vals = sorted(g.values(), reverse=True)
            if r["case"]=="omit_leader":
                vals.pop(0)
            den = world if r["case"]=="world" else sum(vals)
            expected = (100*vals[0]/den,100*sum(vals[:3])/den,10000*sum(v*v for v in vals)/den**2)
            for key, value in zip(("cr1_pct","cr3_pct","hhi"),expected):
                self.assertLessEqual(abs(value-D(r[key])),D("0.000051"))

if __name__ == "__main__":
    unittest.main(verbosity=2)
