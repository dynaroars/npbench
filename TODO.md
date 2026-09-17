# # NPBench Modernization and Expansion

Repository: `https://github.com/dynaroars/npbench`
Website: `https://roars.dev/npbench/`

## 0. Overall goal

Modernize NPBench into a high-quality, searchable, curated archive/index of benchmark instances for classical and modern NP-hard graph/combinatorial optimization problems.

NPBench should preserve its historical DIMACS roots while becoming significantly easier to search, verify, cite, download, and extend.

Do NOT simply redesign the existing pages or download arbitrary benchmark files.

The main goals are:

1. Preserve all existing NPBench benchmarks and historical information.
2. Audit the current collection carefully for errors, duplication, missing files, broken links, stale solution values, and inconsistent metadata.
3. Search extensively for important benchmark collections that NPBench is missing.
4. Preserve important historical benchmark sets, especially those hosted on fragile/old sites.
5. Index modern authoritative benchmark repositories rather than blindly duplicating enormous datasets.
6. Build a structured machine-readable catalog as the single source of truth.
7. Generate the website from that catalog.
8. Add a powerful search/filter interface similar in spirit to `vietprofs.roars.dev`.
9. Make NPBench useful both to humans and programmatically to researchers/agents.
10. Keep every original benchmark intact and reproducible.

The desired identity is roughly:

> **NPBench — Curated Benchmarks for NP-hard Combinatorial Optimization**

Subtitle:

> Classic DIMACS benchmarks and modern benchmark collections for graph and combinatorial optimization.

Do not claim that NPBench contains all NP-complete problems.

The focus should initially remain problems naturally related to the current collection.

---

# 1. FIRST: preserve the current repository

Before changing anything:

* Inventory every file currently under `instances/`.
* Compute SHA-256 for every benchmark.
* Record current path, filename, file size and Git SHA where applicable.
* Do NOT modify original benchmark contents.
* Do NOT silently correct malformed historical benchmarks.
* If an original benchmark contains duplicate edges, incorrect headers, self-loops, etc., preserve it and record the issue in metadata.
* If useful, create a separately generated normalized representation.
* Never replace the historical original with the normalized one.

Create something like:

```text
original/
normalized/
metadata/
```

or maintain the existing paths while explicitly marking originals.

The important rule is:

**Original benchmark bytes are immutable archival objects.**

---

# 2. Audit the current collection

Perform a complete audit before adding new material.

Current major categories include:

* Graph Coloring
* Maximum Clique
* Vertex Cover
* Degree-Constrained Spanning Tree
* coloring generalizations such as fixed coloring / bandwidth / multicoloring

For every existing benchmark:

* parse it;
* determine the actual number of vertices;
* determine the actual number of edges;
* detect duplicate edges;
* detect `(u,v)` / `(v,u)` duplication;
* detect self-loops;
* detect vertices outside declared range;
* detect malformed records;
* check declared `p` line against actual contents;
* determine whether it is ASCII or historical DIMACS binary;
* compute SHA-256;
* identify benchmark family;
* identify source collection;
* identify known optimum / lower bound / upper bound;
* identify whether the current NPBench table disagrees with the actual file;
* identify whether newer literature has improved the known bound or proven the optimum.

Produce an audit report before making destructive structural changes.

Example:

```text
DSJC500.9.col

NPBench:
vertices: 500
edges: 224874
solution: ?

Parsed:
vertices: 500
edge records: 224874
unique undirected edges: 112437

Issue:
contains both (u,v) and (v,u)

Original preserved: yes
Normalized graph available: yes

Current chromatic status:
LB: ...
UB: ...
proven optimum: ...
source: ...
```

The existing NPBench annotations concerning incorrect edge counts are valuable. Preserve and formalize them.

---

# 3. Establish ONE machine-readable catalog

The existing `.org`, `.html`, and `.md` pages should no longer independently encode benchmark tables.

Create one canonical data source.

Prefer either:

```text
catalog/instances.json
catalog/families.json
catalog/collections.json
catalog/problems.json
catalog/references.json
```

or YAML equivalents.

JSON may be preferable for the website/search interface and interoperability.

Each benchmark instance should have a stable ID.

Example schema:

```json
{
  "id": "dimacs-color-dsjc500-5",
  "name": "DSJC500.5",
  "filename": "DSJC500.5.col",
  "problem": ["graph-coloring"],
  "collection": "dimacs-ii",
  "family": "DSJC",

  "graph": {
    "vertices": 500,
    "edges_declared": 62624,
    "edges_unique": 62624,
    "density": 0.502
  },

  "solution": {
    "optimum": null,
    "lower_bound": null,
    "upper_bound": null,
    "status": "unknown",
    "last_checked": "2026-..."
  },

  "format": {
    "name": "DIMACS",
    "variant": "col",
    "encoding": "ascii"
  },

  "source": {
    "name": "Second DIMACS Implementation Challenge",
    "original_url": "...",
    "archived_url": "...",
    "year": 1993
  },

  "files": {
    "original": "...",
    "sha256": "..."
  },

  "properties": {
    "synthetic": true,
    "weighted": false,
    "directed": false
  },

  "issues": [],

  "references": [],

  "tags": [
    "classic",
    "DIMACS",
    "coloring",
    "random"
  ]
}
```

Do not make the schema excessively rigid initially. It must accommodate non-graph structures later, e.g. Hitting Set.

---

# 4. Model benchmark COLLECTIONS separately from INSTANCES

This is important.

Examples of collections:

* Second DIMACS Challenge — Coloring
* Second DIMACS Challenge — Maximum Clique
* COLOR02/03/04
* BHOSLIB / FRB
* SHRD Degree-Constrained Spanning Tree
* PACE 2016 Feedback Vertex Set
* PACE 2022 Directed Feedback Vertex Set
* PACE 2025 Dominating Set
* PACE 2025 Hitting Set

Each collection page should explain:

* what it is;
* why it was created;
* authors/organizers;
* dates;
* original source;
* papers;
* generator if applicable;
* problems represented;
* instance count;
* original formats;
* redistribution/license situation;
* whether NPBench HOSTS or merely INDEXES it;
* recommended citation;
* preservation status.

---

# 5. Use explicit HOSTED vs INDEXED status

Every collection/instance should have one of:

### HOSTED

NPBench contains a preserved copy.

Use HOSTED especially when:

* the benchmark is historically important;
* the original site is old or unstable;
* the collection is relatively small;
* redistribution appears legitimate;
* NPBench already contains it;
* there is substantial value in long-term preservation.

### INDEXED

NPBench provides metadata and links to the authoritative host.

Prefer INDEXED when:

* there is an actively maintained authoritative repository;
* datasets are enormous;
* redistribution rights are unclear;
* duplication adds little value;
* collections change/version frequently.

### EXTERNAL

Optionally use this for resources known but not yet fully curated.

Never download and redistribute data before checking provenance/licensing/redistribution status.

---

# 6. Web archaeology: comprehensively investigate classic DIMACS-era material

This is a major part of the project.

Do not search only GitHub.

Search:

* original university pages;
* DIMACS archives;
* old FTP mirrors;
* research group sites;
* personal faculty pages;
* GitHub/GitLab;
* Internet Archive where necessary;
* papers and supplementary data;
* solver repositories containing benchmark copies.

Search queries should include combinations of:

```text
DIMACS benchmark graph
DIMACS coloring benchmarks
DIMACS clique benchmarks
DIMACS maximum clique
DIMACS vertex cover benchmark
DIMACS independent set benchmark
DIMACS graph instances
.col benchmark
.clq benchmark
.clq.b
.col.b
graph coloring benchmark instances
maximum clique benchmark instances
maximum independent set benchmark graphs
minimum vertex cover benchmark instances
benchmark NP complete graph instances
```

Also search exact family names from current NPBench.

---

# 7. FIRST benchmark source to reconcile: original DIMACS II

Use the surviving official DIMACS archive as the authoritative historical reference wherever possible.

Systematically compare NPBench against ALL files in:

* DIMACS clique archive
* DIMACS coloring archive
* associated SOLUTIONS directories
* descriptions
* format documentation
* generators
* historical benchmark programs

Check:

* missing files;
* files NPBench has that DIMACS does not;
* binary vs ASCII versions;
* checksum differences;
* historical solution files;
* generators;
* benchmark normalization programs;
* documentation.

Do not assume the current NPBench DIMACS collection is complete.

Create a report:

```text
Official DIMACS files: N
NPBench files: N
Exact matches: N
Missing from NPBench: ...
Extra in NPBench: ...
Checksum mismatch: ...
Different encoding only: ...
```

Preserve original DIMACS solution certificates when available.

---

# 8. SECOND major source: COLOR02 / COLOR03 / COLOR04

Perform an exhaustive comparison with Michael Trick's COLOR collections.

This is especially important because NPBench already contains material originating from these collections.

Check all:

### Ordinary graph coloring

including:

* DSJC
* DSJR
* Leighton
* flat
* queen
* Mycielski
* miles
* school
* wap
* quasigroup
* insertion/full-insertion
* Latin-square related
* register allocation
* geometric
* other application families

### Fixed-set coloring

### Multicoloring

