#import "@preview/cetz:0.4.2": canvas, draw

#set document(title: "NPBench: A Curated Website and Verifiable Benchmark Archive for Combinatorial Optimization", author: ("ThanhVu Nguyen",))
#set page(
  paper: "us-letter",
  margin: (top: 0.9in, bottom: 0.9in, left: 0.95in, right: 0.95in),
  numbering: "1",
  number-align: center,
)

#set text(font: "Liberation Serif", size: 11pt)
#set par(justify: true, leading: 0.54em, spacing: 0.82em)
#set heading(numbering: "1.", supplement: [§])
#show ref: it => {
  let el = it.element
  if el != none and el.func() == heading {
    link(el.location(), [§#numbering("1.1", ..counter(heading).at(el.location()))])
  } else { it }
}
#set math.equation(numbering: "(1)")
#set list(indent: 1em)
#set enum(indent: 1em)

#show heading: set block(below: 0.52em, above: 0.9em)
#show figure.caption: it => text(0.88em, it)
#show figure.where(kind: image): set figure(supplement: [Fig.])
#show figure.where(kind: table): set figure(supplement: [Tab.])
#show figure.where(kind: table): set figure.caption(position: top)
#show raw.where(block: false): it => box(fill: rgb("#f3f3f3"), inset: (x: 1.5pt), radius: 2pt, text(size: 0.88em, it))
#show raw.where(block: true): it => block(breakable: false, fill: rgb("#f7f7f7"), stroke: 0.5pt + luma(215), inset: 6pt, radius: 2pt, width: 100%, text(size: 0.82em, it))
#show bibliography: set text(size: 0.88em)
#show bibliography: set par(leading: 0.44em, spacing: 0.38em)
#show link: it => text(fill: rgb("#1a4d8f"), it)

#let paragraph(title, body) = {
  text(weight: "bold")[#highlight(fill: gray.lighten(70%))[#title] ]
  body
}

#let npbench = smallcaps("NPBench")
#let toprule = table.hline(stroke: 0.08em)
#let midrule = table.hline(stroke: 0.05em)
#let bottomrule = table.hline(stroke: 0.08em)
#let screenshot(path, width: 94%) = box(
  stroke: 0.6pt + luma(195),
  radius: 2pt,
  clip: true,
  image(path, width: width),
)

#align(center)[
  #text(size: 1.38em)[*#npbench: A Curated Website and Verifiable Benchmark Archive for Combinatorial Optimization*]
  #v(0.35em)
  #text(size: 1.05em)[ThanhVu Nguyen]
  #v(0.1em)
  #text(size: 0.92em, fill: luma(70))[George Mason University · `tvn@gmu.edu`]
]

#v(0.22em)

#paragraph[Abstract][
  Empirical evaluation of algorithms for NP-hard combinatorial optimization relies on benchmark suites accumulated over more than three decades.
  In practice, these benchmarks are scattered across competition sites, personal web pages, journal supplements, and dead FTP servers.
  Identical graphs also circulate in incompatible formats with undocumented header quirks, while hand-maintained web tables merge feasible heuristic values, planted generator targets, and proven optima into a single column without citations.
  We present #npbench, a live website (#link("https://npbench.roars.dev/")[`https://npbench.roars.dev/`]), curated archive, and verification toolkit.
  We preserve classic suites as immutable files, index active external collections through checksum-pinned manifests, unify equivalent graphs and complements across encodings, and separate feasible solutions from optimality proofs with full citation history.

  Our catalog indexes 2,015 benchmark records across 18 collections, 196 families, and 12 NP-hard problems.
  We host 1,496 records locally (1,244 archival files totaling 824 MiB) and link 519 external inputs from Biq Mac, PACE 2025, TSPLIB95, and KPLIB.
  Grouping results by problem objective and canonical graph identity produces 2,325 entries, including 1,458 sourced entries backed by 1,736 citations, 345 solver credits, and 325 proof-solver credits.
  We further provide an interactive zero-server search interface, a compact 45-page static website with `schema.org` dataset metadata, a static JSON and CSV API, a CLI and Python library, an independent solution verifier, a daily automated DOI discovery and community submission pipeline, and CI checks over 2,388 verified solver runs on 112 graph-and-problem pairs.
]

#paragraph[Keywords][Combinatorial optimization, Graph benchmarks, Provenance, Solution verification, Reproducibility, DIMACS]

= Introduction <sec:intro>

Empirical research on NP-hard combinatorial optimization depends on shared benchmark collections whose inputs, encodings, and reference bounds remain stable over decades.
Classic suites from the Second DIMACS Implementation Challenge~@johnson1996cliques, Michael Trick's COLOR02/03/04 workshops~@trick2002color, the BHOSLIB hidden-optimum generators~@xu2007random, and degree-constrained spanning tree (DCST) testbeds~@krishnamoorthy2001comparison still anchor evaluations of modern solvers.
Alongside newer libraries such as TSPLIB~@reinelt1991, Biq Mac~@wiegele2007, KPLIB~@kplib, and PACE~@pace2025, these collections let researchers test exact branch-and-bound solvers, branch-and-price frameworks, and metaheuristics on common hard inputs~@prosser2012exact @walteros2020why @zheng2026advancing.
Preserving these benchmarks cleanly allows the community to track thirty years of algorithmic progress on a shared yardstick.

Despite their importance, working with combinatorial optimization benchmarks remains surprisingly error-prone.
Consider a researcher evaluating a new graph coloring algorithm on the standard DIMACS instances.
Searching common archives turns up four separate files named `DSJC1000.5` across coloring and clique directories (in ASCII `.col`, ASCII `.clq`, and binary `.col.b` formats), and two of them declare twice as many edges in their headers as the others.
Even after choosing one file, an online table may list `82` next to `DSJC1000.5` without saying whether 82 is a proven chromatic number or merely the best known coloring.
It may also omit the current lower bound, the solver that found the 82-coloring, and the paper to cite.
Across dozens of graphs and multiple problem objectives, these ambiguities quietly distort experimental comparisons.

== Motivations: Why Existing Benchmark Resources Fall Short <sec:motivations>

We built #npbench to address six recurring failures we observed across the combinatorial optimization literature, existing benchmark websites, and solver competitions.

- *Fragmentation across literature, websites, and competitions.*
  Canonical benchmarks are scattered across competition portals (e.g., DIMACS, COLOR, PACE, and CG:SHOP), faculty homepages, journal appendices, theses, and personal GitHub repositories.
  A researcher comparing algorithms across closely related problems (e.g., maximum clique, maximum independent set, minimum vertex cover, and graph coloring) must assemble files from disconnected sites with incompatible naming schemes and metadata.

- *Link rot and vanishing archival hosts.*
  Many classic collections outlive the servers that originally hosted them.
  During our 2026 audit, the canonical COLOR02/03/04 host (`mat.gsia.cmu.edu`) failed DNS resolution, while original BHOSLIB pages (`nlsde.buaa.edu.cn`) and mirrors (`iridia.ulb.ac.be`) returned dead links or intermittent errors.
  Without deliberate preservation, widely cited testbeds risk vanishing or fracturing into unverified third-party copies.

- *Duplicate graphs, incompatible encodings, and undocumented quirks.*
  Identical graphs circulate simultaneously in ASCII `.col`, ASCII `.clq`, packed DIMACS binary `.b`, and complement files.
  Historical files also carry widespread structural quirks, e.g., headers that count every undirected edge twice, nonstandard `p`-prefixed edge records, reciprocal `(u, v)` and `(v, u)` arcs, self-loops, malformed binary preambles, and zero-based vertex IDs in `.sol` certificates paired with one-based graphs.
  Loading a directory naively can silently double-count duplicate graphs or misread edge counts.

- *Conflated solution tables and missing optimality status.*
  Hand-maintained web tables routinely merge three distinct forms of evidence into one column: feasible heuristic values (which prove only a one-sided bound), generator-planted targets (which reflect construction intent), and proven optima backed by dual bounds.
  Tables also rarely separate the solver that discovered the best known solution (BKS) from the exact method that proved optimality.

- *Lack of machine-checkable witnesses and standard tooling.*
  Published tables seldom link reported values to checkable witnesses, and few archives provide unified APIs, command-line tools, converters, or independent solution verifiers.
  Every research group ends up writing ad-hoc parsers, download scripts, and checkers, introducing subtle bugs across papers.

