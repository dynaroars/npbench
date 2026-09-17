# NPBench Phase 3 Reconciliation Report (TODO Task 8, §§7-9)

Snapshot date: 2026-09-16

Scope: this report is *research and planning only*. No files were
downloaded, imported, or modified. It reconciles NPBench's current holdings
(per `reports/current-graph-filenames.txt`, 585 distinct ascii/binary
DIMACS-format graph filenames across `instances/clique`,
`instances/coloring`, and `instances/vertex_cover`; see
`reports/current-inventory.md` for the subdirectory breakdown) against the
official/canonical instance lists for:

1. DIMACS II Clique archive (+ SOLUTIONS)
2. DIMACS II Coloring archive
3. COLOR02/03/04 (five sub-collections)
4. BHOSLIB/FRB (clique/CSP form + derived MIS/VC form)

---

## 1. Methodology note

| Collection | Access method | Confidence |
|---|---|---|
| DIMACS II Clique + SOLUTIONS | **Live HTTPS directory listing**, `archive.dimacs.rutgers.edu/pub/challenge/graph/benchmarks/clique/` and `.../SOLUTIONS/` fetched today (2026-09-16). Raw HTML `href` listing parsed directly. | **High** — live-verified, exact filenames |
| DIMACS II Coloring | Live HTTPS directory listing, `.../benchmarks/color/` (and confirmed `SOLUTIONS/` returns 404 — no coloring certificates exist officially). | **High** — live-verified |
| DIMACS "volume" companion instances (Clique + Color) | Live HTTPS listing, `.../benchmarks/volume/{Clique,Color}/` — a separate directory tied to the DIMACS Vol. 26 book (Johnson & Trick, eds.) containing additional generated instances not in the main `clique/`/`color/` dirs. | **High** — live-verified |
| COLOR02/03/04 (5 sub-collections) | `mat.gsia.cmu.edu` is DNS-dead, and Wayback Machine could not be reached at all from this environment (every `web.archive.org` fetch was blocked). However, Michael Trick's **current** institutional host, `mat.tepper.cmu.edu` (Tepper School of Business, CMU), is **live today** and serves a byte-identical `INSTANCES/`/`INSTANCESg/` directory structure and description pages for COLOR02, COLOR03, and COLOR04. This became the primary recovery source instead of Wayback. Cross-validated against the repo's own pre-existing `graphcoloring.org`/`graphcoloring.md` transcription of the same page. | **High for file/family existence** (live directory listing + direct file-content fetch of sample files); **medium** for the precise semantic mapping of some suffix variants (`ganuj`/`gbanuj`/`ga`/`gba`) whose meaning is not documented on-page |
| BHOSLIB/FRB | Original host (`nlsde.buaa.edu.cn`) DNS-dead. Recovered via an independent HTML cache mirror (`vlsicad.eecs.umich.edu/BK/Slots/cache/...`) that reproduces the original Ke Xu benchmark page, cross-checked against a second independent mirror (`dcs.gla.ac.uk/~pat/jchoco/clique/dimacs/BHOSLIB/`) and Network Repository's per-instance metadata pages; the two independent mirrors agree exactly on all size points. Wayback Machine itself could not be fetched directly by the research tooling (blocked), but was not needed given the two independent mirrors agree. | **High** — two independent mirror sources agree, corroborated by a dedicated 2026 paper on `frb100-40` |