### Bandwidth coloring

### Bandwidth multicoloring

### Generators

Locate and archive/index benchmark generators where important.

Determine precisely which COLOR02/03/04 instances NPBench already has and which it lacks.

Do not create duplicate copies under slightly different names.

---

# 9. BHOSLIB / FRB

Investigate the complete BHOSLIB ecosystem.

Search for:

```text
BHOSLIB
FRB benchmark
frb30-15
frb40-19
frb50-23
frb53-24
frb56-25
frb59-26
maximum independent set BHOSLIB
maximum clique BHOSLIB
vertex cover BHOSLIB
```

These graphs naturally support several related optimization problems:

* Maximum Independent Set
* Minimum Vertex Cover
* Maximum Clique on complement graphs

Do NOT unnecessarily store three copies of each graph.

Instead model relationships mathematically.

For graph G:

```text
MIS(G)
MVC(G)
Clique(complement(G))
```

Record known values and relationships.

---

# 10. Add Maximum Independent Set as a first-class problem

NPBench should expose MIS separately even when it shares graph data with Vertex Cover.

For each graph where appropriate, record:

* maximum independent-set number α(G);
* minimum vertex-cover number τ(G);
* relationship `α(G) + τ(G) = |V|`;
* maximum clique of complement where applicable.

Search established MIS benchmark suites in:

* DIMACS-derived collections;
* BHOSLIB;
* exact MIS solver papers;
* algorithm repositories;
* PACE where relevant;
* modern established solver comparison papers.

Only add recognized benchmark collections, not random graphs pulled from arbitrary repositories.

---

# 11. Maximum Clique: expand beyond current DIMACS data

Search for established maximum-clique benchmark families after DIMACS.

In particular investigate:

* DIMACS classic clique collection;
* BHOSLIB-derived clique instances;
* massive graph / real-world clique benchmark sets;
* maximum-weight clique benchmark collections;
* kidney-exchange clique benchmarks;
* UAI-derived weighted-clique / weighted-independent-set benchmarks;
* established maximum clique solver papers and their public datasets.

Maximum-weight clique should probably be represented as a related problem rather than mixed silently with unweighted clique.

Use metadata such as:

```text
problem: maximum-weight-clique
weighted: true
```

Do not pretend weighted clique and ordinary clique are the same benchmark task.

---

# 12. Graph Coloring: search beyond COLOR04

Search modern exact and heuristic graph-coloring literature for later benchmark suites.

Queries:

```text
graph coloring benchmark 2010
graph coloring benchmark 2015
graph coloring benchmark 2020
graph coloring benchmark 2025
exact graph coloring benchmark
chromatic number benchmark
modern graph coloring instances
hard graph coloring instances
real world graph coloring benchmarks
register allocation coloring benchmark
frequency assignment coloring benchmark
```

For candidate collections, determine whether they genuinely became accepted benchmarks.

Prefer collections cited/reused by multiple independent papers.

Avoid importing a benchmark solely because one paper happened to use it.

---

# 13. PACE benchmark ecosystem

PACE should become one of NPBench's main MODERN sources.

Research every past PACE Challenge and classify which problems fit NPBench.

At minimum investigate:

### 2016

Feedback Vertex Set

### 2017

Treewidth

### 2018

Steiner Tree

### 2019

Vertex Cover / related challenge topics — verify exact challenge specification

### 2020

verify challenge problems

### 2021

verify challenge problems

### 2022

Directed Feedback Vertex Set

### 2023

Twinwidth

### 2024

One-Sided Crossing Minimization

### 2025

Dominating Set
Hitting Set

### 2026

Maximum-Agreement Forest

Do not rely on this prompt for year/problem mapping. Verify every PACE year from the authoritative PACE site.

For each PACE collection record:

* exact challenge;
* problem;
* tracks;
* public instances;
* private instances if later released;
* format;
* number of instances;
* instance provenance;
* generator;
* exact vs heuristic tracks;
* verifier availability;
* known/best solutions;
* authoritative download;
* challenge paper;
* license;
* whether NPBench should HOST or INDEX.

PACE should mostly be **INDEXED** unless there is a good archival reason to mirror it.

---

# 14. Other DIMACS Implementation Challenges

Do not assume "DIMACS" means only clique/coloring.

Investigate all DIMACS Implementation Challenges and determine whether their problems fit NPBench's scope.

DIMACS's official list includes later challenges such as graph partitioning/clustering, Steiner trees, vehicle routing, network flows, shortest paths, etc.

Not all are NP-hard.

NPBench should NOT automatically include polynomial-time problems merely because they were DIMACS Challenges.

