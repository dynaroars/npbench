"""Resolve sourced results by problem and labeled graph, preserving all claims."""

import csv
import json
from collections import defaultdict
from pathlib import Path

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


def read(name):
    return json.loads((CAT / name).read_text())


def summarize(history, problem):
    lower, upper = [], []
    for r in history:
        v, kind = r["claimed_value"], r["value_type"]
        if type(v) is not int or kind not in EXACT | {"lower-bound", "upper-bound"}:
            raise ValueError(r)
        if kind != "upper-bound":
            lower.append(v)
        if kind != "lower-bound":
            upper.append(v)
    lb, ub = max(lower, default=None), min(upper, default=None)
    if lb is not None and ub is not None and lb > ub:
        raise ValueError(f"Contradictory bounds for {problem}: {history}")
    status = "unknown"
    if lb == ub and lb is not None:
        status = (
            "proven-optimum"
            if any(r["value_type"] == "proven-optimum" for r in history)
            else (
                "author-reported-optimum"
                if any(r["value_type"] in EXACT for r in history)
                else "matching-bounds"
            )
        )
    elif lb is not None or ub is not None:
        status = (
            "bounded"
            if lb is not None and ub is not None
            else ("lower-bound" if lb is not None else "upper-bound")
        )
    return {
        "lower_bound": lb,
        "upper_bound": ub,
        "optimum": lb if lb == ub else None,
        "bks": lb if problem in MAXIMIZE else ub,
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
        yield {
            "instance_id": x["id"],
            "problem": TREE,
            "claimed_value": int(value),
            "value_type": {"*": "proven-optimum", "H": "upper-bound"}[flag],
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
    for w in read("clique-witnesses.json")["witnesses"]:
        if w["verified"]:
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
        rec.update(summarize(claims, p), history=claims)
        if not claims:
            continue
        for i in rec["instances"]:
            sol = by_id[i]["solution"]
            sol.setdefault("results", {})[p] = {
                k: rec[k]
                for k in ("lower_bound", "upper_bound", "optimum", "bks", "status")
            }
    for x in instances:
        sol = x["solution"]
        results = sol.get("results", {})
        if not results:
            continue
        # A file with multiple objectives has no single numerical answer.
        if (
            len(results) != len(x["problem"])
            or len({tuple(v.items()) for v in results.values()}) > 1
        ):
            sol.update(status="multiple-objectives", solution_source=None)
            continue
        p = next(iter(results))
        rec = records[p, x["graph"].get("normalized_sha256", x["id"])]
        for field in ("lower_bound", "upper_bound", "optimum"):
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
                bool(r.get("solver")),
                r.get("year") or 0,
            ),
        )
        sol["last_verified"] = primary.get("checked_on")
        sol["solution_source"] = primary["citation_url"]
        if rec["status"] != "author-reported-optimum":
            sol["status"] = "verified-" + rec["status"]
            sol["verified"] = dict(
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
            "status",
            "solver",
            "proof_solver",
            "references",
        ]
        out = csv.DictWriter(stream, fields, extrasaction="ignore", lineterminator="\n")
        out.writeheader()
        for r in rows:
            best = [s for s in r["history"] if s["claimed_value"] == r["bks"]]
            out.writerow(
                dict(
                    r,
                    references=" | ".join(
                        dict.fromkeys(s["citation_url"] for s in r["history"])
                    ),
                    **{
                        k: " | ".join(
                            sorted(
                                {
                                    s[k]
                                    for s in (best if k == "solver" else r["history"])
                                    if s.get(k) and not s.get("derived_from")
                                }
                            )
                        )
                        for k in ("solver", "proof_solver")
                    },
                )
            )
    return sum(bool(r["history"]) for r in rows)