- *Lost provenance and unclear licensing.*
  As benchmark tarballs pass between labs, upstream attributions, generator notes, and licensing details disappear.
  Researchers struggle to credit original creators properly, while curators risk mislabeling undocumented historical data as permissively licensed.

== Project Goals <sec:goals>

To solve these problems systematically, we designed #npbench around six concrete goals.

- *G1: Comprehensive, durable coverage via a dual Host/Index model.*
  We preserve endangered historical suites (e.g., DIMACS-II, COLOR02/03/04, BHOSLIB, and SHRD/IEEE DCST) as immutable, checksummed files in our repository.
  At the same time, we link actively maintained external suites (e.g., Biq Mac, PACE 2025, TSPLIB95, and KPLIB) through SHA-256 manifests so we avoid stale forks.

- *G2: Fast, intuitive web navigation and automated discovery.*
  We deliver a minimalist, zero-server static website with instant search, faceted filtering, collection-grouped instance links, and `schema.org` structured dataset metadata.
  We also run a daily automated discovery feed tracking newly registered dataset and paper DOIs alongside community-submitted sources for maintainer review.

- *G3: Rigorous, citation-backed tracking of best known results and proofs.*
  We maintain an append-only history of literature citations for each objective.
  Our schema explicitly separates best known feasible solutions, opposing proven bounds, absolute optimality gaps, author-reported targets, and independent solver versus proof-solver credits.

- *G4: Canonical graph identity and non-destructive structural auditing.*
  We detect duplicate encodings and verified graph complements automatically via normalized graph hashing.
  We never edit archival bytes; instead, we record all format quirks as structured audit metadata.

- *G5: First-class programmatic access, conversion, and independent verification.*
  We expose the full catalog through a static JSON and CSV API, a Python library, a CLI, format converters, and an independent solution verifier.
  We also publish checked solver comparison tables linked directly to witness files.

- *G6: Transparent provenance, licensing honesty, and continuous validation.*
  We preserve per-collection citations and record licensing honestly (treating missing upstream licenses as unknown).
  We enforce repository invariants via automated continuous-integration (CI) gates on every commit and pull request.

== Contributions and Paper Roadmap <sec:roadmap>

#npbench is a structured, verifiable benchmark platform live at #link("https://npbench.roars.dev/")[`https://npbench.roars.dev/`] and open-sourced at #link("https://github.com/dynaroars/npbench")[`https://github.com/dynaroars/npbench`].
In this paper, we make four main contributions: (i) we describe our curation policy, provenance tracking, and coverage across 2,015 records, 18 collections, 196 families, and 12 NP-hard problems (@sec:collections); (ii) we detail our deterministic build pipeline, non-destructive structural audit, canonical graph identity hashing, and CI gates (@sec:architecture); (iii) we present our evidence model separating feasible bounds, optimality proofs, and author-reported targets across 2,325 objective entries, illustrated with case studies (@sec:evidence); and (iv) we walk through our live website, daily DOI discovery feed, static API, CLI/Python tooling, solution verifier, and solver comparison harness (@sec:capabilities).
We then contrast #npbench with related repositories (@sec:related), discuss current boundaries and our roadmap (@sec:limits), and conclude (@sec:conclusion).

= Benchmark Collections and Curation Policy <sec:collections>

An algorithm that performs well on uniform random graphs can behave very differently on structured instances from register allocation, course scheduling, geometric intersections, or phase-transition constraint satisfaction.
We therefore curate diverse benchmark families spanning both classic graph problems and broader discrete optimization tasks.
We also preserve explicit graph complements so researchers can evaluate maximum clique, maximum independent set (MIS), and minimum vertex cover (MVC) solvers on equivalent inputs.

== Host-vs.-Index Curation Policy <sec:curation-policy>

Traditional benchmark websites typically consist of hand-edited static HTML tables linking directly to raw files.
Manually maintaining such pages does not scale across thousands of instances, multiple optimization objectives per graph, and continually evolving literature bounds.
At the same time, mirroring every active external benchmark library locally wastes storage and creates stale forks whenever upstream maintainers publish updates.

To grow our archive systematically without bloating the repository or duplicating active upstream portals, we scouted 27 major combinatorial optimization collections in `catalog/candidates.json`.
We assigned each candidate collection one of four explicit curation policies:

- *`HOST` (4 suites):* Endangered or unmaintained classic collections whose original hosts are offline or unstable (Second DIMACS Clique, Second DIMACS Coloring, COLOR02/03/04, and BHOSLIB/FRB).
  We archive these files directly inside #npbench as immutable bytes.
- *`INDEX` (16 suites):* Actively maintained challenge portals and benchmark libraries, e.g., PACE 2016--2026, TSPLIB, SteinLib, Network Repository, and the 10th DIMACS Challenge.
  We index selected suites via checksum-pinned metadata manifests so users download canonical upstream files on demand.
- *`SKIP` (6 suites):* Multi-gigabyte or out-of-scope collections better served by their dedicated platforms (SuiteSparse, SNAP, Graph500, SATLIB, and the 8th and 9th DIMACS Challenges).
  For convenience, we still provide optional conversion scripts for selected SNAP networks.
- *`INVESTIGATE` (1 suite):* Collections awaiting further scope or licensing review (11th DIMACS Steiner Tree Challenge).

== Hosted Archival Collections <sec:hosted>

#figure(
  text(size: 0.82em, table(
    columns: 5,
    align: (left, left, right, left, left),
    stroke: none,
    inset: (x: 3.5pt, y: 2.2pt),
    toprule,
    table.header[Collection ID][Problems][Recs][Primary source][Provenance / data status],
    midrule,
    [`shrd-dcst`], [DCST], [472], [Krishnamoorthy et al.~@krishnamoorthy2001comparison], [Archived, cited],
    [`color-bandwidth-multicoloring`], [BW, MC], [365], [COLOR02/03/04~@trick2002color], [Per-family upstream],
    [`dimacs-color-coloring`], [COL], [254], [DIMACS-II~@johnson1996cliques, COLOR~@trick2002color], [Archived, cited],
    [`clique-complement-derived`], [MVC, MIS], [78], [Periannan MS thesis (DIMACS)], [Derived complement],
    [`dimacs-ii-clique`], [CLQ], [66], [DIMACS-II binary~@johnson1996cliques], [Archived, cited],
    [`dimacs-ii-clique-ftp-mirror`], [CLQ], [66], [DIMACS-II FTP mirror~@johnson1996cliques], [Archived, cited],
    [`bhoslib-clique`], [CLQ, COL], [41], [BHOSLIB / Model RB~@xu2007random], [Archived, cited],
    [`bhoslib-mis`], [MVC, MIS], [41], [BHOSLIB / Model RB~@xu2007random], [Archived, cited],
    [`color-additional-cliques`], [CLQ], [37], [Trick COLOR02 ASCII~@trick2002color], [Archived, cited],
    [`color-fixed-set-coloring`], [FSC], [30], [COLOR02/03/04~@trick2002color], [Per-family upstream],
    [`ieee-dcst`], [DCST], [22], [Historical DCST archive], [Citation pending],
    [`dimacs-ii-volume-color`], [COL], [11], [DIMACS Vol. 26~@johnson1996cliques], [Archived, cited],
    [`coloring-unknown-provenance`], [COL], [8], [Unconfirmed directory], [Unknown provenance],
    [`dimacs-dfmax-benchmark`], [None], [5], [DIMACS `dfmax` CPU timing], [Archived, historical],
    midrule,
    [*Total hosted catalog*], [*8 problems*], [*1,496*], [*14 collections, 152 families*], [*1,244 files (824 MiB)*],
    bottomrule,
  )),
  caption: [
    Hosted archival collections in `catalog/collections.json` (1,496 records across 152 families and 1,244 immutable files totaling 863,827,380 bytes).
    Abbreviations denote graph coloring (COL), bandwidth coloring (BW), multicoloring (MC), fixed-set coloring (FSC), maximum clique (CLQ), maximum independent set (MIS), minimum vertex cover (MVC), and degree-constrained spanning tree (DCST).
  ],
) <tab:collections>

