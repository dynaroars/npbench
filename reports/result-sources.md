# Current solution-status web research (TODO §20 / §38)

Snapshot date: 2026-09-17

Scope: as directed, this is a *sample* literature check of ~30 of the most
historically significant / most-cited NPBench instances (maximum clique,
graph coloring, degree-constrained spanning tree), not a full pass over all
1,164 catalog instances. Machine-readable output: `catalog/result-sources.json`
(39 entries, JSON array; every entry maps to a real `instance_id` present in
`catalog/instances.json` as of this snapshot). No existing catalog file was
modified; no files under `instances/` were touched.

## Methodology

1. Selected candidate instances from the task brief and confirmed each one's
   `id`, `name`, `filename`, and current `solution.legacy` / `solution.status`
   in `catalog/instances.json` via `grep`/`python3 -c "json.load(...)"` before
   researching it.
2. For maximum clique, prioritized (a) exact/branch-and-bound papers with a
   DOI (Östergård 2002; McCreesh & Prosser 2015 ACM TOPC; Walteros & Buchanan
   2018/2020 *Operations Research*, whose Table 1 explicitly separates
   "solved exactly" from "only a lower bound known" DIMACS instances as of a
   2012 4-hour-timeout computational study), and (b) the most recent
   heuristic record-holder papers for instances that are still open
   (Grosso, Locatelli & Pullan 2008 for C2000.9; Uğurlu 2026 arXiv preprint
   for frb100-40).
3. For graph coloring, found a very recent (June 2026) exact
   branch-and-price/ZDD paper — Zheng, Baldacci, Furini & Wu, "Advancing
   Branch-and-Price for Graph Coloring: New Pricing Strategies and Benchmark
   Results" (arXiv:2606.08356) — whose Table EC.2 is a compiled LB/UB table
   over all 137 standard DIMACS/COLOR coloring benchmark instances, tested
   against 8 different exact solvers (exactcolors, DSATUR, gc-cdcl,
   CliColCom, POP-S, Assignment, ZykovColor, and the paper's own new BPCOL+).
   This one table let me directly read off current (2026) best-known LB/UB
   for essentially every DSJC/flat/le450/queen/school/latin_square instance
   in scope, and cleanly distinguish "LB=UB" (proven) from "LB<UB" (open).
   PDFs were downloaded and read with `pdftotext -layout` + `grep` rather
   than relying on WebFetch's lossy PDF summarization, to get exact numbers.
4. For degree-constrained spanning tree, the repo's own
   `instances/spanning_tree/SHRD-Graphs/README` points to a `bestSolutions.txt`
   file shipped alongside the data, which itself cites Ernst, Krishnamoorthy
   & Sharaiha's paper and marks values with `*` (proven optimal, by the
   paper's own branch-and-bound) vs `H` (heuristic only). This is a
   first-party primary-source citation, not independently re-verified by a
   third party in this pass — noted explicitly in each entry's `notes` field.
5. Did not invent or guess any value. Several candidates from the brief
   (e.g., p_hat700-2, brock800_4, general DSJC500.1/.9 exact resolution) were
   investigated but skipped from the JSON because no paper with a clear,
   citable, current claim was found in the time available — better to leave
   them un-researched than assert an unverified number.

## What was verified: 39 instances, 3 problem families

- **Maximum clique: 14 instances** (keller4, keller5, keller6, MANN_a27,
  MANN_a45, MANN_a81, C4000.5, p_hat1500-3, brock200_2, brock200_4,
  brock400_2, brock800_2, C2000.9, plus frb100-40 as an independent-set
  bonus).
- **Graph coloring: 22 instances** (DSJC125.1/.5/.9, DSJC250.5/.9,
  DSJC500.1/.5/.9, DSJC1000.5/.9, flat300_20_0/26_0/28_0, flat1000_50_0/60_0/76_0,
  le450_25c, queen11_11, queen13_13, school1, school1_nsh, latin_square_10).
- **Degree-constrained spanning tree: 3 instances** (crd100 deg≤3, crd300
  deg≤2, crd300 deg≤3).

## Notable findings

1. **frb100-40 (BHOSLIB, max independent set) — a 20-year-old gap closed in
   2026.** NPBench's own `reports/benchmark-scouting.md` had already flagged
   this. Confirmed: Onur Uğurlu, arXiv:2609.02804 (Sept 2, 2026), gives a
   directly checkable 100-vertex independent set plus a verified partition
   of the 4,000-vertex graph into 100 disjoint 40-cliques, jointly proving
   max independent set = 100 and min vertex cover = 3,900 — resolving a
   public record that had been stuck at 99 since 2014.

2. **C2000.9 clique — legacy lower bound is stale (77 vs. 80).** The
   original DIMACS-era table records "≥77." Grosso, Locatelli & Pullan
   (Journal of Heuristics, 2008; building on their own 2005 short
   communication) found an 80-node clique via heuristic search — still not
   proven optimal, but a real, citable +3 improvement NPBench's legacy field
   should reflect (it currently just says 77, unverified).

3. **MANN_a81, C4000.5, and p_hat1500-3 clique — legacy lower bounds turned
   out to be exactly correct and are now PROVEN optimal.** McCreesh &
   Prosser's 32-thread parallel branch-and-bound (ACM Transactions on
   Parallel Computing 2(1), 2015) solved all three of these long-open DIMACS
   instances to proven optimality for the first time, and each proven value
   (1100, 18, 94 respectively) exactly matches what the old "≥" legacy table
   entry already said. This is a good instance of TODO §20's warning cutting
   both ways: the historical number wasn't wrong, it just hadn't been proven
   yet — and now it has.