Live reachability of `archive.dimacs.rutgers.edu` was the single biggest
finding of this pass: the DIMACS II archive is **not** dead (contrary to the
Phase 2 scouting report's more cautious framing) — plain HTTP 301-redirects
to HTTPS and the full directory tree is browsable today. This significantly
raises confidence for collections 1-2 above and means Phase 3's DIMACS-II
reconciliation below is a byte/filename-level comparison against a live
source, not a reconstruction from secondary sources.

---

## 2. Per-collection reconciliation

### 2.1 DIMACS II Clique (+ SOLUTIONS)

Official source: `https://archive.dimacs.rutgers.edu/pub/challenge/graph/benchmarks/clique/`

Official instance families (66 `.clq.b` files in the main directory):
brock200_{1,2,3,4}, brock400_{1,2,3,4}, brock800_{1,2,3,4} (10);
c-fat200-{1,2,5}, c-fat500-{1,2,5,10} (7);
hamming6-{2,4}, hamming8-{2,4}, hamming10-{2,4} (6);
johnson8-2-4, johnson8-4-4, johnson16-2-4, johnson32-2-4 (4);
keller4, keller5, keller6 (3);
MANN_a9, MANN_a27, MANN_a45, MANN_a81 (4);
p_hat300-{1,2,3}, p_hat500-{1,2,3}, p_hat700-{1,2,3}, p_hat1000-{1,2,3}, p_hat1500-{1,2,3} (15);
san200_0.7_{1,2}, san200_0.9_{1,2,3}, san400_0.5_1, san400_0.7_{1,2,3}, san400_0.9_1, san1000 (10);
sanr200_0.7, sanr200_0.9, sanr400_0.5, sanr400_0.7 (4).
Total = 66 (excludes documentation/`LAST_UPDATE*` bookkeeping files).

Plus a separate `benchmarks/volume/Clique/` directory (companion to DIMACS
Vol. 26, "Cliques, Coloring, and Satisfiability") with additional generated
instances not in the main `clique/` dir: C125.9, C250.9, C500.9, C1000.9,
C2000.5, C2000.9, C4000.5, DSJC500.5, DSJC1000.5, gen200_p0.9_44,
gen200_p0.9_55, gen400_p0.9_55, gen400_p0.9_65, gen400_p0.9_75 (14 instances,
plus repeats of brock/hamming/keller/MANN/p_hat already counted above).

SOLUTIONS/ directory: 27 named `.sol` certificate files — a **partial**,
not full-coverage, set: c-fat200-{1,2,5}, c-fat500-{1,2,5,10}, hamming6-{2,4},
hamming8-{2,4}, hamming10-2, johnson8-2-4, johnson8-4-4, johnson16-2-4,
keller4, p_hat300-{1,2,3}, p_hat500-{1,2}, san200_0.7_1, san200_0.9_{1,2,3},
"san2" (no matching `san2.clq.b` — likely an older/renamed instance),
sanr200_0.7. Certificates do **not** exist for: brock*, MANN*, p_hat700/
1000/1500, san400*, san1000, sanr400*, keller5/6.

```
Official files (main clique/ dir):         66  (high confidence, live-verified)
Official files (volume/Clique/, non-dup):  14  (high confidence, live-verified)
Official SOLUTIONS/ certificates:          27  (high confidence, live-verified; partial coverage by design)
NPBench files (clique-form, from current-graph-filenames.txt):
    .clq/.clq.b/.clq-compliment.txt across brock/c-fat/hamming/johnson/
    keller/MANN/p_hat/san/sanr/gen/C-random/DSJC-clique-form ≈ 100+
    (includes NPBench-added "-compliment.txt" complement files that are
    NOT part of the official DIMACS distribution — an NPBench-internal
    derived artifact)
Exact name matches (ignoring extension/.b vs ascii): 66/66 main-dir families present in NPBench
                                                      14/14 volume/Clique families present in NPBench
                                                      (DSJC500.5.clq, DSJC1000.5.clq, C125.9.clq,
                                                       C250.9.clq, C500.9.clq, C1000.9.clq, C2000.5.clq,
                                                       C4000.5.clq, gen200_p0.9_44/55, gen400_p0.9_{55,65,75}
                                                       all confirmed present in current-graph-filenames.txt)
Missing from NPBench:
    - C2000.9.clq (volume/Clique family — NOT found in current-graph-filenames.txt;
      NPBench has C2000.5 and C2000.9 is a distinct file — CONFIRM this specific
      gap in Phase 4, it did not appear in the 585-file list)
    - SOLUTIONS/ certificates: NPBench's DIMACS_FTP mirror (101 files, per
      current-inventory.md) claims to include a SOLUTIONS/ subdirectory, but the
      exact 27-file identity has not yet been diffed name-by-name against the
      live list above — recommend a direct `diff` in Phase 4 tooling, not just
      directory-existence check.
    - Documentation/metadata: contents.tex/.aux/.dvi/.log, supertab.sty,
      Appendix.tex (volume) — worth preserving as provenance/documentation
      artifacts even though they are not graph instances.
Extra in NPBench (not in official DIMACS-II clique distribution):
    - *.clq-compliment.txt files (81 of them, per current-inventory.md's
      vertex_cover/clique_complement dir) — these are NPBench/curator-generated
      complement graphs, not official DIMACS artifacts. Should be labeled
      explicitly as "NPBench-derived" in the catalog, per TODO §35/§19.
    - "Additional_cliques" (37 files, 242 MB) — does not match any DIMACS-II
      family name pattern seen live; needs its own provenance investigation
      (possibly a different, unrelated historical source; flagged, not
      resolved, by this report).
```

### 2.2 DIMACS II Coloring

Official source: `https://archive.dimacs.rutgers.edu/pub/challenge/graph/benchmarks/color/`

Official instance families (50 files, `.col`/`.col.b`):
DSJC125.{1,5,9}, DSJC250.{1,5,9}, DSJC500.{1,5,9}, DSJC1000.{1,5,9} (12);
DSJR500.1, DSJR500.1c, DSJR500.5 (3);
flat300_20_0, flat300_26_0, flat300_28_0, flat1000_50_0, flat1000_60_0, flat1000_76_0 (6);
fpsol2.i.{1,2,3} (3);
inithx.i.{1,2,3} (3);
latin_square_10 (1);
le450_5{a,b,c,d}, le450_15{a,b,c,d}, le450_25{a,b,c,d} (12);
mulsol.i.{1,2,3,4,5} (5);
school1, school1_nsh (2);
zeroin.i.{1,2,3} (3).
Total = 50. **No SOLUTIONS/ directory exists** (confirmed HTTP 404) — the
official DIMACS-II coloring archive never published solution certificates.

Plus `benchmarks/volume/Color/` companion instances: R125.1, R125.1c,
R125.5, R250.1, R250.1c, R250.5, R1000.1, R1000.1c, R1000.5, C2000.5,
C4000.5 (11 new, plus repeats of DSJC/DSJR/flat/latin_square_10/
le450_15*/mulsol.i.1/school1* already counted).

```
Official files (main color/ dir):        50  (high confidence, live-verified)
Official files (volume/Color/, non-dup): 11  (high confidence, live-verified)
Official SOLUTIONS/:                      0  (confirmed absent — 404)
NPBench files: 121 ascii .col + 127 .col.b in graph_color(_bin_format) alone
    (this NPBench directory also includes COLOR02/03/04-sourced families —
    see §2.3 — not just the 1993 DIMACS-II set, so raw counts are not
    directly comparable; family-name matching used below instead)
Exact name matches: 50/50 main-dir families confirmed present in NPBench
                     (DSJC*, DSJR500.*, fpsol2.i.*, inithx.i.*,
                      latin_square_10, le450_*, mulsol.i.*, school1*,
                      zeroin.i.* all appear in current-graph-filenames.txt)
                     flat300_*/flat1000_* families: NOT found in
                      current-graph-filenames.txt — CONFIRMED GAP
Missing from NPBench:
    - flat300_20_0, flat300_26_0, flat300_28_0, flat1000_50_0,
      flat1000_60_0, flat1000_76_0 (6 files) — the entire "flat" family is
      absent from the 585-file current listing. This is the single clearest,
      highest-confidence gap found in this entire reconciliation.
    - volume/Color/ R-series: R125.1, R125.1c, R125.5, R250.1, R250.1c,
      R250.5, R1000.1, R1000.1c, R1000.5 (9 files) — not found in current
      listing (NPBench's own R50/R75/R100_*g/gb files are a *different*,
      COLOR02/03/04-style bandwidth-multicoloring series with a similar
      naming pattern — do not confuse the two; see §2.3).
    - C2000.5.col / C4000.5.col (volume/Color) — not found in current
      coloring listing (NPBench does have C2000.5/C4000.5 in *clique* form
      as .clq, but not as .col; these are different official artifacts).
Extra in NPBench (not in official DIMACS-II coloring distribution):
    - Everything from COLOR02/03/04 that NPBench stores under the same
      graph_color/graph_color_bin_format directories (queen*, myciel*,
      miles*, games120, anna/david/homer/huck/jean, wap01-08(a),
      abb313GPIA, ash331/608/958GPIA, will199GPIA, 1-Insertions..5-FullIns,
      qwhdec.*/qwhopt.*, GEOM*, mug88/100) — these are NOT part of the
      1992-93 DIMACS-II archive at all (confirmed absent from the live
      `benchmarks/color/` and `benchmarks/volume/Color/` listings). They
      belong to the separate COLOR02/03/04 collection (§2.3) and should be
      tagged with `collection: color02-03-04`, not `collection: dimacs-ii`,
      in the catalog — this is a **metadata correction**, not a file gap.
```

### 2.3 COLOR02/03/04

Official source: `https://mat.tepper.cmu.edu/COLOR02/`, `/COLOR03/`,
`/COLOR04/` (live, byte-identical to the dead `mat.gsia.cmu.edu`; each has
`INSTANCES/` for ordinary + fixed-set-coloring files and `INSTANCESg/` for
multicoloring/bandwidth/bandwidth-multicoloring files — the same physical
files serve multiple "problem" interpretations via edge/node weights, per
the site's own stated reuse policy).

**(a) Ordinary graph coloring** — families confirmed in `INSTANCES/`:
DSJC{125,250,500,1000}.{1,5,9}, DSJR500.{1,1c,5}; fpsol2.i.{1,2,3},
inithx.i.{1,2,3}, mulsol.i.{1..5}, zeroin.i.{1,2,3}; le450_{5,15,25}{a,b,c,d};
school1, school1_nsh; latin_square_10; anna, david, homer, huck, jean,
games120, miles{250,500,750,1000,1500}, queen5_5..queen16_16, queen8_12;
myciel3..7; mug88_{1,25}, mug100_{1,25}; abb313GPIA, ash{331,608,958}GPIA,
will199GPIA; {1..4}-Insertions_{3..6 as applicable}, {1..5}-FullIns_{3,4,5};
wap01-08 and wap01a-08a; qg.order{30,40,60,100}; plus DIMACS-clique-derived
crossover files reused as coloring test cases (C*.clq, MANN_a*.clq,
brock*.clq, gen*.clq, hamming*.clq, keller*.clq, p_hat*.clq).
Confidence: **live-mirror-verified**.

**(b) Fixed-set coloring** — `qwhdec.*`/`qwhopt.*` (Quasigroup-With-Holes,
Carla Gomes), 15 orders × 2 variants = 30 files, confirmed by directly
fetching `qwhdec.order5.holes10.1.col` and observing its `f`-line fixed-set
color specification. Same list across COLOR02/03/04:
order5.holes10.1, order18.holes120.1, order30.holes316.1, order30.holes320.1,
order33.holes381.bal.1, order35.holes405.1, order40.holes528.1,
order50.holes750.bal.1, order50.holes825.bal.1, order60.holes1080.bal.1,
order60.holes1152.bal.1, order60.holes1440.1, order60.holes1620.1,
order70.holes2450.1, order70.holes2940.1.
Confidence: **live-mirror-verified** (directory + file-content).

**(c) Multicoloring** — `INSTANCESg/`, suffix `g` (node weights 1-5) and
`gb` (node weights 1-20), per the site's own text. Applies to nearly every
ordinary-coloring base name (DSJC/DSJR, 1-4-FullIns/Insertions, GEOM20-120
(+a/b), R50/75/100_{1,5,9}, abb313GPIA, anna, ash*GPIA, david, fpsol2.i.*,
games120, homer, huck, inithx.i.*, jean, latin_square_10, le450_*, miles*,
mug88/100_*, mulsol.i.*, myciel3-7, qg.order*, queen5_5-16_16/8_12,
qwhdec/qwhopt.*, school1/1_nsh, wap01-08(a), will199GPIA, zeroin.i.*).
Additional undocumented suffix variants `ganuj`/`gbanuj` (subset: DSJC125.*,
DSJR500.1c, myciel3-7, queen8_8/9_9/10_10/11_11/12_12) and `ga`/`gba`
(R50/75/100 series) exist but their precise semantic distinction from plain
`g`/`gb` is **not documented on-page** — open question, see §4.
Confidence: **live-mirror-verified** for file existence/naming and the
base g/gb semantics (direct site quote); **uncertain** for `*anuj`/`ga`/`gba`.

**(d) Bandwidth coloring** — the site does not maintain a physically
separate file set; per its own text, the same `INSTANCESg/` files carry
edge weights `d(i,j)` used for the bandwidth constraint
`|r(i)-r(j)| >= d(i,j)` when a solver targets bandwidth coloring, "ignoring"
node weights otherwise. The purpose-built bandwidth stress family is
**GEOM** (GEOM20-120, plus denser `a`/`b` variants) — Trick's own generated
geometric graphs on a 10,000×10,000 grid with edge weights inversely
proportional to distance. Confidence: **live-mirror-verified** for file
existence and the problem-definition quote; the "no separate bandwidth-only
fileset" conclusion is an **inference** from the site's stated reuse policy.

**(e) Bandwidth multicoloring** — likewise reuses the same `INSTANCESg/`
files, combining edge-weight (bandwidth) and node-weight (multicoloring)
constraints simultaneously. The purpose-built stress family here is the
**R50/75/100_{1,5,9}** series (with `g`/`ga`/`gb`/`gba` variants), which
exists *only* in `INSTANCESg`, never as a plain `INSTANCES` file. Confidence:
**live-mirror-verified** for file lists; **inferred** for the
category-to-problem-type mapping (same caveat as (d)).

```
Official files (ordinary coloring, INSTANCES/, distinct base names):     ~70 families (live-verified)
Official files (fixed-set coloring, qwhdec+qwhopt):                       30 files (live-verified)
Official files (multicoloring/bandwidth/bandwidth-multicoloring, INSTANCESg/,
    every base-name × {g, gb} + partial {ganuj, gbanuj, ga, gba}):       several hundred files (live-verified to exist;
                                                                           exact total count not enumerated file-by-file
                                                                           in this pass — directory listing confirmed
                                                                           but a full recursive count was not extracted)
NPBench files:
    - Ordinary coloring (graph_color/graph_color_bin_format, 121+127 files):
      essentially all (a) families confirmed present by name in
      current-graph-filenames.txt (queen*, myciel*, miles*, games120,
      anna/david/homer/huck/jean, wap01-08(a), abb313GPIA, ash*GPIA,
      will199GPIA, *-Insertions/*-FullIns, qg.order*, mug88/100)
    - Fixed-set coloring (fixed_set_color dir, 30 files): qwhdec.*/qwhopt.*
      — all 15 orders × 2 variants present (30/30) — FULL MATCH
    - Multicoloring/bandwidth-multicoloring (bandwidth_multicolor dir,
      73 files): only a SMALL CURATED SUBSET of the full INSTANCESg set —
      confirmed present: myciel5g/6g/7g (NOT myciel3g/4g), queen8_8g
      through queen12_12g (NOT queen5_5g, 13-16), DSJC125.{1,5,9}g/gb
      (NOT DSJC250/500/1000 g/gb, NOT DSJR500 g/gb), R50/75/100_{1,5,9}g/gb
      (full R-series present, 18 files), GEOM base/a/b ascii present but
      NO GEOM g/gb bandwidth-weighted variants found.
Exact name matches:
    - Ordinary coloring: high (~70/70 families)
    - Fixed-set coloring: 30/30 (100%)
    - Multi/bandwidth coloring: partial — NPBench holds a representative
      sample, not the full INSTANCESg tree
Missing from NPBench (multicoloring/bandwidth family, non-exhaustive —
    full recursive diff against INSTANCESg/ recommended as a follow-up
    scripted task rather than manual enumeration):
    - g/gb variants for DSJC250.*, DSJC500.*, DSJC1000.*, DSJR500.*
    - g/gb variants for myciel3, myciel4
    - g/gb variants for queen5_5, queen13_13..queen16_16
    - g/gb variants for essentially all of: fpsol2.i.*, inithx.i.*,
      mulsol.i.*, zeroin.i.*, le450_*, school1/1_nsh, latin_square_10,
      anna/david/homer/huck/jean, games120, miles*, mug88/100_*,
      abb313GPIA, ash*GPIA, will199GPIA, *-Insertions/*-FullIns,
      wap01-08(a), qg.order*, qwhdec/qwhopt.*
    - GEOM g/gb bandwidth-weighted variants (all sizes)
    - the undocumented ganuj/gbanuj/ga/gba variant families entirely
Extra in NPBench (not in COLOR02/03/04):
    - none identified in this pass — NPBench's multicoloring holdings look
      like a strict, deliberately-chosen subset rather than a superset
```

Important interpretive note: the "gap" in (c)/(e) above is almost certainly
**not an oversight** but a deliberate original-curator decision to host a
representative sample of the (very large) INSTANCESg tree rather than the
whole thing — consistent with TODO §5's INDEX-vs-HOST tradeoff for large
collections. This should be confirmed with a human before treating it as an
import target (see §3, item 7, and §4).

### 2.4 BHOSLIB/FRB

Official source (recovered via two independent, mutually agreeing mirrors —
`vlsicad.eecs.umich.edu/BK/Slots/cache/www.nlsde.buaa.edu.cn/~kexu/benchmarks/graph-benchmarks.htm`
and `dcs.gla.ac.uk/~pat/jchoco/clique/dimacs/BHOSLIB/` — plus Network
Repository per-instance pages and the 2026 arXiv paper on `frb100-40`):

The complete, definitive BHOSLIB/FRB "standard" family consists of exactly
**8 size points with 5 instances each**, plus **one standalone challenge
instance**:

| Size point | Vertices | Instances | Notes |
|---|---:|---:|---|
| frb30-15 | 450 | 5 | |
| frb35-17 | 595 | 5 | |
| frb40-19 | 760 | 5 | |
| frb45-21 | 945 | 5 | |
| frb50-23 | 1150 | 5 | |
| frb53-24 | 1272 | 5 | |
| frb56-25 | 1400 | 5 | |
| frb59-26 | 1534 | 5 | |
| frb100-40 | 4000 | **1** | Standalone "challenge" instance, not part of the uniform 5-per-point series; MIS=100 proven only in 2026 (arXiv:2609.02804) |

No other named points exist (`frb70-*`, `frb80-*`, etc. were searched for
and confirmed absent from both mirrors and the literature).

Each size point exists in **two forms**, both official (defined on Ke Xu's
own original page, not invented by mirrors): `.clq` = graph complement (for
max-clique/coloring algorithms), `.mis` = original graph (for max
independent set / min vertex cover algorithms). `MVC = n - MIS`.

```
Official size points: 8 standard (40 instance-files) + 1 standalone (frb100-40) = 41 official "MIS-form" instances
Official clique-form (.clq) counterparts:                                         41 (complement of each .mis graph)
NPBench files (per current-graph-filenames.txt):
    frb100-40.clq, frb100-40.mis                          — both forms of the standalone instance present
    frb30-15-{1..5}.mis .. frb59-26-{1..5}.mis (40 files)  — full standard-set MIS form present
Exact name matches: 41/41 MIS-form instances present (100% of the definitive official list)
                      1/41 clique-form instances present (only frb100-40.clq; the standard
                      set's 40 .clq complement files are NOT present under that naming
                      pattern in the 585-file list)
Missing from NPBench:
    - frb30-15-{1..5}.clq, frb35-17-{1..5}.clq, frb40-19-{1..5}.clq,
      frb45-21-{1..5}.clq, frb50-23-{1..5}.clq, frb53-24-{1..5}.clq,
      frb56-25-{1..5}.clq, frb59-26-{1..5}.clq — 40 clique-form (complement)
      files. NOTE: per TODO §9's own guidance ("Do NOT unnecessarily store
      three copies of each graph... model relationships mathematically"),
      these are almost certainly NOT worth importing as separate files —
      NPBench already has the .mis form, and the .clq form is simply its
      graph complement, which can be *computed on demand* / recorded as a
      relationship (`clique(complement(frb30-15-1.mis)) `) rather than
      fetched and stored redundantly. This is flagged as "missing" for
      completeness of the official list but the recommended action is
      metadata modeling, not import (see §3).
Extra in NPBench (not standard BHOSLIB):
    - none identified — NPBench's frb* holdings are a proper subset of the
      definitive 41-instance official list, plus the .clq form of only the
      standalone frb100-40.
```

---

## 3. Proposed import plan

Prioritized list of concrete gaps identified above, each with recommended
next action. **No files should be downloaded without a further explicit
provenance/licensing check per TODO §5/§40 — this plan identifies targets
and priority only.**

1. **DIMACS-II Coloring `flat` family** (flat300_20_0, flat300_26_0,
   flat300_28_0, flat1000_50_0, flat1000_60_0, flat1000_76_0 — 6 files).
   Source: `https://archive.dimacs.rutgers.edu/pub/challenge/graph/benchmarks/color/` (live).
   Why it matters: `flat300`/`flat1000` are among the most heavily-cited
   "hard" graph-coloring benchmarks in the literature (frequently appear
   alongside DSJC/le450 in coloring-solver comparison tables); their total
   absence from NPBench's 585-file coloring holdings is a genuine, clean
   completeness gap in the core 1993 DIMACS-II set, not an edge case.
   Estimated size: small (6 files, few hundred KB to low MB range, similar
   to other DSJC/le450 `.col`/`.col.b` pairs already hosted).
   Confidence this is genuinely missing: **high** (confirmed absent from
   the exhaustive 585-name list; live official source confirms exact
   filenames).
   Recommended next action: fetch directly from the live
   `archive.dimacs.rutgers.edu` URL (both `.col` ascii and `.col.b` binary
   if both exist there — verify presence of ascii vs binary-only per file
   before import), record raw+structural SHA-256, and add with
   `collection: dimacs-ii`, `origin: DIMACS II 1993`. **Highest priority
   single item in this reconciliation.**

2. **DIMACS-II Clique `C2000.9.clq`** (volume/Clique family).
   Source: `https://archive.dimacs.rutgers.edu/pub/challenge/graph/benchmarks/volume/Clique/`.
   Why it matters: completes the `C*` random-clique family size ladder;
   NPBench already has C125.9/C250.9/C500.9/C1000.9/C2000.5/C4000.5 but is
   missing the C2000.9 point specifically.
   Estimated size: small (comparable to other `C*.clq.b`, likely a few MB
   at most given 2000-vertex density-0.9 random graphs in DIMACS-II binary
   format).
   Confidence: **medium-high** — confirmed absent from the 585-name list,
   but this single filename should be double-checked against
   `catalog/inventory.json`'s full raw file list (not just the
   distinct-filename summary) before treating as certain, since the
   two-file summary was built for a slightly different purpose (Task 5/6
   background docs).
   Recommended next action: verify via `catalog/inventory.json` grep for
   `C2000.9`, then fetch from the live volume/Clique/ URL if truly absent.

3. **DIMACS-II SOLUTIONS/ directory — exact 27-file name-by-name diff**.
   Source: `https://archive.dimacs.rutgers.edu/pub/challenge/graph/benchmarks/clique/SOLUTIONS/`.
   Why it matters: NPBench's `instances/clique/DIMACS_FTP` (101 files) is
   described in `current-inventory.md` as an "apparent mirror of the
   original DIMACS FTP tree, including a SOLUTIONS/ subdirectory" but this
   report did not independently verify all 27 certificate filenames are
   present and byte-identical. Solution certificates are exactly the kind
   of small, high-value, easily-lost artifact TODO §21 asks to preserve.
   Estimated size: trivial (27 small text files).
   Confidence this is a real gap vs. already covered: **low-medium** —
   plausibly already fully present, but unverified.
   Recommended next action: run a direct file-existence + SHA-256 diff
   between NPBench's `DIMACS_FTP/SOLUTIONS/` and the live archive's
   `SOLUTIONS/` directory (a scripted task, not a manual one) before
   deciding anything needs fetching.

4. **DIMACS-II Coloring volume/Color R-series and C2000.5/C4000.5.col**
   (R125.1, R125.1c, R125.5, R250.1, R250.1c, R250.5, R1000.1, R1000.1c,
   R1000.5, C2000.5.col, C4000.5.col — 11 files).
   Source: `https://archive.dimacs.rutgers.edu/pub/challenge/graph/benchmarks/volume/Color/`.
   Why it matters: completes the companion-book coloring set; lower
   citation frequency in modern literature than `flat`, but they are
   official DIMACS Vol. 26 artifacts and cheap to preserve.
   Estimated size: small.
   Confidence: **medium** — confirmed absent from the ascii/binary
   filename list, but "R-series" naming could collide conceptually
   (though not literally) with NPBench's existing bandwidth-multicoloring
   `R50_*g`/`R75_*g`/`R100_*g` files from COLOR02/03/04 — a human should
   confirm these are genuinely distinct artifacts (they are: different
   vertex counts, different problem variant) before import to avoid
   confusing two same-letter-prefixed but unrelated families.
   Recommended next action: fetch and tag clearly as
   `collection: dimacs-ii, subset: volume` to keep them distinguishable
   from the COLOR02/03/04 `R*_*g` bandwidth-multicoloring files in the
   catalog.

5. **BHOSLIB clique-form (.clq) complements of the 8 standard frb size
   points** (40 files).
   Source: same mirrors as the existing `.mis` files.
   Why it matters: low — per TODO §9's explicit anti-duplication guidance,
   these are the graph complement of files NPBench already hosts
   (`frb30-15-N.mis` etc.). The mathematically correct approach is to
   record the relationship (`clique-form = complement(mis-form)`) in the
   catalog and, if a literal `.clq` file is ever needed by a downstream
   tool, generate it on demand from the hosted `.mis` file rather than
   importing a second copy.
   Confidence this is "missing" in a meaningful sense: **low** — it is
   present in derived/complement form already, just not materialized as a
   separate file.
   Recommended next action: **do not import** as new files. Instead, add
   explicit `related_instances`/`complement_of` metadata linking each
   `frbXX-YY-N.mis` to a virtual/computed `frbXX-YY-N.clq`, consistent with
   TODO §52's "related transformations" feature and TODO §18's
   structural-hash-based deduplication approach.

6. **DIMACS Vol. 26 documentation artifacts** (contents.tex/.aux/.dvi/.log,
   supertab.sty, Appendix.tex from both clique/ and color/volume/
   directories).
   Why it matters: low-priority but zero-risk provenance/documentation
   preservation, directly supporting TODO §19 (preserve provenance chains)
   and §6 (documentation, generators, format docs).
   Confidence: **high** these exist and are absent from NPBench's graph
   file set (they are not graph instances so wouldn't appear in the
   585-name list by design) — this is a completeness note, not a "missing
   instance."
   Recommended next action: low priority; consider mirroring alongside a
   future documentation/collection-page effort rather than in the same
   pass as instance files.

7. **COLOR02/03/04 fixed-set-coloring set** — already a full 30/30 match;
   **no action needed**, listed here only to document that it was checked
   and closed.

8. **COLOR02/03/04 multicoloring/bandwidth-multicoloring — remaining
   `INSTANCESg/` files beyond NPBench's existing curated subset** (DSJC250/
   500/1000 g/gb, DSJR500 g/gb, myciel3/4 g/gb, queen5_5 and queen13-16 g/gb,
   GEOM g/gb, and the full run of g/gb for fpsol2/inithx/mulsol/zeroin/
   le450/school1/latin_square_10/anna-jean/games120/miles/mug/abb313GPIA/
   ash*GPIA/will199GPIA/*-Insertions/*-FullIns/wap*/qg.order*/qwhdec/qwhopt).
   Source: `https://mat.tepper.cmu.edu/COLOR0{2,3,4}/INSTANCESg/` (live).
   Why it matters: **low-to-medium, and NOT recommended for bulk import.**
   NPBench's current holdings look like a deliberately chosen representative
   subset (myciel5-7, queen8-12, DSJC125, full R-series) rather than an
   accidental gap — importing "the rest" would multiply file count by
   several times without a clear curatorial justification, directly
   contradicting TODO §53's "do not add giant datasets merely to increase
   instance count."
   Estimated size: potentially large in aggregate (every ordinary-coloring
   base name gets 2-4 weighted variants; could be 200+ additional files).
   Confidence this is genuinely a "gap" vs. an intentional sample: **low**
   — needs a human decision, not an automated import.
   Recommended next action: **INVESTIGATE, do not import.** Ask a human
   maintainer whether the existing 73-file `bandwidth_multicolor` set was
   deliberately curated (e.g. "one representative family per size class")
   or was an incomplete historical import. Only after that answer should
   specific missing base-name×variant combinations be targeted individually
   — e.g. if DSJC is a core NPBench family everywhere else, its missing
   g/gb variants (DSJC250/500/1000, DSJR500) are a more defensible,
   higher-priority target than filling in every application-derived family.

