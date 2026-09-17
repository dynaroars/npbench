# NPBench Task 9/10: Canonical Catalog Schema + Migration

Snapshot date: 2026-09-16

## What this covers

Per TODO.md §3 ("Establish ONE machine-readable catalog") and §55 Tasks 9-10
("design the canonical metadata schema" using what was learned from the
actual collections, then "migrate current NPBench metadata to the canonical
catalog and verify that no existing useful information is lost").

New scripts:

* `scripts/scrape_legacy_org.py` — generic scraper for the hand-maintained
  `*.org` tables (`clique.org`, `graphcoloring.org`, `vertexcovering.org`,
  `spanningtree.org`). It captures every table's header row and every data
  row verbatim (cell text + any `[[url][label]]` link), without guessing
  column semantics, into `catalog/legacy-org-tables.json` (8 tables, 811
  rows).
* `scripts/build_catalog.py` — merges `catalog/current-instances.json`
  (structural/audit facts from Phase 1) with `catalog/legacy-org-tables.json`
  (legacy solution values) into the canonical catalog:
  `catalog/instances.json`, `catalog/collections.json`,
  `catalog/families.json`, `catalog/problems.json`.

## Schema

Each `catalog/instances.json` record has: `id`, `name`, `filename`,
`problem` (list), `collection`, `family`, `graph` (declared/parsed
vertex/edge counts, self-loops), `format` (name/variant/encoding),
`files` (path/sha256/size), `issues` (from the Phase 1 audit),
`legacy_metadata` (raw matched row from the old `.org` table, or `null`),
and `solution` — which deliberately keeps `optimum`/`lower_bound`/
`upper_bound` separate from `legacy` (TODO §20): a legacy value is *never*
copied into `optimum` automatically. `solution.status` starts as
`"historical-unverified"`, `"lower-bound-only-historical"`, `"unknown"`
(legacy table said `?`), or `"not_researched"` (no legacy row matched at
all) — proving/updating any of these against current literature is Task 38
(`catalog/result-sources.json`), not done here.

Collection IDs assigned from directory structure (see `DIR_RULES` in
`scripts/build_catalog.py`): `dimacs-ii-clique`, `dimacs-ii-clique-ftp-mirror`,
`color-additional-cliques`, `bhoslib-clique`, `dimacs-color-coloring`,
`color-fixed-set-coloring`, `color-bandwidth-multicoloring`,
`coloring-unknown-provenance`, `bhoslib-mis`, `clique-complement-derived`,
`random-graphs-legacy`. Family IDs are a best-effort regex guess from the
filename (`brock`, `DSJC`, `p_hat`, `frb`, etc.) — good enough for browsing,
but not hand-verified per instance.

## Migration result

* **1147** instances migrated into `catalog/instances.json`: 653 graph
  instances (ascii + binary DIMACS format) plus **494 Degree-Constrained
  Spanning Tree instances** (added in a follow-up pass, see below).
* **13** collections, **141** families, **8** first-class problems
  (`maximum-clique`, `graph-coloring`, `fixed-set-coloring`,
  `bandwidth-coloring`, `multicoloring`, `minimum-vertex-cover`,
  `maximum-independent-set`, `degree-constrained-spanning-tree`).
* **976/1147 (85%)** instances matched a legacy `.org` table row and so
  carry forward their old solution-value cell verbatim.

### Follow-up: Degree-Constrained Spanning Tree now migrated

The gap noted below (originally: "DCST instances are not yet in the
catalog") is now closed. `scripts/parse_dcst.py` parses the three custom
dense/coordinate formats used under `instances/spanning_tree/`:

* `crd*` (SHRD-Graphs): 2D point coordinates (`vertices = word_count / 2`)
* `sym*`/`shrd*`/`str*` (SHRD-Graphs): half of a symmetric distance matrix
  (`vertices` solves `n(n-1)/2 = word_count`) — note the numeric suffix in
  these filenames is **not** the vertex count (e.g. `sym703` has 70
  vertices, not 703); this was verified against every file before trusting
  it (`vertices` solved cleanly as an integer for all 494 files, 0
  inconsistent)
* IEEE-Graphs (`R*`, `m*`, `zhou*`): full dense n×n distance matrix
  (`vertices = sqrt(word_count)`) — here the filename-encoded size *does*
  match `vertices` exactly, confirmed for all 22 files

DCST solutions are indexed by *(dataset, degree bound)*, not just dataset
— `spanningtree.org`'s table has up to 4 rows per file (one per degree
bound 2-5), each with its own objective value, some marked `*optimal*`.
`build_dcst_instances()` in `scripts/build_catalog.py` therefore emits one
catalog instance per (file, degree bound) pair for the 119 SHRD-Graphs
files that have legacy rows (472 instances), and one plain instance (no
degree bound recorded) for the 22 IEEE-Graphs files, which have **no**
legacy solution data at all — confirmed by reading `spanningtree.org`
directly (its "Additional Instances" section only links the directory,
never a per-instance table).

## Known gaps / things NOT migrated yet

1. **149/653 graph instances have no legacy solution row**, and this is
   mostly *expected*, not a scraper bug:
   - `clique-complement-derived` (78) and `bhoslib-mis` (41): the legacy
     `.org` files only ever described these collections in prose ("Other
     Instances" / "Clique complement graphs" sections), never in a
     per-instance table — confirmed by reading `clique.org` and
     `vertexcovering.org` directly. No information is being lost; there
     was none to migrate.
   - `bhoslib-clique` (`frb100-40`, 1 file): same — prose-only mention.
   - `dimacs-dfmax-benchmark` (5 files): the historical `dfmax` CPU
     benchmark graphs were never part of a solution table (they're a
     hardware-normalization benchmark, not an optimization instance; see
     TODO §36).
   - A residual ~14 files (`wap01.col`/`.col.b` etc., `qwhdec*`/`qwhopt*`)
     did not match by filename. Spot-checking `wap01.col.b`: the legacy
     table's link actually points at `wap01a.col`, not `wap01.col` — a
     genuine legacy naming inconsistency, not a migration bug. Recorded
     here rather than silently resolved.
3. **Pre-existing metadata bug found during migration**: in `clique.org`'s
   "Additional Instances" table, the row labeled `MANN_a45` links to
   `instances/clique/Additional_cliques/MANN_a44.clq` — but the actual file
   in the repo is `MANN_a45.clq` (there is no `MANN_a44.clq`). The link
   target, display label, and physical filename disagree with each other.
   This is exactly the kind of "current NPBench table disagrees with the
   actual file" issue TODO §2 asks to catch. Left unresolved pending a
   decision on which value (126? 345?) actually belongs to which graph —
   flagging here rather than guessing.

## Not done in this pass (future tasks per TODO ordering)

* Certificates/`.sol` files (27) and non-graph "other"/"other_txt" content
  are not yet in the catalog (Task 21/Phase-later work).
* `catalog/candidates.json` (Task 5-7, done separately) is not yet
  cross-linked into `collections.json` — that link (existing vs. candidate
  collections) is worth adding once Phase 3 reconciliation (already
  running as a separate task) lands.
* No solution values have been verified against current literature
  (Task 38) — every `solution.status` here is explicitly historical/
  unverified by design.
