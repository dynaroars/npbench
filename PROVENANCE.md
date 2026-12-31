# Provenance and licensing

This file summarizes what's currently known about where each collection
NPBench hosts originally came from, and its licensing status. **Unknown
means unknown — it is not treated as permissive.** See TODO.md §40.

NPBench's own code, catalog-building scripts, and website content are
under the MIT License (see `LICENSE`, at the repository root). That
license explicitly does **not** extend to the benchmark data files it
preserves — those retain whatever provenance/licensing status is recorded below,
independent of the code license.

| Collection (`catalog/collections.json` id) | Original source | Licensing status |
|---|---|---|
| `dimacs-ii-clique`, `dimacs-ii-clique-ftp-mirror` | Second DIMACS Implementation Challenge, 1992-93 (`archive.dimacs.rutgers.edu`) | No explicit license found on the archive; long-standing (30+ years) academic redistribution norm. Treated as UNKNOWN-but-conventionally-redistributed, not as public domain. |
| `dimacs-color-coloring` | Same DIMACS-II archive, plus COLOR02/03/04 redistribution (Michael Trick et al., now at `mat.tepper.cmu.edu`) | Same as above for the DIMACS-II subset. COLOR02/03/04 additions were contributed by many named researchers per-family; per-family attribution should be preserved rather than assuming one blanket license (see `reports/reconciliation-phase3.md` §4). |
| `color-fixed-set-coloring`, `color-bandwidth-multicoloring` | COLOR02/03/04 | Same COLOR02/03/04 caveat as above. |
| `color-additional-cliques` | ASCII-format redistribution of the same DIMACS-II clique instances hosted (in binary) under `dimacs-ii-clique` -- confirmed by reading each file's own header comments (e.g. `brock200_2.clq` credits Brockington & Culberson; `C2000.5.clq` credits M. Trick's `ggen`; `gen200_p0.9_44.clq` credits L. Sanchis), matching `clique.org`'s own note that these came via Mike Trick's COLOR02 clique page | Same status as `dimacs-ii-clique` -- same underlying data, different (ASCII) encoding, not a separate collection with its own licensing question. |
| `bhoslib-clique`, `bhoslib-mis` | [BHOSLIB / FRB (Ke Xu et al.)](https://rb-bench.github.io/benchmarks/hidden-opt-graph.html), including [40 derived binary complements](docs/graph-collections.md) | No explicit license found; long-standing academic redistribution norm, corroborated by continued use/redistribution in solver papers through 2026. |
| `clique-complement-derived` | **NPBench's own derived content**, not a third-party collection. The directory's own `README` is dated and attributed: `070426: Muthu: Developed a file converter, which converts the test graph instances for the max clique problem into the complement graph...` (070426 = 2007-04-26). "Muthu" is Muthubharathi Periannan, whose MS thesis on this conversion (clique -> complement -> min vertex cover) is credited in `vertexcovering.org`, done under Thang Bui's supervision at Penn State Harrisburg. The converter itself (`fileconverter.cpp`) ships in the repo. Confirmed by the maintainer (2026-09-17): this was an incomplete/forgotten addition from that era, not an externally-sourced or mysterious collection. | The *derivation* (complementing a graph) is NPBench's/the maintainer's own work product, and can reasonably be licensed under NPBench's own MIT terms if desired. The underlying base graphs being complemented still carry the `dimacs-ii-clique` caveat above. |
| `random-graphs-legacy` | Unclear — not yet traced to a specific external source | UNKNOWN. Flagged for follow-up. |
| `coloring-unknown-provenance` | Unclear (directory name is literally `coloring/unknown`) | UNKNOWN by design — needs investigation before any licensing claim. |
| `dimacs-dfmax-benchmark` | DIMACS-II historical `dfmax` CPU-normalization benchmark | Same DIMACS-II caveat. |

## Resolved provenance questions

Phase 3 reconciliation (see `reports/reconciliation-phase3.md` §4, item 2)
initially could not match `Additional_cliques/` and `clique_complement/` to
any official upstream family pattern from live directory listings alone.
Both were resolved on 2026-09-17 by reading the files' own header comments
and READMEs directly (see the table above) plus confirmation from the
repository maintainer that neither is a deliberate curated subset -- they
were simply incomplete/forgotten historical additions. No further action
needed on provenance for these two directories.
