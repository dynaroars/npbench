# Graph properties, witnesses and data splits

Use [graph-resources.json](../catalog/graph-resources.json) to select simple DIMACS graphs for clique, coloring, independent set and vertex cover experiments.
Each entry uses the instance ID from [the catalog](../catalog/instances.json).
The generator skips inputs without a normalized labeled graph identity.

```python
import npbench

key = "dimacs-color-coloring-myciel3-myciel3-col"
graph = npbench.resources(key)
print(graph["degeneracy"], graph["split"], graph["same"])
solution = npbench.solution(key, "graph-coloring")
for vertex, color in enumerate(solution["assignment"], 1):
    print(f"{vertex}:{color}")
```

## Selecting graphs

We count each undirected edge once and include isolated vertices in the vertex and component counts.
Density is the fraction of possible edges present, rounded to nine decimal places.
Degeneracy is the largest minimum degree of any nonempty subgraph.
We compute it by repeatedly removing a vertex of minimum remaining degree, keeping degree counts at least as high as the current core number.
The field `greedy_colors` counts the colors used by first-fit coloring in decreasing degree order, breaking ties by increasing vertex ID.

The `same` field lists other instances with identical labeled graphs.
The `complements` field lists instances on the same numbered vertices with every adjacency reversed between distinct vertices.
We match complements by comparing hashes of the strict upper triangle of each adjacency matrix against hashes of the corresponding inverted bits.

## Using assignments

The `witnesses` field maps each supported objective to a feasible assignment, its objective value and its source.
For a coloring, array position zero gives the color of vertex one, and color labels can start at zero.
For the other objectives, the array lists one-based vertex IDs.
These assignments establish feasibility only.
Consult [the results guide](results.md) for sourced bounds and optimality claims.

For clique and coloring, we keep the best feasible value among the local clique certificates, the runs used in the [trial comparisons](../reports/comparisons.csv) and a deterministic greedy baseline.
The generator checks clique pairs and every coloring class against the graph.
The greedy clique scan visits vertices in decreasing degree order, accepting each vertex adjacent to all earlier selections.
For an independent set, we use increasing degree order and accept vertices with no edges to earlier selections.
We also consider a checked clique of the labeled complement, which yields an independent set on the original graph.
The remaining vertices form a vertex cover.

## Holding out families

Choose one instance per `identity` and objective to avoid counting duplicate encodings.
Use `split` to select training, validation or test graphs.
We group equal identities, labeled complements and families transitively before assigning splits.
We lowercase each catalog family name and remove digits and periods so that, e.g., `DSJC250` and `DSJC500` stay together.

For each group we take the first eight hexadecimal digits of its lexicographically smallest graph identity modulo 100.
Buckets 0–69 select `train`, 70–84 select `validation` and 85–99 select `test`.
The proportions apply to the bucket ranges and actual graph counts depend on group sizes.
This procedure cannot detect all vertex relabelings or related generators under unrelated names.
Keep witnesses and target values out of the model inputs and record the catalog commit since adding instances can merge groups.

After rebuilding graph identities, instances and trial comparisons, run `python3 scripts/graph_resources.py` to refresh the file.
Run `python3 scripts/graph_resources.py --check` to verify it against the local inputs.
