"""Exercise both the default baseline and external solver protocol."""
import csv
import json
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import npbench
from npbench.experiments import latex, trial

ROOT = Path(__file__).resolve().parents[1]


class ExperimentTests(unittest.TestCase):
    def test_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            def command(*args, ok=True):
                proc = subprocess.run([ROOT / "bin/npbench", *args], cwd=directory,
                                      text=True, capture_output=True, check=False)
                self.assertEqual(proc.returncode, 0 if ok else 1, proc.stderr)
                return proc.stdout
            command("run", "--suite", "clique-tiny", "--seeds", "2")
            command("run", "--suite", "clique-tiny", ok=False)
            rows = list(csv.DictReader(command("report", "results.csv").splitlines()))
            self.assertEqual(len(rows), 2)
            for row in rows:
                self.assertEqual(row["Valid"], "2")
                self.assertEqual(int(row["Gap"]), int(row["BKS"]) - int(row["Best"]))
            selection = Path(directory) / "selection.json"
            row = npbench.suite("clique-tiny")["instances"][0]
            single = dict(row, problem="maximum-clique")
            selection.write_text(json.dumps({"version": 1, "instances": [single]}))
            command("run", "--manifest", str(selection), "--out", "custom.csv")
            selection.write_text(json.dumps({"version": 1, "instances": [dict(single, sha256="bad")]}))
            command("run", "--manifest", str(selection), "--out", "bad.csv", ok=False)
            self.assertFalse((Path(directory) / "bad.csv").exists())
            solver = Path(directory) / "color.py"
            solver.write_text(
                "import os, sys, json\n"
                "n=int(open(sys.argv[1]).readline().split()[2])\n"
                "assert sys.argv[2]==os.environ['NPBENCH_SEED']\n"
                "print(json.dumps(dict(colors=list(range(n)))))\n")
            command("run", "--suite", "coloring-tiny", "--out", "color.csv",
                    "--solver", shlex.join([sys.executable, str(solver), "{instance}", "{seed}"]))
            self.assertIn(r"\begin{tabular}", command("report", "color.csv", "--format", "latex"))
            for row in csv.DictReader(command("report", "color.csv").splitlines()):
                self.assertEqual(int(row["Gap"]), int(row["Best"]) - int(row["BKS"]))

    def test_bad_solutions(self):
        def status(problem, code, timeout=3):
            return trial(problem, 3, {(1, 2)}, "", [sys.executable, "-c", code], timeout, 1)[1]
        for data in ('{"vertices":[1,3]}', '{"vertices":[1,1]}',
                     '{"vertices":[1,2],"value":3}', '[]', 'invalid'):
            self.assertEqual(status("clique", f"print({data!r})"), "invalid")
        self.assertEqual(status("coloring", """print('{"colors":[1,1,2]}')"""), "invalid")
        self.assertEqual(status("coloring", """print('{"colors":[1,2]}')"""), "invalid")
        self.assertEqual(status("clique", "exit(1)"), "error")
        self.assertEqual(status("clique", "import time; time.sleep(1)", .05), "timeout")

    def test_latex(self):
        self.assertEqual(latex("a_b&c"), r"a\_b\&c")
        self.assertEqual(latex(0), "0")