@tab:collections summarizes the 14 collections hosted directly under `instances/`.
Our archive stores 1,244 immutable files (863,827,380 bytes, roughly 824 MiB), comprising 1,142 benchmark input files and 102 companion artifacts (e.g., `.sol` witnesses, original `README` notes, and legacy C tools such as `asc2bin`, `bin2asc`, and `dfmax`).
Those 1,142 benchmark files expand into 1,496 catalog records because each of the 118 SHRD spanning-tree files specifies four distinct degree bounds, producing 472 `shrd-dcst` records.

Our provenance audit (`PROVENANCE.md`) resolved two previously unattributed directories whose origins were initially unclear.
Inspecting file header comments confirmed that `color-additional-cliques` redistributes 37 DIMACS-II clique graphs in ASCII from Michael Trick's COLOR02 page, preserving generator credits to Brockington, Culberson, Sanchis, and Trick.
Likewise, dated `README` entries and converter code showed that `clique-complement-derived` was produced in April 2007 by Muthubharathi Periannan for an MS thesis at Penn State Harrisburg supervised by Thang Bui.
We license our own code, build scripts, and website under the MIT License while explicitly excluding third-party files under `instances/`, where per-collection provenance and redistribution norms are documented honestly.

== Linked On-Demand Collections and Reconstructed Datasets <sec:linked>

#figure(
  text(size: 0.84em, table(
    columns: 6,
    align: (left, left, right, right, left, left),
    stroke: none,
    inset: (x: 4pt, y: 2.2pt),
    toprule,
    table.header[Collection ID][Problem][Recs][Families][Upstream source][Reference bounds],
    midrule,
    [`biqmac`], [Max-Cut], [178], [25], [Biq Mac Library~@wiegele2007], [178 proven optima],
    [`kplib`], [0--1 Knapsack], [130], [13], [KPLIB (`likr/kplib`)~@kplib], [130 exact DP optima],
    [`tsplib`], [Symmetric TSP], [111], [5], [TSPLIB95~@reinelt1991], [111 proven optima],
    [`pace-ds`], [Min. Dominating Set], [100], [1], [PACE 2025 Exact Track~@pace2025], [Open (0 recorded)],
    midrule,
    [*Total linked*], [*4 problems*], [*519*], [*44*], [*SHA-256 manifest (`on-demand.json`)*], [*419 proven optima*],
    bottomrule,
  )),
  caption: [
    External collections indexed via checksum-pinned on-demand manifests in `catalog/on-demand.json`.
    Combined with the 14 hosted collections (@tab:collections), our catalog contains 2,015 records across 18 collections, 196 families (152 hosted plus 44 linked), and 12 problems.
  ],
) <tab:linked>

@tab:linked details the four external collections indexed through `catalog/on-demand.json`, adding 519 records and 44 families across four NP-hard problems.
We index 178 weighted Max-Cut graphs from the Biq Mac Library~@wiegele2007, all 111 symmetric traveling salesman problem (TSP) instances from TSPLIB95~@reinelt1991 (spanning five distance types: `ATT`, `CEIL_2D`, `EUC_2D`, `EXPLICIT`, and `GEO`), 100 public exact-track graphs for minimum dominating set from PACE 2025~@pace2025, and 130 0--1 knapsack instances from KPLIB~@kplib.
For KPLIB, we select ten 50-item instances ($R = 1000$, seeds `0`--`9`) from each of 13 correlation families.
Every linked entry stores its upstream HTTPS URL, uncompressed byte size, and 64-character SHA-256 hash; when requested via our CLI or Python library, #npbench downloads the file, verifies its checksum, and caches it locally under `build/benchmarks/`.

Beyond these 18 cataloged collections, we include deterministic reconstruction and conversion scripts for three important graph sources:

- *BHOSLIB binary complements (`scripts/bhoslib.py`).*
  BHOSLIB distributes 41 independent-set files (`frb30-15` through `frb59-26` plus `frb100-40.mis`), while public mirrors frequently omit the corresponding clique binaries other than `frb100-40.clq`.
  We reconstruct all 40 missing DIMACS binary clique complements deterministically (eight parameter pairs, five instances each), and `--check` validates every binary byte-for-byte against our hosted copy or Xu's original archives.
- *DIMACS `Insertions` binary preamble recovery.*
  Eleven binary coloring files in the `Insertions` family count the first zero byte of row 1 inside their declared preamble length.
  Our parser recovers this byte automatically, and regression tests verify every decoded edge against the corresponding ASCII `.col` copies.
- *Optional sparse and geometric graph converters.*
  We provide checksum-verified downloaders and converters for five sparse SNAP networks~@leskovec2014snap (`ca-GrQc` at 5,242 vertices up to `web-Stanford` at 281,903) and selected instances from the 225 CG:SHOP 2022 segment-intersection problems~@fekete2022cgshop (e.g., `reecn3382` with 3,382 vertices and 1,366,668 edges).

= System Architecture and Data Pipeline <sec:architecture>

We designed #npbench so that every user-facing artifact is generated deterministically from a small set of version-controlled source inputs.
This includes all catalog JSON files, the client-side search index, 45 published HTML pages, the static JSON/CSV API, and solver comparison CSVs.
We never hand-edit generated files, and the platform requires no backend database or dynamic application server.

== End-to-End Deterministic Build Pipeline <sec:pipeline>

