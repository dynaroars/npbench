"""Check the structure, linked assignments and partition invariants."""

import re
import unittest
from collections import defaultdict

from graph_resources import (
    CLIQUE,
    COLOR,
    COVER,
    MIS,
    ROOT,
    adjacency,
    clique,
    fingerprints,
    greedy,
    neighbors,
    read,
    structure,
    verify,
)


class ResourceTests(unittest.TestCase):
    def test_triangle_and_isolate(self):
        rows = [bytearray(5) for _ in range(5)]
        rows[1][2] = rows[1][3] = rows[2][3] = 1
        graph = neighbors(rows)
        self.assertEqual(
            structure(graph),
            {
                "vertices": 4,
                "edges": 3,
                "isolated": 1,
                "components": 2,
                "density": 0.5,
                "min_degree": 0,
                "max_degree": 2,
                "degeneracy": 2,
                "bipartite": False,
            },
        )
        self.assertEqual(verify(COLOR, rows, greedy(graph)), 3)
        self.assertEqual(verify(CLIQUE, rows, clique(rows, graph)), 3)
        self.assertEqual(len(clique(rows, graph, True)), 2)
        star = [bytearray(5) for _ in range(5)]
        star[1][4] = star[2][4] = star[3][4] = 1
        self.assertEqual(fingerprints(rows), fingerprints(star)[::-1])
        self.assertTrue(structure(neighbors(star))["bipartite"])
        self.assertEqual(structure(neighbors(star))["degeneracy"], 1)

    def test_catalog_bounds(self):
        data = read("graph-resources.json")
        for row in read("results.json"):
            problem = row["problem"]
            for key in row["instances"]:
                if key not in data:
                    continue
                solution = data[key]["witnesses"][problem]
                if problem in {CLIQUE, MIS}:
                    if row["upper_bound"] is not None:
                        self.assertLessEqual(solution["value"], row["upper_bound"], key)
                elif row["lower_bound"] is not None:
                    self.assertGreaterEqual(solution["value"], row["lower_bound"], key)

    def test_resources(self):
        instances = {x["id"]: x for x in read("instances.json")}
        hashes = read("graph-identities.json")
        data = read("graph-resources.json")
        self.assertEqual(
            set(data),
            {
                key
                for key, x in instances.items()
                if hashes.get(x["files"].get("sha256"))
                and set(x["problem"]) & {CLIQUE, COLOR, MIS, COVER}
            },
        )
        families = defaultdict(set)
        identities = defaultdict(set)
        checked = set()
        for key, row in data.items():
            x = instances[key]
            self.assertEqual(row["identity"], hashes[x["files"]["sha256"]])
            families[re.sub(r"[0-9.]+", "", x["family"].lower())].add(row["split"])
            identities[row["identity"]].add(row["split"])
            for relation in ("same", "complements"):
                for other in row[relation]:
                    self.assertIn(key, data[other][relation])
                    self.assertEqual(data[other]["split"], row["split"])
            witnesses = row["witnesses"]
            self.assertEqual(set(witnesses), set(x["problem"]))
            n = row["vertices"]
            for p, witness in witnesses.items():
                assignment = witness["assignment"]
                self.assertEqual(witness["value"], len(set(assignment)))
                self.assertTrue(witness["source"])
                if p == COLOR:
                    self.assertEqual(n, len(assignment))
                else:
                    self.assertEqual(len(assignment), len(set(assignment)))
                    self.assertTrue(all(1 <= v <= n for v in assignment))
            if MIS in witnesses and COVER in witnesses:
                self.assertEqual(
                    sorted(
                        witnesses[MIS]["assignment"] + witnesses[COVER]["assignment"]
                    ),
                    list(range(1, n + 1)),
                )
            # Independently read small original files, including transformed solutions.
            if n <= 200:
                rows = adjacency(ROOT / x["files"]["path"], n, row["edges"])
                for p, witness in witnesses.items():
                    if p in {CLIQUE, COLOR}:
                        self.assertEqual(
                            verify(p, rows, witness["assignment"]), witness["value"]
                        )
                    else:
                        selected = set(witness["assignment"])
                        if p == COVER:
                            selected = set(range(1, n + 1)) - selected
                        for u in selected:
                            self.assertFalse(any(rows[u][v] for v in selected))
                    checked.add(p)
        self.assertEqual(checked, {CLIQUE, COLOR, COVER, MIS})
        self.assertEqual(
            {row["split"] for row in data.values()}, {"train", "validation", "test"}
        )
        for group in (families, identities):
            self.assertTrue(all(len(names) == 1 for names in group.values()))
