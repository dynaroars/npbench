"""Regression checks for linked benchmarks and local optima."""

import gzip
import hashlib
import io
import json
import unittest
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from on_demand import MANIFEST, knapsack

from npbench.fetch import fetch


class LinkedBenchmarks(unittest.TestCase):
    def test_sources(self):
        records = json.loads(MANIFEST.read_text())
        self.assertEqual(
            Counter(r["collection"] for r in records),
            {"tsplib": 111, "kplib": 130, "pace-ds": 100, "biqmac": 178},
        )
        for r in records:
            self.assertEqual("optimum" in r, r["collection"] != "pace-ds")
        by_name = {r["name"]: r for r in records}
        self.assertEqual(by_name["berlin52"]["optimum"], 7542)
        self.assertEqual(by_name["dsj1000"]["graph"]["edge_weight_type"], "CEIL_2D")
        self.assertEqual(by_name["dsj1000"]["optimum"], 18660188)
        self.assertEqual(by_name["g05_60.0"]["optimum"], 536)

    def test_exact_knapsack(self):
        self.assertEqual(knapsack([], 0), (0, []))
        items = [(7, 4), (4, 2), (5, 2), (8, 5), (10, 9)]
        for capacity in range(23):
            optimum = max(
                sum(p for p, w in subset)
                for n in range(len(items) + 1)
                for subset in combinations(items, n)
                if sum(w for p, w in subset) <= capacity
            )
            value, chosen = knapsack(items, capacity)
            self.assertEqual(value, optimum)
            self.assertEqual(sum(items[i - 1][0] for i in chosen), value)
            self.assertLessEqual(sum(items[i - 1][1] for i in chosen), capacity)

    def test_cache(self):
        data = b"NAME: example\n"
        files = {
            "path": "cache/test.tsp",
            "url": "https://example.org/test.gz",
            "size_bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        with TemporaryDirectory() as root, patch(
            "npbench.fetch.urlopen", return_value=io.BytesIO(gzip.compress(data))
        ) as download:
            target = Path(fetch(files, root))
            self.assertEqual(target.read_bytes(), data)
            target.write_bytes(data.upper())
            with self.assertRaises(ValueError):
                fetch(files, root)
            download.assert_called_once()
