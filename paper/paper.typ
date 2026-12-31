#set document(title: "NPBench: A Website for Combinatorial Optimization Benchmarks", author: ("ThanhVu Nguyen", "Thang Bui"))
#set page(
  paper: "us-letter",
  margin: (top: 0.92in, bottom: 0.92in, left: 0.95in, right: 0.95in),
  numbering: "1",
  number-align: center,
)

#set text(font: "Liberation Serif", size: 11pt)
#set par(justify: true, leading: 0.52em, spacing: 0.78em)
#set heading(numbering: "1.", supplement: [§])
#show ref: it => {
  let el = it.element
  if el != none and el.func() == heading {
    link(el.location(), [§#numbering("1.1", ..counter(heading).at(el.location()))])
  } else { it }
}
#set math.equation(numbering: "(1)")

#show heading: set block(below: 0.5em, above: 0.8em)
#show figure.caption: it => text(0.88em, it)
#show figure.where(kind: image): set figure(supplement: [Fig.])
#show figure.where(kind: table): set figure(supplement: [Tab.])
#show figure.where(kind: table): set figure.caption(position: top)
#show raw.where(block: false): it => box(fill: rgb("#f3f3f3"), inset: (x: 1.5pt), radius: 2pt, text(size: 0.9em, it))
#show raw.where(block: true): it => block(fill: rgb("#f7f7f7"), inset: 4.5pt, radius: 2pt, width: 100%, text(size: 0.82em, it))
#show bibliography: set text(size: 0.88em)
#show bibliography: set par(leading: 0.42em, spacing: 0.38em)

#let paragraph(title, body) = {
  text(weight: "bold")[#highlight(fill: gray.lighten(70%))[#title] ]
  body
}

#let npbench = smallcaps("NPBench")
#let toprule = table.hline(stroke: 0.08em)
#let midrule = table.hline(stroke: 0.05em)
#let bottomrule = table.hline(stroke: 0.08em)

#align(center)[
  #text(size: 1.35em)[*#npbench: A Website for Combinatorial Optimization Benchmarks*]
  #v(0.22em)
  #text(size: 1.0em)[ThanhVu Nguyen, Thang Bui]
]

#v(0.15em)

#paragraph[Abstract][
  Researchers comparing graph algorithms often encounter several files for the same graph and several reported solutions for each file.
  For example, a table may report that a graph can be colored with 82 colors without saying whether fewer colors suffice.
  We present #npbench, a live website (#link("https://npbench.roars.dev/")[`https://npbench.roars.dev/`]) that collects benchmark instances, identifies equivalent graph encodings, and links reported solutions and proofs to their sources.

  Each day, the website automatically collects references to new datasets and papers for review.

  Our catalog contains 2,015 records across 18 collections and 12 optimization problems.
  We organize the results by problem and input, obtaining 2,325 entries, of which 1,458 have a bound or an optimum.
  These include all 121 maximum clique entries and 175 of the 193 graph coloring entries.
  We also check the solutions from 2,388 runs on 112 graph and problem pairs.

]

#paragraph[Keywords][Combinatorial optimization, Graph benchmarks, Provenance, Verification, DIMACS]

= Introduction <sec:intro>

Empirical research on NP-hard graph optimization depends on shared benchmark collections whose inputs, encodings, and known bounds remain stable over decades.
Suites from the Second DIMACS Implementation Challenge~@johnson1996cliques, Michael Trick's COLOR02/03/04 collections~@trick2002color, the BHOSLIB hidden-optimum generators~@xu2007random, and degree-constrained spanning tree (DCST) testbeds~@krishnamoorthy2001comparison still anchor evaluations of exact branch-and-bound solvers, branch-and-price frameworks, and metaheuristics~@prosser2012exact @walteros2020why @zheng2026advancing.
Preserving these benchmarks allows researchers to evaluate algorithms on community-tested hard graphs and trace thirty years of progress.

Consider a researcher who wants to evaluate a graph coloring algorithm on the DIMACS benchmarks.
Four files in the coloring and clique collections share the name `DSJC1000.5`.
Do these files represent four different benchmarks?
If the algorithm uses 82 colors, has it solved the problem?
Which algorithm previously obtained this result?

Identical graphs circulate in ASCII `.col`, ASCII `.clq`, and packed binary `.b` formats carrying historical quirks, e.g., doubled directed edge counts in headers, `p`-prefixed edge records, and zero-based vertex IDs in solution files.
Hand-maintained web tables also merge feasible heuristic values, planted generator targets, and proven optima into one column, making it difficult to separate settled optima from open bounds.

