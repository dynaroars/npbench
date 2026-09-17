# NPBench Phase 2 Benchmark Scouting Report

Snapshot date: 2026-09-16

Scope: Task 5/6 (TODO §§6-13, 15, 55). This report is *research only* — no
files were downloaded or redistributed. It compares what NPBench already
hosts (per `reports/current-inventory.md` and `reports/audit.md`: 895 files,
~615 MB, covering DIMACS-II clique ASCII+binary, an "Additional_cliques" set,
one BHOSLIB clique file `frb100-40`, DIMACS-derived `.col`/`.col.b` graph
coloring, bandwidth/multicoloring, fixed-set-coloring, BHOSLIB `frb*-mis`
vertex-cover/independent-set instances, a `clique_complement` vertex-cover
derivative set, random graphs, and SHRD/IEEE degree-constrained-spanning-tree
data) against the major external ecosystems named in TODO §§6-15.

All "instance counts" and "size" figures for external collections are taken
from secondary sources (search results, papers, mirror sites) since the
canonical DIMACS/CMU hosts are largely dead; they should be treated as
approximate until Phase 3 file-by-file reconciliation.

---

## 1. Summary table

| Collection | Problem | Years | Instances | Format | Authority/source | NPBench overlap | Current availability | Size | License | Known solutions | Recommendation | Reason |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Second DIMACS Challenge — Clique | Max Clique | 1992-1993 | ~80 named instances (`brock`, `c-fat`, `hamming`, `johnson`, `keller`, `MANN`, `p_hat`, `san`/`sanr`, `DSJC` clique-form, random `C*`, `gen*`) + `SOLUTIONS/` certificates | ASCII `.clq` + binary `.clq.b` (DIMACS II binary preamble/lower-triangular bitmatrix) | `archive.dimacs.rutgers.edu` FTP mirror (`pub/challenge/graph`), Volume 26 (Johnson & Trick, eds., AMS 1996) | Already largely hosted: `instances/clique/DIMACS_cliques` (66 `.clq.b`), `instances/clique/DIMACS_FTP` (101 files incl. `SOLUTIONS/`), `instances/clique/Additional_cliques` (37 files). Not yet verified file-by-file against the live FTP mirror; some ASCII `.clq` counterparts and a handful of the largest named families (e.g. certain `MANN_a*`, `keller6`, larger `p_hat1500-*`) were not confirmed present in the current inventory listing and should be checked in Phase 3. | Historical FTP tree partially survives at `archive.dimacs.rutgers.edu`; frequently re-mirrored (e.g. iridia.ulb.ac.be, solver repos on GitHub) | Whole collection is small (tens of MB) | No explicit license; historical academic-archive convention, redistribution widely practiced by solver papers/mirrors for 30+ years | Yes — original `SOLUTIONS/` directory + many later-improved bounds in literature (e.g. `frb100-40`/DIMACS clique proofs) | HOST | Already hosted; historically fragile origin; small size; NPBench should complete/verify the set rather than duplicate elsewhere |
| Second DIMACS Challenge — Coloring | Graph Coloring | 1992-1993 | ~70+ named instances (`DSJC`, `DSJR`, `flat`, `le450`, `queen`, `myciel`, `miles`, `games120`, `anna`/`david`/`homer`/`huck`/`jean` register-alloc graphs, `school1`) | ASCII `.col` + binary `.col.b` | Same DIMACS FTP archive; later redistributed via COLOR02/03/04 | Hosted: `instances/coloring/graph_color` (121 ASCII) + `graph_color_bin_format` (127 binary). Overlap with COLOR02/03/04 redistribution is high (see below); some coloring-specific families such as `le450` variants and `flat*` were not clearly identified in the current inventory and warrant a Phase 3 name-by-name check. | Same as above | Included in coloring size above (~70 MB combined ascii+binary) | Same as clique | Some proven chromatic numbers (small graphs); many `DSJC`/`flat`/`le450` remain open or only bounded — must be re-verified per instance, not copied from 1993 tables | HOST | Already hosted; historically important; small |
| COLOR02/03/04 (M. Trick et al.) | Graph Coloring + Fixed-Set Coloring + Multicoloring + Bandwidth Coloring + Bandwidth Multicoloring | 2002 (COLOR02, CP2002 workshop, Cornell) / 2003 (COLOR03, ISMP Copenhagen) / 2004 (special issue, *Discrete Applied Mathematics*) | Ordinary coloring: the DIMACS set plus additions (`queen`, `myciel`, `miles`, `school`, `wap01-08`, `zeroin`, `latin_square`, `qg.order*`, `abb313GPIA`/`ash331GPIA`/`will199GPIA`, `1-FullIns`..`5-FullIns`, `1-Insertions`..`4-Insertions`, `2-FullIns`, `qwhdec`, `r1000.1c`, geometric `GEOM*`); fixed/bandwidth/multicoloring subsets separately generated | ASCII `.col`; generator source for some families | `mat.gsia.cmu.edu/COLOR03/`, `mat.gsia.cmu.edu/COLOR/instances.html` (CMU host now defunct — DNS no longer resolves as of 2026-09; needs Internet Archive rescue) | High overlap already present: `instances/coloring/graph_color` includes `wap*`, `abb313GPIA`, `ash331GPIA`, `will199GPIA`, `queen*`, `miles*`, `games120`, `anna`/`david`/`homer`/`huck`/`jean`. `instances/coloring/graph_color_bin_format/*-Insertions_*.col.b` covers the FullIns/Insertions families. `instances/coloring/bandwidth_multicolor` (73 files, incl. `GEOM*`, `Instances_g` queen variants) and `instances/coloring/fixed_set_color` (30 files) appear to be NPBench's copy of the COLOR02/03/04 bandwidth-coloring / fixed-set-coloring tracks. Full family-by-family diff still needed (e.g. `latin_square`, `qg.order*`, `zeroin`, `r1000.1c`, `qwhdec` not obviously present). | **CMU host (`mat.gsia.cmu.edu`) is dead** (`getaddrinfo ENOTFOUND` as of this research). Must rely on Wayback Machine and third-party mirrors/solver-repo copies. This is exactly the "old university page going stale" risk TODO §6/§19 warns about. | Medium (comparable to DIMACS coloring set) | Unclear; academic archive, no explicit license | 2002-2004 workshop tables; many since superseded (`DSJC*`, `flat*`, `le450_25c` chromatic number history is actively studied) — must attribute per-instance | HOST (already partially done; complete + preserve via archival mirror) | High historical value, source going dark, NPBench already holds most of it — an ideal candidate for aggressive preservation before the last live/cached copies disappear |
| BHOSLIB / FRB (Ke Xu et al.) | Max Clique / Max Independent Set / Min Vertex Cover / (also used for coloring & SAT) | Introduced ~2004-2005 (model RB phase-transition random graphs) | ~41 core FRB graphs across families `frb30-15` .. `frb59-26` (5 instances per size point, e.g. `frb30-15-1`..`-5`), scaling from 450 vertices/83,198 edges up to ~4,000 vertices/~7M edges; NPBench currently holds only `frb100-40` (clique) plus 41 `frb*-mis` files under vertex_cover | DIMACS-style `.clq`/`.mis`/`.col` ASCII | Originally `nlsde.buaa.edu.cn/~kexu/benchmarks/graph-benchmarks.htm` (Beihang Univ., Ke Xu) — now best reached via cached/mirror copies (e.g. `vlsicad.eecs.umich.edu` cache, `iridia.ulb.ac.be/~fmascia/maximum_clique/BHOSLIB-benchmark` (currently 404, may be stale link), Penn State `turing.cs.hbg.psu.edu/txn131/vertex_cover.html`) | NPBench hosts `frb100-40` (clique, 92 MB — an outlier large instance famous for being open ~20 years before an optimality certificate; see arXiv:2609.02804 "frb100-40 After Two Decades") and a `frb*-mis` 41-file set (38 MB) under vertex_cover/benchmarks. The smaller `frb30-15`..`frb59-26` *clique*-formatted instances (as opposed to the `-mis` variants) do not appear present and are a plausible gap — needs file-by-file name check in Phase 3. | Original host defunct/unreliable; multiple secondary mirrors, none clearly canonical/stable | Full family ~tens of MB (small graphs) up to `frb100-40`'s 92 MB outlier | No explicit license found; long-standing academic redistribution norm | Yes — many exact optima published in original BHOSLIB papers (Xu, Boussemart, Hemery, Lecoutre 2005/2007) and re-verified since; `frb100-40` specifically resolved 2026 (arXiv:2609.02804) | HOST | Small, historically important, fragile/defunct original host, and NPBench already anchors part of the family — completing it is low-cost, high preservation value |
| PACE 2016 — Treewidth & Feedback Vertex Set | Treewidth (Track A) / Feedback Vertex Set (Track B) | 2016 | FVS track: 230 instances (per PACE slides); Treewidth track instance count not confirmed here | `.gr`/PACE graph format | `pacechallenge.org/2016/`, `github.com/PACE-challenge` | None currently in NPBench | Actively maintained via `PACE-challenge` GitHub org | Small-modest (graph instances, not massive) | Typically permissive/open on GitHub, not formally stated | Best-known solutions tracked via challenge results pages/IPEC proceedings | INDEX | Modern, actively maintained GitHub-hosted challenge; per TODO §13 PACE should mostly be indexed, not mirrored |
| PACE 2017 — Treewidth & Minimum Fill-In | Treewidth / Minimum Fill-In | 2017 | Not confirmed here | PACE graph format | `pacechallenge.org/2017/` | None | GitHub `PACE-challenge` org | Small-modest | Unclear | Challenge results/IPEC proceedings | INDEX | Same rationale |
| PACE 2018 — Steiner Tree | Steiner Tree in Graphs | 2018 | 3 tracks (2 exact + 1 heuristic); instance repo `PACE-challenge/SteinerTree-PACE-2018-instances` | STP-like/PACE format | `pacechallenge.org/2018/`, GitHub | None | GitHub, actively linked | Modest | Unclear | Yes, tracked per-track | INDEX | Steiner Tree is Tier-A candidate problem (TODO §16) but instances best indexed alongside SteinLib rather than hosted twice |
| PACE 2019 — Vertex Cover & Hypertree Width | Vertex Cover / Hypertree Width | 2019 | Not confirmed here | PACE format | `pacechallenge.org/2019/` | Vertex Cover overlaps conceptually with NPBench's existing BHOSLIB/`clique_complement` vertex-cover material, but these are separate, unrelated instance sets (modern PACE VC instances vs. classic BHOSLIB-derived ones) | GitHub | Modest | Unclear | Yes | INDEX | Modern maintained source; do not conflate with classic vertex-cover holdings |
| PACE 2020 — Treedepth | Treedepth | 2020 | ~200 instances (per `lkowalik/Treedepth-PACE-2020-instances`, ordered lexicographically by (n,m)) | `p tdp V E` format | `pacechallenge.org/2020/`, GitHub | None | GitHub, actively maintained | Modest | Unclear | Yes | INDEX | New Tier-C-adjacent problem; index only, not currently in NPBench's problem scope |
| PACE 2021 — Cluster Editing | Cluster Editing | 2021 | Not confirmed here (repo `Cluster-Editing-PACE-2021-instances`) | PACE format | `pacechallenge.org/2021/` | None | GitHub | Modest | Unclear | Yes | INDEX | Not in TODO's Tier A/B lists; index for completeness only |
| PACE 2022 — Directed Feedback Vertex Set | Directed Feedback Vertex Set | 2022 | Public + private instance archives (exact counts not confirmed) | METIS-style adjacency format | `pacechallenge.org/2022/tracks/` | None (NPBench has no DFVS material) | GitHub, verifier available | Modest | Unclear | Yes, per track results | INDEX | Tier-A candidate problem (DFVS); PACE is the natural authoritative modern source — index, do not fork a private copy |
| PACE 2023 — Twinwidth | Twinwidth | 2023 | Not confirmed here | PACE format | `pacechallenge.org/2023/` | None | GitHub | Modest | Unclear | Yes | INDEX | Tier-B candidate; index only |
| PACE 2024 — One-Sided Crossing Minimization | One-Sided Crossing Minimization | 2024 | Public GitHub test-instance repo referenced; exact count not confirmed | PACE bipartite-graph format | `pacechallenge.org/2024/`, DROPS/LIPIcs proceedings | None | GitHub | Modest | Unclear | Yes | INDEX | Tier-B candidate; index |
| PACE 2025 — Dominating Set | Dominating Set | 2025 | 100 public instances + 100 private evaluation instances | DIMACS-like `.gr` (`p ds n m` + edges); output = vertex list | `pacechallenge.org/2025/ds/`, `github.com/MarioGrobler/PACE2025-instances` | None | GitHub, verifier available | Modest | Not formally stated on page | Exact-track winners tracked in IPEC 2025 proceedings | INDEX | Tier-A candidate problem (Dominating Set); modern maintained source, TODO explicitly calls this out |
| PACE 2025 — Hitting Set | Hitting Set | 2025 | Companion track to Dominating Set (2025 dual-problem year) | PACE hypergraph format | `pacechallenge.org/2025/` | None | GitHub | Modest | Unclear | Yes | INDEX | Tier-B candidate problem |
| PACE 2026 — Maximum-Agreement Forest | Maximum-Agreement Forest (phylogenetics) | 2026 | Not confirmed here (challenge in progress/just concluding as of 2026-09) | PACE format (TBD) | `pacechallenge.org/2026/` | None | GitHub (challenge site live) | Unknown | Unclear | TBD (challenge results pending/recent) | INDEX | Newest PACE year, not in TODO's original Tier A/B/C lists but fits "modern maintained source, index" pattern |
| Network Repository (networkrepository.com) | Multiple (clique/IS/coloring/community graphs used as source data) | Ongoing | Tens of thousands of graphs | Varies (edge list, `.mtx`, etc.) | networkrepository.com | Occasional overlap where specific named benchmark graphs (e.g. some coloring/clique instances) are mirrored there | Actively maintained, huge | Enormous (many GB) | Mixed/unclear per-graph | Varies | INDEX (selectively) | TODO §15: index only specific established-benchmark selections, never bulk-clone; huge dataset, mixed provenance |
| SuiteSparse Matrix Collection | Source data for derived graph benchmarks | Ongoing | ~3,000+ matrices | `.mtx` | sparse.tamu.edu (Tim Davis) | None directly; only relevant if a specific clique/IS paper derives its graph from a named SuiteSparse matrix | Actively maintained | Large | Per-matrix, mostly open/academic | N/A | SKIP for v1 (record provenance only if a specific derived instance is later added) | TODO §15: do not indiscriminately copy; treat as upstream source only |
| SNAP (Stanford Large Network Dataset Collection) | Real-world graph datasets, some reused in MIS/clique experiments | Ongoing | Large | Edge list / `.txt.gz` | snap.stanford.edu/data | None | Actively maintained; now also mirrored via SuiteSparse | Large (GB-scale) | Mixed, mostly research-use | N/A | SKIP for v1 / INDEX individual established instances only if literature-cited | Real-world graph source, not itself a curated NP-hard optimization benchmark set |
| Graph500 | Synthetic large-scale graph generator/benchmark (BFS/SSSP HPC benchmark, not optimization) | Ongoing (benchmark since 2010) | Generator-based (R-MAT), scalable sizes | Generator output | graph500.org, github.com/graph500/graph500 | None | Actively maintained | Generator, no fixed dataset size | Open source (generator code) | N/A (HPC performance benchmark, not solution-quality benchmark) | SKIP | Graph500 measures HPC traversal performance, not NP-hard combinatorial-optimization solution quality; out of scope per TODO §0/§15 |
| SteinLib | Steiner Tree in Graphs | Introduced 1997, updated (SteinLib "updated library" paper) | Hundreds of instances across multiple sub-libraries (I080, I160, PUC, TSPFST, WRP, etc.) | STP format | steinlib.zib.de (Zuse Institute Berlin) | None (NPBench has no Steiner Tree data yet) | Believed still available via ZIB; needs a live-link check in Phase 3/5 | Modest-to-large depending on sub-library | Academic, redistribution generally permitted | Yes, extensive best-known-value tables maintained by SteinLib | INDEX first | TODO §15: "important candidate for Steiner Tree... likely INDEX first"; also feeds PACE 2018 |
| TSPLIB | Traveling Salesman Problem | Introduced 1990s, still referenced | ~100+ instances | TSPLIB format | Univ. Heidelberg (Gerhard Reinelt) | None; TSP is Tier-C in TODO §16 | Still available via mirrors; original Heidelberg host status should be reverified | Small-modest | Academic, longstanding informal redistribution | Yes, well-known optimal tours for most instances | SKIP for v1 | Per TODO §15: link under "Related Benchmark Libraries" rather than incorporate; would expand scope beyond graph/combinatorial optimization identity |
| SATLIB | Boolean Satisfiability | Introduced 1990s | Hundreds-thousands of CNF instances | DIMACS CNF | `www.cs.ubc.ca/~hoos/SATLIB/` (historical) | None; SAT explicitly out of initial scope (TODO §15) | Uncertain/possibly stale; needs Phase-later check only if ever revisited | Modest | Academic | Yes (many instances now trivial for modern solvers) | SKIP for v1 | Per TODO §15: "Do NOT add SAT benchmarks in the first modernization" — link only under Related Benchmark Libraries |
| 10th DIMACS Challenge — Graph Partitioning/Clustering | Graph Partitioning / Clustering | 2011-2012 | Large multi-source testbed (real-world + synthetic + generators: Walshaw archive, Delaunay, Kronecker, etc.) | METIS/Chaco/DIMACS graph formats | `www.cc.gatech.edu/dimacs10/` (10th DIMACS Challenge site), results published at 10th DIMACS Implementation Challenge Workshop | None | Site status should be reverified in Phase 5; historically ~20 GB testbed per TODO §14 | ~20 GB | Mixed provenance per sub-source | Partial (best-cut tables per sub-benchmark) | INDEX | TODO §14 explicitly cites this ~20GB testbed as the canonical example of an INDEX-not-HOST collection |
| DIMACS 9th Challenge — Shortest Paths | Shortest Path (polynomial-time) | 2005-2006 | N/A | N/A | dimacs.rutgers.edu | N/A | N/A | N/A | N/A | N/A | SKIP | Polynomial-time problem; explicitly out of scope per TODO §14 ("Not all are NP-hard... NPBench should NOT automatically include polynomial-time problems") |
| DIMACS 8th Challenge — TSP | TSP | 2000-2001 | N/A | N/A | dimacs.rutgers.edu | N/A | N/A | N/A | N/A | N/A | SKIP (see TSPLIB entry) | Overlaps with TSPLIB scope decision; Tier-C in TODO §16 |
| DIMACS 11th Challenge — Steiner Tree Problems | Steiner Tree | 2014 | N/A | N/A | dimacs.rutgers.edu (11th Challenge) | None | Needs live-link check | Unknown | Unclear | Likely yes, tied to SteinLib | INVESTIGATE | Directly relevant to Tier-A Steiner Tree candidate; should be reconciled together with SteinLib before deciding HOST/INDEX split |

