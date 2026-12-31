# Reading NPBench results

The [results table](../search/results/index.html) lists one row per problem and input.
Download the [summary](../catalog/results.csv), the [cited history](../catalog/results.json), or the [solver comparisons](../reports/comparisons.csv).
The results describe the sources reviewed for this snapshot.
A blank entry leaves the question open in the catalog.

## Reading an entry

For `DSJC1000.5`, the [coloring study by Zheng et al., Table EC.2](https://arxiv.org/pdf/2606.08356#page=43) gives a lower bound of 73 and an upper bound of 82.
[Moalic and Gondran, Table 3](https://arxiv.org/pdf/1401.2184v2#page=8) report that HEAD found an 82-coloring.
A coloring with 82 colors establishes feasibility.
Proving optimality would also require ruling out every coloring with 81 colors.
The clique results for the same graph answer a different question.

The best known solution (BKS) is the largest recorded feasible value for clique, independent set, Max-Cut, and knapsack and the smallest for minimization problems.
We keep the largest lower bound and the smallest upper bound and reject contradictory bounds.
A proven optimum reflects a cited optimality result or an exact computation documented here.
We distinguish optima reported by the benchmark author from published proofs and from a pair of matching bounds.
The API and CSV keep an author claim in `reported_optimum` and leave unsupported bounds empty.
The table shows that value as Reported when no feasible result is available.
A source review date records when someone checked a citation.
The `evidence` field in each history entry distinguishes a cited result, an author report, a checked witness and an exact computation.
Use `solution.results` for the status of each objective.
A solver name credits a documented run.
We leave priority and unreported solver names unspecified.

## Coverage and identity

The [source records](../catalog/result-sources.json) identify a problem, an instance ID, a value, a claim type, and a reference.
Append a new claim to preserve the old result.
Use `solver` for the algorithm that found the solution and `proof_solver` for one that established the bound.
Keep the paper year separate from `checked_on`, the date of source review.
The build also reads [archived tree results](../instances/spanning_tree/SHRD-Graphs/bestSolutions.txt) by degree limit and [checked clique certificates](../catalog/clique-witnesses.json).
The older [sample audit](../reports/result-sources.md) documents the initial 39 entries.

For simple labeled graphs we hash the normalized DIMACS header and sorted unique undirected edges with endpoints in increasing order.
The vertex count preserves isolated vertices.
The original file hash remains available in the catalog.
We share results only within an objective and a matching identity.
For the archived clique complements, we also hash the complement and use the corresponding clique result to bound the independent set.
Subtracting that bound from the vertex count reverses the bound direction for vertex cover.
Other inputs retain their instance IDs, including the degree limit for spanning trees.

The GPIA edge counts in [Van Gelder, Table 2](https://users.soe.ucsc.edu/~avg/Papers/colorsat07.pdf#page=10) count unique edges.
Zheng et al. count the original edge records for `abb313GPIA`, `ash331GPIA`, and `will199GPIA`.
Each pair of ASCII and binary files agrees after normalization.
We leave the two `homer` files with self-loops and the 16 `wap01` through `wap08` variants unresolved.
The latter include zero-based input and binary graphs with different edge counts.
The GEOM entries cover the bandwidth coloring objective from [Dias et al., Table 2](https://optimization-online.org/wp-content/uploads/2016/06/5514.pdf#page=17).
Their values do not apply to multicoloring.

## Comparing runs

Each comparison groups trials by graph, problem, report, solver label, budget, thread count, and mode.
The older labels `clique` and `coloring` denote CliqueFox and ColorBee.
The report path identifies the experiment when a binary revision was not recorded.
The seed, elapsed time, and witness line identify one best run.
The gap counts missing clique vertices or excess colors.
A negative gap flags a result for review before anyone claims a new record.
A hit reaches or improves on the target.
Only a timestamped improvement trace supplies a time to target.
The fixed-target AHEAD feasibility trials remain separate.

Regenerate the files with the [catalog build commands](../README.md#repository-layout).

## Linked inputs

The [manifest](../catalog/on-demand.json) lists 519 inputs with source URLs, uncompressed sizes, and SHA-256 hashes.
We use the [Biq Mac tables](https://biqmac.aau.at/biqmaclib.html) for 178 Max-Cut instances and the [TSPLIB95 table](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/TSP-BEST.html) for 111 symmetric TSP instances.
For `dsj1000`, the file specifies `CEIL_2D`, which selects the optimum 18,660,188.
We solved 130 [KPLIB](https://github.com/likr/kplib) instances by dynamic programming and recorded the selected items using one-based indices.
The sample covers 13 families with 50 items, range 1,000, and seeds 0 through 9.
We leave the optima for the 100 [PACE 2025](https://pacechallenge.org/2025/ds/) public exact-track dominating set graphs open pending a verified source.

Run `./bin/npbench download tsplib-berlin52 --to build/berlin52.tsp` to retrieve one instance.
The CLI checks the input against the manifest and caches it in `build/benchmarks/`.
The solution verifier does not yet support these four formats.

The standard catalog build reads the manifest offline.
To refresh the manifest, run the following commands from the repository root with network access.

```sh
python3 - <<'PY'
import npbench
for record in npbench.search():
    if "url" in record["files"]:
        npbench.path(record["id"])
PY
python3 scripts/on_demand.py
```

Review changes to the manifest before rebuilding the catalog.
