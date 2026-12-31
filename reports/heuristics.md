# Heuristic solver comparison

We ran each solver with seeds 1 through 5 and a one-second wall-clock budget per trial.
We compared the median objective for each graph, maximizing clique size and minimizing color count.
Each problem had 16 development graphs and 12 additional evaluation graphs.
The development results informed tuning, and the evaluation graphs include other members of some of the same families.

| Solver | Baseline | Split | Wins | Ties | Losses | Target hits, ours | Target hits, baseline |
|---|---|---|---:|---:|---:|---:|---:|
| Maximum clique | NuMVC | Development | 1 | 13 | 2 | 70/75 | 65/75 |
| Maximum clique | NuMVC | Evaluation | 1 | 8 | 3 | 35/50 | 33/50 |
| Coloring | HybridEA | Development | 3 | 12 | 1 | 41/65 | 40/65 |
| Coloring | HybridEA | Evaluation | 5 | 5 | 2 | 10/35 | 10/35 |

Target hits count individual trials only on graphs with cataloged literature optima or BHOSLIB author targets.
The evaluation sets contain ten such clique graphs and seven such coloring graphs.
The [clique CSV](clique-trials.csv) and [coloring CSV](coloring-trials.csv) contain every solution, its normalized input hash, seed, budget, and elapsed time.
All 560 witnesses passed the [independent checks](../solvers/check_trials.py).

| Evaluation graph | Clique | NuMVC | Evaluation graph | Colors | HybridEA |
|---|---:|---:|---|---:|---:|
| brock200_4 | 17 | 17 | DSJC250.5 | 29 | 29 |
| brock400_4 | 33 | 25 | DSJC500.1 | 13 | 13 |
| brock800_2 | 21 | 21 | DSJC500.9 | 131 | 135 |
| p_hat500-3 | 50 | 50 | DSJC1000.5 | 94 | 97 |
| san400_0.9_1 | 100 | 100 | DSJR500.5 | 127 | 125 |
| sanr200_0.9 | 42 | 42 | queen12_12 | 13 | 13 |
| gen400_p0.9_65 | 65 | 65 | le450_15d | 16 | 19 |
| C1000.9 | 67 | 68 | le450_25c | 26 | 27 |
| DSJC500.5 | 13 | 13 | flat300_26_0 | 32 | 31 |
| johnson16-2-4 | 8 | 8 | 2-Insertions_5 | 6 | 6 |
| frb35-17-2 | 34 | 35 | miles1500 | 73 | 73 |
| frb56-25-3 | 52 | 54 | latin_square_10 | 108 | 112 |

## Method and limits

We used an Intel Core i7-13700 with GCC 16.2.1, `-O3 -march=native`, and eight workers pinned to logical CPUs 0, 2, 4, 6, 8, 10, 12, and 14.
Each worker ran the two single-threaded programs sequentially on the same CPU and alternated their order by seed.
Graph normalization and complementation took place before timing.
Reading the solver input was part of the budget.
The median measured process duration was about 1.001 seconds for the clique runs and 1.002 seconds for the coloring runs.
The longest elapsed time was 1.142 seconds including scheduling, process startup, and result collection.

[NuMVC 1.1](https://lcs.ios.ac.cn/~caisw/VC.html) searches for a vertex cover on the complement.
We enabled its independent-set output, switched the cutoff to wall time, and checked its vertices as a clique in the original graph.
We added atomic incumbent checkpoints to [Rhyd Lewis's HybridEA](https://rhydlewis.eu/resources/gCol.zip) so a wall-clock timeout preserves the last complete coloring.
Neither baseline received a known target.

These results compare short runs against two established implementations.
They do not establish a ranking against newer methods, longer budgets, or the full catalog.
See the [build and reproduction instructions](../solvers/README.md).