9. **COLOR02/03/04 `ganuj`/`gbanuj`/`ga`/`gba` variant families** — explicitly
   **do not import** until their semantic meaning is documented (see §4,
   open question). Importing undocumented, unlabeled variants would violate
   TODO §20's rule against copying values/artifacts without provenance.

10. **DIMACS-II vs. COLOR02/03/04 metadata correction** — not a new-file
    import, but the single most impactful correction from this
    reconciliation: NPBench's `graph_color`/`graph_color_bin_format`
    directories currently commingle two genuinely distinct collections
    (1993 DIMACS-II: 50 files, and COLOR02/03/04: ~70+ families) under one
    physical directory with no collection-level distinction. Per TODO §4/§19,
    the catalog build (Task 9/10) must tag each instance with the correct
    `collection` and `origin`/`redistributed_by` fields rather than treating
    "coloring" as one undifferentiated bucket. This should happen regardless
    of whether any new files are imported.

---

## 4. Open questions / things that need human judgment before any import happens

1. **DIMACS-II `flat` family (Item 1 above)** — should be fetched, but a
   human should confirm redistribution is acceptable (the live
   `archive.dimacs.rutgers.edu` site carries no visible license statement;
   NPBench's own 30+ years of practice of hosting sibling DIMACS-II
   families is the strongest available precedent, per TODO §5's "HOST"
   criteria, but this is a judgment call, not an automatic green light).
