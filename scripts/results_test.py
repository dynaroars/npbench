"""Check graph identity, result attribution, bounds and trial interpretation."""

import json
import tempfile
import unittest
from itertools import combinations
from pathlib import Path

from compare_results import compare, verify
from graph_identity import adjacency, normalized
from results import (
    CLIQUE,
    COLOR,
    COVER,
    MIS,
    ROOT,
    derive,
    read,
    result_summary,
    summarize,
)


class ResultsTest(unittest.TestCase):
    def test_reports_do_not_prove_bounds(self):
        report = {"claimed_value": 30, "value_type": "author-reported-optimum"}
        result = summarize([report], CLIQUE)
        for key in ("lower_bound", "upper_bound", "optimum"):
            self.assertIsNone(result[key])
        self.assertEqual(result["reported_optimum"], 30)
        improved = summarize([report, {"claimed_value": 31, "value_type": "lower-bound"}], CLIQUE)
        self.assertEqual(improved["bks"], 31)
        self.assertIsNone(improved["optimum"])
        bounds = [{"claimed_value": 30, "value_type": k} for k in ("lower-bound", "upper-bound")]
        self.assertEqual(summarize([report, *bounds], CLIQUE)["status"], "matching-bounds")

    def test_objective_status(self):
        import npbench
        for problem in ("bandwidth-coloring", "multicoloring"):
            expected = {i["id"] for i in read("instances.json")
                        if i["solution"].get("results", {}).get(problem, {}).get("optimum") is not None}
            actual = npbench.search(problem=problem, status="proven")
            self.assertEqual({i["id"] for i in actual}, expected)

    def test_family_links(self):
        from urllib.parse import quote
        facets = json.loads((ROOT / "search/assets/facets.json").read_text())
        for family in read("families.json"):
            link = "../../?family=" + quote(family["name"], safe="")
            page = ROOT / "search/family" / family["id"] / "index.html"
            self.assertIn(link, page.read_text())
            self.assertEqual(facets["familyNames"][family["id"]], family["name"])

    def test_cover_exports(self):
        covers = [h for r in read("results.json") if r["problem"] == COVER
                  for h in r["history"] if "cover_vertices" in h]
        self.assertEqual(len(covers), 27)
        for claim in covers:
            self.assertEqual(len(set(claim["cover_vertices"])), claim["claimed_value"])
            self.assertNotIn("witness", claim)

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

    def test_search_results_per_problem(self):
        index = json.loads((ROOT / "search/assets/search-index.json").read_text())
        by_id = {item["id"]: item for item in index}
        self.assertEqual(len(by_id), len(read("instances.json")))
        for row in read("results.json"):
            for key in row["instances"]:
                entry = by_id[key]["results"].get(row["problem"])
                if not row["history"]:
                    self.assertIsNone(entry)
                    continue
                self.assertEqual(entry["bks"], row["bks"])
                self.assertEqual(entry["status"], row["status"])
                if entry["optimal"] == "Reported":
                    self.assertIsNone(entry["gap"])
                    self.assertIsNone(entry["bound"])
        berlin = by_id["tsplib-berlin52"]
        self.assertEqual(berlin["size"], 52)
        self.assertEqual(berlin["results"]["traveling-salesman-problem"]["bks"], 7542)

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
