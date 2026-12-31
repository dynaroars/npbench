"""Checks for the CG:SHOP 2022 intersection rule and DIMACS conversion."""

import json
import tempfile
import unittest
from pathlib import Path

from cgshop2022 import conflict, convert


class ConflictTests(unittest.TestCase):
    def test_crossings_and_t_junctions(self):
        self.assertTrue(conflict((0, 0), (4, 4), (0, 4), (4, 0)))
        self.assertTrue(conflict((0, 0), (4, 0), (2, 0), (2, 3)))
        self.assertTrue(conflict((0, 0), (4, 0), (2, 0), (6, 0)))

    def test_shared_endpoint_and_disjoint_segments(self):
        self.assertFalse(conflict((0, 0), (4, 0), (4, 0), (4, 3)))
        self.assertFalse(conflict((0, 0), (4, 0), (4, 0), (6, 0)))
        self.assertFalse(conflict((0, 0), (4, 0), (5, -1), (5, 1)))

    def test_convert_preserves_isolates_and_edge_order(self):
        instance = {
            "type": "Instance_CGSHOP2022", "id": "example", "meta": {},
            "n": 6, "m": 3,
            "x": [0, 4, 0, 4, 7, 8],
            "y": [0, 4, 4, 0, 7, 8],
            "edge_i": [0, 2, 4], "edge_j": [1, 3, 5],
        }
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "example.col"
            metadata = convert(json.dumps(instance).encode(), output)
            self.assertIn("p edge 3 1\ne 1 2\n", output.read_text())
            self.assertEqual(metadata["conflict_edges"], 1)
            self.assertEqual(json.loads(output.with_suffix(".json").read_text())[
                "source_instance"], "example")


if __name__ == "__main__":
    unittest.main()
