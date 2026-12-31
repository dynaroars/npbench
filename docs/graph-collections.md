# Graph collections

## BHOSLIB

NPBench generates 40 DIMACS binaries from the archived independent-set graphs in `instances/vertex_cover/benchmarks/`.
These graphs cover eight parameter pairs from `frb30-15` through `frb59-26`, each with five instances.
They complement the existing `frb100-40.clq`.
For the 40 binaries, [Ke Xu](https://rb-bench.github.io/benchmarks/hidden-opt-graph.html) reports equal maximum clique sizes and chromatic numbers.
The catalog marks these values as `author-reported-optimum`.
For example, `frb30-15-1` has 450 vertices, 83,198 edges, and a target of 30 for each problem.

Run `python3 scripts/bhoslib.py --check` to reconstruct every binary in memory and check it against the hosted file.
Run without `--check` to regenerate them.
To repeat the edge-by-edge comparison with Xu's eight original clique archives, download the `*-clq.tar.gz` files from his page into one directory and pass `--check --archives DIRECTORY`.

## DIMACS

[The certificate audit](../catalog/clique-witnesses.json) records the 26 verified clique witnesses and the failed `san2.sol` check.
Each verified certificate establishes a lower bound after adding one to its vertex IDs.
Run `python3 scripts/clique_witnesses.py --check` to repeat the checks.
The parser also recovers the first matrix byte from the declared preamble of 11 Insertions coloring files.
The regression tests compare all decoded edges with the corresponding ASCII graphs.

## On-demand datasets

The following commands download the [SNAP graphs](https://snap.stanford.edu/data/) and [CG:SHOP 2022 instances](https://cgshop.ibr.cs.tu-bs.de/competition/cg-shop-2022/) into the ignored build directory.
The downloaders check the archive hashes.

```sh
python3 scripts/sparse_graphs.py all
python3 scripts/cgshop2022.py fetch build/cgshop.zip
python3 scripts/cgshop2022.py list build/cgshop.zip
python3 scripts/cgshop2022.py convert build/cgshop.zip build/cgshop --id reecn3382
```

SNAP conversion merges reciprocal arcs, removes loops, and renumbers the observed vertices from one.
The five graphs range from 5,242 vertices in ca-GrQc to 281,903 in web-Stanford.
The CG:SHOP archive contains 225 geometric instances.
Each segment becomes one vertex and two segments conflict if they intersect beyond a shared endpoint.
Conversion tests pairs of segments and skips inputs above 5,000 segments by default.
Use `--max-edges` to adjust this limit.
The example produces 3,382 vertices and 1,366,668 edges.