Note on the "Additional_cliques" and "clique_complement" sets already in NPBench: these appear to be earlier curator-assembled supplementary collections (not obviously distinct upstream "collections" with their own authority page found during this research). They should be reconciled against the canonical DIMACS/COLOR family names in Phase 3 rather than treated as independent external ecosystems here.

---

## 2. Prose sections per major ecosystem

### 2.1 Second DIMACS Implementation Challenge (Clique, Coloring, Satisfiability), 1992-1993

The Second DIMACS Implementation Challenge ran September 1992 through a
workshop at DIMACS/Rutgers in October 1993, and specifically targeted
maximum clique, graph coloring, and satisfiability as canonical NP-hard
testbeds. Source code and benchmark data were distributed by anonymous FTP
from `dimacs.rutgers.edu` (`pub/challenge/graph`, `pub/djs`), and refereed
papers appeared in *Volume 26: Cliques, Coloring, and Satisfiability*
(Johnson & Trick, eds., AMS, 1996). The clique testbed (~80 named instances)
draws from coding theory, fault diagnosis, Keller's conjecture on hypercube
tilings, the Steiner triple problem, and random graphs; families such as
`brock`, `c-fat`, `hamming`, `johnson`, `keller`, `MANN`, `p_hat`, and `san`
originate here. The coloring testbed reuses many of the same graphs
(register-allocation graphs `anna`/`david`/`homer`/`huck`/`jean`, `queen*`,
`DSJC*`, `miles*`, `games120`) plus school-timetabling and other
application-derived graphs. NPBench already hosts large fractions of both
sub-collections (ASCII and DIMACS-II binary), including what looks like a
mirrored FTP tree with a `SOLUTIONS/` directory — this is exactly the kind
of "old FTP mirror" content the TODO's web-archaeology section (§6-7) wants
preserved. Because the DIMACS FTP archive survives only partially and
inconsistently across mirrors today, **HOST** remains correct, but Phase 3
should do a byte-level reconciliation against `archive.dimacs.rutgers.edu`
(and secondary mirrors such as `iridia.ulb.ac.be/~fmascia/maximum_clique/`)
to confirm no named family or SOLUTIONS certificate is missing, and that
binary/ASCII pairs are consistent.

