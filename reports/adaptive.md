# Four-worker search for clique and coloring

On 32 additional graphs, changing the search strategy improved the median on one graph, hurt it on one, and left it unchanged on 30.
We kept the previous defaults and added `--mode adaptive` and `--mode auto` as options.
The [solver guide](../solvers/README.md#choose-a-search-strategy) explains the worker roles and selection rules.

## One-second comparison

We compared the median clique size (larger is better) or color count (smaller is better) across five groups of seeds.
The fixed modes use cooperative search for CliqueFox and independent search for ColorBee.
The previous binaries used those same modes before the changes to the repair loops.
The [1,120 process results](adaptive.csv) include every solution returned by all four external processes in each group.

| Adaptive solver | Opponent | Wins | Ties | Losses |
|---|---|---:|---:|---:|
| CliqueFox | Previous CliqueFox | 0 | 15 | 1 |
| CliqueFox | Fixed CliqueFox | 0 | 15 | 1 |
| CliqueFox | NuMVC | 0 | 15 | 1 |
| ColorBee | Previous ColorBee | 1 | 15 | 0 |
| ColorBee | Fixed ColorBee | 1 | 15 | 0 |
| ColorBee | HybridEA | 6 | 9 | 1 |

The following table lists every graph where any median differed.
Both previous binaries matched their corresponding fixed mode at the median on every graph.

| Graph | Fixed | Adaptive | External |
|---|---:|---:|---:|
| san1000 | 10 | 10 | 15 |
| frb45-21-2 | 45 | 44 | 44 |
| flat1000_50_0 | 93 | 93 | 95 |
| flat1000_60_0 | 93 | 93 | 95 |
| le450_15a | 15 | 15 | 16 |
| queen14_14 | 15 | 15 | 16 |
| abb313GPIA | 10 | 10 | 9 |
| wap01a | 43 | 43 | 44 |
| wap02a | 43 | 42 | 43 |

## Selecting a strategy from the graph

The original CliqueFox density test skipped weighted repair on san1000.
After seeing that result, we added an optional selector that tries repair on some graphs with moderate density and relatively uniform degrees.
In a [follow-up on san1000](diagnostic.csv) with the same five seed groups and a one-second budget, automatic CliqueFox reached 15 in all five runs.
The fixed mode found 11 once and 10 four times.
NuMVC reached 15 in every group.
We used this graph to design the rule, so it provides a diagnostic check only.

Both selectors use degrees already computed during input.
We timed one pass on each of the 36 distinct graphs with `--time 0 --mode auto`.
The median time for the additional analysis was 1.68 microseconds for CliqueFox and 1.06 microseconds for ColorBee.
The slowest pass took 3.45 microseconds.
These measurements exclude input, graph construction, and printing the selection.

## Longer searches on four additional graphs

We compared [one second](quality-1.csv) with [60 seconds](quality-60.csv) using base seed 1 and four workers.
Each pair gives the result at one second followed by the result at 60 seconds.
The first two rows maximize clique size, and the last two minimize color count.

| Graph | Fixed | Automatic | External |
|---|---:|---:|---:|
| sanr400_0.5 | 13 / 13 | 13 / 13 | 13 / 13 |
| frb59-26-2 | 58 / 58 | 57 / 58 | 57 / 58 |
| qg.order40 | 40 / 40 | 40 / 40 | 40 / 40 |
| wap03a | 47 / 45 | 46 / 46 | 52 / 46 |

On wap03a, automatic ColorBee saved one color at one second, whereas independent search saved one color at 60 seconds.
On frb59-26-2, automatic and fixed CliqueFox both used cooperative weighted repair.
Timing and worker scheduling can affect results even with identical seeds.
These were separate runs at the two deadlines with only one seed group per graph.
We need repeated long runs before choosing defaults by time budget.

## Method

We used an Intel Core i7-13700 and built both solvers with GCC 16.2.1, `-O3 -march=native -std=c++17 -pthread`.
Linux restricted each graph to one CPU group throughout the experiment.
The four groups used logical CPUs (0, 2, 4, 6), (8, 10, 12, 14), (16, 17, 18, 19), and (20, 21, 22, 23).
They ran different graphs concurrently.
The groups include different core types, so comparisons pair results on the same graph and CPU group.

The 32-graph comparison and the follow-up on san1000 used base seeds 1, 5, 9, 13, and 17.
For each base seed, we shuffled the order of the solvers.
Each native program ran four threads with consecutive seeds and one shared input.
We ran four single-threaded copies of NuMVC or HybridEA concurrently using the same four seeds and took the best valid result.
The [baseline builders](../solvers/README.md#run-the-original-benchmark-suite) enable wall-clock cutoffs and save solutions.
Each process read its input within its time budget.
Graph normalization, graph complementation for NuMVC, and solution checking took place outside that budget.
In the one-second experiment the longest recorded process duration was 1.081 s, including startup and result collection.

The [runner and checker](../solvers/adaptive.py) verify each saved clique or coloring, objective, input hash, seed group, and trial count.
No normalized input hash from the 36 graphs appeared in the earlier comparisons.
The short trials give little evidence about how the methods compare after several minutes.
