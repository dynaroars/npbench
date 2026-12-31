# CPU scaling for CliqueFox and ColorBee

At a 0.5 s deadline, eight cooperative CliqueFox workers found larger median cliques than one worker on all three graphs.
Eight independent ColorBee workers used fewer colors than one worker on all three graphs.
No configuration with 16 or 24 workers improved on these six medians.

The [solver commands](../solvers/README.md#parallel-search) default to one worker.
For short deadlines, try `--threads 8` with either solver.
CliqueFox defaults to cooperative search and ColorBee to independent search when using multiple workers.
Four independent workers matched all three CliqueFox medians at about half the CPU cost.

## Solution quality

Each entry gives the median over three seeds.
For two or more workers, the left number gives the independent result and the right number gives the cooperative result.
All columns use 0.5 s except the last, which gives one worker 4 s to approximate the CPU cost of eight workers.

### CliqueFox (larger cliques are better)

| Graph | 1 | 2 | 4 | 8 | 16 | 24 | 1 at 4 s |
|---|---:|---:|---:|---:|---:|---:|---:|
| brock400_1 | 25 | 25 / 27 | 27 / 27 | 27 / 27 | 27 / 25 | 27 / 27 | 25 |
| frb50-23-4 | 49 | 49 / 49 | 50 / 50 | 49 / 50 | 50 / 50 | 50 / 49 | 50 |
| frb59-26-5 | 56 | 56 / 56 | 57 / 56 | 57 / 57 | 57 / 56 | 56 / 56 | 57 |

On brock400_1, eight cooperative workers found a clique of size 27 in two of three trials.
One worker found 25 twice and 27 once in the 4 s trials.
On the two BHOSLIB instances, the longer single search matched the median from eight cooperative workers.

### ColorBee (fewer colors are better)

| Graph | 1 | 2 | 4 | 8 | 16 | 24 | 1 at 4 s |
|---|---:|---:|---:|---:|---:|---:|---:|
| DSJC1000.9 | 241 | 240 / 242 | 240 / 240 | 239 / 240 | 239 / 241 | 242 / 242 | 233 |
| queen15_15 | 17 | 17 / 17 | 16 / 16 | 16 / 16 | 16 / 16 | 16 / 16 | 16 |
| DSJR500.1c | 87 | 86 / 86 | 86 / 86 | 86 / 86 | 86 / 86 | 86 / 86 | 86 |

On DSJC1000.9, eight independent workers used 239 colors in all three trials.
A single 4 s search saved another six colors at the median.
If the CPU budget matters more than latency on that graph, give each search more time.

## Cost and method

Each timing is the median over 18 runs per configuration.
Wall time includes process startup, graph input, search, and output.
CPU time sums user and system time across the solver's threads.

| Workers | Budget (s) | Independent wall (s) | Cooperative wall (s) | Independent CPU (s) | Cooperative CPU (s) |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.5 | 0.502 | | 0.50 | |
| 2 | 0.5 | 0.502 | 0.502 | 0.98 | 0.98 |
| 4 | 0.5 | 0.502 | 0.502 | 1.94 | 1.95 |
| 8 | 0.5 | 0.502 | 0.503 | 3.87 | 3.89 |
| 16 | 0.5 | 0.504 | 0.504 | 7.69 | 7.69 |
| 24 | 0.5 | 0.504 | 0.504 | 11.31 | 11.54 |
| 1 | 4 | 4.002 | | 4.00 | |

We used GCC 16.2.1 with `-O3 -march=native` on an Intel Core i7-13700 with 16 cores and 24 hardware threads.
Linux scheduled the workers without CPU pinning.
The [runner](../solvers/scaling.py) shuffled configurations within each graph and base seed (1, 25, 49) and timed one solver process at a time.
Worker *i* started with the base seed plus *i*, starting at zero.
Independent workers competed at the end, while cooperative workers could adopt better solutions during search.

The [216 trials](scaling.csv) include the normalized graph hashes, seeds, solution exchanges, timings, and full solutions.
Run `python3 solvers/scaling.py --check reports/scaling.csv` to verify each clique or coloring against its graph and recompute the medians.
We also checked the previous single-threaded binaries at 0.5 s on the same seeds.
The new single-worker medians matched five previous medians and improved from 48 to 49 on frb50-23-4.

This pilot reuses six graphs from the [external solver comparison](challenge.md).
Three seeds on one machine provide limited evidence for choosing defaults.
We measured quality at a deadline, so these data cannot establish speedup to a fixed target or rank the parallel versions against external solvers.
