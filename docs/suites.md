# Choosing an NPBench experiment

Try two small coloring graphs and check the results of five seeded greedy runs on each.

```sh
./bin/npbench suites
./bin/npbench download --suite coloring-tiny --to inputs
./bin/npbench run --suite coloring-tiny --seeds 5 --out trials.csv
./bin/npbench report trials.csv --format latex > results.tex
```

See [running experiments](experiments.md) for the solver interface and timeout behavior.
The runner reads the original files from the checkout, so the download step is optional.

## Choosing inputs

The [v1 manifests](../catalog/suites-v1.json) fix the objective, file IDs, SHA-256 digests, bounds and result status.
Cite the suite name, version, NPBench revision and the collections listed in the downloaded `sources.json`.
Preserve v1 when revising a suite and publish the next version separately.

Both `clique-` and `coloring-` support the following suffixes.

| Suffix | Selection |
|---|---|
| tiny | Two small correctness checks. |
| quick | Four families with at most 200 vertices each. |
| standard | A sample across families, sizes and graph structures. |
| hard | Stress tests chosen for size or structure. |
| open | Eight clique lower bounds or three one-color gaps at release. |
| classic | A sample of historical DIMACS families. |

Three more suites cover coloring.
The `real-world` suite includes register allocation, character co-occurrence and scheduling graphs.
Use `teaching` to compare chessboard graphs and Mycielski graphs.
In `pathological`, compare the maximum clique size of two with chromatic numbers from four through eight on the five Mycielski graphs.
These selections overlap and should not serve as independent training and test sets.

## Custom selections

Choose rows in [search](https://npbench.roars.dev/) or leave all boxes unchecked to export every match across pages.
Selected rows persist across filter changes.
Copy link preserves up to 20 checked rows in the URL.
Use Download manifest for larger selections.
Copy BibTeX exports collection references, including attribution notes where available.
Check the original source before citing individual records.

```sh
./bin/npbench download --manifest npbench.json --to selection
./bin/npbench run --manifest npbench.json --out custom.csv
```

Download accepts mixed objectives and checks each input against the catalog before creating the destination.
Linked inputs require network access on the first download.
Each ID gets its own directory to avoid filename collisions.
The package includes the manifest, collection metadata and a blank results CSV.
Run accepts one objective at a time, either clique or coloring on simple DIMACS graphs.
The search page shows current catalog targets, which may change after a suite release.

Use [Open bounds](https://npbench.roars.dev/?view=results&status=unproven&sort=gap) to find improvements worth checking against newer papers.
[Gap of one](https://npbench.roars.dev/?view=results&gap=one&copies=unique) keeps one encoding per labeled graph and objective.
A missing bound leaves the gap undefined.
The year filter uses the latest dated source in the record and excludes records without dated sources.
A citation date does not establish when the value last improved.

The difficulty filter counts target hits in the [five-seed experiment](../reports/heuristics.md) with one thread and one second per seed.
Details lists the other archived runs separately by solver, budget, mode and thread count.
For a small stress test, set the maximum size and select zero hits.
See [graph resources](graph-resources.md) for graph statistics, duplicate detection and family-disjoint splits.

## Solutions

Open Details to download the checked assignment for a row.
Feasible values can differ from published targets.
For unweighted clique, coloring, independent set and vertex cover, the verifier accepts the downloaded JSON.

```sh
id=dimacs-color-coloring-myciel3-myciel3-col
./bin/npbench verify "$id" "$id-graph-coloring.json" --problem coloring
./bin/npbench convert "$id" --complement --to dimacs --out complement.col
```

The [baseline guide](coverage.md) describes dominating sets, three coloring variants and [additional upstream collections](coverage.md#related-collections).
The [weighted assignments](../catalog/weighted-witnesses.json) use one-based indices.

| Problem | Assignment |
|---|---|
| Knapsack | Selected items from the exact dynamic program, checked against capacity and profit. |
| Max-Cut | One side of a greedy cut, with the objective summed over crossing edges. |
| TSP | City order with an implicit return to the first city. |
| Degree-constrained tree | Vertex order of a spanning path with no return edge. |

We order cities by alternating sweeps of vertical strips for coordinate inputs and nearest neighbor otherwise.
We use TSPLIB's metric through tsplib95 and check that each city occurs once.
The tree paths use nearest neighbor and have maximum degree two.
We omit the IEEE trees without a degree limit.
To reproduce the weighted results, run the following command with cached inputs or append `--download` to fetch missing files.

```sh
uv run --no-project --with tsplib95==0.7.1 python scripts/weighted_witnesses.py --check
```

## crd300

The [archived table](../instances/spanning_tree/SHRD-Graphs/bestSolutions.txt#L42) marks 4472 optimal at degree two.
The following path visits each of the 30 points once and gives each interior vertex degree two.

```text
1 13 5 7 16 26 22 2 19 3 17 23 21 24 9 14 8 15 30 27 25 20 28 6 12 18 4 10 11 29
```

Summing the 29 rounded Euclidean edge lengths gives 4297.
Truncating each length as the [original README](../instances/spanning_tree/SHRD-Graphs/README) specifies gives 4288.
Rounding reproduces the degree-five minimum spanning tree costs for all 40 coordinate files, so NPBench uses that convention for the displayed path costs.
Both conventions contradict the archived optimality claim for this input under the spanning tree objective.
We retain 4472 as a disputed report and record 4297 as a feasible upper bound.
The [regression test](../scripts/suites_test.py) recomputes both costs from the original coordinates.
