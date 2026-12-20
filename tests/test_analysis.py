import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyze import read_csv, validate_pair, metrics, EXPECTED, aggregate, net, DATA

class AnalysisTests(unittest.TestCase):
    def test_snapshots(self):
        original, updated = read_csv("original"), read_csv("updated")
        self.assertEqual(validate_pair(original, updated), {"changed": 240, "unchanged": 60})
        for snapshot, rows in (("original", original), ("updated", updated)):
            self.assertEqual(metrics(rows), EXPECTED[snapshot])
            for field in ("sale_date", "product_name", "category", "channel"):
                self.assertEqual(sum(r["value"] for r in aggregate(rows, field)), sum(map(net, rows)))
            text = (DATA / f"{snapshot}.js").read_text(encoding="utf-8")
            output = json.loads(text.split(" = ", 2)[2].rstrip(";\n"))
            self.assertEqual(output["metrics"], EXPECTED[snapshot])
            self.assertEqual(len(output["daily"]), 30)
            self.assertEqual(len(output["products"]), 10)
            self.assertEqual(len(output["scatter"]), 300)
            self.assertEqual(sum(x["value"] for x in output["categories"]), EXPECTED[snapshot]["netRevenue"])
    def test_reject_modified_data(self):
        original, updated = read_csv("original"), read_csv("updated")
        updated[0]["quantity"] += 1
        with self.assertRaises(ValueError):
            validate_pair(original, updated)

if __name__ == "__main__":
    unittest.main()
