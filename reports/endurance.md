# Longer searches with CliqueFox and ColorBee

On the two 30-minute graphs, CliqueFox gained one vertex after the first minute and ColorBee saved three colors.
NuMVC still found two more vertices, and HybridEA used five fewer colors.
At five minutes our solvers beat the external programs on two different graphs, where the earlier versions also achieved the same results.

## Progress over 30 minutes

We recorded the best complete solution each time a worker improved the score.
Each column below samples the same run at a later time.
The external column shows the best of two separate processes at the full deadline.

| Graph | 30 s | 1 min | 5 min | 10 min | 15 min | 30 min | External at 30 min |
|:--|--:|--:|--:|--:|--:|--:|--:|
| frb100-40 | 94 | 94 | 95 | 95 | 95 | 95 | 97 |
| DSJC1000.9 | 233 | 232 | 232 | 232 | 230 | 229 | 224 |

CliqueFox found 94 vertices after 8.70 seconds and 95 after 266.16 seconds.
ColorBee reached 232 colors after 44.48 seconds and then spent more than ten minutes at that score.
It reached 231 after 684.52 seconds, 230 after 800.73 seconds, and 229 after 1,768.11 seconds, with 32 seconds left.
A rule that stopped after one minute without progress would have missed the later improvements on both graphs.
NuMVC found cliques of size 96 and 97, and HybridEA used 225 and 224 colors.

## One and five minutes

At one minute on DSJC1000.5, ColorBee used 89, 90, and 89 colors across three seed groups.
The previous version used 90, 90, and 89, and HybridEA used 89, 90, and 90.
In the first group ColorBee reached 89 after 58.84 seconds.
All three clique solvers had the same median on frb59-26-3.
Both versions of CliqueFox found 59 once and 58 twice, while NuMVC found 58 in all three groups.

| Graph | Goal | Budget | Current | Previous | External |
|:--|:--|--:|--:|--:|--:|
| frb59-26-3 | Larger clique | 60 s | 58 | 58 | 58 |
| DSJC1000.5 | Fewer colors | 60 s | 89 | 90 | 90 |
| C2000.9 | Larger clique | 300 s | 79 | 79 | 78 |
| wap04a | Fewer colors | 300 s | 44 | 44 | 45 |

The one-minute rows report medians and the five-minute rows report a single seed group.
At five minutes both versions beat the external solvers by one on each graph.
The new CliqueFox first found 79 vertices after 13.90 seconds, and ColorBee first used 44 colors after 0.073 seconds.
Neither improved again before the five-minute deadline.

### Repeating the earlier comparison

We [repeated](endurance/revisit.csv) the [four-graph test](adaptive.md#longer-searches-on-four-additional-graphs) at 60 seconds using base seed 1 and four workers.
The automatic and fixed modes tied on all four graphs.
CliqueFox found 13 vertices on sanr400_0.5 and 58 on frb59-26-2.
ColorBee used 40 colors on qg.order40 and 45 on wap03a.
HybridEA used 46 colors on wap03a, and the external solvers tied our results elsewhere.
The previous automatic ColorBee had used 46 colors on wap03a.
The repeat used two CPU groups instead of four, so the one-color difference across experiments could also reflect scheduling or core type.

## How we measured solution quality

CliqueFox maximizes clique size and ColorBee minimizes the number of colors.
We ran both versions of each native solver in `--mode auto`.
The previous version selected its search strategy from the graph alone.
The current version also uses the requested time budget and logs each improvement with a complete solution.
The [solver guide](../solvers/README.md#automatic-selection-and-longer-runs) describes the changes and the [commands](../solvers/README.md#compare-parallel-solvers) reproduce the runs.

For each graph and seed group we compared one multithreaded solver with the best of the same number of simultaneous single-threaded runs of NuMVC or HybridEA.
We assigned the same consecutive seeds to each side, e.g., seeds 5 through 8 for the second one-minute trial.
Every solver had to read its graph within its wall-clock budget.
We normalized the graphs, constructed the complements for NuMVC, and checked the solutions outside the timer.
NuMVC returned an independent set in the complement, which we checked as a clique in the original graph.
We used HybridEA's last complete coloring at the deadline.

| Budget | Workers | Base seeds | Trial records |
|:--|--:|:--|:--|
| 60 s | 4 | 1, 5, 9 | [Current](endurance/minute-auto.jsonl), [previous](endurance/minute-previous.jsonl), [external](endurance/minute-external.jsonl) |
| 300 s | 4 | 1 | [Current](endurance/five-auto.jsonl), [previous](endurance/five-previous.jsonl), [external](endurance/five-external.jsonl) |
| 1,800 s | 2 | 1 | [Current](endurance/thirty-auto.jsonl), [external](endurance/thirty-external.jsonl) |

We used GCC 16.2.1 with `-O3 -march=native -std=c++17 -pthread` for CliqueFox and ColorBee on an Intel Core i7-13700 running Linux.
For one and five minutes, each variant used CPUs 0, 2, 4, 6 for clique and 8, 10, 12, 14 for coloring.
We ran variants in separate batches.
The 30-minute runs overlapped on different efficiency cores.
NuMVC used CPUs 16 and 17, CliqueFox 18 and 19, HybridEA 20 and 21, and ColorBee 22 and 23.
The trial records include the normalized input hash, CPU assignment, seed, elapsed time, and solution.
The repeat used CPUs 0, 2, 4, 6 for sanr400_0.5 and qg.order40 and CPUs 8, 10, 12, 14 for frb59-26-2 and wap03a.

The [offline checker](../solvers/endurance.py) verifies the final results and each logged improvement against the corresponding graph.
The three budgets produced 54 process results and 494 progress records, including the last improvement of each traced run.
The four-graph repeat added 24 process results.
It checks that each history improves strictly, that timestamps never decrease, and that the last solution matches the final answer.
The previous binaries are specific to the development machine and remain outside version control.

The experiments used different graphs at different budgets.
Some graphs also appeared in earlier comparisons.
We chose the 30-second cutoff for switching strategies before the comparisons.
We have yet to test which cutoff works best.
The five- and 30-minute results each use one seed group per graph, so they give limited evidence about performance on other graphs or seeds.
