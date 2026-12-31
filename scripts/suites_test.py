"""Check suite versions, exports and weighted solutions offline."""

import json
import math
import subprocess
import tempfile
import unittest
from pathlib import Path

from weighted_witnesses import ROOT, cut, path_tree

import npbench
from npbench.bundle import materialize, resolve


class Suites(unittest.TestCase):
    def test_manifests(self):
        graphs = npbench._catalog("graph-resources")
        for name, manifest in npbench.suites().items():
            with self.subTest(name=name):
                records = list(resolve(manifest))
                identities = {graphs[x["id"]]["identity"] for x, _ in records}
                self.assertEqual(len(identities), len(records))
                for x, problem in records:
                    self.assertIn(problem, graphs[x["id"]]["witnesses"])

    def test_download(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "tiny"
            suite = npbench.suite("coloring-tiny")
            self.assertEqual(materialize(suite, target), 2)
            self.assertEqual(json.loads((target / "manifest.json").read_text()), suite)
            with self.assertRaises(FileExistsError):
                materialize(suite, target)
            suite["instances"][1]["sha256"] = "incorrect"
            with self.assertRaises(ValueError):
                materialize(suite, target / "broken")
            self.assertFalse((target / "broken").exists())

    def test_witness_round_trip(self):
        item = npbench.suite("coloring-tiny")["instances"][0]
        witness = npbench.solution(item["id"], "graph-coloring")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "witness.json"
            path.write_text(json.dumps(dict(witness, problem="graph-coloring")))
            cmd = [
                ROOT / "bin/npbench",
                "verify",
                item["id"],
                path,
                "--problem",
                "coloring",
            ]
            subprocess.run(cmd, capture_output=True, check=True)
            path.write_text(
                json.dumps(dict(witness, problem="graph-coloring", value=-1))
            )
            self.assertNotEqual(subprocess.run(cmd, capture_output=True, check=False).returncode, 0)
        output = subprocess.check_output(
            [
                ROOT / "bin/npbench",
                "convert",
                item["id"],
                "--complement",
                "--to",
                "dimacs",
            ],
            text=True,
        )
        self.assertEqual(output.splitlines()[0], "p edge 11 35")

    def test_weighted(self):
        records = {i["id"]: i for i in npbench.search()}
        for key, w in npbench._catalog("weighted-witnesses").items():
            x = records[key]
            self.assertEqual(x["files"]["sha256"], w["sha256"])
            self.assertEqual(x["problem"], [w["problem"]])
            if x["collection"] == "shrd-dcst":
                graph = x["graph"]
                cost, order = path_tree(
                    (ROOT / x["files"]["path"]).read_bytes(),
                    graph["vertices_declared"],
                    graph["format_detail"] == "coordinates-2d",
                )
                self.assertEqual((cost, order), (w["value"], w["assignment"]))
            if x["collection"] == "tsplib":
                self.assertEqual(
                    sorted(w["assignment"]),
                    list(range(1, x["graph"]["vertices_declared"] + 1)),
                )
        self.assertEqual(cut(b"3 3\n1 2 3\n1 3 -2\n2 3 4\n", 3), (7, [2]))

    def test_crd300(self):
        key = "shrd-dcst-crd-crd300-deg2"
        result = npbench.get(key)["solution"]
        order = npbench.solution(key, "degree-constrained-spanning-tree")["assignment"]
        self.assertEqual(sorted(order), list(range(1, 31)))
        coords = list(map(int, Path(npbench.path(key)).read_text().split()))
        points = list(zip(coords[::2], coords[1::2]))
        lengths = [
            math.dist(points[u - 1], points[v - 1]) for u, v in zip(order, order[1:])
        ]
        self.assertEqual(sum(map(int, lengths)), 4288)
        self.assertEqual(sum(map(round, lengths)), 4297)
        self.assertEqual(result["reported_optimum"], 4472)
        self.assertIsNone(result["optimum"])
        self.assertEqual(result["upper_bound"], 4297)
