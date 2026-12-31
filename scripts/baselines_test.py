"""Offline checks for the published feasible assignments."""

import gzip
import json
import unittest

from baselines import (
    BAND,
    CATALOG,
    DS,
    FIXED,
    MULTI,
    ROOT,
    VALUES,
    WITNESSES,
    check,
    color,
    dominate,
    graph,
    objectives,
)


class Baselines(unittest.TestCase):
    def test_dominating(self):
        g = graph(b"p ds 4 2\n1 2\n2 3\n", 4, 2, True)
        self.assertEqual(check(*g, DS, dominate(g[0])), 2)
        for invalid in ([2], [2, 4, 4], [0, 2, 4], [1, 4]):
            with self.assertRaises(ValueError):
                check(*g, DS, invalid)

    def test_coloring(self):
        g = graph(b"p band 2 2\ne 1 1 8\ne 1 2 3\nn 1 2\nn 2 1\n", 2, 2, False)
        for problem, expected in [(BAND, 4), (MULTI, 3)]:
            self.assertEqual(check(*g, problem, color(*g, problem)), expected)
        for invalid in ([[1, 1], [2]], [[1, 2], [2]], [[1], [3]]):
            with self.assertRaises(ValueError):
                check(*g, MULTI, invalid)
        with self.assertRaises(ValueError):
            check(*g, BAND, [1, 3])
        fixed = graph(b"p edges 2 1\ne 1 2\nf 2 1\n", 2, 1, False)
        self.assertEqual(color(*fixed, FIXED), [2, 1])
        with self.assertRaises(ValueError):
            check(*fixed, FIXED, [1, 2])

    def test_archive(self):
        values = json.loads(VALUES.read_text())
        witnesses = json.loads(gzip.decompress(WITNESSES.read_bytes()))
        items = {
            i["id"]: i
            for i in json.loads((CATALOG / "instances.json").read_text())
            if objectives(i)
        }
        self.assertEqual(values.keys(), items.keys())
        self.assertEqual(witnesses.keys(), items.keys())
        for key, item in items.items():
            self.assertEqual(set(objectives(item)), set(values[key]))
            self.assertEqual(witnesses[key].keys(), values[key].keys())
            for problem, record in values[key].items():
                self.assertEqual(record["sha256"], item["files"]["sha256"])
                self.assertGreater(record["value"], 0)
                if problem == DS:
                    self.assertEqual(len(witnesses[key][problem]), record["value"])
                elif item["graph"]["vertices_declared"] <= 100:
                    g = item["graph"]
                    data = (ROOT / item["files"]["path"]).read_bytes()
                    parsed = graph(
                        data, g["vertices_declared"], g["edges_declared"], False
                    )
                    self.assertEqual(
                        check(*parsed, problem, witnesses[key][problem]),
                        record["value"],
                    )
