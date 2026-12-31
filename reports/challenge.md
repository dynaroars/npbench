# Second heuristic solver comparison

We reserved eight additional graphs per problem after the first comparison.
We measured the median objective across seeds 1, 2, and 3 at one and five seconds.
A win means finding a larger clique or using fewer colors.
The [trial data](challenge.csv) contains the input hashes, elapsed times, and solutions for all 336 optimization runs.

| Current solver | Compared with | 1 s wins / ties / losses | 5 s wins / ties / losses |
|---|---|---:|---:|
| CliqueFox | Previous version | 1 / 7 / 0 | 3 / 4 / 1 |
| CliqueFox | NuMVC | 1 / 6 / 1 | 0 / 6 / 2 |
| CliqueFox | StableSolver local search | 7 / 1 / 0 | 5 / 3 / 0 |
| ColorBee | Previous version | 2 / 6 / 0 | 1 / 7 / 0 |
| ColorBee | HybridEA | 3 / 5 / 0 | 3 / 4 / 1 |

## Maximum clique at five seconds

The new search permits temporary conflicts while trying to grow a clique by one vertex.
It improved on the previous solver on all three BHOSLIB graphs.
NuMVC still found larger cliques on two of them, and the previous solver found a larger clique on brock400_1.

| Graph | CliqueFox | Previous | NuMVC | StableSolver |
|---|---:|---:|---:|---:|
| brock400_1 | 25 | 27 | 25 | 24 |
| brock800_4 | 21 | 21 | 21 | 21 |
| gen400_p0.9_75 | 75 | 75 | 75 | 75 |
| C250.9 | 44 | 44 | 44 | 44 |
| DSJC1000.5 | 15 | 15 | 15 | 14 |
| frb40-19-3 | 40 | 39 | 40 | 38 |
| frb50-23-4 | 49 | 48 | 50 | 48 |
| frb59-26-5 | 57 | 56 | 58 | 53 |

## Coloring at five seconds

The new solver combines color classes from promising assignments and searches vertices on conflicting edges.
Its largest improvement came on DSJC1000.9.
HybridEA still used one fewer color on DSJC1000.1.

| Graph | ColorBee | Previous | HybridEA | AHEAD hits at current target |
|---|---:|---:|---:|---:|
| DSJC125.9 | 44 | 44 | 44 | 3/3 |
| DSJC1000.1 | 22 | 22 | 21 | 3/3 |
| DSJC1000.9 | 234 | 237 | 250 | 2/3 |
| flat300_20_0 | 20 | 20 | 20 | 3/3 |
| le450_25a | 25 | 25 | 25 | 3/3 |
| queen15_15 | 16 | 16 | 17 | 1/3 |
| DSJR500.1c | 86 | 86 | 88 | 0/3 |
| wap05a | 50 | 50 | 50 | 3/3 |

[AHEAD](https://github.com/Cyril-Grelier/gcp_ahead/tree/04da9dd489f6e8e76fa3504d105c137bdf9ea323) takes a fixed number of colors in its memetic mode.
We supplied the current solver's five-second median for each graph and used the upstream `ahead_deleter.json` configuration with one OpenMP thread.
AHEAD returned valid colorings in [18 of 24 attempts](ahead.csv).
All successful calls finished in under four seconds.
The six unsuccessful calls took up to 6.32 seconds with AHEAD's five-second setting and wrapper overhead.
These results measure target attainment separately because this experiment gives AHEAD the target in advance and stops at the first feasible coloring.

## Method and limits

We ran one worker per logical CPU on CPUs 0, 2, 4, 6, 8, 10, 18, and 19 of an Intel Core i7-13700.
The same graph used the same CPU across solvers.
We ran the previous versions and the original baselines together, then ran the new versions and [StableSolver](https://github.com/fontanf/stablesolver/tree/27153f1424eed8809cd226de9fb135905cbfcfc1) in separate batches.
The timers include input reading and exclude normalization and complementation.
The largest measured process durations were 1.009 and 5.051 seconds for the two optimization budgets.
We checked NuMVC independent sets against the original clique graphs and converted StableSolver's zero-based vertex IDs to one-based IDs.
The [offline checker](../solvers/check_trials.py) verifies all 354 returned solutions, graph hashes, and trial counts.

The graphs are new to this comparison, but some families also appeared in the [first evaluation](heuristics.md).
These small samples and short budgets leave long-run performance and performance on other families open.
The [solver guide](../solvers/README.md) gives build and run commands.