Candidate NP-hard collections worth evaluating include:

* graph partitioning;
* graph clustering where optimization formulation is NP-hard;
* Steiner Tree;
* TSP-related collections if justified;
* vehicle routing, perhaps later.

The 10th DIMACS Graph Partitioning/Clustering testbed alone is around 20 GB, so it is an excellent example of a collection that should probably be **INDEXED rather than HOSTED**.

Prioritize NP-hard graph problems consistent with NPBench's identity.

---

# 15. Search these additional benchmark ecosystems

Systematically investigate:

### Network Repository

Check graph collections used for:

* clique;
* independent set;
* coloring;
* community-related problems;
* other relevant graph optimization.

Use as an external source/index rather than blindly cloning graphs.

### SuiteSparse Matrix Collection

Some graph benchmark papers derive graph instances from SuiteSparse matrices.

Record provenance if relevant.

Do NOT indiscriminately copy SuiteSparse.

### SNAP

Likewise, real-world graph datasets may be used in modern MIS/clique experiments.

Treat SNAP as an upstream graph-data source, not automatically as an NPBench benchmark collection.

Only include/index specific benchmark selections if established in optimization literature.

### Graph500

Consider graph generators/instances when they are used in relevant NP-hard benchmark suites.

### SteinLib

Important candidate for Steiner Tree.

Investigate whether adding Steiner Tree substantially improves NPBench while staying coherent.

Likely INDEX first.

### TSPLIB

Important historically, but NPBench should not immediately become another TSPLIB mirror.

Potentially INDEX under "Related benchmark libraries" rather than incorporate in v1.

### SATLIB

Likewise: SAT is obviously NP-complete and historically central to DIMACS, but adding SAT would dramatically expand NPBench's scope.

Do NOT add SAT benchmarks in the first modernization.

Instead create a "Related benchmark libraries" section linking SATLIB / SAT Competition / similar resources.

NPBench should first become excellent for graph/combinatorial optimization.

---

# 16. Candidate new FIRST-CLASS problems

Evaluate these in roughly this priority order:

## Tier A — strongly aligned

1. Graph Coloring
2. Maximum Clique
3. Maximum Independent Set
4. Minimum Vertex Cover
5. Degree-Constrained Spanning Tree
6. Feedback Vertex Set
7. Directed Feedback Vertex Set
8. Dominating Set
9. Steiner Tree

## Tier B — reasonable extensions

10. Hitting Set
11. Maximum-Weight Clique
12. Treewidth
13. Graph Partitioning
14. One-Sided Crossing Minimization
15. Twinwidth

## Tier C — investigate but do not add initially

* TSP
* Vehicle Routing
* SAT
* MaxSAT
* Set Cover broadly
* Scheduling
* Knapsack
* generic MIP benchmarks

Do not let scope explode.

The archive should remain coherent.

---

# 17. Create a scouting database BEFORE importing anything

Every discovered source should be entered into:

```text
catalog/candidates.json
```

or CSV.

Fields:

```text
name
problem
collection
year
authors
original_url
archive_url
paper
format
instance_count
approx_size
currently_available
currently_maintained
already_in_npbench
overlap_count
license
redistribution_known
known_solutions_available
certificates_available
generator_available
historical_importance
current_usage
recommended_action
notes
```

`recommended_action` must be:

```text
HOST
INDEX
SKIP
INVESTIGATE
```

Produce this inventory for review before mass-importing data.

---

# 18. Deduplication must be content-based

Do not rely on filenames.

For every graph:

1. compute raw SHA-256;
2. parse;
3. normalize undirected edges;
4. remove comments for structural comparison;
5. canonicalize `(min(u,v), max(u,v))`;
6. sort edges;
7. compute a structural SHA-256.

This will detect:

* identical files renamed;
* ASCII vs binary representation of same graph;
* edge ordering differences;
* `(u,v)` vs `(v,u)` differences;
* duplicate-edge versions.

Store both:

```text
raw_sha256
structural_sha256
```

This is extremely useful.

---

# 19. Preserve provenance chains

For every hosted file distinguish:

```text
original_source
npbench_source
download_date
original_filename
local_filename
raw_checksum
```

If file A came from Michael Trick's COLOR archive but originally came from DIMACS, preserve both:

```text
origin: DIMACS II
redistributed_by: COLOR02/04
retrieved_from: ...
```

Do not erase history.

---

# 20. Solution values: distinguish OPTIMUM from BOUNDS

Never use a single ambiguous `Sol` column anymore.

Use:

```text
LB
UB
OPT
STATUS
```

Examples:

```text
42  42  42  proven
39  41   —  open
59   —   —  lower-bound-only
```

