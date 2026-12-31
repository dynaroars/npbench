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
        self.assertEqual(discover.merge(result, rows), result)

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
