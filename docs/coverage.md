# Feasible solutions for four minimization problems

The [baseline table](../catalog/baselines.json) contains 769 checked upper bounds on 442 inputs.
The [compressed JSON archive](../catalog/baseline-witnesses.json.gz) contains the corresponding assignments.
These are results of deterministic greedy algorithms.
We keep them separate from the [cited results](../catalog/results.csv) because a baseline can be much worse than the best published solution.

For bandwidth coloring on GEOM20, the largest color label is 25 even though only 10 distinct labels occur.
The bandwidth objective counts the full palette, including gaps.
You can inspect its assignment in Python.

```python
import gzip
import json
from pathlib import Path

key = "color-bandwidth-multicoloring-geom-geom20-col"
problem = "bandwidth-coloring"
values = json.loads(Path("catalog/baselines.json").read_text())
with gzip.open("catalog/baseline-witnesses.json.gz", "rt") as stream:
    assignment = json.load(stream)[key][problem]
print(values[key][problem]["value"], assignment)
```

Each entry identifies the original input by its SHA-256 digest.
Vertex IDs and colors start at one.
A coloring array lists the colors in vertex order, so element zero corresponds to vertex one.

| Problem | Inputs | Assignment and verification |
|---|---:|---|
| Dominating set | 100 | Every vertex appears in the selected list or has a neighbor in it. |
| Bandwidth coloring | 327 | Adjacent colors differ by at least the edge weight, which defaults to one. |
| Multicoloring | 327 | Each vertex receives its requested number of distinct colors, and neighboring sets are disjoint. |
| Fixed-set coloring | 15 | Every edge has differently colored endpoints, and each preassigned color stays fixed. |

For dominating set, we visit vertices in increasing degree order.
For each uncovered vertex, we select a vertex of maximum degree in its closed neighborhood.
For coloring, we visit vertices in decreasing degree order and choose the smallest available colors after loading any fixed colors.

We interpret [bandwidth coloring and multicoloring](../graphcoloring.org) separately.
Bandwidth coloring assigns one color per vertex and ignores node demands.
Multicoloring ignores edge weights.
We ignore GEOM diagonal records for both objectives.

We exclude the WAP family pending reconciliation of vertex numbering across variants, the two Homer inputs with loops, and four inputs with edge count discrepancies.
The fixed-set baselines cover the optimization variants only.
The decision variants require a solution within a prescribed palette, e.g., five colors for the order-five instance.

## Reproduce the results

From the repository root, run the following commands to check saved witnesses and then regenerate them.

```sh
python3 scripts/baselines.py --check --download
python3 scripts/baselines.py
```

The first command fetches missing [PACE 2025](https://pacechallenge.org/2025/ds/) inputs and checks their hashes.
Omit `--download` to use an existing cache offline.
The checker reads explicit assignments and recomputes feasibility and cost without running the heuristic.

## Related collections

The following links point to upstream data and problem descriptions.
We leave the files with their maintainers and exclude them from NPBench instance counts.

| Problem | Upstream collection |
|---|---|
| Maximum weighted clique | [McCreesh et al., CP 2017 instances](https://github.com/jamestrimble/max-weight-clique-instances) |
| Set cover | [OR-Library set covering](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/scpinfo.html) |
| Steiner tree | [SteinLib graph instances and variants](https://steinlib.zib.de/steinlib.php) |
| Graph partitioning | [Walshaw partition archive](https://chriswalshaw.co.uk/partition/index.html) |
| Feedback vertex set | [PACE 2016 track B](https://pacechallenge.org/2016/feedback-vertex-set/) |
| Treewidth | [PACE 2016 track A](https://pacechallenge.org/2016/treewidth/) |
| Bin packing | [OR-Library one-dimensional instances](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/binpackinfo.html) |
| Facility location | [OR-Library capacitated warehouse location](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/capinfo.html) |
| Job-shop scheduling | [OR-Library job shop](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/jobshopinfo.html) |
| Quadratic assignment | [QAPLIB instances and solutions](https://coral.ise.lehigh.edu/data-sets/qaplib/qaplib-problem-instances-and-solutions/) |
| SAT | [SAT Competition 2024 benchmarks](https://zenodo.org/records/13379892) |
| MaxSAT | [MaxSAT Evaluation 2024](https://maxsat-evaluations.github.io/2024/) |
| Mixed-integer programming | [MIPLIB 2017 benchmark set](https://miplib.zib.de/set_benchmark.html) |

You can also reuse a vertex-weighted clique instance for maximum weighted independent set by complementing the simple graph and preserving vertex weights.
The remaining vertices form a minimum weighted vertex cover of the complement when the independent set has maximum weight.
