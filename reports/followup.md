# Does graph size predict which clique solver wins?

The 425-vertex rule gained five vertices over CliqueFox across 93 held-out graphs.
When I repeated the 12 cases where the solvers disagreed, the gain disappeared.
I would keep the current default.

## Which solver won?

The [earlier experiment](portfolio.md) suggested choosing CliqueFox on graphs with at most 425 vertices and NuMVC on larger graphs.
I kept that rule fixed and ran the two solvers on 121 graphs from 13 families.
The first 28 graphs were the development and evaluation sets of the earlier experiment.
I held out all 93 remaining graph names in the DIMACS_cliques, Additional_cliques, and benchmarks directories.
All 121 normalized graph files had distinct SHA-256 digests.

Each solver had one worker, one second, and five seeds (101 through 105) per graph.
I used the median clique size per graph and summed those medians.
A gain of five means five additional vertices across all 93 graphs, or 0.054 per graph.
The last row chooses the larger median after seeing both results.

| Strategy | Total on 93 graphs | Graphs matching the larger median |
|:--|--:|--:|
| CliqueFox auto | 5,592 | 85 |
| NuMVC | 5,591 | 89 |
| 425-vertex rule | 5,597 | 90 |
| Best in hindsight | 5,601 | 93 |

The solvers tied on 81 graphs.
The rule improved on CliqueFox eight times and lost three times.
Its other 82 choices matched CliqueFox's score, including a 31 to 25 win over NuMVC on `brock400_3`.
The [per-graph results](selection.csv) include the graph features and predictions.
A one-split tree trained on fresh runs of the original 28 graphs also chose 425 vertices as its cutoff.

### Do the disagreements repeat?

I [reran the 12 disagreements](repeat.csv) with 11 new seeds (301 through 311).
Seven became ties.
CliqueFox retained its advantage on `brock400_3`, `frb100-40`, and `p_hat1500-1`.
NuMVC kept a one-vertex advantage on `frb50-23-3` and `keller6`.
The rule gained those two vertices and lost one each on `frb100-40` and `p_hat1500-1`.
Both the rule and CliqueFox totaled 560, compared with 554 for NuMVC.
This check measures the stability of the original disagreements.
It gives no new estimate for the other 81 graphs.

### What if the graph family is new?

I grouped names by the prefix before the first digit and held out each of the 13 families in turn.
Each fold used the other families to choose a fixed solver and to fit a one-split tree using vertex count, density, or the coefficient of variation of degrees.
Each leaf needed at least four training graphs.
I chose the split with the largest sum of training medians and kept the constant choice on ties.

Across the 121 out-of-family predictions the tree scored 6,660, ahead of the fold-specific fixed choice (6,652) and behind always running CliqueFox (6,666).
The tree chose NuMVC on both `brock400_3` and `brock400_4`, losing 14 vertices there.
A small number of graphs can change the ranking.
These scores measure clique quality with precomputed graph files and exclude graph conversion and selection costs.

## Do cooperative workers search the same vertices?

Cooperative workers returned identical best cliques in 99 of 108 runs.
Their current vertex sets averaged only 13.9% overlap during the search.
On `frb100-40` their final cliques agreed in all nine runs, but current overlap averaged 4.0%.
On `san1000` the corresponding overlap was 0.8%.

<!-- Earlier rounded row: | Cooperative | 13.9% | 97.9% | 99/108 | -->

| Four-worker mode | Mean current overlap | Mean final overlap | All four final cliques identical |
|:--|--:|--:|--:|
| Independent | 12.1% | 21.1% | 9/108 |
| Cooperative | 13.9% | 97.8% | 99/108 |
| Adaptive | 10.3% | 64.2% | 27/108 |

Cooperative search beat independent search in 11 paired runs, tied in 85, and lost in 12.
The only median difference between them was on `C2000.9`, where cooperative workers found 75 and independent workers found 74.
Identical final solutions alone give little evidence that workers duplicated their search.

I ran each mode on 12 graphs with nine seed groups, starting at 201 and increasing by four.
Each group gave the four workers distinct consecutive seeds.
The budget was 0.5 seconds except for `frb59-26-3` (1 second) and `frb100-40` (3 seconds).
The [worker results](workers.csv) include time to the final score, import count, and both overlap measures.

I sampled the current set at each tenth of the time budget, from 10% to 90%.
During repair, a current set may contain conflicting vertices.
At 2,784 of 2,916 sample times, all four workers reported within the allowed delay (2% of the budget, e.g., 10 ms for a 0.5-second run).
I used only these samples.
I averaged the six pairwise Jaccard similarities at each time, then averaged across times within each run and across runs.
Final overlap uses each worker's best feasible clique.
The samples cannot establish how much of the full search history the workers shared.

## Reproduction

Build the solvers using the [solver guide](../solvers/README.md) and run these commands from the NPBench root.
The runner resumes completed graphs in `build/followup`.
Use a fresh output directory by moving any previous run aside before collecting new timings.

```sh
make -C solvers cliquefox
python3 solvers/followup.py paired --cpus 0,2,4,6,8,10,12,14
python3 solvers/followup.py workers --cpus 16,17,18,19,20,21,22,23
python3 solvers/followup.py summarize
python3 solvers/followup.py repeat --cpus 0,2,4,6,8,10,12,14
```

I ran the first two groups concurrently on disjoint CPU sets and the repeats afterward.
The initial comparison used the build before adding current-set sampling.
The worker and repeat trials used the updated build with sampling enabled only for the worker study.
Solver order was randomized within each graph and seed.
The runner verifies final cliques against the normalized input, including all four worker solutions.
The CSV files under `build/followup` summarize the raw JSON lines.
The repeat command selects the disagreements from that run, so its graph list can vary.