Sources: [DIMACS Implementation Challenges](http://archive.dimacs.rutgers.edu/Challenges/), [Volume 26: Cliques, Coloring and Satisfiability](http://archive.dimacs.rutgers.edu/Volumes/Vol26.html), [DIMACS benchmark set mirror](https://iridia.ulb.ac.be/~fmascia/maximum_clique/DIMACS-benchmark).

### 2.2 COLOR02 / COLOR03 / COLOR04 (Michael Trick et al.)

COLOR02/03/04 is a linked series (a CP2002 computational symposium at
Cornell, an ISMP2003 session in Copenhagen, and a 2004 special issue of
*Discrete Applied Mathematics*) organized to give graph-coloring algorithms
a common, evolving testbed beyond the original 1993 DIMACS set, and to
extend it to fixed-set coloring, multicoloring, bandwidth coloring, and
bandwidth multicoloring variants. It is widely cited as, together with the
original DIMACS instances, "the most widely used benchmark instances for
assessing the performance of graph coloring algorithms." Its authoritative
host, `mat.gsia.cmu.edu` (Carnegie Mellon, Michael Trick's old page), **no
longer resolves in DNS** as of this research (2026-09) — a textbook case of
the "old university/personal faculty page" fragility the TODO's web
archaeology section warns about, and a strong argument for treating what
NPBench already holds as a preservation asset rather than something to
re-fetch from the origin. NPBench's `graph_color`, `graph_color_bin_format`,
`bandwidth_multicolor`, and `fixed_set_color` directories collectively look
like a substantial prior capture of this collection (FullIns/Insertions
family, `wap01-08`, `GEOM*` bandwidth series, `queen*_*g` bandwidth
multicoloring variants, `abb313GPIA`/`ash331GPIA`/`will199GPIA`).
Recommendation is **HOST** (already largely done) with a priority action to
locate an Internet Archive Wayback Machine snapshot of `mat.gsia.cmu.edu`
to fill any remaining family gaps (e.g. `latin_square`, `qg.order*`,
`zeroin`, `r1000.1c`, `qwhdec` were referenced in the literature but not
clearly identified in the current inventory) before that last copy of the
page disappears from caches entirely.

Sources: [COLOR03](https://mat.gsia.cmu.edu/COLOR03/) (site itself now unreachable; cite for provenance), [Michael Trick's DIMACS submission on clique/coloring literature](http://archive.dimacs.rutgers.edu/pub/netflow/submit/trick.text).

### 2.3 BHOSLIB / FRB (Ke Xu et al.)

BHOSLIB ("Benchmarks with Hidden Optimum Solutions") is a set of graphs
generated from the phase-transition region of the random model RB, and is
used interchangeably for Maximum Clique, Maximum Independent Set, Minimum
Vertex Cover, and (on a complement/derived basis) graph coloring and SAT.
The classic FRB naming convention (`frb30-15` through `frb59-26`, each with
5 random instances per size point) ranges from 450 vertices/83,198 edges up
to roughly 4,000 vertices/7,000,000 edges. Because MIS(G), MVC(G), and
Clique(complement(G)) are mathematically related on the *same* graph
(α(G)+τ(G)=|V|; clique in G's complement = independent set in G), TODO §9
correctly warns against storing three redundant copies — NPBench's existing
split between a clique-format `frb100-40` and a separate `frb*-mis`
vertex-cover set already risks exactly this duplication and should be
reconciled with explicit relationship metadata rather than 3x storage. The
originating host (`nlsde.buaa.edu.cn/~kexu/benchmarks/`) appears to be
unreliable/defunct today; secondary mirrors (Penn State, various solver
repos, `iridia.ulb.ac.be`) are inconsistent in what they still serve. Given
BHOSLIB's outsized historical importance — `frb100-40` alone remained an
*open* maximum-clique instance for roughly two decades before a 2026
optimality certificate (arXiv:2609.02804) — and its small total footprint,
**HOST** is the right call; NPBench should complete the missing
`frb30-15`..`frb59-26` clique-format instances (5 replicates each) that are
not yet present alongside the existing `frb100-40` and `frb*-mis` sets.

Sources: [BHOSLIB via cached UMich mirror](http://vlsicad.eecs.umich.edu/BK/Slots/cache/www.nlsde.buaa.edu.cn/~kexu/benchmarks/graph-benchmarks.htm), [Penn State Vertex Cover Benchmark Instances](https://turing.cs.hbg.psu.edu/txn131/vertex_cover.html), ["frb100-40 After Two Decades: An Optimality Certificate and a Preregistered Search Study"](https://arxiv.org/html/2609.02804).

### 2.4 PACE Challenge ecosystem (2016-2026)

The authoritative year-by-year mapping (confirmed directly from
`pacechallenge.org/past/`, which supersedes any prior assumption including
the year/problem list in TODO §13 itself, which is imprecise about several
years) is:

| Year | Problem(s) |
|---|---|
| 2016 | Treewidth (Track A) and Feedback Vertex Set (Track B) |
| 2017 | Treewidth and Minimum Fill-In |
| 2018 | Steiner Tree |
| 2019 | Vertex Cover and Hypertree Width |
| 2020 | Treedepth |
| 2021 | Cluster Editing |
| 2022 | Directed Feedback Vertex Set |
| 2023 | Twinwidth |
| 2024 | One-Sided Crossing Minimization |
| 2025 | Dominating Set and Hitting Set |
| 2026 | Maximum-Agreement Forest |
| 2027 (announced) | k-Path |

Each year is run by the PACE steering committee (founded Fall 2015),
publishes exact and heuristic tracks with strict time/memory limits, hosts
public instances plus (usually) a held-out private evaluation set, provides
verifiers, and reports results at IPEC. Instances and tooling live on
GitHub under the `PACE-challenge` organization and per-year repos (e.g.
`PACE-challenge/SteinerTree-PACE-2018-instances`,
`MarioGrobler/PACE2025-instances`, `lkowalik/Treedepth-PACE-2020-instances`)
— i.e. an actively maintained, versioned, modern host. Per TODO §13's own
guidance ("PACE should mostly be INDEXED unless there is a good archival
reason to mirror it"), and because every year is already durably preserved
on GitHub with no sign of link rot, **every PACE year is recommended
INDEX**, not HOST. NPBench should record, per year: problem, tracks, exact
GitHub instance-repo URL, verifier link, and IPEC proceedings citation, and
link out rather than mirror. The years matching NPBench's Tier-A/B problem
list (Dominating Set 2025, DFVS 2022, Hitting Set 2025, Steiner Tree 2018,
Twinwidth 2023, One-Sided Crossing Minimization 2024) are the highest
near-term value for NPBench's problem pages/search filters; Treewidth,
Treedepth, Cluster Editing, Minimum Fill-In, and k-Path are lower priority
(not in TODO's Tier A/B) but should still be indexed for completeness of
the "PACE per-year" collection pages envisioned in TODO §28.

Sources: [About · PACE Challenge](https://pacechallenge.org/about/), [Past Challenges · PACE Challenge](https://pacechallenge.org/past/), [PACE 2025 - Dominating Set](https://pacechallenge.org/2025/ds/), [PACE 2022 - Track Details](https://pacechallenge.org/2022/tracks/), [PACE-challenge GitHub org](https://github.com/PACE-challenge).

### 2.5 Other ecosystems (TODO §15, brief pass)

- **Network Repository** (networkrepository.com) — tens of thousands of
  real-world/synthetic graphs across many domains; some clique/coloring/IS
  benchmark instances are mirrored there incidentally. **INDEX selectively**
  (only specific instances already established in optimization literature),
  never bulk-import.
- **SuiteSparse Matrix Collection** (sparse.tamu.edu) — a general sparse
  matrix repository (Tim Davis, Texas A&M); some graph benchmarks in the
  literature are *derived from* specific named SuiteSparse matrices.
  **SKIP for v1**; record provenance only if/when a specific derived
  instance is deliberately added later.
- **SNAP** (snap.stanford.edu/data) — large real-world network datasets,
  now also mirrored inside SuiteSparse. Used as upstream data for some
  modern MIS/clique experiments but is not itself a curated NP-hard
  optimization benchmark suite. **SKIP for v1 / INDEX per-instance** only
  when literature-established.
- **Graph500** (graph500.org) — an HPC traversal-performance benchmark
  (BFS/SSSP on R-MAT synthetic graphs), not a solution-quality
  combinatorial-optimization benchmark. **SKIP** — out of scope for
  NPBench's identity regardless of size.
- **SteinLib** (steinlib.zib.de) — the standard Steiner Tree in Graphs
  benchmark library, feeding directly into PACE 2018 and DIMACS's own 11th
  Challenge (2014). Since Steiner Tree is a Tier-A candidate problem for
  NPBench, SteinLib deserves real attention, but as an actively maintained
  external library it should be **INDEX first**, consistent with TODO §15's
  explicit guidance; hosting could be revisited later if the ZIB host shows
  DIMACS-style fragility.
- **TSPLIB** — historically important TSP benchmark library (Univ.
  Heidelberg). TSP is Tier-C in TODO §16. **SKIP for v1**; list under a
  future "Related Benchmark Libraries" section rather than incorporate.
- **SATLIB** — the standard SAT benchmark library. SAT is explicitly
  excluded from the first modernization per TODO §15. **SKIP for v1**; list
  under "Related Benchmark Libraries" only.
- **10th DIMACS Challenge (Graph Partitioning/Clustering, 2011-2012)** —
  cited directly in TODO §14 as a ~20 GB testbed and the canonical example
  of "index, don't host." **INDEX.**
- **9th DIMACS Challenge (Shortest Paths)** and **8th DIMACS Challenge
  (TSP)** — shortest paths is polynomial-time (**SKIP**, per TODO §14's
  explicit warning against including P-time DIMACS challenges); TSP
  overlaps with the TSPLIB decision above (**SKIP for v1**).
- **11th DIMACS Challenge (Steiner Tree Problems, 2014)** — directly
  relevant to the Tier-A Steiner Tree candidate and to SteinLib; live-link
  status not verified in this pass. **INVESTIGATE** in Phase 3/5 alongside
  SteinLib before deciding a HOST/INDEX split.

Sources: [SNAP - Stanford Large Network Dataset Collection](https://snap.stanford.edu/data/), [SNAP - SuiteSparse Matrix Collection](https://sparse.tamu.edu/SNAP), [Graph 500 Networks - Network Data Repository](https://networkrepository.com/graph500.php), [graph500/graph500 GitHub](https://github.com/graph500/graph500), [SuiteSparse GitHub](https://github.com/DrTimothyAldenDavis/SuiteSparse), [mastqe/tsplib GitHub mirror](https://github.com/mastqe/tsplib).

---

## 3. Key risks / follow-ups for Phase 3

1. `mat.gsia.cmu.edu` (COLOR02/03/04's canonical host) is dead in DNS as of
   this research. Locate a Wayback Machine snapshot (this environment could
   not reach `web.archive.org` directly) and cross-check family names
   before the last cached copies vanish.
2. BHOSLIB's original host (`nlsde.buaa.edu.cn/~kexu/...`) and the
   `iridia.ulb.ac.be/~fmascia/maximum_clique/BHOSLIB-benchmark` mirror both
   showed signs of being unreliable/404 during this research session;
   confirm a working live mirror and complete the `frb30-15`..`frb59-26`
   set.
3. TODO §13's own year/problem sketch for PACE differs from the
   authoritative `pacechallenge.org/past/` mapping in several years (e.g.
   2016 is Treewidth **and** FVS, not FVS alone; 2019 is Vertex Cover **and**
   Hypertree Width, not just "verify"; 2020 is Treedepth, not unspecified;
   2021 is Cluster Editing). Use the table in §2.4 above as the corrected
   reference going forward.
4. NPBench's existing `Additional_cliques` and `vertex_cover/clique_complement`
   directories need to be reconciled against canonical DIMACS/BHOSLIB family
   names (content-based, per TODO §18) rather than assumed to be a distinct
   external collection — this report treats them as NPBench-internal
   supplementary sets pending that reconciliation.