We developed #npbench~@nguyen2026npbench to help researchers answer these questions.
The #link("https://npbench.roars.dev/")[website] provides the original problem tables and a #link("https://npbench.roars.dev/search/")[searchable catalog].
// On December 31, 2026, the public catalog listed 1,456 records.
// This paper describes our expanded snapshot, which adds 40 BHOSLIB graphs and indexes 519 inputs from four external collections.
The December 31, 2026 snapshot includes 40 additional BHOSLIB graphs and 519 inputs from four external collections.

We describe the collections (@sec:collections), explain how we identify duplicate inputs and track bounds (@sec:architecture and @sec:evidence), and show how to reproduce a benchmark selection (@sec:walkthrough).

= Benchmark Collections <sec:collections>

An algorithm that works well on random graphs may behave differently on graphs that encode scheduling constraints or graphs constructed to have a particular optimum.
The collections include both kinds of inputs, e.g., course schedules from COLOR and graphs generated from random constraint satisfaction problems in BHOSLIB~@trick2002color @xu2007random.

We also collect graphs and their complements so that researchers can compare algorithms for maximum clique, maximum independent set (MIS), and minimum vertex cover (MVC) on equivalent problems.

#figure(
  text(size: 0.81em, table(
    columns: 5,
    align: (left, left, right, left, left),
    stroke: none,
    inset: (x: 3pt, y: 1.8pt),
    toprule,
    table.header[Collection ID][Problems][Recs][Primary source][Provenance / data status],
    midrule,
    [`shrd-dcst`], [DCST], [472], [Krishnamoorthy et al.~@krishnamoorthy2001comparison], [Archived, cited],
    [`color-bandwidth-multicoloring`], [BW, MC], [365], [COLOR02/03/04~@trick2002color], [Per-family upstream],
    [`dimacs-color-coloring`], [COL], [254], [DIMACS-II~@johnson1996cliques, COLOR~@trick2002color], [Archived],
    [`clique-complement-derived`], [MVC, MIS], [78], [Periannan MS thesis (DIMACS)], [Complement],
    [`dimacs-ii-clique`], [CLQ], [66], [DIMACS-II binary~@johnson1996cliques], [Archived],
    [`dimacs-ii-clique-ftp-mirror`], [CLQ], [66], [DIMACS-II FTP mirror~@johnson1996cliques], [Archived],
    [`bhoslib-clique`], [CLQ, COL], [41], [BHOSLIB / Model RB~@xu2007random], [Archived],
    [`bhoslib-mis`], [MVC, MIS], [41], [BHOSLIB / Model RB~@xu2007random], [Archived],
    [`color-additional-cliques`], [CLQ], [37], [Trick COLOR02 ASCII~@trick2002color], [Archived],
    [`color-fixed-set-coloring`], [FSC], [30], [COLOR02/03/04~@trick2002color], [Per-family upstream],
    [`ieee-dcst`], [DCST], [22], [Legacy NPBench archive], [Citation pending],
    [`dimacs-ii-volume-color`], [COL], [11], [DIMACS Vol. 26~@johnson1996cliques], [Archived],
    [`coloring-unknown-provenance`], [COL], [8], [Unconfirmed directory], [Unknown provenance],
    [`dimacs-dfmax-benchmark`], [None], [5], [DIMACS `dfmax` CPU timing], [Archived],
    midrule,
    [*Total hosted catalog*], [*8 problems*], [*1,496*], [*14 collections, 152 families*], [*1,244 files (824 MiB)*],
    bottomrule,
  )),
  caption: [
    Hosted collections in `catalog/collections.json` (1,496 records across 152 families and 1,244 immutable files totaling 863,827,380 bytes).
    Abbreviations denote graph coloring (COL), bandwidth coloring (BW), multicoloring (MC), fixed-set coloring (FSC), maximum clique (CLQ), maximum independent set (MIS), minimum vertex cover (MVC), and degree-constrained spanning tree (DCST).

  ],
) <tab:collections>

@tab:collections summarizes the 14 collections archived in #npbench.
Our archive stores 1,244 immutable files (about 824 MiB) under `instances/`, comprising 1,142 benchmark files and 102 companion files such as `.sol` witnesses, `README` notes, and conversion code.
Those 1,142 files yield 1,496 catalog records because 118 SHRD graph files each define four DCST degree bounds, giving 472 `shrd-dcst` records.
As documented in `PROVENANCE.md`, reading file headers and repository history resolved two legacy directories, confirming that `color-additional-cliques` redistributes DIMACS-II clique graphs in ASCII and `clique-complement-derived` was produced in 2007 by Muthubharathi Periannan under Thang Bui's supervision.

