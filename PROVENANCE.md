# Provenance and licensing

This file summarizes what's currently known about where each collection
NPBench hosts originally came from, and its licensing status. **Unknown
means unknown — it is not treated as permissive.** See TODO.md §40.

NPBench's own code, catalog-building scripts, and website content are not
yet under an explicit license (no `LICENSE` file exists in this repository
as of this writing); that is a decision for the repository maintainer, not
asserted here. Whatever license eventually applies to NPBench's own code
does **not** automatically extend to the benchmark data files it preserves
— those retain whatever provenance/licensing status is recorded below,
independent of the code license.

| Collection (`catalog/collections.json` id) | Original source | Licensing status |
|---|---|---|
| `dimacs-ii-clique`, `dimacs-ii-clique-ftp-mirror` | Second DIMACS Implementation Challenge, 1992-93 (`archive.dimacs.rutgers.edu`) | No explicit license found on the archive; long-standing (30+ years) academic redistribution norm. Treated as UNKNOWN-but-conventionally-redistributed, not as public domain. |
| `dimacs-color-coloring` | Same DIMACS-II archive, plus COLOR02/03/04 redistribution (Michael Trick et al., now at `mat.tepper.cmu.edu`) | Same as above for the DIMACS-II subset. COLOR02/03/04 additions were contributed by many named researchers per-family; per-family attribution should be preserved rather than assuming one blanket license (see `reports/reconciliation-phase3.md` §4). |
| `color-fixed-set-coloring`, `color-bandwidth-multicoloring` | COLOR02/03/04 | Same COLOR02/03/04 caveat as above. |
| `color-additional-cliques` | Attributed in `clique.org` to Mike Trick's COLOR02 page | Unknown; not independently verified. |
| `bhoslib-clique`, `bhoslib-mis` | BHOSLIB / FRB (Ke Xu et al.), originally `nlsde.buaa.edu.cn` (now dead; recovered via independent mirrors, see `reports/benchmark-scouting.md`) | No explicit license found; long-standing academic redistribution norm, corroborated by continued use/redistribution in solver papers through 2026. |
| `clique-complement-derived` | Derived by a prior NPBench contributor (Muthubharathi Periannan's MS thesis, Penn State Harrisburg) from the DIMACS clique instances above, per `vertexcovering.org` | Derivative of DIMACS-II data; same upstream caveat applies to the base graphs. The conversion code itself (`fileconverter.cpp`) is in-repo. |
| `random-graphs-legacy` | Unclear — not yet traced to a specific external source | UNKNOWN. Flagged for follow-up. |
| `coloring-unknown-provenance` | Unclear (directory name is literally `coloring/unknown`) | UNKNOWN by design — needs investigation before any licensing claim. |
| `dimacs-dfmax-benchmark` | DIMACS-II historical `dfmax` CPU-normalization benchmark | Same DIMACS-II caveat. |

## Open provenance questions

Two directories could not be matched to any official upstream family
pattern during Phase 3 reconciliation and need a human who knows NPBench's
history to weigh in (see `reports/reconciliation-phase3.md` §4, item 2):

- `instances/clique/Additional_cliques/` (37 files)
- `instances/vertex_cover/clique_complement/` (81 files — but see the
  `clique-complement-derived` row above; the *derivation method* is
  documented even though full upstream provenance of the base graphs
  hasn't been independently re-verified against a live DIMACS listing
  file-by-file yet)

Do not assume these are safe to relicense, rename, or remove without
resolving their provenance first.