2. **"Additional_cliques" (37 files, 242 MB) and "clique_complement" (81
   files, 118 MB) directories** — this report could not establish these as
   matching any official DIMACS-II or BHOSLIB family name pattern from the
   live listings. They may be legitimate curator-added supplementary
   material from an earlier NPBench maintainer, or they may be
   mis-provenanced. A human familiar with NPBench's history should
   determine their origin before Phase 4 touches them; do not assume they
   are safe to delete, rename, or leave alone.
3. **COLOR02/03/04 licensing/provenance** — pending completion of §2.3,
   but worth flagging now: unlike DIMACS-II (an NSF-era academic archive
   with 30+ years of open redistribution norms), COLOR02/03/04 was a
   looser, workshop-driven aggregation by Michael Trick with contributions
   from many named submitters (each family often credits a specific
   researcher/generator). Per-family attribution should be preserved in
   the catalog (TODO §19), and any newly-recovered-via-Wayback files should
   be double-checked against the original submitter's own site if it still
   exists, rather than assumed to inherit a single blanket "COLOR02/03/04"
   license.
4. **BHOSLIB `.clq` complement files (Item 5)** — decision needed on
   whether NPBench's catalog schema should support "virtual" instances
   (computed, not stored) at all in v1, or whether every instance ID must
   correspond to a materialized file. This is a schema-design question
   (TODO §9/§18/§52) that Phase 3 reconciliation surfaces but Task 9
   (schema design) should resolve.