We also index inputs that researchers can download directly from their maintainers.
The #link("https://biqmac.aau.at/biqmaclib.html")[Biq Mac Library]~@wiegele2007 supplies 178 weighted Max-Cut instances, and #link("https://pacechallenge.org/2025/ds/")[PACE 2025]~@pace2025 supplies 100 public graphs for minimum dominating set.
We include all 111 symmetric traveling salesman problem (TSP) instances in #link("https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/")[TSPLIB95]~@reinelt1991 and 130 instances of 0–1 knapsack from #link("https://github.com/likr/kplib")[KPLIB]~@kplib.
For knapsack we select ten 50-item instances from each of 13 families.
Our downloader checks each file against its recorded SHA-256 hash and caches it locally.

For BHOSLIB, `scripts/bhoslib.py` reconstructs 40 DIMACS binary complements covering eight parameter pairs from `frb30-15` through `frb59-26` (five instances per pair) alongside `frb100-40.clq`, and `--check` validates every binary against the hosted file or Xu's original archives.
For DIMACS coloring, our parser recovers the first matrix byte from the declared preamble of 11 `Insertions` binary files, verified edge-for-edge against ASCII copies.
Separately, two scripts support the conversion of five SNAP networks~@leskovec2014snap (`ca-GrQc` at 5,242 vertices up to `web-Stanford` at 281,903) and selected instances from the 225 CG:SHOP 2022 segment-intersection problems~@fekete2022cgshop (e.g., `reecn3382` with 3,382 vertices and 1,366,668 edges) to DIMACS format.

= From Files to Benchmark Results <sec:architecture>

For the 14 archived collections we retain the original input files under `instances/` and record their SHA-256 hashes in `catalog/inventory.json`.
A file hash lets us detect a change to an archived file, but two files representing the same graph can have different hashes.

To preserve original archival bytes untouched, we log formatting anomalies as structured metadata in `reports/audit.md` via `scripts/build_audit.py`.
Audited quirks include 78 `p`-prefixed edge files in `clique-complement-derived`, 72 files listing both `(u, v)` and `(v, u)` arcs, 42 declared-edge mismatches, 37 files with self-loops, and 29 binary files declaring doubled directed edge counts.

For simple graphs we keep the vertex labels and number of vertices, order the endpoints of each edge, remove duplicate edges, and sort the edges.
We then compute a second SHA-256 hash over the resulting DIMACS representation.
This identifies equivalent encodings, including those with isolated vertices.
Relabeling vertices can change the hash.
We also check graph complements before using $alpha(G) = omega(overline(G))$ and $tau(G) = |V| - alpha(G)$ to derive independent set and vertex cover bounds.

We group results by problem and normalized graph hash (542 entries) or, when this normalization does not apply, by problem and instance identifier (1,783 entries).
Of the 2,325 entries, 184 combine multiple catalog records.
A graph used for two problems, e.g., MIS and MVC, has a separate entry for each problem.

During aggregation, we enforce bound consistency and reject any build where a cited lower bound exceeds a cited upper bound.

#figure(
  text(size: 0.82em, table(
    columns: 7,
    align: (left, right, right, right, right, right, right),
    stroke: none,
    inset: (x: 4pt, y: 1.8pt),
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
    [Traveling salesman], [111], [111], [111], [0], [0], [0],
    [Minimum dominating set], [100], [0], [0], [0], [0], [100],
    [0–1 knapsack], [130], [130], [130], [0], [0], [0],
    midrule,
    [*Total*], [*2,325*], [*1,458*], [*1,127*], [*160*], [*171*], [*867*],

    bottomrule,
  )),
  caption: [
    Results by problem.
    Sourced entries include published optima, optima reported by benchmark authors, bounds, and our exact knapsack results.
    Unknown means that we have yet to record a sourced value.

  ],
) <tab:results>

@tab:results gives the coverage for all 12 problems.
For the 472 SHRD records we use the authors' `bestSolutions.txt` file~@krishnamoorthy2001comparison.
Biq Mac and TSPLIB publish optimal values for the instances we index.
For the 130 knapsack instances, we compute optimal profits by dynamic programming and record the selected items.
A second implementation indexed by capacity gives the same profits for all 130 instances.

