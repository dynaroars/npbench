"""Check graph identity, result attribution, bounds and trial interpretation."""

import tempfile
import unittest
from itertools import combinations
from pathlib import Path

from build_pages import result_summary
from compare_results import compare, verify
from graph_identity import adjacency, normalized
from results import CLIQUE, COLOR, COVER, MIS, ROOT, derive, read, summarize


class ResultsTest(unittest.TestCase):
    def test_bounds(self):
        claims = [
            {"claimed_value": n, "value_type": k + "-bound"}
            for n, k in [(5, "lower"), (6, "lower"), (8, "upper"), (7, "upper")]
        ]
        self.assertEqual(summarize(claims, CLIQUE)["bks"], 6)
        self.assertEqual(summarize(claims[::-1], COLOR)["bks"], 7)
        self.assertIsNone(summarize(claims[:1], COLOR)["bks"])
        self.assertEqual(derive(claims[0], COVER, 20)["claimed_value"], 15)
        self.assertEqual(derive(claims[0], COVER, 20)["value_type"], "upper-bound")
        self.assertEqual(derive(claims[0], MIS, 20)["claimed_value"], 5)
        with self.assertRaises(ValueError):
            summarize(
                claims + [{"claimed_value": 8, "value_type": "lower-bound"}], COLOR
            )

    def test_result_summary(self):
        def summary(problem, *claims):
            history = [{"claimed_value": n, "value_type": k} for n, k in claims]
            return result_summary({"problem": problem, **summarize(history, problem)})

        lo, hi = (73, "lower-bound"), (82, "upper-bound")
        self.assertEqual(summary(COLOR, lo, hi), (82, "≥73", 9, "Unproven"))
        self.assertEqual(summary(CLIQUE, lo, hi), (73, "≤82", 9, "Unproven"))
        self.assertEqual(summary(COLOR, lo), (None, "≥73", None, None))
        self.assertEqual(summary(COLOR, hi), (82, None, None, "Unproven"))
        self.assertEqual(summary(COLOR), (None, None, None, None))
        self.assertEqual(
            summary("maximum-cut", (0, "proven-optimum")), (0, "≤0", 0, "Yes")
        )
        self.assertEqual(
            summary(COLOR, (7, "author-reported-optimum")), (7, None, None, "Reported")
        )

    def test_normalization(self):
        with tempfile.TemporaryDirectory() as temp:
            graph = Path(temp) / "graph.col"
            graph.write_text("p edge 3 3\ne 3 2\ne 1 2\ne 2 1\n")
            original = normalized(graph, 3, 2)
            graph.write_text("p edge 3 1\ne 1 3\n")
            self.assertEqual(normalized(graph, 3, 1, True), original)
            self.assertNotEqual(normalized(graph, 3, 1), original)

    def test_catalog(self):
        data = read("instances.json")
        variants = [
            x for x in data if x["name"] == "DSJC1000.5" and COLOR in x["problem"]
        ]
        self.assertGreaterEqual(len(variants), 2)
        self.assertEqual(len({x["graph"]["normalized_sha256"] for x in variants}), 1)
        for x in variants:
            self.assertGreaterEqual(x["solution"]["lower_bound"], 73)
            self.assertLessEqual(x["solution"]["upper_bound"], 82)
        self.assertEqual(
            {x["solution"]["results"][COLOR]["bks"] for x in variants},
            {variants[0]["solution"]["upper_bound"]},
        )
        for x in data:
            if COVER in x["problem"] and len(x["solution"].get("results", {})) > 1:
                results = x["solution"]["results"]
                self.assertEqual(
                    results[COVER]["bks"] + results[MIS]["bks"],
                    x["graph"]["vertices_declared"],
                )

    def test_frb100_certificate(self):
        source = next(
            r
            for r in read("result-sources.json")
            if r.get("vertices") and r["problem"] == MIS
        )
        x = next(x for x in read("instances.json") if x["id"] == source["instance_id"])
        self.assertEqual(
            x["files"]["sha256"],
            "1f94968e4506fa91674e5728ff2d0a54a006e44363302c2c83b188cb2c870066",
        )
        rows = adjacency(ROOT / x["files"]["path"], 4000, 572774)
        selected = sorted(source["vertices"])
        self.assertEqual([i // 40 for i in (v - 1 for v in selected)], list(range(100)))
        self.assertFalse(any(rows[u][v] for u, v in combinations(selected, 2)))
        for start in range(1, 4001, 40):
            self.assertTrue(
                all(rows[u][v] for u, v in combinations(range(start, start + 40), 2))
            )
        other = next(
            x
            for x in read("instances.json")
            if x["name"] == "frb100-40" and CLIQUE in x["problem"]
        )
        self.assertEqual(
            read("complements.json")[x["files"]["sha256"]],
            other["graph"]["normalized_sha256"],
        )

    def test_comparison(self):
        rows = [[0] * 4 for _ in range(4)]
        rows[1][2] = 1
        rec = {
            "problem": CLIQUE,
            "bks": 2,
            "name": "test",
            "identity": "test",
            "optimum": None,
        }
        run = {
            "witness": [1, 2],
            "value": 2,
            "solver": "test",
            "seed": 1,
            "file": "test",
            "line": 1,
            "budget_s": 5,
            "elapsed_s": 5,
        }
        result = next(compare(rec, [run], rows))
        self.assertIsNone(result["fastest_hit_s"])
        self.assertEqual(result["gap"], 0)
        run["improvements"] = [{"witness": [1, 2], "value": 2, "elapsed_s": 0.4}]
        self.assertEqual(next(compare(rec, [run], rows))["fastest_hit_s"], 0.4)
        self.assertEqual(
            next(compare(dict(rec, bks=1), [run], rows))["review"], "candidate"
        )
        with self.assertRaises(ValueError):
            verify(COLOR, rows, [1, 1, 2])
        with self.assertRaises(ValueError):
            verify(CLIQUE, rows, [1, 1])
