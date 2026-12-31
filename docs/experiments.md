# Running solver experiments

Start with a seeded greedy search on a small clique suite.
The runner uses seeds 1 through 5 and checks each solution before writing its value to the CSV.

```sh
./bin/npbench run --suite clique-tiny --seeds 5 --out greedy.csv
./bin/npbench report greedy.csv
./bin/npbench report greedy.csv --format latex > greedy.tex
```

The built-in baseline visits vertices in a random permutation.
For clique it keeps each vertex adjacent to every vertex already selected.
For coloring it assigns the smallest positive color absent from the neighbors already colored.

Use `./bin/npbench suites` to list selections.
You can also replace `--suite clique-tiny` with `--manifest selection.json` for a selection exported from the website.
Choose a single objective (maximum clique or graph coloring) and simple, unweighted DIMACS graphs.
The runner checks input hashes against the catalog and verifies the original bytes before conversion.
It holds each graph in memory, so check the graph size before running a custom selection.

## Using another solver

After [building CliqueFox and ColorBee](../solvers/README.md), try these commands.

```sh
./bin/npbench run --suite clique-tiny --seeds 3 --timeout 3 \
  --solver 'build/cliquefox {instance} --time 1 --seed {seed}' --out clique.csv
./bin/npbench run --suite coloring-tiny --seeds 3 --timeout 3 \
  --solver 'build/colorbee {instance} --time 1 --seed {seed}' --out coloring.csv
```

Only run executables you trust.
The runner splits the command into arguments with shell quoting rules and executes it directly.
It replaces `{instance}` with a temporary ASCII DIMACS path and `{seed}` with the trial seed, also available through `NPBENCH_SEED`.
The graph starts with `p edge N M` followed by sorted, unique `e u v` lines with one-based IDs.
Set the external process timeout high enough to allow startup and output after the solver's own budget expires.

Write one JSON object to standard output and send diagnostics to standard error.
For a three-vertex path with edges (1,2) and (2,3), a clique solver could return `{"vertices":[1,2],"value":2}` and a coloring solver could return `{"colors":[1,2,1],"value":2}`.
The runner requires integer arrays, recomputes the objective, and checks any supplied `value`.
A valid solution establishes feasibility.
The CSV records failed trials as `invalid`, `timeout`, or `error` and the runner returns a nonzero exit code if any trial failed.
The runner refuses to overwrite an existing CSV.

## Reporting results

Keep the trial CSV, the suite or manifest, and the exact solver sources with the experiment.
Each trial records the graph ID and hash, seed, solver command, executable hash (the module hash for the baseline), wall time and any verified witness.
For interpreted commands the executable hash identifies the interpreter, so record the script revision separately.
Record the hardware, system and dependency versions when comparing timings.

The report counts all runs and computes the best value, median value and median wall time over valid runs only.
Timing excludes graph preparation and verification.
The best known solution (BKS) comes from the frozen suite or, for custom selections, the local catalog at run time.
The gap counts missing clique vertices or excess colors.
A blank gap means the BKS or a valid trial is missing.
Review a negative gap against current sources before claiming an improvement.
The LaTeX output is a tabular fragment for inclusion in a table.