Our sources include exact studies~@ostergard2002fast @prosser2012exact @mccreesh2015shape @walteros2020why, heuristic algorithms~@pullan2006dynamic @grosso2008randomness @moalic2018variations, bandwidth coloring~@dias2016solving, and 2026 studies~@zheng2026advancing @ugurlu2026frb100.

We generate the search index, per-instance pages, and JSON files from the same catalog.
We also check solutions from 2,388 optimization runs across 112 graph and problem pairs and link each comparison to the file containing the witness.

= Separating Feasible Solutions from Optimality Proofs <sec:evidence>

Benchmark tables often blur three distinct forms of evidence into one number.
A feasible solution (e.g., an explicit clique or proper coloring) proves a one-sided bound only.
An optimality proof requires a matching dual bound showing that no better feasible solution exists.
A generator target (such as a planted coloring or author-reported hidden optimum) reflects construction intent and awaits an independent certificate or exact proof.

We record the best known solution (BKS) as the largest feasible value for maximization and the smallest for minimization among the sources we reviewed.
We credit solvers that obtained the BKS (345 entries) separately from those that established a proof (325 entries).
These credits identify documented runs and need not identify the first solver to achieve a result.
We preserve uncited historical values separately.

#figure(
  text(size: 0.81em, table(
    columns: 6,
    align: (left, left, right, left, left, left),
    stroke: none,
    inset: (x: 3pt, y: 1.8pt),
    toprule,
    table.header[Instance][Objective][Files][Bounds][Status][Evidence],
    midrule,
    [`DSJC1000.5`], [Graph coloring], [3], [`73..82`], [`bounded`], [Reported bounds~@zheng2026advancing @moalic2018variations],
    [`DSJC1000.5`], [Maximum clique], [1], [`15`], [`proven-optimum`], [Clique number~@pullan2006dynamic],
    [`frb100-40`], [MIS / MVC], [1], [`100` / `3900`], [`proven-optimum`], [Clique partition~@ugurlu2026frb100],
    [`flat1000_76_0`], [Graph coloring], [1], [`72..81`], [`bounded`], [Reported interval~@zheng2026advancing],
    [`keller6`], [Maximum clique], [3], [$>= 59$], [`lower-bound`], [Lower bound~@walteros2020why],
    [`C2000.9`], [Maximum clique], [1], [$>= 80$], [`lower-bound`], [Improved from 77~@grosso2008randomness],
    [`MANN_a81`], [Maximum clique], [3], [`1100`], [`proven-optimum`], [Branch and bound~@mccreesh2015shape],
    bottomrule,
  )),
  caption: [
    Selected results for six graphs.
    A single graph can have different bounds for different objectives.
  ],
) <tab:cases>

@tab:cases shows how the type of evidence affects what we can conclude from a reported value.

- *`DSJC1000.5`, chromatic `73..82` versus clique bound 15.*
  The four files in @sec:intro represent one graph with 1,000 vertices and 249,826 undirected edges.
  Both `.clq` headers count each undirected edge twice.
  Three files are indexed for coloring and one for maximum clique.
  Pullan and Hoos~@pullan2006dynamic report a clique number of 15, so we need at least 15 colors.
  Zheng et al.~@zheng2026advancing report a stronger lower bound of 73.
  Moalic and Gondran~@moalic2018variations obtained an 82-coloring with HEAD.
  Thus, an algorithm using 82 colors matches the best coloring in our sources, but proving optimality would also require ruling out an 81-coloring.

- *`frb100-40`, checked certificate and solution versus proof.*
  The largest BHOSLIB graph, `frb100-40` (4,000 vertices and 572,774 edges in MIS form), had an author-reported hidden optimum of 100~@xu2007random while public search stalled at 99.
  Uğurlu~@ugurlu2026frb100 published an independent set of 100 vertices found by `ULSA+`.
  We checked that no two of these vertices are adjacent, which proves $alpha(G) >= 100$.
  We also checked that each block of 40 consecutive vertices induces a clique.
  An independent set contains at most one vertex from each of the 100 blocks.
  Thus $alpha(G) <= 100$, proving optimality.
  It follows that the minimum vertex cover has size 3,900 and the complement graph has clique number 100.

- *Partial witnesses and planted targets.*
  We checked 27 DIMACS clique certificates.
  After converting zero-based vertex identifiers to one-based identifiers, 26 passed.
  We excluded the malformed `san2.sol`.
  Each verified clique gives a lower bound.
  A claim of optimality in a solution file still requires evidence that no larger clique exists.