For minimization reverse appropriately.

Also record:

```text
solution_source
solution_year
proof/certificate if available
last_verified
```

A value copied from a 1993 table should not automatically be labeled a proven modern optimum.

---

# 21. Certificates and verifiers

Where feasible, preserve solution certificates.

Examples:

* clique vertex set;
* independent set;
* vertex cover;
* coloring assignment;
* dominating set;
* feedback vertex set.

Create simple independent validators.

For example:

```bash
npbench verify-solution \
    DSJC500.5.col \
    candidate.sol
```

A benchmark archive is substantially more useful if claimed solutions can be automatically checked.

---

# 22. Modern website: overall design

Redesign `roars.dev/npbench/`.

Use the general usability philosophy of `vietprofs.roars.dev`:

* clean;
* extremely fast;
* mostly static;
* prominent search;
* filter chips/dropdowns;
* sortable results;
* responsive;
* URL-addressable filters;
* no unnecessary framework complexity.

NPBench should feel more like a searchable scientific database than an old HTML document.

---

# 23. Homepage

Suggested hero:

# NPBench

**Curated benchmarks for NP-hard combinatorial optimization**

Classic DIMACS benchmarks, modern challenge datasets, known solutions, provenance, and machine-readable metadata.

Immediately below show statistics, generated dynamically from catalog:

```text
1,247 instances
9 problems
38 benchmark families
14 source collections
```

Do not hard-code numbers.

Then:

```text
[ Search benchmarks...                              ]
```

Placeholder examples:

```text
DSJC500
graph coloring
DIMACS
BHOSLIB
500 vertices
unresolved
```

Then compact problem/filter cards.

---

# 24. Search interface similar to VietProfs

Implement instantaneous client-side search over a generated compact JSON index.

Search should support:

### Free text

Examples:

```text
DSJC500
brock
queen
DIMACS
BHOSLIB
coloring
clique
PACE
```

### Problem filter

```text
All
Coloring
Clique
Independent Set
Vertex Cover
DCST
FVS
DFVS
Dominating Set
...
```

### Collection

```text
DIMACS II
COLOR02/03/04
BHOSLIB
PACE 2016
PACE 2022
...
```

### Benchmark family

```text
DSJC
BROCK
MANN
Keller
p_hat
Queen
Mycielski
FRB
...
```

### Status

```text
Proven optimum
Known bounds
Unknown/open
Historical value only
```

### Source type

```text
Classic
Modern
Synthetic
Real-world
Application-derived
```

### Availability

```text
Hosted
Indexed
```

### Size

Allow filters such as:

```text
vertices >=
vertices <=
edges >=
edges <=
```

Potential density range too.

---

# 25. Search should support query URLs

Like VietProfs, searches should be linkable/bookmarkable.

Examples:

```text
/npbench/?q=DSJC
/npbench/?problem=coloring
/npbench/?collection=dimacs
/npbench/?problem=clique&status=proven
```

Browser back/forward must work.

Search should not require a server.

---

# 26. Results table

Use a modern sortable table.

Default columns:

```text
Instance
Problem
Collection
|V|
|E|
Optimum / Bounds
Status
Format
```

Possibly:

```text
Hosted
Year
Family
```

Clicking a result opens its instance page.

Avoid giant static tables containing 100+ rows with no interaction.

---

# 27. Instance pages

Every benchmark should have a permanent URL such as:

```text
/npbench/instance/dsjc500-5/
```

Page should contain:

### Header

```text
DSJC500.5
Graph Coloring
DIMACS II / DSJC
```

### Key facts

```text
Vertices        500
Edges           62,624
Density         ...
Chromatic       48? / bounds...
Status          ...
Format          DIMACS .col
Source          DIMACS II
```

### Downloads

```text
Original
Normalized
Metadata JSON
Solution/certificate
```

where available.

### Integrity

```text
SHA-256
structural SHA-256
```

### Provenance

Explain where file originated.

### Known results

Chronological table:

```text
1993  UB ...
2002  UB ...
2010  ...
2026  proven ...
```

Only include results with reliable citations.

### Known issues

Example:

```text
Original file contains both directions of each undirected edge.
Header therefore reports twice the number of unique edges.
```

### Related instances

Same family, adjacent size, complement relationships, etc.

---

# 28. Collection pages

Example:

```text
/npbench/collection/dimacs-ii/
```

Explain the DIMACS Challenge, source, publication, benchmark philosophy and included problem families.

Then searchable subset.

Likewise:

```text
/collection/color04
/collection/bhoslib
/collection/pace-2025-ds
```

---

# 29. Problem pages

Example:

```text
/npbench/problem/graph-coloring/
```

