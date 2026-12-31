"""Regression checks for graph encodings and complete coloring witnesses."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from parse_graph import load_ascii_edges, load_binary_edges, parse_binary_dimacs

ROOT = Path(__file__).resolve().parents[1]


class GraphTests(unittest.TestCase):
    def test_insertions(self):
        root = ROOT / "instances/coloring"
        binaries = sorted((root / "graph_color_bin_format").glob("*-Insertions_*.col.b"))
        self.assertEqual(len(binaries), 11)
        for binary in binaries:
            with self.subTest(binary=binary.name):
                ascii_graph = load_ascii_edges(root / "graph_color" / binary.stem)
                self.assertEqual(load_binary_edges(binary), ascii_graph)
                self.assertEqual(parse_binary_dimacs(binary)["decoded_undirected_edges"],
                                 len(ascii_graph[1]))

    def test_strict_verification(self):
        with tempfile.TemporaryDirectory() as temp:
            graph = Path(temp) / "graph.col"
            candidate = Path(temp) / "solution"
            def verify(text, problem="clique", *options):
                candidate.write_text(text)
                return subprocess.run(
                    [sys.executable, ROOT / "scripts/verify_solution.py", graph,
                     candidate, "--problem", problem, *options], capture_output=True
                ).returncode

            graph.write_text("p edge 3 1\ne 2 3\n")
            self.assertEqual(verify("1\n2\n"), 1)
            self.assertEqual(verify("1\n2\n", "clique", "--shift", "1"), 0)
            for text in ("2\n2", "2\n3\nbad", "s cqu 3\nv 2\nv 3", "4", "2\n1:3"):
                self.assertNotEqual(verify(text), 0)
            self.assertNotEqual(verify("1:1\n2:1\n3:1\n3:2", "coloring"), 0)
            for edge in ("e 1 1", "e 0 1", "e 1 3", "e 1 2 6", "bad"):
                graph.write_text("p edge 2 1\n" + edge + "\n")
                self.assertNotEqual(verify("1:1\n2:2", "coloring"), 0)
            graph.write_text("p edge 2 0\n")
            self.assertEqual(verify("1\n2"), 1)

    def test_reject_unsupported_instances(self):
        for name in ("shrd-dcst-crd-crd100-deg2", "coloring-unknown-provenance-wap05-col",
                     "color-bandwidth-multicoloring-geom-geom20-col"):
            result = subprocess.run([ROOT / "bin/npbench", "convert", name, "--to", "dimacs"],
                                    capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")

    def test_coloring_requires_all_vertices(self):
        with tempfile.TemporaryDirectory() as temp:
            graph = Path(temp) / "graph.col"
            graph.write_text("p edge 3 1\ne 1 2\n")
            sol = Path(temp) / "candidate"
            for colors, expected in [("1:1\n2:2\n", 1), ("1:1\n2:2\n4:1\n", 1),
                                     ("1:1\n2:1\n3:2\n", 1), ("1:1\n2:2\n3:1\n", 0)]:
                sol.write_text(colors)
                result = subprocess.run([sys.executable, ROOT / "scripts/verify_solution.py",
                                         graph, sol, "--problem", "coloring"], capture_output=True)
                self.assertEqual(result.returncode, expected, result.stdout)


if __name__ == "__main__":
    unittest.main()