= Using the Website <sec:walkthrough>

#npbench is live at #link("https://npbench.roars.dev/")[`https://npbench.roars.dev/`], and researchers can browse the #link("https://npbench.roars.dev/search/")[searchable catalog] online (or serve the expanded snapshot locally via `python3 -m http.server 8000` in the repository root).
To reproduce our example, search for `DSJC1000.5` and select graph coloring.
The browser filters the compact index by problem, collection, family, and number of vertices.
For example, selecting the three coloring files as separate test cases would give the same graph three times the weight of a graph stored only once.
The results table links each input to the cited bounds and solver runs.

Select `DSJC1000.5.col` to obtain the ASCII file, its checksum, and the sources for the interval $73 <= chi(G) <= 82$.
Opening `frb100-40` similarly exposes its `complement_of` link to `frb100-40.clq` and the clickable certificate from Uğurlu~@ugurlu2026frb100.
Scripts can fetch identical metadata directly from `search/api/instance/<id>.json`.

The following commands retrieve the same graph and check a candidate independent set for `frb100-40`.
The file `cand.sol` lists one vertex per line.
```sh
./bin/npbench search DSJC1000.5 --problem graph-coloring
./bin/npbench info dimacs-color-coloring-dsjc1000-dsjc1000-5-col
./bin/npbench download dimacs-color-coloring-dsjc1000-dsjc1000-5-col --to ./DSJC1000.5.col
./bin/npbench verify bhoslib-mis-frb100-frb100-40-mis cand.sol --problem independent-set
```
The last command checks that no two selected vertices share an edge.
The clique partition in @sec:evidence supplies the upper bound needed to prove optimality.

Finally, the researcher cites both #npbench (`CITATION.cff`) and the original collection and result papers listed on those pages.

// To track new benchmarks and papers without modifying the curated catalog automatically, a daily scheduled GitHub Actions workflow (`.github/workflows/discover.yml`) runs `scripts/discover.py` across all 12 #npbench problems.
// The script queries DataCite for dataset DOIs and Crossref for papers registered within the past 90 days.
// It strips markup from titles, checks DOI syntax, and matches whole-word problem phrases (including spelling variants such as `coloring`/`colouring` and `traveling`/`travelling`) while excluding false positives such as `SAT`, `satisfiability`, `cryptosystem`, and `knapsack database`.
// To deduplicate results across runs and repository versions, `scripts/discover.py` merges records by lowercased DOI and case-insensitive title, retaining the newest registration per title.
//
// The workflow writes the resulting JSON feed to a separate `discovery` branch, preserving previously saved entries if one registry fails.
// Visitors can browse these leads in a public searchable feed at #link("https://npbench.roars.dev/search/updates/")[`https://npbench.roars.dev/search/updates/`], filtering by source (datasets or papers) or problem and searching by title or DOI.
// Because title matches can include related problem variants, each entry is an unreviewed lead rather than a curated catalog record.
// Maintainers review candidate datasets and papers before adding new instances, bounds, or certificates to #npbench.
Each day, GitHub Actions runs `scripts/discover.py` to look for new datasets and papers on all 12 problems.
The script queries DataCite for datasets and Crossref for papers registered in the past 90 days.
It matches problem names in titles, checks DOI syntax, and keeps the newest registration for each title within each source.

Researchers can filter the #link("https://npbench.roars.dev/search/updates/")[discovery feed] by source and problem or search by title or DOI.
The workflow stores the feed separately and retains earlier records if a registry is unavailable.
A title match can refer to a variant of the problem, so we review each source before adding instances, bounds, or certificates to the catalog.

= Limitations and Conclusion <sec:limits>

We have yet to record bounds for 867 entries, including all 365 multicoloring instances, 332 bandwidth coloring instances, and 100 dominating set instances.
For example, the PACE exact track identifies instances for testing exact solvers.
That designation alone tells us nothing about the size of a minimum dominating set.
Similarly, the absence of a proof in the catalog leaves open the possibility that a paper we missed already resolved the instance.

#npbench preserves the provenance of each collection when available.
We are still tracing eight coloring files and 22 IEEE spanning tree instances.
Researchers can contribute missing citations, improved bounds, and certificates through the #link("https://github.com/dynaroars/npbench")[repository].

The example of `DSJC1000.5` illustrates what we want a benchmark website to tell its users.
A researcher comparing coloring algorithms can count the graph once, cite the 82-coloring, and distinguish matching that result from proving it optimal.

#bibliography("paper.bib", title: [References], style: "ieee")
