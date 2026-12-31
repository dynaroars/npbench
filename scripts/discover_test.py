import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import discover


class DiscoveryTest(unittest.TestCase):
    def test_match(self):
        self.assertEqual(len(discover.TOPICS), 12)
        self.assertEqual(discover.matches("Two Max-Cut instances"), ["Max-Cut"])
        self.assertEqual(
            discover.matches("Travelling salesman"), ["Traveling salesman"]
        )
        self.assertFalse(discover.matches("SAT benchmarks for maximal cliques"))

        self.assertFalse(discover.matches("SAT encodings for graph coloring"))
        self.assertFalse(discover.matches("The KNApSAcK database"))

    def test_versions(self):
        rows = discover.collect(
            lambda: [
                ("10.1234/OLD", "Max-Cut", "2026-01-01"),
                ("10.1234/new", "<b>Max-Cut</b>", "2026-01-02"),
                ("invalid", "Knapsack", "2026-01-03"),
            ]
        )
        result = discover.merge([], rows)
        self.assertEqual([r["doi"] for r in result], ["10.1234/new"])
        self.assertEqual(result[0]["related"][0]["doi"], "10.1234/old")
        self.assertEqual(discover.merge(result, rows), result)
        self.assertEqual(discover.merge(result, {}), result)

    def test_invalid_records_and_partial_outage(self):
        records = {"data": [
            {"attributes": {"doi": "10.1111/empty", "titles": []}},
            {"attributes": {"doi": "10.1111/test", "titles": [{"title": "Max&ndash;Cut"}],
                            "created": "2026-01-01"}},
        ]}
        with patch.object(discover, "request", return_value=records), patch("sys.stderr"):
            self.assertEqual(list(discover.collect(discover.datasets)), ["10.1111/test"])
        paper = {"DOI": "10.1111/p", "title": ["Graph coloring"],
                 "created": {"date-time": "2026-01-01"}}
        replies = [OSError("offline"), {"message": {"items": [paper]}}]
        with patch.object(discover, "request", side_effect=replies), patch("time.sleep"), \
             patch.object(discover, "TOPICS", dict(list(discover.TOPICS.items())[:2])), patch("sys.stderr"):
            errors = []
            self.assertIn("10.1111/p", discover.collect(discover.papers, errors))
            self.assertTrue(errors)

    def test_outage(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "updates.json"
            saved = {"checked": "2026-01-01", "items": []}
            path.write_text(json.dumps({"DataCite": saved}))
            sources = {
                "DataCite": list,
                "Crossref": lambda: [("10.1111/p", "Graph coloring", "2026-01-02")],
            }
            with patch.object(discover, "SOURCES", sources), patch("sys.stderr"):
                self.assertEqual(discover.refresh(path), 1)
            data = json.loads(path.read_text())
            self.assertEqual(data["DataCite"], saved)
            self.assertEqual(len(data["Crossref"]["items"]), 1)
