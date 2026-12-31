"""Resolve sourced results by problem and labeled graph, preserving all claims."""

import csv
import json
from collections import defaultdict
from pathlib import Path
from itertools import combinations

from graph_identity import adjacency

import on_demand

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / "catalog"
CLIQUE = "maximum-clique"
MIS = "maximum-independent-set"
COVER = "minimum-vertex-cover"
COLOR = "graph-coloring"
TREE = "degree-constrained-spanning-tree"
MAXIMIZE = {CLIQUE, MIS, "maximum-cut", "0-1-knapsack"}
EXACT = {"proven-optimum", "author-reported-optimum"}


def result_summary(r):
    """Pair a feasible value with the bound that limits further improvement."""
    best = r["bks"]
    if r["status"] == "author-reported-optimum":
        return best, None, None, "Reported"
    maximize = r["problem"] in MAXIMIZE
    bound = r["upper_bound" if maximize else "lower_bound"]
    limit = None if bound is None else f"{'≤' if maximize else '≥'}{bound}"
    if best is None or bound is None:
        return best, limit, None, "Unproven" if best is not None else None
    gap = bound - best if maximize else best - bound
    return best, limit, gap, "Yes" if gap == 0 else "Unproven"


def result_credits(r, separator=", "):
    names = []
    for key in ("solver", "proof_solver"):
        names.append(
            separator.join(
                sorted(
                    {
                        s[key]
                        for s in r["history"]
                        if s.get(key)
                        and not s.get("derived_from")
                        and s["claimed_value"] == r["bks"]
                    }
                )
            )
        )
    return names


def read(name):
    return json.loads((CAT / name).read_text())


def summarize(history, problem):
    lower, upper, reports = [], [], []
    for r in history:
        v, kind = r["claimed_value"], r["value_type"]
        if type(v) is not int or kind not in EXACT | {"lower-bound", "upper-bound"}:
            raise ValueError(r)
        if kind == "author-reported-optimum":
            reports.append(v)
            continue
        if kind != "upper-bound":
            lower.append(v)
        if kind != "lower-bound":
            upper.append(v)
    lb, ub = max(lower, default=None), min(upper, default=None)
    if lb is not None and ub is not None and lb > ub:
        raise ValueError(f"Contradictory bounds for {problem}: {history}")
    best = lb if problem in MAXIMIZE else ub
    reported = (max if problem in MAXIMIZE else min)(reports, default=None)
    if lb == ub and lb is not None:
        status = ("proven-optimum" if any(r["value_type"] == "proven-optimum" for r in history)
                  else "matching-bounds")
    elif best is None and reported is not None and (lb is None or reported >= lb) and (ub is None or reported <= ub):
        status = "author-reported-optimum"
        best = reported
    elif lb is not None and ub is not None:
        status = "bounded"
    elif lb is not None:
        status = "lower-bound"
    elif ub is not None:
        status = "upper-bound"
    else:
        status = "unknown"
    return {
        "lower_bound": lb,
        "upper_bound": ub,
        "optimum": lb if lb == ub else None,
        "bks": best,
        "reported_optimum": reported,
        "status": status,
    }


def tree_sources(instances):
    path = "instances/spanning_tree/SHRD-Graphs/bestSolutions.txt"
    lookup = {
        (x["filename"], x["graph"]["degree_bound"]): x
        for x in instances
        if TREE in x["problem"]
    }
    for line, row in enumerate((ROOT / path).read_text().splitlines()[1:], 2):
        name, degree, value, flag = row.split()
        x = lookup.get((Path(name).name, int(degree)))
        if x is None:
            raise ValueError(row)
        if x["filename"] == "crd300" and int(degree) == 2:
            from weighted_witnesses import path_tree

            data = (ROOT / x["files"]["path"]).read_bytes()
            cost, order = path_tree(data, x["graph"]["vertices_declared"], True)
            if cost >= int(value):
                raise ValueError("Revisit the crd300 discrepancy")
            yield {
                "instance_id": x["id"], "problem": TREE, "claimed_value": cost,
                "value_type": "upper-bound", "solver": "NPBench nearest-neighbor path",
                "citation": "Checked spanning path on crd300 with rounded Euclidean lengths",
                "citation_url": "https://github.com/dynaroars/npbench/blob/master/docs/suites.md#crd300",
                "tree_path": order,
                "notes": "The archive marks 4472 optimal. This path costs 4297 rounded or 4288 truncated.",
            }
            flag = "disputed"
        yield {
            "instance_id": x["id"],
            "problem": TREE,
            "claimed_value": int(value),
            "value_type": {"*": "proven-optimum", "H": "upper-bound", "disputed": "author-reported-optimum"}[flag],
            "citation": "Ernst, Krishnamoorthy and Sharaiha (2001), archived bestSolutions.txt",
            "citation_url": f"https://github.com/dynaroars/npbench/blob/master/{path}#L{line}",
            "year": 2001,
        }