Include:

* mathematical definition;
* relevant DIMACS format;
* number of benchmark instances;
* major collections;
* known benchmark families;
* search/filter results;
* related problems.

Keep definitions concise.

Do NOT turn NPBench into a textbook.

---

# 30. Family pages

Example:

```text
/family/DSJC
/family/BROCK
/family/FRB
```

Explain:

* origin;
* generator;
* intended difficulty;
* parameterization;
* references;
* all instances.

This is an important improvement because benchmark family names currently appear with very little explanation.

---

# 31. Search implementation

Prefer simple static implementation.

Likely architecture:

```text
catalog/*.json
      ↓
Python build script
      ↓
site/assets/search-index.json
      ↓
static JavaScript UI
```

Search dataset should contain just necessary fields.

Use something lightweight such as:

* Fuse.js if fuzzy search is needed;
* MiniSearch;
* simple custom token indexing if sufficient.

Do NOT add Elasticsearch, databases, Node servers, etc.

Everything should remain deployable as static GitHub Pages / `roars.dev`.

---

# 32. Useful search semantics

Support aliases.

Examples:

```text
MIS
maximum independent set
independent set
```

should be equivalent.

Likewise:

```text
MVC
vertex cover
minimum vertex cover
```

and:

```text
GC
coloring
graph coloring
```

Potentially support field syntax later:

```text
problem:coloring
family:DSJC
vertices:>1000
status:open
```

Do not delay initial deployment for advanced syntax.

---

# 33. API / machine access

Generate:

```text
/npbench/api/instances.json
/npbench/api/collections.json
/npbench/api/problems.json
/npbench/api/families.json
```

These are static JSON files, not an actual server API.

Also let every instance metadata record be downloaded individually.

This makes NPBench convenient for agents and researchers.

---

# 34. CLI

After catalog stabilization, implement a small Python CLI.

Desired examples:

```bash
pip install npbench
```

then:

```bash
npbench search DSJC
npbench search --problem coloring
npbench info DSJC500.5
npbench download DSJC500.5
npbench verify DSJC500.5
npbench convert DSJC500.5 --to edgelist
```

Python:

```python
import npbench

x = npbench.get("DSJC500.5")
G = npbench.load("DSJC500.5")
```

Do not build this before catalog/audit work is solid.

---

# 35. Formats

Keep original DIMACS formats.

Do not migrate canonical datasets to GraphML.

Provide generated conversions where useful:

```text
DIMACS
edge list
METIS
GraphML
JSON
NetworkX
```

Generated formats should be clearly labeled as NPBench conversions.

The original source file remains canonical.

---

# 36. Historical `dfmax` benchmark

Preserve the current `dfmax` CPU benchmark and old reference results.

Do NOT present it as recommended current hardware normalization.

Create:

```text
Historical DIMACS benchmarking methodology
```

Explain its original role.

Keep:

* source code;
* r100/r200/... benchmark data;
* historical result files;
* instructions.

This is useful for interpreting old papers.

---

# 37. "Still hard today?" metadata

This would be a particularly valuable future feature.

Eventually classify classic benchmarks based on modern solver performance.

DO NOT start by assigning subjective labels manually.

Instead build reproducible runs.

For suitable problems test multiple modern approaches.

Possible categories:

```text
trivial-modern
easy-modern
moderate
challenging
unresolved
not-tested
```

But derive them from explicit reproducible criteria.

Record:

```text
solver
version
machine
threads
timeout
result
runtime
certificate
date
```

Avoid claiming a benchmark is "easy" solely because one solver solved it once.

This should be Phase 2/3, not initial work.

---

# 38. Current solution-status web research

For all existing `?`, `>=`, etc., investigate the current literature.

Search:

```text
"DSJC500.5" chromatic number
"DSJC1000.5" coloring
"MANN_a81" maximum clique
"keller6" maximum clique
"p_hat1500-3" clique
...
```

Prioritize:

1. primary research papers;
2. challenge result pages;
3. authoritative benchmark repositories;
4. solver repositories with reproducible results.

Do not accept random table values without provenance.

Maintain a file:

```text
catalog/result-sources.json
```

---

# 39. CITATION and attribution

Add:

```text
CITATION.cff
```

for NPBench itself.

But make it clear that users should also cite original benchmark sources.

Every collection and instance page should expose:

```text
How to cite this benchmark
```

with upstream source citation.

NPBench must not accidentally present itself as creator of datasets it merely preserves.

---

# 40. Licensing

Add repository-level licensing carefully.

Code and website content can have an explicit license.

Benchmark files may have different/unclear provenance.

Do NOT label every benchmark under the repository's code license unless verified.

