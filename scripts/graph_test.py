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