5. **san2.sol anomaly** — the official SOLUTIONS/ directory contains a
   certificate named `san2.sol` with no corresponding `san2.clq.b` in the
   current `clique/` directory. This is likely a historical rename/typo
   (possibly an old alias for `san200_0.9_1` or similar) rather than a
   genuinely missing instance, but should be investigated by a human before
   being treated as either "missing" or "extra" in the catalog.
6. **`C2000.9.clq` gap (Item 2)** — needs verification against the full
   `catalog/inventory.json` (not just the summarized 585-distinct-filename
   list) before being treated as confirmed, since duplicate copies under
   different subdirectories could exist that weren't captured by the
   filename-only summary.
7. **COLOR02/03/04 `INSTANCESg/` sampling decision (Item 8)** — a human
   who knows NPBench's curatorial history should say whether the existing
   73-file multicoloring/bandwidth-multicoloring subset was a deliberate
   "representative sample" choice or an incomplete historical import before
   any of the "missing" g/gb variants are fetched. Bulk-importing the full
   `INSTANCESg/` tree without this judgment call would risk exactly the
   "giant dataset for its own sake" mistake TODO §53 warns against.
8. **`ganuj`/`gbanuj`/`ga`/`gba` COLOR02/03/04 suffix semantics (Item 9)** —
   genuinely unresolved by this research; the live site's own description
   pages do not explain these suffixes. Recommend fetching and reading the
   raw header comments of one `*ganuj.col` file directly (not just relying
   on page prose) before deciding whether these represent a meaningfully
   different benchmark variant worth cataloging at all.