Create something like:

```text
LICENSE
LICENSES/
PROVENANCE.md
```

Record dataset-specific licensing where known.

Unknown means UNKNOWN, not assumed permissive.

---

# 41. README overhaul

The GitHub README is currently far too minimal.

Rewrite it to explain:

* what NPBench is;
* why it exists;
* current problems;
* instance count;
* historical preservation;
* machine-readable metadata;
* website link;
* quick search;
* CLI if available;
* contribution procedure;
* citation;
* provenance policy;
* preservation policy.

Include a small screenshot after the new website exists.

---

# 42. Contributions

Create:

```text
CONTRIBUTING.md
```

Allow researchers to propose:

* benchmark collections;
* missing instances;
* corrected metadata;
* improved bounds;
* proven optima;
* solution certificates;
* provenance corrections.

Provide a template.

Example benchmark submission:

```text
Collection:
Problem:
Source:
Paper:
Original URL:
License:
Instances:
Known solutions:
Why this is an established benchmark:
```

Do NOT accept arbitrary generated benchmark dumps without justification.

---

# 43. GitHub Issues templates

Create templates:

```text
Missing benchmark
Incorrect metadata
New known solution/bound
Broken source link
New benchmark collection
Benchmark file discrepancy
```

---

# 44. Automated CI

On every PR:

### Validate metadata

* valid schema;
* unique IDs;
* valid file paths;
* no dangling references.

### Validate hosted graphs

* parse files;
* verify expected vertices/edges;
* calculate hashes;
* detect structural changes.

### Verify generated website

* no broken local links;
* JSON builds correctly.

### Prevent accidental benchmark modification

If raw SHA-256 of an archived original changes, CI should fail unless explicitly approved.

---

# 45. Build scripts

Create scripts roughly like:

```text
scripts/
    inventory.py
    validate_instances.py
    structural_hash.py
    compare_collections.py
    fetch_metadata.py
    build_catalog.py
    build_search_index.py
    build_site.py
    check_links.py
```

Network downloading should NOT occur during normal build.

External data ingestion should be explicit and reviewed.

---

# 46. Repository cleanup

Eventually remove unnecessary duplication among:

```text
*.org
*.html
docs/*.md
```

But only after the new generated site reproduces all historically useful information.

Do not delete historical source materials prematurely.

If useful, move legacy content to:

```text
legacy/
```

rather than deleting it immediately.

---

# 47. Migration strategy

Use phases.

## Phase 0 — inventory, no visible changes

* inspect repo;
* catalog every current file;
* hash everything;
* identify duplicate representations;
* document existing collections.

Deliver:

```text
reports/current-inventory.md
```

---

## Phase 1 — validate existing NPBench

Build parsers and compare actual files with current tables.

Deliver:

```text
reports/audit.md
reports/discrepancies.csv
catalog/current-instances.json
```

Do not redesign yet.

---

## Phase 2 — benchmark web scouting

Perform extensive external research.

Deliver:

```text
reports/benchmark-scouting.md
catalog/candidates.json
```

For every candidate use:

```text
HOST / INDEX / SKIP / INVESTIGATE
```

Do not mass-download yet.

---

## Phase 3 — reconcile classic collections

Priority:

1. DIMACS II clique
2. DIMACS II coloring
3. COLOR02/03/04
4. BHOSLIB
5. existing SHRD/DCST source

Establish which files are missing or inconsistent.

Deliver a proposed import plan.

---

## Phase 4 — import valuable historical gaps

Only after provenance/redistribution checking.

Add high-value missing historical instances.

Do not add huge modern collections yet.

---

## Phase 5 — add modern collection metadata

Start with PACE and other established challenge repositories.

Mostly INDEX these datasets.

---

## Phase 6 — website redesign

Generate website from catalog.

Implement:

* homepage;
* search;
* filters;
* sortable table;
* instance pages;
* collection pages;
* problem pages;
* family pages.

---

## Phase 7 — SEO and discoverability

Each instance should have an indexable page with a meaningful title:

```text
DSJC500.5 Graph Coloring Benchmark | NPBench
```

Metadata description:

```text
DSJC500.5 graph coloring benchmark from the DIMACS Challenge:
500 vertices, 62,624 edges, known chromatic bounds...
```

Collection pages similarly.

Generate:

```text
sitemap.xml
robots.txt
canonical URLs
OpenGraph metadata
```

Avoid JavaScript-only content that search engines cannot index.

The interactive table may use JS, but important instance metadata must exist in generated HTML.

---

# 48. Relationship to VietProfs UI

Use VietProfs as inspiration for:

* fast client-side search;
* immediate filtering;
* clean cards/table;
* mobile responsiveness;
* URL state;
* low visual clutter;
* static hosting.

Do NOT copy professor-specific UI concepts that do not apply.

NPBench should look more technical/data-oriented.

Useful visual hierarchy:

```text
Search
↓
filters
↓
results
↓
instance details
```

Not:

```text
long explanation
long explanation
long explanation
giant table
```

---

# 49. Homepage useful quick filters

Provide clickable examples:

```text
Classic DIMACS
Graph Coloring
Maximum Clique
Known Optimum
Open Problems
PACE
Real-world
Synthetic
Hosted Locally
```

Maybe display:

```text
Browse by Problem
Browse by Collection
Browse by Family
```

---

# 50. Interesting optional feature: unresolved benchmarks

Create:

```text
/npbench/open/
```

showing instances whose exact optimum is apparently still unresolved.

But only mark something unresolved after checking recent reliable sources.

Possible columns:

```text
Instance
Problem
LB
UB
Last improvement
Collection
```

This could become genuinely useful to researchers.

---

# 51. Interesting optional feature: benchmark history

For historically important instances, show timeline:

```text
1993  DIMACS Challenge
2002  COLOR02
2008  improved UB ...
2015  optimum proved ...
```

This is valuable but lower priority.

---

# 52. Interesting optional feature: related transformations

Encode mathematical relationships explicitly.

For example:

```text
maximum-independent-set(G)
minimum-vertex-cover(G)
maximum-clique(complement(G))
```

Do not duplicate graph data merely to represent another problem.

Likewise record complement graph relationships where a named benchmark exists in both forms.

---

# 53. Avoid these mistakes

DO NOT:

* download every graph on the Internet;
* indiscriminately import SNAP/Network Repository/SuiteSparse;
* convert originals and delete originals;
* overwrite malformed historical benchmarks;
* assume filenames identify duplicates;
* assign unknown values as optima;
* copy solution tables without citations;
* describe an old lower bound as an optimum;
* add giant datasets merely to increase instance count;
* turn NPBench into SATLIB;
* turn NPBench into general OR-Library;
* introduce a server/database unnecessarily;
* redesign the site before establishing the metadata catalog;
* manually maintain giant HTML benchmark tables;
* use one opaque "Sol" field for modern results;
* treat the repository license as automatically applying to every historical dataset.

---

# 54. Definition of success

NPBench should eventually allow someone to type:

```text
DSJC500
```

and immediately discover:

* what the benchmark is;
* which problem it belongs to;
* where it came from;
* original file;
* verified size;
* quirks/errors;
* current known bounds/optimum;
* references;
* related instances;
* checksum;
* machine-readable metadata.

Or search:

```text
maximum clique DIMACS >1000 vertices
```

and quickly filter relevant benchmarks.

Or programmatically obtain:

```python
npbench.search(problem="maximum-clique", collection="dimacs")
```

The objective is not merely a larger collection.

The objective is to make NPBench an **authoritative, preserved, searchable, verifiable benchmark resource**.

---

# 55. Immediate execution order

Start NOW with these tasks, in this exact order:

### Task 1

Clone and inspect the current NPBench repository deeply.

### Task 2

Create a complete inventory of every benchmark and archive currently stored.

### Task 3

Implement parsing/hash/integrity scripts sufficient to analyze the current formats.

### Task 4

Generate `reports/audit.md` describing inconsistencies already present.

### Task 5

Perform the comprehensive benchmark web-scouting work described above.

Spend substantial effort here. Search broadly and follow citations/source pages rather than stopping at the first search result.

### Task 6

Create `reports/benchmark-scouting.md` containing a table:

```text
Collection
Problem
Years
Instances
Format
Authority/source
NPBench overlap
Current availability
Size
License
Known solutions
Recommendation
Reason
```

Use recommendations:

```text
HOST
INDEX
SKIP
INVESTIGATE
```

### Task 7

Produce `catalog/candidates.json`.

### Task 8

Reconcile original DIMACS + COLOR02/03/04 + BHOSLIB against current NPBench.

### Task 9

Only after all of the above, design the canonical metadata schema.

Use what you learned from the actual collections to design the schema rather than guessing it in advance.

### Task 10

Migrate current NPBench metadata to the canonical catalog and verify that no existing useful information is lost.

### Task 11

Implement the new generated/searchable website.

### Task 12

Add carefully selected missing benchmarks and indexed modern collections.

Commit work in logical stages with clear commit messages. Do not make one enormous commit.

Throughout the work, preserve backward compatibility with existing `roars.dev/npbench/...` URLs wherever practical. Add redirects when paths must change.