#figure(
  canvas(length: 0.96cm, {
    import draw: *

    let box-style = (stroke: 0.75pt + black, fill: white, radius: 0.08)
    let pipe-style = (stroke: 0.75pt + black, fill: luma(244), radius: 0.08)
    let out-style = (stroke: 0.75pt + rgb("#1d4f8a"), fill: rgb("#eef4fb"), radius: 0.08)
    let ci-style = (stroke: (paint: luma(70), thickness: 0.75pt, dash: "dashed"), fill: luma(250), radius: 0.08)

    // Column headers
    content((2.3, 6.45), text(size: 8.6pt, weight: "bold")[Versioned Sources])
    content((8.1, 6.45), text(size: 8.6pt, weight: "bold")[Deterministic Build Pipeline])
    content((14.0, 6.45), text(size: 8.6pt, weight: "bold")[Generated Outputs & Interfaces])

    // Left column: Sources (x: 0.0 .. 4.6)
    rect((0.0, 4.9), (4.6, 6.05), ..box-style, name: "src-inst")
    content("src-inst", align(center, text(size: 7.7pt)[*Immutable Archive*\ `instances/` (1,244 files)\ 824 MiB, untouched bytes]))

    rect((0.0, 3.5), (4.6, 4.65), ..box-style, name: "src-link")
    content("src-link", align(center, text(size: 7.7pt)[*Linked Manifest*\ `on-demand.json` (519)\ Biq Mac, PACE, TSP, KPLIB]))

    rect((0.0, 2.1), (4.6, 3.25), ..box-style, name: "src-res")
    content("src-res", align(center, text(size: 7.7pt)[*Cited Result Sources*\ `result-sources.json`\ SHRD, `.sol` witnesses]))

    rect((0.0, 0.7), (4.6, 1.85), ..box-style, name: "src-solv")
    content("src-solv", align(center, text(size: 7.7pt)[*Solver Trial Logs*\ `reports/*.csv`, `endurance/`\ 2,388 checked runs]))

    // Middle column: Pipeline stages (x: 5.7 .. 10.5)
    rect((5.7, 4.9), (10.5, 6.05), ..pipe-style, name: "p-inv")
    content("p-inv", align(center, text(size: 7.7pt)[*1. Inventory & Audit*\ `inventory.py`, `build_audit.py`\ SHA-256 + quirk metadata]))

    rect((5.7, 3.5), (10.5, 4.65), ..pipe-style, name: "p-id")
    content("p-id", align(center, text(size: 7.7pt)[*2. Graph Identity*\ `graph_identity.py`\ Canonical hash + complements]))

    rect((5.7, 2.1), (10.5, 3.25), ..pipe-style, name: "p-cat")
    content("p-cat", align(center, text(size: 7.7pt)[*3. Catalog & Results*\ `build_catalog.py`, `results.py`\ Bound check (LB $<=$ UB)]))

    rect((5.7, 0.7), (10.5, 1.85), ..pipe-style, name: "p-cmp")
    content("p-cmp", align(center, text(size: 7.7pt)[*4. Compare & Validate*\ `compare_results.py`\ `validate_catalog.py`]))

    // Right column: Outputs (x: 11.6 .. 16.4)
    rect((11.6, 4.9), (16.4, 6.05), ..out-style, name: "out-web")
    content("out-web", align(center, text(size: 7.7pt)[*Static Website (Pages)*\ Search UI + Results + Submit\ 45 HTML pages + JSON-LD]))

    rect((11.6, 3.5), (16.4, 4.65), ..out-style, name: "out-api")
    content("out-api", align(center, text(size: 7.7pt)[*Static JSON / CSV API*\ `search/api/*.json`, `results.csv`\ 2,015 per-instance JSONs]))

    rect((11.6, 2.1), (16.4, 3.25), ..out-style, name: "out-cli")
    content("out-cli", align(center, text(size: 7.7pt)[*CLI, Python & Verifier*\ `./bin/npbench`, `import npbench`\ `verify_solution.py`]))

    rect((11.6, 0.7), (16.4, 1.85), ..out-style, name: "out-disc")
    content("out-disc", align(center, text(size: 7.7pt)[*Daily Discovery & Triage*\ `discover.yml` -> `discovery` branch\ DataCite, Crossref & Community]))

    // Bottom CI bar (x: 0.0 .. 16.4, two clean lines)
    rect((0.0, -0.75), (16.4, 0.2), ..ci-style, name: "ci-bar")
    content("ci-bar", align(center, text(size: 7.6pt)[*GitHub Actions CI Gates (`validate.yml`, `pages.yml`)*\ SHA-256 checks · Zero-diff rebuild · ≤100-page & sitemap guard · Witness, BHOSLIB & unit tests]))

    // Arrows: Left -> Middle (clean routed paths)
    line("src-inst.east", "p-inv.west", mark: (end: ">", scale: 0.6), stroke: 0.7pt)
    line("src-link.east", (5.15, 4.075), (5.15, 2.85), (5.7, 2.85), mark: (end: ">", scale: 0.6), stroke: 0.7pt)
    line("src-res.east", "p-cat.west", mark: (end: ">", scale: 0.6), stroke: 0.7pt)
    line("src-solv.east", "p-cmp.west", mark: (end: ">", scale: 0.6), stroke: 0.7pt)

    // Arrows: Middle vertical flow
    line("p-inv.south", "p-id.north", mark: (end: ">", scale: 0.6), stroke: 0.7pt)
    line("p-id.south", "p-cat.north", mark: (end: ">", scale: 0.6), stroke: 0.7pt)
    line("p-cat.south", "p-cmp.north", mark: (end: ">", scale: 0.6), stroke: 0.7pt)

    // Arrows: Middle -> Right (clean bus at x = 11.05)
    line("p-cat.east", (11.05, 2.675), stroke: 0.7pt)
    line((11.05, 2.675), (11.05, 5.475), "out-web.west", mark: (end: ">", scale: 0.6), stroke: 0.7pt)
    line((11.05, 4.075), "out-api.west", mark: (end: ">", scale: 0.6), stroke: 0.7pt)
    line((11.05, 2.675), "out-cli.west", mark: (end: ">", scale: 0.6), stroke: 0.7pt)
    line("p-cmp.east", (11.28, 1.275), (11.28, 5.2), (11.6, 5.2), mark: (end: ">", scale: 0.55), stroke: (paint: luma(90), thickness: 0.65pt, dash: "dotted"))

    // Dashed connections to bottom CI bar
    line((8.1, 0.7), (8.1, 0.2), mark: (end: ">", scale: 0.55), stroke: (paint: luma(70), thickness: 0.65pt, dash: "dashed"))
    line((14.0, 0.7), (14.0, 0.2), stroke: (paint: luma(90), thickness: 0.65pt, dash: "dashed"))
  }),
  caption: [
    Overview of the #npbench architecture and deterministic build pipeline.
    Immutable archival files, checksum-pinned external manifests, cited source records, and solver logs feed four build stages that generate the static website, static API, CLI/Python package, and verification reports under automated GitHub Actions checks.
    The daily DOI discovery workflow writes to an isolated `discovery` branch so unreviewed leads never alter the curated catalog.
  ],
) <fig:architecture>

@fig:architecture shows our four-stage build pipeline from versioned inputs to public outputs.
In Stage 1, `scripts/inventory.py` hashes every file under `instances/` (recording byte size, SHA-256, and Git blob SHA-1 in `catalog/inventory.json`), while `scripts/build_audit.py` parses each ASCII and binary file to log vertex counts, unique edges, and format quirks in `catalog/current-instances.json` and `reports/audit.md`.
In Stage 2, `scripts/graph_identity.py` computes canonical graph hashes and verifies complement pairs across the archive.

In Stage 3, `scripts/build_catalog.py` combines the audited files, historical benchmark metadata, linked external manifests (`catalog/on-demand.json`), verified clique witnesses (`catalog/clique-witnesses.json`), SHRD spanning-tree records, and literature citations (`catalog/result-sources.json`).
This stage produces our canonical catalog files (`instances.json`, `collections.json`, `families.json`, `problems.json`, `results.json`, and `results.csv`).
In Stage 4, `scripts/compare_results.py`, `scripts/build_search_index.py`, `scripts/build_pages.py`, and `scripts/build_api.py` generate the solver comparison CSV, compact browser search index, 45 static HTML pages (with `sitemap.xml` and `robots.txt`), and 2,015 per-instance JSON endpoints.

== Immutable Archival Storage and Non-Destructive Auditing <sec:audit>

Editing a quirky historical benchmark file---for example, stripping self-loops or fixing a doubled edge count in a header---breaks checksum compatibility with decades of existing scripts and archives.
We therefore treat every file under `instances/` as an immutable archival object whose raw bytes never change.
File-level SHA-256 digests let us catch any accidental modification at once.

To prevent users from tripping over format irregularities, `scripts/build_audit.py` classifies all 1,244 archival files (681 ASCII DIMACS, 321 binary DIMACS, 179 other benchmark/DCST files, 36 text notes, and 27 `.sol` files).
It records every structural anomaly as explicit metadata in `reports/audit.md` and inside each instance's catalog record.

#figure(
  text(size: 0.84em, table(
    columns: 3,
    align: (left, right, left),
    stroke: none,
    inset: (x: 5pt, y: 2.2pt),
    toprule,
    table.header[Audited format anomaly][Files][Interpretation and handling in #npbench],
    midrule,
    [`nonstandard_p_prefixed_edge_lines`], [78], [All `clique-complement-derived` files use `p u v` instead of `e u v`; parsed explicitly],
    [`both_uv_and_vu_present`], [72], [Both `(u, v)` and `(v, u)` appear in ASCII edge lists; deduplicated on load],
    [`declared_edges_disagree_with_unique_undirected`], [42], [Header edge count differs from unique undirected edge count; both reported],
    [`self_loops`], [37], [Edges of the form `(v, v)` present (e.g., `GEOM`, `homer`); logged and rejected by strict verifier],
    [`declared_edges_is_2x_decoded_directed_count`], [29], [DIMACS binary headers count undirected edges twice; normalized cleanly],
    [`declared_edges_disagree_with_decoded`], [12], [Binary header mismatches decoded edge count; surfaced in instance metadata],
    [`edge_record_count_mismatch`], [9], [ASCII header mismatches raw edge-line count (e.g., `DSJC1000.5.clq`, `DSJC500.5.clq`)],
    [`duplicate_edge_records`], [8], [Exact duplicate edge lines appear in ASCII input; deduplicated safely],
    bottomrule,
  )),
  caption: [
    Summary of structural quirks detected across the 1,244 immutable files in `reports/audit.md`.
    Logging quirks as metadata rather than editing archival bytes preserves checksum compatibility while warning parsers and users automatically.
  ],
) <tab:audit>

@tab:audit lists the eight categories of structural anomalies uncovered by our audit.
For example, all 78 files in `clique-complement-derived` reuse the `p` prefix (`p u v`) for edge records instead of `e u v`, 72 ASCII files list both `(u, v)` and `(v, u)`, and 29 binary files declare twice the undirected edge count in their headers.
Exposing these anomalies as metadata lets our parsers, converters, and users interpret historical files consistently without changing a single archival byte.

== Canonical Graph Identity and Complement Linking <sec:identity>

