# When does it help to choose a clique solver by graph?

Current CliqueFox matched the best median clique size on all 12 evaluation graphs at one second.
The archived comparison gave a different answer.

## Selecting a solver

I fit a decision tree with at most one split on the 16 development graphs.
The candidate features were vertex count, edge density, and the coefficient of variation of vertex degrees.
Each leaf needed at least four graphs.
I maximized the sum of per-graph median clique sizes, preferring a constant choice on ties.
The table gives that sum on the 12 evaluation graphs.
The last column chooses the best median separately for each evaluation graph after seeing the results.

| Experiment | Best fixed choice on development graphs | Fixed | Tree | Best in hindsight |
|---|---|---:|---:|---:|
| Archived Clique and NuMVC, 1 s | Clique | 502 | 506 | 506 |
| Current CliqueFox auto and NuMVC, 1 s | CliqueFox | 506 | 506 | 506 |
| Four CliqueFox modes, 0.25 s | Independent | 504 | 504 | 504 |

The [archive](clique-trials.csv) used five seeds.
The tree chose Clique through 425 vertices and NuMVC above that size.
It retained Clique's eight-vertex advantage on brock400_4 and gained one vertex each on C1000.9 and frb35-17-2 and two on frb56-25-3.
In the new single-worker runs, CliqueFox tied NuMVC on those three graphs and eight others and won 33 to 25 on brock400_4.
The new runs used three seeds, so these differences cannot be attributed to a code change alone.

The four-worker comparison included independent, cooperative, adaptive, and auto modes.
Only frb56-25-3 separated their evaluation medians.
Cooperative reached 52 and the others reached 53.
The new trees both selected a constant.
The split holds out graphs, but some graph families occur in both sets.
A larger suite with more disagreements between solvers would give a stronger test.

## Worker behavior

I ran three seed groups per configuration and compared one worker with four at equal nominal worker-seconds.
The table shows medians.
Actual CPU use can differ because the budget includes reading the graph.

| Graph | Seconds for four workers | One independent | Four independent | Cooperative | Adaptive | Auto |
|---|---:|---:|---:|---:|---:|---:|
| brock400_2 | 0.25 | 29 | 29 | 29 | 29 | 29 |
| frb59-26-3 | 1 | 57 | 57 | 57 | 57 | 57 |
| frb100-40 | 3 | 94 | 91 | 92 | 93 | 91 |

On brock400_2 every configuration reached 29 twice in three trials.
On frb59-26-3 every trial reached 57.
The median time to 57 was 0.71 s for cooperative workers and 1.49 s for one worker.
On frb100-40 only the single worker reached 94, twice in three trials.
Cooperative workers returned identical cliques in each trial, with 11 to 16 imports per run.
Independent workers had mean pairwise Jaccard similarities of 0.011 to 0.016.
Final incumbents measure overlap in the stored solutions, which cannot tell us whether workers explored the same states.

Two additional 60-second auto runs on frb100-40 reached 94 after 8.23 and 10.79 seconds.
Seed 1 reached 95 after 53.45 seconds and seed 5 finished at 94.
In each run three workers ended with the same clique and the fourth kept a different one.
These short runs cannot establish how often a 30-minute search stalls.

## Reproduction

Build CliqueFox and the NPBench NuMVC baseline as described in the [solver guide](../solvers/README.md).
Run these commands from the NPBench root.

```sh
mkdir -p build/portfolio
for group in dev eval study paired; do
    python3 solvers/portfolio.py "$group" > "build/portfolio/$group.jsonl"
done
python3 solvers/portfolio.py summarize build/portfolio
for seed in 1 5; do
    build/cliquefox build/graphs/frb100-40.dimacs 60 "$seed" --threads 4 --mode auto --diagnostics
done
```

The new trials used seeds 1, 5, and 9.
The summary checks every final witness against the original graph and reports time to the largest observed clique per diagnostic graph.
A missing time means the trial missed that target.
The reported runs used CPUs 8,10,12,14 for both mode splits and 0,2,4,6 for the worker study.
The two minute runs used CPUs 16–19 and 20–23.
The paired comparison assigned each graph to one of eight physical cores and ran the two solvers sequentially there.
The commands above run the groups serially without CPU pinning.
Timing and scores can vary.

## Follow-up

The [larger comparison](followup.md) tests the 425-vertex rule on 93 additional graphs and measures overlap during the search.