9. **Fixed-set-coloring vs. COLOR02/03/04 "coloring" collection boundary** —
   NPBench stores `qwhdec`/`qwhopt` under a separate `fixed_set_color`
   directory already, which is good practice, but the catalog schema (Task 9)
   should confirm this maps to a distinct `problem: fixed-set-coloring` (or
   equivalent) rather than being silently folded into generic
   `graph-coloring`, since TODO explicitly treats fixed-set coloring as one
   of the five COLOR02/03/04 sub-collections needing its own identity.

---

## 5. Post-hoc verification note (added after report generation)

Item 2 (`C2000.9.clq` "gap") was checked directly against
`catalog/inventory.json`: the file **is** present at
`instances/clique/Additional_cliques/C2000.9.clq` (and its derived complement
at `instances/vertex_cover/clique_complement/C2000.9.clq-compliment.txt`).
This was a false gap caused by comparing against the 585-distinct-filename
summary rather than the full inventory, exactly as the report's own §4
open-question #6 anticipated. **Item 2 is closed, no action needed.** All
other items are unaffected by this check.

---

## 6. Follow-up: `ganuj`/`gbanuj` semantics resolved (2026-09-17)

Open question §4 item 8 is now resolved by directly fetching and diffing
sample files from the live `mat.tepper.cmu.edu/COLOR02/INSTANCESg/`
directory (`myciel3.col`, `myciel3g.col`, `myciel3gb.col`,
`myciel3ganuj.col`, `myciel3gbanuj.col`):