A file-level SHA-256 hash verifies byte integrity, but different encodings of the same graph (e.g., `DSJC1000.5.col`, `DSJC1000.5.col.b`, and `DSJC1000.5.clq`) have different file hashes.
To identify equivalent graphs, `scripts/graph_identity.py` normalizes each simple undirected graph while keeping its vertex labels and declared vertex count $n$.
For every edge $\{u, v\}$ with $u != v$, we order its endpoints as $(min(u, v), max(u, v))$, remove duplicate edges, sort the edge list lexicographically, and compute a second SHA-256 digest over the canonical DIMACS stream.

This canonical hash identifies 532 unique simple graphs across our hosted collections, including graphs with isolated vertices (because $n$ is hashed in the header).
Preserving vertex labels avoids costly graph isomorphism checks while cleanly unifying ASCII, binary, and mirror copies that share a labeling.
We intentionally leave ambiguous files unmerged, e.g., two `homer` files with self-loops and 16 `wap01`--`wap08` variants whose zero-based and binary encodings disagree in edge count.

We also verify 119 explicit complement pairs in `catalog/complements.json` by checking edge-for-edge that one graph equals the exact complement $overline(G)$ of the other.
Once verified, we transfer bounds safely across problems via $alpha(G) = omega(overline(G))$ (maximum independent set equals maximum clique of the complement) and $tau(G) = |V| - alpha(G)$ (minimum vertex cover equals vertex count minus maximum independent set).
In our results catalog, we group entries by problem and canonical graph hash for 542 pairs, and by problem and instance identifier for the remaining 1,783 entries (e.g., DCST degree limits, Max-Cut, TSP, knapsack, and dominating set).
Across all 2,325 objective entries, 184 consolidate two or more duplicate catalog files into one result row.

== Continuous Validation Gates <sec:ci>

To ensure that our catalog, website, static API, and archival files stay synchronized, every pull request and deployment runs automated GitHub Actions workflows (`.github/workflows/validate.yml` and `pages.yml`) enforcing five gates:

1. *Schema and byte-integrity validation:* `scripts/validate_catalog.py` checks every JSON schema, unique ID, foreign key, linked manifest format, and live SHA-256 checksum of every file under `instances/`.
2. *Deterministic catalog and comparison rebuild:* The job re-runs `graph_identity.py`, `build_catalog.py`, and `compare_results.py`, failing on any unexpected diff in `catalog/` or `reports/comparisons.csv`.
3. *Clean-room website, API, and page-budget checks:* The job deletes generated directories in the disposable checkout, re-runs `build_search_index.py`, `build_pages.py`, and `build_api.py`, and requires zero diff across `index.html`, `robots.txt`, `sitemap.xml`, `search/`, and `catalog/`.
   Both `scripts/pages_test.py` and `pages.yml` also verify canonical links, `schema.org` JSON-LD consistency, and a hard cap of at most 100 published HTML pages (currently 45).
4. *Reconstruction, witness, and unit tests:* The job executes `bhoslib.py --check`, `clique_witnesses.py --check`, all `scripts/*_test.py` unit tests (including page, discovery, and submission tests), and offline verification of all 2,388 archived solver trial witnesses.
5. *CLI and verifier smoke tests:* The job runs `./bin/npbench search` and verifies a zero-based DIMACS clique certificate (`c-fat200-1.sol` against `c-fat200-1.clq.b` with `--shift 1`) end-to-end.

= Evidence-Based Tracking of Best-Known Results and Proofs <sec:evidence>

A major weakness of traditional benchmark sites is that they show one number per instance without stating what that number proves.
We replace those ad-hoc tables with an explicit, citation-backed evidence model.

== Separating Feasible Solutions, Bounds, Proofs, and Credits <sec:evidence-model>

For any optimization instance and objective, a reported number can represent three distinct kinds of evidence:

- *A feasible solution* (e.g., an explicit $k$-clique or proper $k$-coloring) establishes a one-sided bound only: $omega(G) >= k$ for maximization or $chi(G) <= k$ for minimization.
- *An optimality proof* requires a matching opposing bound ruling out any better solution (e.g., exact branch-and-bound pruning, a branch-and-price dual bound, or a clique partition proving $alpha(G) <= k$).
- *A generator-planted target* (such as a BHOSLIB hidden optimum) records construction intent rather than an independent proof that no stronger solution exists.

In `catalog/result-sources.json`, we store each literature claim as an append-only record containing the problem, instance ID, value, claim type, bibliographic citation, optional certificate URL, `solver` (the algorithm that found the feasible solution), `proof_solver` (the method that proved optimality or a dual bound), publication year, and `checked_on` review date.
Because records are append-only, we preserve the historical progression of bounds rather than overwriting older citations.

During aggregation (`scripts/results.py`), we compute the best known solution (BKS) as the largest cited feasible value for maximization and the smallest for minimization.
We retain the tightest opposing proven bound, compute the absolute gap, and assign one of six statuses: `proven-optimum`, `author-reported-optimum`, `bounded`, `lower-bound`, `upper-bound`, or `unknown`.
Each history record also tags its `evidence` kind (cited result, author report, checked witness, or exact computation) alongside a source review date, while our API and CSV store author-reported targets separately in `reported_optimum` so unsupported bounds remain blank.
Where a checked certificate exists (e.g., on `frb100-40`), the published record exposes an expandable verified witness alongside the primary link.
Our build automatically rejects any entry where a cited lower bound exceeds a cited upper bound.
We keep uncited historical values inherited from older benchmark tables separately under `solution.legacy` so they never mix with sourced bounds.

== Result Coverage Across All 12 Problems <sec:coverage>

#figure(
  text(size: 0.82em, table(
    columns: 7,
    align: (left, right, right, right, right, right, right),
    stroke: none,
    inset: (x: 4pt, y: 2.2pt),
    toprule,
    table.header[Problem objective][Rows][Sourced][Proven opt.][Author-rep.][Open bounds][Unknown],
    midrule,
    [Maximum clique], [121], [121], [73], [40], [8], [0],
    [Maximum independent set], [119], [119], [71], [40], [8], [0],
    [Minimum vertex cover], [119], [119], [71], [40], [8], [0],
    [Graph coloring], [193], [175], [117], [40], [18], [18],
    [Degree-constrained spanning tree], [494], [472], [350], [0], [122], [22],
    [Bandwidth coloring], [365], [33], [26], [0], [7], [332],
    [Fixed-set coloring], [30], [0], [0], [0], [0], [30],
    [Multicoloring], [365], [0], [0], [0], [0], [365],
    [Max-Cut], [178], [178], [178], [0], [0], [0],
    [Traveling salesman (TSP)], [111], [111], [111], [0], [0], [0],
    [Minimum dominating set], [100], [0], [0], [0], [0], [100],
    [0--1 knapsack], [130], [130], [130], [0], [0], [0],
    midrule,
    [*Total*], [*2,325*], [*1,458*], [*1,127*], [*160*], [*171*], [*867*],
    bottomrule,
  )),
  caption: [
    Sourced result coverage across all 12 optimization problems (2,325 objective entries in `catalog/results.json`).
    Sourced rows (1,458) aggregate 1,736 historical citations, including 1,127 proven optima, 160 author-reported optima, and 171 open bounds (137 upper-bound, 18 two-sided bounded, and 16 lower-bound).
    Unknown rows (867) indicate that we have not yet recorded a verified source.
  ],
) <tab:results>

@tab:results reports our coverage across all 2,325 objective entries.
Overall, 1,458 entries have cited results backed by 1,736 source records.
We achieve 100% coverage on maximum clique (121/121), maximum independent set (119/119), minimum vertex cover (119/119), Max-Cut (178/178), symmetric TSP (111/111), and 0--1 knapsack (130/130), alongside 175 of 193 graph coloring entries and 472 of 494 DCST entries.
Across sourced entries, we credit a solution solver on 345 rows and a proof solver on 325 rows.

