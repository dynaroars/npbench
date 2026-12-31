"""Check the actual solver executables against independent witness checks."""
import json
import os
from itertools import combinations
from pathlib import Path
import random
import subprocess
import tempfile
import unittest

from benchmark import BUILD, SOLVERS, verify
from endurance import verify_result


class SolverTests(unittest.TestCase):
    def test_names_and_aliases(self):
        for problem, name in (("clique", "CliqueFox"), ("coloring", "ColorBee")):
            for command in (name.lower(), problem):
                help_text = subprocess.check_output([BUILD / command, "--help"], text=True)
                self.assertIn(name, help_text)
                self.assertIn("usage: " + name.lower(), help_text)
                mode = "cooperative" if problem == "clique" else "independent"
                self.assertIn("defaults: --threads 1 --mode " + mode, help_text)

    def test_bad_options(self):
        for solver in SOLVERS.values():
            for options in (["--threads", "0"], ["--threads", "-1"], ["--threads", "2x"],
                            ["--threads"], ["--mode", "invalid"], ["--time", "2"],
                            ["--seed", "-1"], ["--seed", "2", "--seed", "3"], ["--trace", "--trace"]):
                result = subprocess.run([BUILD / solver, "missing", "0.1", *options],
                                        text=True, capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 2)
                self.assertIn("usage:", result.stderr)
                self.assertNotIn("cannot open graph", result.stderr)

    def test_cliquefox_diagnostics(self):
        threads = min(2, os.cpu_count() or 1)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "triangle.col"
            path.write_text("p col 3 3\ne 1 2\ne 2 3\ne 1 3\n")
            cmd = [BUILD / "cliquefox", path, "0.05", "--threads", str(threads),
                   "--mode", "independent", "--trace", "--diagnostics"]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=5)
            self.assertEqual(json.loads(result.stdout)["vertices"], [1, 2, 3])
            rows = [json.loads(line) for line in result.stderr.splitlines() if line.startswith("{")]
            workers = [r for r in rows if "worker" in r]
            self.assertEqual([r["worker"] for r in workers], list(range(threads)))
            self.assertTrue(any("witness" in r for r in rows))
            for row in workers:
                self.assertEqual(sorted(row["vertices"]), [1, 2, 3])
                values = [e["value"] for e in row["events"]]
                self.assertEqual(values, sorted(set(values)))
                self.assertEqual(values[-1], 3)
                self.assertTrue(all(e["kind"] == "local" for e in row["events"]))
            self.assertEqual(subprocess.run(cmd + ["--diagnostics"], capture_output=True).returncode, 2)

    def test_cliquefox_samples(self):
        rng = random.Random(211)
        n = 120
        edges = {e for e in combinations(range(1, n + 1), 2) if rng.random() < 0.7}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'sample.dimacs'
            path.write_text(f'p edge {n} {len(edges)}\n' +
                            ''.join(f'e {u} {v}\n' for u, v in sorted(edges)))
            cmd = [BUILD / 'cliquefox', path, '0.15', '--diagnostics']
            result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=5)
            worker = json.loads(result.stderr)
            samples = worker['samples']
            self.assertTrue(samples)
            self.assertEqual([s['decile'] for s in samples], sorted({s['decile'] for s in samples}))
            for s in samples:
                self.assertIn(s['decile'], range(1, 10))
                self.assertIn(s['phase'], ('swap', 'repair'))
                self.assertEqual(s['current'], sorted(set(s['current'])))
                self.assertTrue(1 <= min(s['current']) <= max(s['current']) <= n)
                if s['phase'] == 'swap':
                    verify('clique', n, edges, s['current'])
            self.assertEqual(verify('clique', n, edges, worker['vertices']),
                             json.loads(result.stdout)['value'])

    def test_improvements(self):
        rng = random.Random(111)
        n = 100
        edges = {e for e in combinations(range(1, n + 1), 2) if rng.random() < 0.65}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.dimacs"
            path.write_text(f"p edge {n} {len(edges)}\n" +
                            "".join(f"e {u} {v}\n" for u, v in sorted(edges)))
            for problem, key in (("clique", "vertices"), ("coloring", "colors")):
                cmd = [BUILD / SOLVERS[problem], path, "--trace", "--time", "0.1",
                       "--threads", str(min(4, os.cpu_count() or 1)), "--mode", "independent"]
                proc = subprocess.run(cmd, capture_output=True, check=True, text=True, timeout=5)
                data = json.loads(proc.stdout)
                improvements = [json.loads(line) for line in proc.stderr.splitlines() if line.startswith("{")]
                row = dict(improvements=improvements, value=data["value"], witness=data[key], elapsed_s=5)
                verify_result(problem, (n, edges, path), row, True)
                if (os.cpu_count() or 1) > 1:
                    self.assertIn("imports=0\n", proc.stderr)
                improvements.append(improvements[-1])
                with self.assertRaises(ValueError):
                    verify_result(problem, (n, edges, path), row, True)

    def test_long_auto(self):
        # A bipartite graph lets ColorBee finish before its deadline.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cycle.dimacs"
            path.write_text("p edge 4 4\ne 1 2\ne 2 3\ne 3 4\ne 4 1\n")
            for seconds, plan in ((29, "tabu"), (30, "chain-repair")):
                proc = subprocess.run([BUILD / "colorbee", path, str(seconds), "--mode", "auto"],
                                      text=True, capture_output=True, check=True, timeout=5)
                self.assertIn(f"plan={plan} ", proc.stderr)
                self.assertEqual(json.loads(proc.stdout)["value"], 2)
            path.write_text("p edge 4 6\ne 1 2\ne 1 3\ne 1 4\ne 2 3\ne 2 4\ne 3 4\n")
            proc = subprocess.run([BUILD / "cliquefox", path, "30", "--mode", "auto", "--trace"],
                                  text=True, capture_output=True, check=True, timeout=6)
            self.assertIn("plan=extended-repair ", proc.stderr)
            self.assertEqual(json.loads(proc.stdout)["vertices"], [1, 2, 3, 4])

    def test_auto_profile(self):
        # Cycles and disjoint triangles include both orientations of every edge.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cycle.dimacs"
            for n, distance, strategy in ((6, 1, "mixed-repair"), (7, 1, "swaps"), (6, 2, "mixed-repair")):
                edges = {tuple(sorted((i + 1, (i + distance) % n + 1))) for i in range(n)}
                path.write_text(f"p edge {n} {2 * n}\n" +
                                "".join(f"e {u} {v}\ne {v} {u}\n" for u, v in sorted(edges)))
                for problem, key in (("clique", "vertices"), ("coloring", "colors")):
                    proc = subprocess.run([BUILD / SOLVERS[problem], path, "0.01", "--mode", "auto"],
                                          capture_output=True, check=True, text=True, timeout=5)
                    fields = dict(item.split("=") for item in proc.stderr.split())
                    self.assertEqual(fields["plan"], strategy if problem == "clique" else "tabu")
                    self.assertEqual(int(fields["edges"]), n)
                    self.assertAlmostEqual(float(fields["density"]), 2 / (n - 1), places=5)
                    self.assertEqual(float(fields["degree_cv"]), 0)
                    result = json.loads(proc.stdout)
                    self.assertEqual(result["value"], verify(problem, n, edges, result[key]))

    @unittest.skipIf((os.cpu_count() or 1) < 2, "needs at least two hardware threads")
    def test_parallel_witnesses(self):
        rng = random.Random(442)
        count = min(4, os.cpu_count())
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "parallel.dimacs"
            for n, density in ((65, 0.3), (201, 0.86)):
                edges = {e for e in combinations(range(1, n + 1), 2) if rng.random() < density}
                path.write_text(f"p edge {n} {len(edges)}\n" +
                                "".join(f"e {u} {v}\n" for u, v in sorted(edges)))
                for problem, key in [("clique", "vertices"), ("coloring", "colors")]:
                    for mode in ("independent", "cooperative", "adaptive", "auto"):
                        with self.subTest(problem=problem, mode=mode, n=n):
                            proc = subprocess.run([BUILD / SOLVERS[problem], path, "--threads", str(count),
                                                   "--mode", mode, "--time", "0.08", "--seed", "27"],
                                                  timeout=5, capture_output=True, text=True, check=True)
                            result = json.loads(proc.stdout)
                            self.assertEqual(verify(problem, n, edges, result[key]), result["value"])
                            self.assertIn(f"workers={count} ", proc.stderr)
                            if mode == "independent":
                                self.assertIn("imports=0", proc.stderr)

    def test_witnesses(self):
        rng = random.Random(42)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.dimacs"
            for n in (1, 2, 7, 64, 65, 129):
                for density in (0, 0.2, 0.7, 1):
                    edges = {e for e in combinations(range(1, n + 1), 2) if rng.random() < density}
                    path.write_text(f"p edge {n} {len(edges)}\n" +
                                    "".join(f"e {u} {v}\n" for u, v in sorted(edges)))
                    for problem, key in [("clique", "vertices"), ("coloring", "colors")]:
                        raw = subprocess.check_output([BUILD / SOLVERS[problem], path, "0.01", "13"], timeout=5)
                        result = json.loads(raw)
                        self.assertEqual(result["status"], "heuristic")
                        value = verify(problem, n, edges, result[key])
                        self.assertEqual(result["value"], value)
                        if density in (0, 1):
                            self.assertEqual(value, n if density else 1)


if __name__ == "__main__":
    unittest.main()