4. **keller6 clique remains genuinely open (no 2020s resolution found).** I
   specifically searched for any exact resolution of keller6 (≥59) in 2016
   through 2026 and found none; Walteros & Buchanan's 2018/2020 paper still
   lists it as unsolved (huge clique-core gap, degeneracy bound ≈2,632–2,691
   vs. best clique 59). NPBench's `lower-bound-only-historical` status for
   keller6 is correct and should NOT be "upgraded."

5. **flat1000_76_0 — the planted chromatic number was never actually
   confirmed.** This instance was generated (Culberson's flat-graph
   generator) with an intended chromatic number of 76, and its sibling
   instances (flat300_20/26/28_0, flat1000_50/60_0) do have their planted
   values proven exactly (LB=UB) in the 2026 compiled table. But
   flat1000_76_0 itself shows LB=72 / UB=81 in that same table — i.e., no
   algorithm has ever proven a 76-coloring is optimal, nor even found a
   valid coloring using fewer than 81 colors, despite decades of heuristic
   attention. This is a good concrete example of the exact
   "planted/assumed value ≠ proven value" trap TODO §20 warns about.

6. **school1 / school1_nsh chromatic number — resolved from totally unknown
   to proven.** NPBench's legacy status for both was `unknown` (raw value
   `?`). The 2026 compiled table shows both now proven at exactly 14 colors.

7. **DSJC500.5, DSJC500.9, DSJC1000.5, DSJC1000.9, DSJC500.1, DSJC250.5, and
   latin_square_10 all remain genuinely open** as of 2026 (LB≠UB in every
   case, all timing out for every exact solver tested, including the 2026
   paper's own new algorithm) — confirming NPBench's existing `unknown`
   status is still correct for these, not stale.

## Primary sources used (with DOIs/arXiv IDs)

- P. R. J. Östergård, "A fast algorithm for the maximum clique problem,"
  *Discrete Applied Mathematics* 120 (2002) 197–207.
  https://doi.org/10.1016/S0166-218X(01)00290-6
- C. McCreesh, P. Prosser, "The Shape of the Search Tree for the Maximum
  Clique Problem, and the Implications for Parallel Branch and Bound,"
  *ACM Transactions on Parallel Computing* 2(1), article 8 (2015).
  https://doi.org/10.1145/2742359
- J. L. Walteros, A. Buchanan, "Why is maximum clique often easy in
  practice?," *Operations Research* 68(6) (2020) 1866–1895 (preprint:
  https://optimization-online.org/wp-content/uploads/2018/07/6710.pdf),
  citing P. Prosser, "Exact Algorithms for Maximum Clique: A Computational
  Study," *Algorithms* 5(4) (2012) 545–587.
- A. Grosso, M. Locatelli, W. J. Pullan, "Randomness, plateau search,
  penalties, restart rules: simple ingredients leading to very efficient
  heuristics for the Maximum Clique Problem," *Journal of Heuristics* 14
  (2008) 587–612. https://doi.org/10.1007/s10732-007-9055-x
- O. Uğurlu, "frb100-40 After Two Decades: An Optimality Certificate and a
  Preregistered Search Study," arXiv:2609.02804 (2026).
  https://arxiv.org/abs/2609.02804
- M. Zheng, R. Baldacci, F. Furini, Q. Wu, "Advancing Branch-and-Price for
  Graph Coloring: New Pricing Strategies and Benchmark Results,"
  arXiv:2606.08356 (2026). https://arxiv.org/abs/2606.08356
- A. T. Ernst, M. Krishnamoorthy, Y. M. Sharaiha, "Comparison of Algorithms
  for the Degree Constrained Minimum Spanning Tree," *Journal of Heuristics*
  7(6) (2001) 587–611. https://doi.org/10.1023/A:1011977126230

## Caveats / what was NOT done

- The old `iridia.ulb.ac.be/~fmascia/maximum_clique/DIMACS-benchmark`
  reference table (frequently cited elsewhere in this repo) now 404s; this
  reconfirms TODO §6/§19's "old university/personal page going stale"
  concern and is a reason to prefer arXiv/DOI-backed papers over that page
  going forward.
- `web.archive.org` was not reachable from this environment, so no Wayback
  Machine fallback was attempted for the dead DIMACS mirror pages.
- p_hat700-2 (clique), brock800_4, and DSJC500.1/.9's exact resolution
  status beyond the bounds already reported were investigated but not
  included, since no sufficiently authoritative/current citation was found
  in the time available for this pass. Left for a future research pass
  rather than guessed.
- Vertex cover, independent set (beyond frb100-40), and dominating set were
  out of the requested scope (max clique / graph coloring / DCST) and were
  not researched here, aside from the frb100-40 bonus entry.