Our citations draw from exact computational studies~@ostergard2002fast @prosser2012exact @mccreesh2015shape @walteros2020why, local-search and memetic heuristics~@pullan2006dynamic @grosso2008randomness @moalic2018variations, bandwidth coloring studies~@dias2016solving, upstream benchmark tables (`bestSolutions.txt` for SHRD~@krishnamoorthy2001comparison, Biq Mac~@wiegele2007, and TSPLIB95~@reinelt1991), and 2026 results~@zheng2026advancing @ugurlu2026frb100.
For all 130 linked KPLIB knapsack instances, we computed exact optimal profits by dynamic programming and saved one-based item witnesses.
We cross-checked all 130 values with an independent capacity-indexed dynamic programming implementation and obtained identical profits on every instance.

== Case Studies: What Evidence Separation Reveals <sec:cases>

#figure(
  text(size: 0.82em, table(
    columns: 6,
    align: (left, left, right, left, left, left),
    stroke: none,
    inset: (x: 3.5pt, y: 2.2pt),
    toprule,
    table.header[Instance][Objective][Files][Bounds][Status][Evidence summary],
    midrule,
    [`DSJC1000.5`], [Graph coloring], [3], [`73..82`], [`bounded`], [HEAD 82~@moalic2018variations; LB 73~@zheng2026advancing],
    [`DSJC1000.5`], [Maximum clique], [1], [`15`], [`proven-optimum`], [Clique number~@pullan2006dynamic],
    [`frb100-40`], [MIS / MVC], [1], [`100` / `3900`], [`proven-optimum`], [`ULSA+` + clique partition~@ugurlu2026frb100],
    [`flat1000_76_0`], [Graph coloring], [1], [`72..81`], [`bounded`], [Reported interval~@zheng2026advancing],
    [`keller6`], [Maximum clique], [3], [$>= 59$], [`lower-bound`], [Lower bound~@walteros2020why],
    [`C2000.9`], [Maximum clique], [1], [$>= 80$], [`lower-bound`], [Improved from 77~@grosso2008randomness],
    [`MANN_a81`], [Maximum clique], [3], [`1100`], [`proven-optimum`], [Parallel B&B~@mccreesh2015shape],
    bottomrule,
  )),
  caption: [
    Selected benchmark cases illustrating how we separate objectives, consolidate duplicate files, and distinguish open intervals from proven optima.
  ],
) <tab:cases>

@tab:cases highlights six concrete graphs where canonical identity and evidence separation prevent common reporting mistakes.

- *`DSJC1000.5`: four files, two objectives, and an open chromatic gap.*
  The four files in @sec:intro (`DSJC1000.5.col`, `DSJC1000.5.col.b`, `DSJC1000.5.clq` under coloring, and `DSJC1000.5.clq` under additional cliques) normalize to one undirected graph with 1,000 vertices and 249,826 edges.
  Both `.clq` headers count each undirected edge twice (declaring 499,652).
  Under maximum clique, the graph has a proven clique number of 15~@pullan2006dynamic, which implies $chi(G) >= 15$.
  Under graph coloring, Zheng et al.~@zheng2026advancing prove a tighter lower bound of 73, while Moalic and Gondran's HEAD algorithm~@moalic2018variations finds an 82-coloring.
  #npbench therefore shows Best Known `82`, Proven Bound `≥73`, Gap `9`, Optimal `Unproven`, and Solver `HEAD (with elites)`, making clear that matching 82 colors does not prove optimality.

- *`frb100-40`: closing a twenty-year open BHOSLIB instance.*
  The largest BHOSLIB graph, `frb100-40` (4,000 vertices and 572,774 edges in MIS form), had an author-reported hidden optimum of 100~@xu2007random while public search stalled at 99 for two decades.
  In 2026, Uğurlu~@ugurlu2026frb100 published a 100-vertex independent set found by `ULSA+`.
  We independently verified that no two vertices in that witness share an edge (proving $alpha(G) >= 100$) and that each consecutive block of 40 vertices induces a clique (proving $alpha(G) <= 100$).
  Via verified complement linking, this single proof settles three entries at once: $alpha(G) = 100$, $tau(G) = 3900$, and $omega(overline(G)) = 100$.

- *Auditing legacy DIMACS `.sol` certificates.*
  We audited all 27 historical DIMACS clique `.sol` files using `scripts/clique_witnesses.py`.
  Twenty-six pass feasibility checks only after shifting zero-based vertex IDs by $+1$ to match one-based graphs, whereas `san2.sol` is malformed and excluded.
  Even a verified `.sol` witness proves only a lower bound ($omega(G) >= k$) until paired with an optimality proof.

= Website, Interfaces, and Developer Capabilities <sec:capabilities>

To serve both interactive browsing and automated experimental pipelines, we expose #npbench through five complementary interfaces: an interactive static web application, compact collection-grouped pages with structured metadata, a daily discovery and community submission pipeline, a zero-server JSON/CSV API with CLI and Python bindings, and an independent verifier paired with solver comparison tables.

== Interactive Web Catalog and Results Explorer <sec:web-ui>

#figure(
  screenshot("figures/ui-catalog.png", width: 94%),
  caption: [
    Main #npbench benchmark catalog at `https://npbench.roars.dev/` with advanced filters expanded.
    The browser loads a compact static JSON index (`search-index.json`), enabling instant search by instance name, solver, family, or problem alias (e.g., `mis`, `mvc`, `gc`, `tsp`), alongside facet selectors for problem, collection, family, optimality status, and size.
  ],
) <fig:ui-catalog>

We host #npbench (#link("https://npbench.roars.dev/")[`https://npbench.roars.dev/`]) as a pure static site on GitHub Pages with no server-side runtime and automatic light/dark system-theme support.
As shown in @fig:ui-catalog, the landing page displays live collection counters (`2,015 instances · 12 problems · 18 collections`), row-and-file totals (`1--50 of 2,539 rows across 2,015 files`), and a unified search bar matching names, filenames, families, collections, problem aliases (`mis`, `mvc`, `gc`, `maxcut`, `tsp`), and solver credits.
Expanding *Advanced filters* adds selectors for family, optimality status (`Proven optimal`, `Author-reported optimum`, `Unproven`, `No result recorded`), and minimum/maximum size (vertices, cities, or items), while mobile viewports provide dedicated sort controls and a collapsible problem directory works even without JavaScript.
Every filter, sort order, and page number stays synced with the URL query string so researchers can bookmark or share exact benchmark subsets.

#figure(
  screenshot("figures/ui-results.png", width: 94%),
  caption: [
    The Results view (`?view=results`) filtered to Graph Coloring.
    Columns separate Best Known feasible value, Proven Bound, absolute Gap, Optimal status, Solver credit (who found the BKS), and Proof Solver credit (who proved optimality), immediately separating open gaps such as `DSJC1000.5` (`82`, `≥73`, gap `9`) from proven instances like `myciel3.col` (`4`, `≥4`, gap `0`).
  ],
) <fig:ui-results>

Switching to the *Results* tab (@fig:ui-results) expands the table to display `Best known`, `Proven bound`, `Gap`, `Optimal?`, `Solver`, and `Proof Solver` side by side.
This view restricts rows to sourced entries so researchers can sort by gap or see which solvers dominate a problem class.
Clicking any value, bound, status, or solver name opens an inline citation modal (@fig:ui-sources-modal) that fetches the instance's static source block on demand and shows clickable links to every paper, table, and certificate without leaving the table.

#figure(
  screenshot("figures/ui-sources-modal.png", width: 88%),
  caption: [
    Interactive citation dialog triggered directly from the Results table for `DSJC1000.5 · Graph Coloring`.
    Users can inspect the full citation history---both Moalic and Gondran's 2016 HEAD 82-coloring and Zheng et al.'s 2026 lower bound of 73---along with review dates, expandable source notes, and a direct link to the anchored collection record.
  ],
) <fig:ui-sources-modal>

== Compact Collection-Grouped Pages and Structured Metadata <sec:permalinks>

Generating thousands of nearly identical per-instance HTML pages inflates repository diffs, slows deployments, and dilutes search-engine crawl budgets.
We therefore limit static publication to *45 HTML pages* (enforced by a hard 100-page CI cap in `pages.yml` and `scripts/pages_test.py`) with a 38-URL root `sitemap.xml` and `robots.txt`.
Specifically, `scripts/build_pages.py` publishes 19 collection pages (`search/collection/` plus one page for each of the 18 collections), 13 problem pages (`search/problem/` plus 12 per-problem pages), one unified directory for all 196 families (`search/family/`), the main catalog (`index.html` and `search/`), a no-JavaScript full results table (`search/results/`), a missing-results page (`search/open/`), the discoveries and submission pages (`search/updates/` and `search/submit/`), a bookmark-restoring `404.html`, and five preserved summary tables.