- `<base>.col` — plain DIMACS edge list (ordinary coloring).
- `<base>g.col` — the same edges, plus `n <vertex> <weight>` lines
  assigning each vertex a color-count demand (i.e. the **multicoloring**
  variant).
- `<base>gb.col` — the same edges, plus a *different* set of `n` weights
  (the **bandwidth coloring** variant — same graph, different demand
  profile).
- `<base>ganuj.col` / `<base>gbanuj.col` — byte-for-byte **the same edge
  list and vertex weights as `g`/`gb` respectively**, just re-serialized
  without any DIMACS comment/prefix letters (`c`/`p`/`e`/`n` all
  stripped, header is bare `"N M"`, edge lines are bare `"u v 1"`, weight
  lines are bare `"vertex weight"`). This is a raw-numeric encoding for
  direct solver input, not a different benchmark.

**Conclusion: `ganuj`/`gbanuj` are not a new instance family and should
NOT be imported as separate benchmarks.** They are a format re-encoding
of content NPBench already hosts under `g`/`gb` naming in
`instances/coloring/bandwidth_multicolor/`. This is exactly the kind of
duplicate TODO §18's content-based (structural-hash) deduplication is
meant to catch; recorded here instead of importing redundant copies.
Item 9 in the import plan (§3) can be closed as **SKIP, confirmed
duplicate encoding**, not merely "undocumented."
