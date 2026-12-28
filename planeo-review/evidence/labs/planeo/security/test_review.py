import json
import unittest
from collections import Counter
from datetime import date

from review import BASE, read, rollup


class Review(unittest.TestCase):
    def test_sources_and_matrix(self):
        urls = {x["url"] for x in read("pages.csv")}
        self.assertEqual(len(urls), 190)
        claims = read("comparison.csv")
        backlog = {x["id"] for x in read("backlog.csv")}
        self.assertEqual(len(backlog), 52)
        self.assertEqual(len({(x["competitor"], x["id"]) for x in claims}), 468)
        matrix = {x["id"]: x for x in read("matrix.csv")}
        self.assertEqual(len(matrix), 36)
        self.assertEqual(len(read("connectors.csv")), 76)
        for item in claims:
            self.assertIn(item["id"], backlog)
            self.assertEqual(matrix[item["id"]][item["competitor"]], item["competitor_claim"])
            self.assertEqual(item["roboshadow_claim"], "Included")
        for item in [*claims, *read("backlog.csv"), *read("connectors.csv")]:
            self.assertIn(item["source_url"], urls)
        for vendor in read("competitors.csv"):
            subset = [x for x in claims if x["competitor"] == vendor["competitor"]]
            self.assertEqual(len(subset), 36)
            counts = Counter(x["competitor_claim"] for x in subset)
            self.assertEqual([counts[k] for k in ("Included", "Partial", "Not included")],
                             [int(vendor[k]) for k in ("included", "partial", "not_included")])

    def test_scoped_rollup(self):
        data = json.loads((BASE / "observations.json").read_text())
        scope = ("example.invalid", "vote", date(2026, 12, 10))
        result = rollup(data, *scope)
        self.assertEqual(result["summary"], dict(missing=48, stale=1, gap=1, conflict=1, observed=1))
        self.assertEqual(result, rollup(data + data, *scope))
        self.assertNotIn("score-7", str(result))
        self.assertNotIn("tenant-5", str(result))
        self.assertEqual(rollup(data, "example.invalid", "new", scope[2])["summary"], {"missing": 52})
        for patch in (dict(date="2027-01-01"), dict(source=""), dict(result="certified"), dict(id="bad")):
            with self.assertRaises(ValueError):
                rollup([data[0] | patch], *scope)


if __name__ == "__main__":
    unittest.main()