Rather than emitting 2,015 separate instance HTML files, we embed every instance's full record as an anchored `<section class="record" id="<id>">` inside its collection page (`search/collection/<collection>/#<id>`).
Using pure CSS (`:target` and `:has()`), opening a collection URL displays its overview table and citation block, whereas opening an anchored instance URL isolates that single instance record without requiring JavaScript.
To preserve external bookmarks, `404.html` detects older `/search/instance/<id>/` and `/search/family/<id>/` paths and redirects them transparently using the static JSON API.
Furthermore, `index.html`, all 18 collection pages, and `search/results/` embed `schema.org` JSON-LD metadata (`DataCatalog`, `Dataset`, and `DataDownload` distributions) so academic search engines and Google Dataset Search index #npbench collections directly.

#figure(
  screenshot("figures/ui-instance-frb100.png", width: 70%),
  caption: [
    Anchored instance record for `frb100-40` inside its collection page (`search/collection/bhoslib-mis/#bhoslib-mis-frb100-frb100-40-mis`), isolated via CSS `:target` and `:has()`.
    The record provides direct file and metadata JSON downloads, separate objective sections for maximum independent set (100) and minimum vertex cover (3,900) with checked-solution status, review dates, clickable certificates, an expandable 3,900-vertex cover witness, graph dimensions, SHA-256 hash, and verified `complement_of` links to `frb100-40.clq`.
  ],
) <fig:ui-instance>

@fig:ui-instance illustrates the anchored instance record for `frb100-40`.
Each record consolidates everything needed to inspect and cite one benchmark: direct links to the raw file (or checksum-verified download commands for linked inputs) and its metadata JSON, structured evidence blocks with review dates and expandable checked witnesses, archived solver comparisons (when available, e.g., on `DSJC1000.5`), parsed vertex and edge counts, known audit quirks, SHA-256 integrity hash, verified graph transformations (`complement_of`), and links back to the parent collection and sibling instances.

== Daily Discovery Feed and Community Source Submissions <sec:discovery>

Benchmark archives fall behind quickly when new datasets and improved bounds appear every week.
Rather than modifying our curated catalog automatically---which could inject unverified claims or off-topic variants---we run a scheduled daily GitHub Actions workflow (`.github/workflows/discover.yml`) executing both `scripts/discover.py` and `scripts/submissions.py` across all 12 problems.

#figure(
  screenshot("figures/ui-discoveries.png", width: 88%),
  caption: [
    Public Discoveries page at `https://npbench.roars.dev/search/updates/`.
    Updated daily via GitHub Actions, the feed aggregates newly registered DataCite dataset DOIs, Crossref paper DOIs (211 titles in the December 31, 2026 snapshot), and reviewed Community submissions with URL-synced filtering by source, problem domain, and keyword or DOI search.
  ],
) <fig:ui-discoveries>

First, `scripts/discover.py` queries DataCite for new dataset DOIs and Crossref for papers registered within the past 90 days.
The script unescapes HTML entities and strips markup from titles, validates ISO dates and DOI syntax, matches whole-word problem phrases including spelling variants (`coloring`/`colouring`, `traveling`/`travelling`), and filters recurring false positives (e.g., `SAT`, `satisfiability`, `cryptosystem`, and `knapsack database`).
We group identical titles within each registry while retaining all related DOIs (`related`), track partial check status if a single topic query fails, and write `updates.json` to an isolated `discovery` branch so earlier entries survive transient API errors.
As shown in @fig:ui-discoveries, visitors can filter all leads (44 DataCite datasets and 167 Crossref papers as of December 31, 2026) by source, problem, or keyword, with filter state synced to the URL.

#figure(
  screenshot("figures/ui-submit.png", width: 64%),
  caption: [
    Community source submission page at `https://npbench.roars.dev/search/submit/`.
    Contributors enter a public HTTPS URL or DOI plus optional notes (e.g., instance names or table numbers); the form validates the link client-side and pre-fills a structured GitHub issue for automated daily review.
  ],
) <fig:ui-submit>

Second, researchers can propose new papers, benchmark collections, or solver results directly via our *Submit* page (@fig:ui-submit).
The page validates that the user supplied a public HTTPS URL or DOI and redirects to a pre-filled GitHub issue (`[NPBench submission] ...` with a `Source:` header line).
During the daily workflow, `scripts/submissions.py` inspects open submission issues (processing up to five new or retried URLs per run) and sends each public link to Gemini (`gemini-3.1-flash-lite` with URL context, so our CI runner never fetches untrusted user URLs directly).
The model returns strict JSON specifying matching #npbench problem topics and a concise summary (at most 450 characters) highlighting instances, solvers, values, and proof status while treating all source text as untrusted evidence.
Relevant leads appear under the *Community* filter in Discoveries labeled as unverified AI summaries; maintainers inspect the primary evidence before recording supported claims in `catalog/result-sources.json`, and closing the GitHub issue automatically removes the lead on the next run.

== Static JSON/CSV API, Command-Line Tool, and Python Library <sec:cli-api>

Researchers running large experimental suites need programmatic access without scraping HTML pages.
We mirror the entire catalog under `search/api/` via `scripts/build_api.py`, exposing `instances.json`, `collections.json`, `problems.json`, `families.json`, `results.json`, `results.csv`, and 2,015 individual `search/api/instance/<id>.json` files.
Because these endpoints are plain static files, any script in Python, R, Julia, or shell can retrieve machine-readable metadata directly over HTTPS.

For local workflows inside a checkout, we provide a CLI (`./bin/npbench`) and Python library (`import npbench`) supporting search, inspection, checksum-verified downloading, format conversion, and solution checking.
The commands below reproduce our `DSJC1000.5` lookup, fetch a linked TSPLIB benchmark with SHA-256 verification, convert a binary clique file to clean ASCII DIMACS, and check a candidate independent set for `frb100-40`:

```sh
./bin/npbench search DSJC1000.5 --problem graph-coloring
./bin/npbench info dimacs-color-coloring-dsjc1000-dsjc1000-5-col
./bin/npbench download dimacs-color-coloring-dsjc1000-dsjc1000-5-col --to ./DSJC1000.5.col
./bin/npbench download tsplib-berlin52 --to ./berlin52.tsp
./bin/npbench convert dimacs-ii-clique-brock-brock200-1-clq-b --to dimacs --out ./brock200_1.dimacs
./bin/npbench verify bhoslib-mis-frb100-frb100-40-mis cand.sol --problem independent-set
```

Our Python library exposes four corresponding helpers: `npbench.search(...)` for faceted queries, `npbench.get(name)` (raising an error if a short name like `DSJC1000.5` is ambiguous), `npbench.path(name)` (returning a local path or downloading and caching a linked input after SHA-256 checks), and `npbench.load(name)` (returning `(num_vertices, edges, self_loops)` through our quirk-aware parser):

```python
import npbench
hits = npbench.search(problem="maximum-clique", min_vertices=1000)
inst = npbench.get("dimacs-color-coloring-dsjc1000-dsjc1000-5-col")
graph_path = npbench.path(inst["id"])
n, edges, self_loops = npbench.load(inst["id"])
```

== Independent Solution Verification and Solver Comparison Tracking <sec:verifier>

Trusting self-reported solver scores without checking the underlying witness is a common source of benchmark bugs.
We therefore ship `scripts/verify_solution.py` (invoked via `./bin/npbench verify`), an independent feasibility verifier for maximum clique, maximum independent set, minimum vertex cover, and proper vertex coloring on unweighted DIMACS graphs.
The verifier accepts both DIMACS `.sol` files (`s cqu N` and `v idx` lines) and plain-text vertex or `vertex:color` lists, enforcing strict parsing that rejects self-loops, duplicate vertex IDs, mismatched header sizes, mixed formats, and objectives unsupported by the target instance.
It expects one-based vertex IDs by default (`--shift 0`) and supports an explicit `--shift` flag (`-1`, `0`, or `1`, e.g., `--shift 1` for zero-based DIMACS certificates) rather than guessing silently, printing the exact missing edge, forbidden edge, uncovered edge, or color conflict whenever a candidate fails.