def derive(r, problem, n):
    d = dict(r, problem=problem, derived_from=CLIQUE)
    if problem == COVER:
        d["claimed_value"] = n - r["claimed_value"]
        d["value_type"] = {
            "lower-bound": "upper-bound",
            "upper-bound": "lower-bound",
        }.get(r["value_type"], r["value_type"])
    return d


def checked_cover(instance, independent, value):
    """Check the complement of a one-based independent set on the actual cover input."""
    graph = instance["graph"]
    n = graph["vertices_declared"]
    rows = adjacency(ROOT / instance["files"]["path"], n, graph["unique_undirected_edges"])
    selected = sorted(set(independent))
    if (rows is None or len(selected) != len(independent) or len(selected) != n - value
            or any(v < 1 or v > n for v in selected)
            or any(rows[u][v] for u, v in combinations(selected, 2))):
        raise ValueError(f"Invalid cover evidence for {instance['id']}")
    return sorted(set(range(1, n + 1)).difference(selected))


def build_results(instances):
    hashes, complements = read("graph-identities.json"), read("complements.json")
    history = defaultdict(list)
    records = {}
    by_id = {x["id"]: x for x in instances}
    for x in instances:
        identity = (
            hashes.get(x["files"]["sha256"])
            if set(x["problem"]) & {CLIQUE, COLOR, MIS}
            else None
        )
        if identity:
            x["graph"]["normalized_sha256"] = identity
        for p in x["problem"]:
            key = p, identity or x["id"]
            rec = records.setdefault(
                key,
                {"problem": p, "name": x["name"], "identity": key[1], "instances": []},
            )
            rec["instances"].append(x["id"])
    for r in [
        *read("result-sources.json"),
        *tree_sources(instances),
        *on_demand.claims(),
    ]:
        x = by_id[r["instance_id"]]
        if (
            r["problem"] not in x["problem"]
            or not r["citation"]
            or not r["citation_url"].startswith("https://")
        ):
            raise ValueError(r)
        history[r["problem"], x["graph"].get("normalized_sha256", x["id"])].append(r)
    independent_sets = {}
    for w in read("clique-witnesses.json")["witnesses"]:
        if w["verified"]:
            independent_sets[w["certificate"]] = w["vertices"]
            key = CLIQUE, hashes[w["graph_sha256"]]
            if key not in records:
                raise ValueError(w)
            header = (ROOT / w["certificate"]).read_text(errors="replace")
            credit = (
                "J.-M. Bourjolly et al., "
                if "SOLVER: Jean-Marie Bourjolly" in header
                else ""
            )
            history[key].append(
                {
                    "problem": CLIQUE,
                    "claimed_value": w["lower_bound"],
                    "value_type": "lower-bound",
                    "citation": credit + "DIMACS clique certificate checked by NPBench",
                    "witness": w["certificate"],
                    "vertex_shift": w["vertex_id_shift"],
                    "citation_url": "https://github.com/dynaroars/npbench/blob/master/"
                    + w["certificate"],
                }
            )
    for (p, identity), rec in records.items():
        x = by_id[rec["instances"][0]]
        claims = history[p, identity]
        if p in (MIS, COVER):
            other = complements.get(x["files"]["sha256"])
            if other and x["collection"] == "clique-complement-derived":
                claims.extend(
                    derive(r, p, x["graph"]["vertices_declared"])
                    for r in history.get((CLIQUE, other), [])
                )
        if p == COVER:
            for claim in claims:
                independent = None
                if claim.get("witness") and claim.get("derived_from") == CLIQUE:
                    independent = independent_sets[claim.pop("witness")]
                    claim["source_vertex_shift"] = claim.pop("vertex_shift")
                elif claim.get("witness_url") and claim.get("derived_from") == MIS:
                    independent = next(s["vertices"] for s in history[MIS, identity]
                                       if s.get("vertices") and s.get("witness_url") == claim["witness_url"])
                if independent is not None:
                    claim["cover_vertices"] = checked_cover(x, independent, claim["claimed_value"])
        for claim in claims:
            if "tree_path" in claim or "cover_vertices" in claim or "witness" in claim or "vertices" in claim:
                claim["evidence"] = "checked-witness"
            elif "selected_items" in claim:
                claim["evidence"] = "exact-computation"
            elif claim["value_type"] == "author-reported-optimum":
                claim["evidence"] = "author-report"
            else:
                claim["evidence"] = "cited-result"
        rec.update(summarize(claims, p), history=claims)
        if not claims:
            continue
        for i in rec["instances"]:
            sol = by_id[i]["solution"]
            sol.setdefault("results", {})[p] = {
                k: rec[k]
                for k in ("lower_bound", "upper_bound", "optimum", "bks", "status", "reported_optimum")
            }
    for x in instances:
        sol = x["solution"]
        results = sol.get("results", {})
        if not results:
            continue
        # A file with multiple objectives has no single numerical answer.
        if len(x["problem"]) > 1:
            sol.update(status="multiple-objectives", solution_source=None)
            continue
        p = next(iter(results))
        rec = records[p, x["graph"].get("normalized_sha256", x["id"])]
        for field in ("lower_bound", "upper_bound", "optimum", "reported_optimum", "bks"):
            sol[field] = rec[field]
        sol["status"] = rec["status"]
        claims = rec["history"]
        target = rec["bks"]
        if target is None:
            target = rec["upper_bound"] if p in MAXIMIZE else rec["lower_bound"]
        primary = max(
            (r for r in claims if r["claimed_value"] == target),
            key=lambda r: (
                r["value_type"] == rec["status"],
                r["value_type"] != "author-reported-optimum",
                bool(r.get("solver")),
                r.get("year") or 0,
            ),
        )
        sol["source_reviewed_on"] = primary.get("checked_on")
        sol["solution_source"] = primary["citation_url"]
        if rec["status"] != "author-reported-optimum":
            sol["status"] = "sourced-" + rec["status"]
            sol["sourced"] = dict(
                value=primary["claimed_value"],
                **{
                    k: primary.get(k)
                    for k in ("value_type", "citation", "citation_url", "year", "notes")
                },
            )
        for r in claims:
            if "witness" in r and p == CLIQUE:
                sol.update(
                    certificate=r["witness"], certificate_vertex_shift=r["vertex_shift"]
                )
                break
    rows = sorted(
        records.values(), key=lambda r: (r["problem"], r["name"], r["identity"])
    )
    (CAT / "results.json").write_text(
        json.dumps(rows, indent=2, ensure_ascii=False) + "\n"
    )
    with (CAT / "results.csv").open("w", newline="") as stream:
        fields = [
            "problem",
            "name",
            "identity",
            "lower_bound",
            "upper_bound",
            "bks",
            "reported_optimum",
            "status",
            "solver",
            "proof_solver",
            "references",
        ]
        out = csv.DictWriter(stream, fields, extrasaction="ignore", lineterminator="\n")
        out.writeheader()
        for r in rows:
            solver, proof = result_credits(r, " | ")
            out.writerow(dict(r, solver=solver, proof_solver=proof, references=" | ".join(
                dict.fromkeys(s["citation_url"] for s in r["history"]))))
    return sum(bool(r["history"]) for r in rows)
