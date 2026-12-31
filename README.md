# NPBench

**Curated benchmarks for NP-hard combinatorial optimization**

Classic DIMACS benchmarks, modern challenge datasets, known solutions,
provenance, and machine-readable metadata for classical and modern
NP-hard graph/combinatorial optimization problems.

[Search the public catalog](https://npbench.roars.dev/) or [browse the original collections](legacy.html).

## Run an experiment

Choose one of [15 versioned suites](docs/suites.md) or export a selection from the search page.
The following commands run a greedy baseline on two graphs and produce a LaTeX table.

```sh
./bin/npbench suites
./bin/npbench run --suite clique-tiny --seeds 5 --out trials.csv
./bin/npbench report trials.csv --format latex
```

See [external solvers](docs/experiments.md), [checked assignments and family-disjoint splits](docs/graph-resources.md), [baseline coverage](docs/coverage.md) and the [disputed crd300 result](docs/suites.md#crd300).

## What this is

NPBench preserves and indexes benchmark instances for problems including:

- Graph Coloring (and generalizations: fixed-set coloring, bandwidth
  coloring, multicoloring)
- Maximum Clique
- Maximum Independent Set
- Minimum Vertex Cover
- Degree-Constrained Spanning Tree

Its historical roots are the Second DIMACS Implementation Challenge
(1992-93) and Michael Trick's COLOR02/03/04 collections, extended over
the years with BHOSLIB/FRB instances and other supplementary sets. Some
of the collections NPBench hosts have already outlived their original
web homes (DIMACS/Trick/BHOSLIB hosts have gone dead and come back at
different addresses more than once); part of NPBench's job is simply
not letting that material disappear.

NPBench is being modernized (see `TODO.md` for the in-progress plan) into
a structured, searchable, verifiable archive rather than a set of
hand-maintained HTML/org tables. This is in progress — some of what's
below describes where the project is headed, not only where it is today.

## Heuristic solvers and benchmarks

[Build and run CliqueFox and ColorBee](solvers/README.md) for maximum clique and graph coloring, respectively.
Both C++17 solvers support independent, cooperative, and adaptive CPU search, plus an optional graph-based selector.
The [longer runs](reports/endurance.md) compare solution quality at budgets of one, five, and 30 minutes and record when each improvement occurred.
The [four-worker comparison](reports/adaptive.md) covers 32 additional graphs and a separate test at one and 60 seconds.
The [scaling experiment](reports/scaling.md) measures solution quality and CPU time from one to 24 workers.
The [comparison with external solvers](reports/challenge.md) covers 16 additional graphs and four external heuristics.
The [first comparison](reports/heuristics.md) records 560 runs of the earlier versions and their baselines.
The [graph collection guide](docs/graph-collections.md) covers BHOSLIB, verified clique certificates, SNAP, and CG:SHOP 2022.

## By the numbers (current snapshot)

- **1,244 files** (~824 MiB) under `instances/`, hashed and inventoried in
  `catalog/inventory.json`
- **2,015 entries** across **18 collections**, **196 families**, and **12 problems** in [the catalog](catalog/instances.json).
  We host 1,496 entries for eight problems and link to 519 upstream inputs for Max-Cut, minimum dominating set, 0–1 knapsack, and symmetric TSP.

Read the [five-page paper](paper/paper.pdf) or see [how we document solutions and download linked inputs](docs/results.md).

## Repository layout

```text
instances/          Original benchmark files (immutable archival bytes)
catalog/            Machine-readable catalog: instances/collections/families/problems.json
scripts/            Inventory, parsing, audit, catalog-build, and validation scripts
npbench/, bin/      Python API + CLI over the catalog
reports/            Human-readable audit/scouting/reconciliation reports
search/             Static search UI, generated pages and API
docs/, *.org, *.html   Legacy hand-maintained pages (being superseded by the catalog)
```

## Machine-readable metadata

Record new citations and values in `catalog/result-sources.json`.
The build generates the following files.

```text
catalog/inventory.json          every file: path, size, SHA-256
catalog/current-instances.json  per-file structural audit (parsed V/E, issues)
catalog/instances.json          canonical per-instance record (id, problem,
                                 collection, family, graph stats, solution)
catalog/collections.json        one record per benchmark collection
catalog/families.json           one record per benchmark family
catalog/problems.json           one record per first-class problem
catalog/candidates.json         external collections scouted but not (yet)
                                 imported, each tagged HOST/INDEX/SKIP/INVESTIGATE
```

Regenerate the catalog from source with:

```bash
python3 scripts/bhoslib.py --check
python3 scripts/clique_witnesses.py --check
python3 scripts/inventory.py
python3 scripts/build_audit.py
python3 scripts/scrape_legacy_org.py
python3 scripts/graph_identity.py
python3 scripts/build_catalog.py
python3 scripts/compare_results.py
python3 scripts/graph_resources.py
python3 scripts/build_search_index.py
python3 scripts/build_pages.py
python3 scripts/build_api.py
python3 scripts/validate_catalog.py
```

Static JSON "API" endpoints (no server) live under `search/api/`:
`instances.json`, `collections.json`, `problems.json`, `families.json`,
and every instance individually at `search/api/instance/<id>.json`.

## Command-line / programmatic access

A small CLI and Python API read directly from the catalog (not yet a
published pip package — see `TODO.md` Task 34):

```bash
./bin/npbench search DSJC500
./bin/npbench search --problem maximum-clique --min-vertices 1000
./bin/npbench info <instance-id>
./bin/npbench download <instance-id> --to ./mygraph.col
./bin/npbench verify <instance-id> mysolution.sol --problem clique
./bin/npbench convert <instance-id> --to edgelist
```

```python
import npbench
hits = npbench.search(problem="maximum-clique", min_vertices=1000)
inst = npbench.get("dimacs-color-coloring-dsjc500-dsjc500-5-col")
path = npbench.path(inst["id"])
```

`scripts/verify_solution.py` independently checks *feasibility* (not
optimality) of a candidate clique/independent-set/vertex-cover/coloring
solution against an unweighted DIMACS graph.
The verifier expects one-based vertex IDs.
Pass `--shift 1` for a zero-based certificate.
The verifier rejects loops and unsupported graph formats.

## Shared theme

NPBench follows the system color scheme.
Like CSPicks, it keeps an unchanged copy of the VietProfs stylesheet in `search/assets/vietprofs/`.
The stylesheet belongs to VietProfs and retains its original terms.
Keep NPBench-specific rules in `search/assets/app.css`.
To refresh the shared styles from this checkout, run

```sh
cp ../../vietprofs/src/roars-ui.css search/assets/vietprofs/
```

## Search and permalink pages

Use [Suites](search/suites/index.html) to choose inputs, [Results](search/coverage/index.html) to find checked solutions and [Open bounds](search/gaps/index.html) to find gaps.
[Experiments](search/experiments/index.html) walks through a first run, and [Graphs](search/graphs/index.html) links to graph filters and machine learning splits.

Edit `scripts/search.html` for the search form and `scripts/mast.html` for the shared navigation.
Run `python3 scripts/build_pages.py` to rebuild the homepages, topic pages, directories, sitemap and crawler instructions.

The site has one page per problem and collection, with at most 100 published HTML pages.
Each collection groups its instances and uses URL fragments to link to individual results.
The [public search site](https://npbench.roars.dev/search/) and this working tree can describe different snapshots.
Run the following command from the repository root to browse the generated collection pages and results in your checkout.

```bash
python3 -m http.server 8000
# open http://localhost:8000/search/
```

## Solution values

Browse the [results table](search/results/index.html) or download the [bounds and solver credits](catalog/results.csv), [source history](catalog/results.json), and [trial comparisons](reports/comparisons.csv).
The [results guide](docs/results.md) explains how we match graph encodings, distinguish claims from proofs, and compare solver runs.
The catalog keeps uncited historical values under `solution.legacy` and reports sourced bounds separately for each objective under `solution.results`.

## Provenance and preservation policy

- **Original benchmark bytes are immutable archival objects.** NPBench
  does not silently "fix" malformed historical files; issues (self-loops,
  duplicate edges, header/content mismatches, etc.) are recorded as
  metadata instead — see `reports/audit.md`.
- Where NPBench merely indexes an external, actively-maintained
  collection (e.g. PACE challenges) rather than hosting a copy, that is
  recorded explicitly (`HOST` vs `INDEX` vs `SKIP` in `catalog/candidates.json`).
- NPBench's own code/website (`LICENSE`, MIT) is licensed separately from
  the benchmark data it preserves. Licensing on individual benchmark
  files is often unclear or undocumented upstream; the MIT license does
  **not** extend to anything under `instances/` — see `PROVENANCE.md`
  for the per-collection licensing status.

## Contributing

See `CONTRIBUTING.md`. Corrections to metadata, proposals for missing
benchmark collections, improved bounds/optima with citations, and
solution certificates are all welcome — please don't submit arbitrary
generated benchmark dumps.

## Citation

See `CITATION.cff` for citing NPBench itself. Please also cite the
original source of any specific benchmark you use — see the `citation`
field on that instance's collection in `catalog/collections.json` (also
shown on that collection's page under `search/collection/<id>/`), where
verified. Not every collection has one yet.

## Contact

Maintained by [ThanhVu (Vu) Nguyen](https://nguyenthanhvuh.github.io) and
[Thang Bui](http://cs.hbg.psu.edu/~bui).