To show how curated bounds support reproducible empirical evaluations, we aggregate checked solver trials in `reports/comparisons.csv` (`scripts/compare_results.py`) and render them inside each instance's anchored collection record.
Our current snapshot tracks 2,388 verified optimization runs grouped into 479 summary rows across 112 graph-and-problem pairs.
These trials compare our #box[C++17] parallel heuristics (`CliqueFox` for maximum clique and `ColorBee` for graph coloring, plus earlier revisions) against external baselines (`HybridEA`, `NuMVC`, and `StableSolver`) over budgets from one second to 30 minutes.
Each comparison row records the solver, mode, thread count, budget, best and median score, gap to our catalog's BKS, hit rate, elapsed time, random seed, and witness file and line number.
Whenever a run produces a negative gap (beating our recorded BKS), `compare_results.py` flags the row for manual review before anyone claims a new record.

= Related Benchmark Archives and Platforms <sec:related>

Combinatorial optimization researchers rely on three main classes of benchmark repositories, each built with different goals.

#figure(
  text(size: 0.78em, table(
    columns: (33%, auto, auto, auto, auto, auto, auto),
    align: (left, center, center, center, center, center, center),
    stroke: none,
    inset: (x: 3pt, y: 2.2pt),
    toprule,
    table.header[Platform / Archive][Problems][Host + Link][Canon. ID][BKS vs. Proof][Verifier][API / Feed],
    midrule,
    [DIMACS / COLOR / BHOSLIB~@johnson1996cliques @trick2002color @xu2007random], [1--4], [Host only], [No], [Mixed], [Manual], [No / No],
    [PACE / CG:SHOP~@pace2025 @fekete2022cgshop], [Per-year], [Host only], [No], [Event], [Per-track], [Git / No],
    [Network Repo / SNAP / SuiteSparse~@rossi2015network @davis2011university @leskovec2014snap], [Graphs], [Host only], [No], [N/A], [No], [Web / No],
    [MIPLIB 2017~@gleixner2021miplib], [MILP], [Host only], [N/A], [Yes], [Yes], [Web / No],
    [SATLIB~@hoos2000satlib], [SAT], [Host only], [No], [SAT/UNSAT], [External], [No / No],
    midrule,
    [*#npbench (this work)*], [*12*], [*Yes*], [*Yes*], [*Yes*], [*Yes*], [*Yes / Yes*],
    bottomrule,
  )),
  caption: [
    Comparison of #npbench with representative benchmark archives and platforms across multi-problem scope, hybrid hosting/linking, canonical graph deduplication, explicit separation of feasible solutions from proofs, independent verification, and static API / daily discovery support.
  ],
) <tab:related>

@tab:related contrasts #npbench with representative platforms across seven practical criteria.

- *Single-problem and competition archives.*
  Suites such as the Second DIMACS Challenge~@johnson1996cliques, COLOR02/03/04~@trick2002color, TSPLIB~@reinelt1991, Biq Mac~@wiegele2007, BHOSLIB~@xu2007random, PACE~@pace2025, and CG:SHOP~@fekete2022cgshop created the foundational benchmarks of empirical optimization.
  However, each archive focuses on one problem or event, adopts bespoke formats and web layouts, and rarely tracks post-competition bounds over later decades.
  In contrast, we preserve endangered classic suites locally, link active competition suites via SHA-256 manifests, and unify 12 problems under one searchable catalog and evidence schema.

- *Large graph and sparse matrix repositories.*
  The Network Data Repository~@rossi2015network, SNAP~@leskovec2014snap, and the SuiteSparse Matrix Collection~@davis2011university provide valuable large-scale networks and matrices with structural statistics and interactive portals.
  Those sites emphasize graph mining and numerical linear algebra rather than NP-hard optimization objectives, literature bounds, optimality proofs, or witness verification.
  #npbench complements them by concentrating on hard combinatorial optimization instances and cited objective bounds, while offering optional conversion scripts for selected SNAP networks.

- *Mixed-integer programming and SAT libraries.*
  MIPLIB 2017~@gleixner2021miplib sets the standard for community-curated optimization libraries, combining rigorous status categories (`easy`, `hard`, `open`), solution checkers, and machine-readable metadata for mixed-integer linear programs, while SATLIB~@hoos2000satlib played a comparable role for Boolean satisfiability.
  We bring MIPLIB-style rigor---explicit optimality status, dual bounds, provenance tracking, and automated checks---to classic graph and discrete optimization problems, while adding canonical cross-encoding graph identity, complement linking, zero-server static APIs, and daily automated DOI discovery.

= Limitations, Governance, and Future Roadmap <sec:limits>

Although #npbench already organizes 2,015 records and 1,458 sourced results, five clear limitations bound our current snapshot and guide future work.

- *Unrecorded bounds on specialized and recent suites.*
  As shown in @tab:results, 867 of 2,325 objective entries remain `unknown`, mainly in multicoloring (365), bandwidth coloring (332), PACE 2025 dominating set (100), fixed-set coloring (30), IEEE DCST (22), and 18 graph coloring rows.
  For example, inclusion in the PACE 2025 exact track marks a graph for exact-solver evaluation but does not itself supply a proven minimum dominating set size.
  Similarly, marking an entry as `bounded` or `unknown` reflects only the papers we have reviewed; an unindexed study may already have closed the gap.

- *Scope of canonical graph identity.*
  Our normalized DIMACS hash unifies equivalent encodings that share vertex labels quickly and deterministically, but it does not detect isomorphic graphs under vertex relabeling.
  We also leave 18 irregular files---two `homer` graphs with self-loops and 16 `wap01`--`wap08` variants with conflicting edge counts---unmerged pending manual reconciliation.

- *Verifier coverage for linked non-DIMACS formats.*
  `scripts/verify_solution.py` independently checks clique, independent set, vertex cover, and proper coloring solutions on DIMACS graphs.
  It does not yet validate TSPLIB tours, Biq Mac cuts, KPLIB item selections (verified separately by dual DP implementations), or PACE 2025 dominating sets.

- *Remaining provenance traces.*
  Eight files in `coloring-unknown-provenance` and 22 files in `ieee-dcst` still lack confirmed primary citations.
  Rather than guessing upstream sources, we flag these directories openly on their collection pages and in `PROVENANCE.md` so community contributors can help trace them.

- *Packaging and catalog expansion.*
  Our Python library and CLI currently run from a local repository checkout rather than an installed PyPI package.
  Our project roadmap and `CONTRIBUTING.md` prioritize (i) releasing a standalone installable Python package with lazy remote index caching, (ii) adding format-specific solution verifiers for TSP, Max-Cut, knapsack, and dominating set, (iii) expanding linked suites from our 16 scouted `INDEX` candidates (e.g., PACE 2016--2026 and SteinLib), and (iv) integrating community pull requests for missing citations, tighter bounds, and verified witnesses.

= Conclusion <sec:conclusion>

Empirical progress in combinatorial optimization depends on knowing which graph a solver ran on, what previous algorithms achieved, and whether a cited number is a feasible bound or a proven optimum.
For decades, researchers have pieced those facts together from scattered competition sites, fragile university mirrors, quirky historical encodings, and unsourced HTML tables.

We built #npbench to replace that ad-hoc workflow with a live, continuously validated public archive combining local preservation, checksum-pinned external linking, canonical graph identity, citation-backed bound and proof tracking, fast static web navigation, daily automated DOI discovery, and independent verification tooling.
Returning to our opening example, a researcher testing a coloring solver on `DSJC1000.5` can now deduplicate its four files automatically, fetch the exact checksummed input via browser, API, or CLI, cite both HEAD's 82-coloring and the 2026 branch-and-price lower bound of 73, and verify every new candidate coloring before reporting a result.
By turning fragile static tables into an auditable benchmark platform, #npbench makes empirical evaluation across NP-hard optimization cleaner, faster, and more reproducible.

#paragraph[Acknowledgments][
  We thank the original creators of the DIMACS, COLOR02/03/04, BHOSLIB, SHRD, Biq Mac, TSPLIB, KPLIB, PACE, SNAP, and CG:SHOP benchmark suites, as well as the researchers whose published bounds and optimality certificates populate #npbench.
]

#bibliography("paper.bib", title: [References], style: "ieee")
