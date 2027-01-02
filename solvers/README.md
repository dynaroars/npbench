# CliqueFox and ColorBee

CliqueFox searches for a maximum clique.
ColorBee searches for a proper vertex coloring with as few colors as possible.

Each executable reads a simple undirected graph in ASCII DIMACS format (`p edge N M`, followed by one `e u v` per edge).
Supply the graph path and a wall-clock budget in seconds.
The seed and thread count both default to one.
Both solvers return a feasible solution.
CliqueFox reports `"status":"optimal"` when it proves a matching upper bound and prints the reason as `proven=<reason>` on standard error.
Other CliqueFox answers and all ColorBee answers report `"status":"heuristic"`.
The benchmark checks feasibility and compares objective values regardless of status.
For a separate run with bounded branch and bound, add `--exact` to the CliqueFox command.
Worker zero switches to exact search after spending half its remaining time on the heuristic.
The other workers continue the heuristic search.
If the deadline expires without a proof, the solver retains the best feasible clique and reports `heuristic`.
The benchmark leaves this option off by default.

Build CliqueFox with Cargo and a Rust 2024 compiler and ColorBee with a C++17 compiler.
Clone [CliqueFox](https://github.com/dynaroars/cliquefox) and [coloring](https://github.com/dynaroars/coloring) alongside npbench.
Set `CLIQUEFOX_DIR` to the absolute path of the directory containing `Cargo.toml` if the checkout is elsewhere.
Run these commands from the npbench repository root.

```sh
make -C solvers
python3 solvers/benchmark.py --prepare-only --split dev
build/cliquefox build/graphs/brock400_2.dimacs --time 300 --seed 42 --threads 4 --mode auto
build/colorbee build/graphs/DSJC500.5.dimacs --time 300 --seed 42 --threads 4 --mode auto
```

The positional syntax still works, e.g., `build/cliquefox graph.dimacs 1 42`.
The earlier commands `build/clique` and `build/coloring` remain available as aliases.
New benchmark CSVs use `cliquefox` and `colorbee` in the solver column.
The problem IDs and archived trial data retain `clique` and `coloring`.

To use other archived graphs, find the unique catalog ID with `./bin/npbench search NAME` and export it with `./bin/npbench convert ID --to dimacs --out build/input.dimacs`.

- **CliqueFox** maximizes `value` and returns the 1-based vertex IDs in `vertices`.
  It uses bitset intersections on dense graphs and can peel low-degree vertices from large sparse graphs before searching the remaining core.
  It swaps vertices, replaces one vertex with two when possible, and penalizes frequently chosen vertices across restarts.
  On eligible inputs up to 4,096 vertices, workers can repair a candidate one vertex larger than the best clique.
  It increases weights on persistent conflicts and keeps the last valid clique until all conflicts disappear.
- **ColorBee** minimizes `value` and returns `colors` in vertex order starting at vertex 1.
  It uses randomized DSATUR starts, removes a color class, and applies tabu search to repair the resulting conflicts.
  It tracks vertices on conflicting edges and periodically combines large color classes from two promising assignments.
  A failed repair leaves the last valid coloring intact.

Both use quadratic storage in the worst case and target small to medium graphs.
Avoid running them on the largest SNAP inputs without checking memory requirements.

## Parallel search

Both programs read the graph once, then launch up to `--threads N` workers on it, including the calling thread.
The limit is the number of hardware threads reported by the system.
All workers share the deadline, including input time.
Worker *i* starts with the supplied seed plus *i*, counting from zero.
A time limit and the order of thread execution both affect reproducibility.

- `--mode independent` (ColorBee's default) lets each worker finish its own search and selects the best feasible solution.
- `--mode cooperative` lets workers adopt a better feasible solution during the search.
  CliqueFox uses incoming cliques for restarts and keeps its own conflict weights when it switches cliques during repair.
  ColorBee restarts with the smaller palette and clears the old population and tabu state.
- `--mode adaptive` gives workers different search strategies.
  Worker zero publishes improvements and always keeps its own solution.
  After each improvement, worker *i* skips the next *2i* opportunities to adopt a better solution from another worker.
- `--mode fresh` (CliqueFox only) grows a new clique from a single vertex at every restart.
- `--mode auto` (CliqueFox's default) chooses a strategy after reading the graph.
  Standard error reports the plan, unique edge count, density, and analysis time in microseconds.

The JSON on standard output retains the single-worker format.
With multiple workers, standard error reports the worker count and the number of times a worker adopted an improved solution.
Memory use increases with the worker count because each worker keeps its own state, including conflict tables.

### Choose a search strategy

Use four workers to try all four adaptive roles.
Additional workers repeat the roles with different seeds and delays.
Outside structural searches, automatic CliqueFox reserves the last worker for fresh starts when at least two workers search.
ColorBee keeps two workers on tabu search, lets one remove several small color classes at once and halve the number after failed repairs, and lets one work with a partial coloring.
The last worker inserts uncolored vertices and temporarily removes neighbors of the same color.
Only complete, feasible solutions enter the shared pool.

### Automatic selection and longer runs

CliqueFox checks for partitions and triangle patterns before choosing between local search and conflict repair.
See the [CliqueFox README](https://github.com/dynaroars/cliquefox) for the search plans.
The archived timing studies used the earlier C++ implementation.

For budgets below 30 seconds, automatic ColorBee uses adaptive search on graphs with at least 1,000 vertices or with density below 0.1 and degree variation below 0.5.
It uses independent search otherwise.
With one worker on a large graph, automatic ColorBee starts with two DSATUR passes and tries removing several colors.

At 30 seconds or more, ColorBee runs independent searches and tries removing one color at a time.
With multiple workers, one in four keeps the original tabu search.
The others try Kempe interchanges before accepting conflicts.
If only one neighbor blocks a color, the worker tries swapping two colors throughout that neighbor's connected component in the two-color subgraph.
A swap must free the color for the displaced vertex and preserve the partial coloring.
Each attempt considers up to 12 colors and components of at most 64 vertices.
A single worker uses the interchange strategy.

The 30-second cutoff is an experimental choice.
We kept automatic selection optional because it tied the fixed modes on all four graphs in the [one-minute repeat](../reports/endurance.md#repeating-the-earlier-comparison).
The explicit independent, cooperative, and adaptive modes retain their schedules at every budget.

### Record improvements

Add `--trace` to log a JSON object on standard error whenever a worker improves the best known solution.
Each record gives `elapsed_s` since the start of input, `value`, and the full `witness`.
The witness lists one-based vertex IDs for a clique or a color per vertex in vertex order.
Independent workers can publish improvements for logging without adopting another worker's solution.
Standard output still contains just the final answer.

```sh
build/colorbee build/graphs/DSJC500.5.dimacs --time 300 --threads 4 --mode auto --trace \
  > build/answer.json 2> build/search.log
grep '^{' build/search.log > build/improvements.jsonl
```

The log also contains non-JSON lines describing the plan and worker activity.
After an interrupted run, use the last complete JSON record as the best solution observed so far.

### Measure parallel performance

In our [scaling experiment](../reports/scaling.md), we timed one solver process at a time on Linux.
The `--cpus` option of `benchmark.py` and `challenge.py` runs different instances concurrently and leaves each solver single-threaded.
To measure one graph with multiple workers, use the commands below.
Choose thread counts that fit the machine.
The offline check can run on a smaller machine.

```sh
python3 solvers/scaling.py --out build/scaling.csv
python3 solvers/scaling.py --check build/scaling.csv
python3 solvers/scaling.py --check reports/scaling.csv
```

We used three seeds and a half-second deadline at 1, 2, 4, 8, 16, and 24 threads, which are the runner's defaults.
Pass `--adaptive` to both the runner and checker to include adaptive search.
Including eight workers adds a single-worker run with eight times the wall budget to approximate the same CPU budget.
For a longer run, pass the same options to the experiment and checker, e.g., `--seconds 10 --threads 1 4 8 --seeds 30`.

## Compare parallel solvers

We gave each solver 60, 300, or 1,800 seconds in the [longer comparisons](../reports/endurance.md).
The runner assigns one CPU group to the clique graph and another to the coloring graph.
For our external comparison we ran one NuMVC or HybridEA process per worker and kept the best score per seed group.
To reproduce the current and external results on Linux, run the two variants separately.

```sh
make -C solvers all baselines
for variant in external auto; do
  python3 solvers/endurance.py minute "$variant" --cpus 0 2 4 6 8 10 12 14
  python3 solvers/endurance.py five "$variant" --cpus 0 2 4 6 8 10 12 14
  python3 solvers/endurance.py thirty "$variant" --cpus 16 17 20 21
done
python3 solvers/adaptive.py --suite quality --seconds 60 --seeds 1 --cpus 0 2 4 6 8 10 12 14 --out build/endurance/revisit.csv
```

Choose available CPU IDs on your machine.
For the 30-minute comparison, we ran the variants concurrently on separate cores.
We used `--cpus 16 17 20 21` for the external solvers and `--cpus 18 19 22 23` for our programs.
The optional `previous` variant expects the local pre-change binaries in `build/pre-budget/`.
The runner writes one file per suite and variant in `build/endurance/` and saves progress logs under `build/`.
These commands independently verify the archived results and intermediate solutions without running any solver.

```sh
python3 solvers/endurance.py minute --check reports/endurance --previous
python3 solvers/endurance.py five --check reports/endurance --previous
python3 solvers/endurance.py thirty --check reports/endurance
python3 solvers/adaptive.py --suite quality --seconds 60 --seeds 1 --check reports/endurance/revisit.csv
```

### Short comparisons

In the [four-worker evaluation](../reports/adaptive.md) we compared each solver with four concurrent runs of NuMVC or HybridEA.
Without an explicit CPU list, the runner uses the first four available logical CPUs on Linux.
Supply `--cpus 0 2 4 6 8 10 12 14 16 17 18 19 20 21 22 23` on the original host to run four groups of four.

```sh
make -C solvers all baselines
python3 solvers/adaptive.py --out build/adaptive.csv
python3 solvers/adaptive.py --suite quality --seconds 60 --seeds 1 --out build/quality-60.csv
python3 solvers/adaptive.py --suite diagnostic --cpus 20 21 22 23 --out build/diagnostic.csv
```

In the original 32-graph experiment we also used `--previous` to compare with local binaries saved under `build/pre-adaptive/`.
The binaries are machine-specific and excluded from version control.
These offline checks require only Python and the archive.

```sh
python3 solvers/adaptive.py --previous --check reports/adaptive.csv
python3 solvers/adaptive.py --suite diagnostic --check reports/diagnostic.csv
python3 solvers/adaptive.py --suite quality --seconds 1 --seeds 1 --check reports/quality-1.csv
python3 solvers/adaptive.py --suite quality --seconds 60 --seeds 1 --check reports/quality-60.csv
```

## Compare single-threaded solvers

We used three seeds and two time limits on 16 graphs in our [single-threaded evaluation](../reports/challenge.md).
The following commands require Git, CMake, a C++ compiler, and network access for the external solvers.
The AHEAD build also downloads CPU libtorch.

```sh
make -C solvers all baselines
python3 solvers/build_clique_baseline.py
python3 solvers/challenge.py --problem clique --variants new base extra --out build/clique-comparison.csv
python3 solvers/challenge.py --problem coloring --variants new base --out build/coloring-comparison.csv
python3 solvers/build_color_baseline.py build
python3 solvers/fixed_targets.py
```

We ran eight workers on Linux with `--cpus 0 2 4 6 8 10 18 19`.
The fixed-target script takes its targets from the archived comparison unless you pass `--trials build/coloring-comparison.csv`.
The optional `old` variant expects the original local executable under `build/clique-v1` or `build/coloring-v1`.
Those binaries are machine-specific and excluded from version control.
Use `python3 solvers/check_trials.py` to recheck the archived single-threaded solutions offline.

## Run the original benchmark suite

```sh
make -C solvers baselines
python3 solvers/benchmark.py --problem clique --out build/clique.csv
python3 solvers/benchmark.py --problem coloring --out build/coloring.csv
python3 solvers/check_trials.py
```

The baseline builders download checksum-pinned source archives and compile them under `build/`.
The benchmark defaults to one worker, one second per run, and five seeds.
Use `--cpus 0,2,4,6,8,10,12,14` on Linux to reproduce the worker placement in the [original report](../reports/heuristics.md) on a machine with those logical CPUs.
Use `--split dev` for tuning.
The runner checks every solution before writing the CSV.
The final command separately checks the archived CSVs under `reports/` and prints their median scores without downloading any external solvers.
