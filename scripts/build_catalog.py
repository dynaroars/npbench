#!/usr/bin/env python3
"""Phase/Task 9-10: build the canonical machine-readable catalog
(catalog/instances.json, families.json, collections.json, problems.json)
from catalog/current-instances.json (structural audit data) and
catalog/legacy-org-tables.json (scraped legacy solution-value tables),
per TODO.md §3-4 and §55 Task 9/10.

This migrates existing metadata; it does not invent new solution values.
Legacy values are preserved verbatim under `solution.legacy` and are
explicitly NOT asserted as proven/current (TODO §20).
"""
import json
import os
import re
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GRAPH_EXTS = {".col", ".clq", ".mis", ".b"}


# --- directory -> (collection id, collection name, problems, format hint) ---
DIR_RULES = [
    ("instances/clique/DIMACS_cliques", "dimacs-ii-clique", "DIMACS II Clique (binary)",
     ["maximum-clique"]),
    ("instances/clique/DIMACS_FTP", "dimacs-ii-clique-ftp-mirror", "DIMACS II Clique FTP mirror",
     ["maximum-clique"]),
    ("instances/clique/Additional_cliques", "color-additional-cliques",
     "Additional cliques (via M. Trick / COLOR02)", ["maximum-clique"]),
    ("instances/clique/benchmarks", "bhoslib-clique", "BHOSLIB / FRB (clique form)",
     ["maximum-clique"]),
    ("instances/coloring/graph_color_bin_format", "dimacs-color-coloring",
     "DIMACS II / COLOR02-04 Graph Coloring (binary)", ["graph-coloring"]),
    ("instances/coloring/graph_color", "dimacs-color-coloring",
     "DIMACS II / COLOR02-04 Graph Coloring (ascii)", ["graph-coloring"]),
    ("instances/coloring/fixed_set_color", "color-fixed-set-coloring",
     "COLOR02-04 Fixed-Set Coloring", ["fixed-set-coloring"]),
    ("instances/coloring/bandwidth_multicolor", "color-bandwidth-multicoloring",
     "COLOR02-04 Bandwidth / Multicoloring", ["bandwidth-coloring", "multicoloring"]),
    ("instances/coloring/unknown", "coloring-unknown-provenance",
     "Graph coloring instances of unconfirmed provenance", ["graph-coloring"]),
    ("instances/spanning_tree/SHRD-Graphs", "shrd-dcst",
     "SHRD Degree-Constrained Spanning Tree", ["degree-constrained-spanning-tree"]),
    ("instances/spanning_tree/IEEE-Graphs", "ieee-dcst",
     "IEEE Degree-Constrained Spanning Tree", ["degree-constrained-spanning-tree"]),
    ("instances/vertex_cover/benchmarks", "bhoslib-mis",
     "BHOSLIB / FRB (MIS/vertex-cover form)",
     ["minimum-vertex-cover", "maximum-independent-set"]),
    ("instances/vertex_cover/clique_complement", "clique-complement-derived",
     "Clique-complement derived Vertex Cover instances",
     ["minimum-vertex-cover", "maximum-independent-set"]),
    ("instances/vertex_cover/random_graphs", "random-graphs-legacy",
     "Legacy random graphs (vertex cover)", ["minimum-vertex-cover"]),
    ("instances/benchmark", "dimacs-dfmax-benchmark",
     "Historical DIMACS dfmax CPU benchmark", []),
]


def match_dir_rule(rel_path):
    best = None
    for prefix, cid, cname, problems in DIR_RULES:
        if rel_path.startswith(prefix + "/") or rel_path == prefix:
            if best is None or len(prefix) > len(best[0]):
                best = (prefix, cid, cname, problems)
    return best


FAMILY_PATTERNS = [
    r"^p_hat\d+",
    r"^c-fat\d+",
    r"^\d+-FullIns",
    r"^\d+-Insertions",
    r"^DSJC\d+",
    r"^DSJR\d+",
    r"^brock\d+",
    r"^hamming\d+",
    r"^johnson\d+",
    r"^keller\d+",
    r"^MANN_a\d+",
    r"^san[r]?\d+",
    r"^gen\d+",
    r"^frb\d+",
    r"^le450",
    r"^latin_square",
    r"^queen\d+",
    r"^myciel\d+",
    r"^miles\d+",
    r"^games\d+",
    r"^school\d*",
    r"^wap\d+",
    r"^zeroin",
    r"^qg[\._]order",
    r"^r1000",
    r"^GEOM",
    r"^inithx",
    r"^fpsol2",
    r"^abb313GPIA",
    r"^ash331GPIA|^ash608GPIA|^ash958GPIA",
    r"^will199GPIA",
    r"^[Cc]\d+\.\d+",  # C125.9 etc
    r"^anna$|^david$|^homer$|^huck$|^jean$",
    r"^sym\d+",
    r"^[Rr]\d+n\d+",
    r"^m\d+n\d+",
    r"^crd\d+",
]


def guess_family(name):
    base = name
    for ext in (".clq.b", ".col.b", ".clq", ".col", ".mis", ".sol"):
        if base.endswith(ext):
            base = base[: -len(ext)]
            break
    for pat in FAMILY_PATTERNS:
        m = re.match(pat, base)
        if m:
            return m.group(0)
    # fallback: leading alpha run
    m = re.match(r"^[A-Za-z_\-]+", base)
    if m and m.group(0):
        return m.group(0).rstrip("_-")
    return base


def slugify(*parts):
    s = "-".join(p for p in parts if p)
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s


def load_legacy_index():
    """Build filename -> list of legacy row matches from scraped org tables."""
    path = os.path.join(ROOT, "catalog", "legacy-org-tables.json")
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        data = json.load(f)

    index = {}
    for org_file, tables in data.items():
        for table in tables:
            header = table["header"]
            if "File" not in header:
                continue
            file_col = header.index("File")
            for row in table["rows"]:
                if file_col >= len(row):
                    continue
                cell = row[file_col]
                candidates = []
                if cell["link_url"]:
                    base = os.path.basename(urllib.parse.urlparse(cell["link_url"]).path)
                    if base:
                        candidates.append(base)
                if cell["link_label"]:
                    label = cell["link_label"].strip()
                    label = re.sub(r"^\(\*\)", "", label).strip()
                    candidates.append(label)
                if cell["text"]:
                    label = re.sub(r"^\(\*\)", "", cell["text"]).strip()
                    candidates.append(label)

                row_dict = {}
                for h, c in zip(header, row):
                    row_dict[h] = c["text"]

                entry = {
                    "source_org_file": org_file,
                    "section": table["section"],
                    "table_name": table["name"],
                    "row": row_dict,
                    "file_link_url": cell["link_url"],
                    "file_link_label": cell["link_label"],
                }
                for cand in set(candidates):
                    index.setdefault(cand, []).append(entry)
    return index


def normalize_legacy_solution(row_dict):
    """Best-effort extraction of a single legacy objective value, without
    asserting it is a current/proven result (TODO §20)."""
    for key in ("Sol", "Sol[fn:1]", "Max Clique[fn:1]", "Min VC", "Max IS[fn:1]"):
        if key in row_dict:
            raw = row_dict[key].strip()
            if not raw:
                continue
            if raw == "?":
                return {"column": key, "raw": raw, "value": None, "is_lower_bound": False,
                         "status": "unknown"}
            is_lb = "\\ge" in raw or ">=" in raw
            num_match = re.search(r"-?\d+", raw)
            value = int(num_match.group(0)) if num_match else None
            return {
                "column": key,
                "raw": raw,
                "value": value,
                "is_lower_bound": is_lb,
                "status": "lower-bound-only-historical" if is_lb else "historical-unverified",
            }
    return None


def main():
    with open(os.path.join(ROOT, "catalog", "current-instances.json")) as f:
        current = json.load(f)

    legacy_index = load_legacy_index()

    instances = []
    collections = {}
    families = {}
    problems = {}
    unmatched_dirs = set()

    for entry in current:
        rel = entry["path"]
        filename = entry["filename"]
        kind = entry["kind"]
        if kind not in ("ascii_dimacs", "binary_dimacs"):
            continue  # catalog v1 covers graph instances; certs/other handled separately

        rule = match_dir_rule(rel)
        if rule is None:
            unmatched_dirs.add(os.path.dirname(rel))
            collection_id, collection_name, probs = "uncategorized", "Uncategorized", []
        else:
            _, collection_id, collection_name, probs = rule

        family = guess_family(filename)
        inst_id = slugify(collection_id, family, filename.replace(".", "-"))

        parsed = entry.get("parsed", {})
        if kind == "ascii_dimacs":
            graph = {
                "vertices_declared": parsed.get("declared_vertices"),
                "edges_declared": parsed.get("declared_edges"),
                "edge_records": parsed.get("edge_records"),
                "unique_undirected_edges": parsed.get("unique_undirected_edges"),
                "self_loops": parsed.get("self_loops"),
                "max_vertex_id": parsed.get("max_vertex_id"),
            }
            fmt_variant = os.path.splitext(filename)[1].lstrip(".")
            encoding = "ascii"
        else:
            graph = {
                "vertices_declared": parsed.get("declared_vertices"),
                "edges_declared": parsed.get("declared_edges"),
                "unique_undirected_edges": parsed.get("decoded_undirected_edges"),
                "self_loops": parsed.get("decoded_self_loops"),
            }
            fmt_variant = os.path.splitext(filename)[1].lstrip(".")
            encoding = "binary"

        legacy_candidates = (
            legacy_index.get(filename)
            or legacy_index.get(os.path.splitext(filename)[0])
            or []
        )
        legacy_solution = None
        legacy_metadata = None
        if legacy_candidates:
            legacy_metadata = legacy_candidates[0]
            legacy_solution = normalize_legacy_solution(legacy_metadata["row"])

        record = {
            "id": inst_id,
            "name": os.path.splitext(filename)[0],
            "filename": filename,
            "problem": probs,
            "collection": collection_id,
            "family": family,
            "graph": graph,
            "format": {
                "name": "DIMACS",
                "variant": fmt_variant,
                "encoding": encoding,
            },
            "files": {
                "path": rel,
                "sha256": entry["sha256"],
                "size_bytes": entry["size_bytes"],
            },
            "issues": entry.get("issues", []),
            "legacy_metadata": legacy_metadata,
            "solution": {
                "legacy": legacy_solution,
                "optimum": None,
                "lower_bound": None,
                "upper_bound": None,
                "status": legacy_solution["status"] if legacy_solution else "not_researched",
                "solution_source": "legacy npbench table (uncited)" if legacy_solution else None,
                "last_verified": None,
            },
            "tags": [],
        }
        instances.append(record)

        if collection_id not in collections:
            collections[collection_id] = {
                "id": collection_id,
                "name": collection_name,
                "problems": probs,
                "instance_count": 0,
                "hosted": True,
            }
        collections[collection_id]["instance_count"] += 1

        if family not in families:
            families[family] = {
                "id": slugify(family),
                "name": family,
                "collections": [],
                "instance_count": 0,
            }
        families[family]["instance_count"] += 1
        if collection_id not in families[family]["collections"]:
            families[family]["collections"].append(collection_id)

        for p in probs:
            if p not in problems:
                problems[p] = {"id": p, "name": p.replace("-", " ").title(),
                                "instance_count": 0, "collections": []}
            problems[p]["instance_count"] += 1
            if collection_id not in problems[p]["collections"]:
                problems[p]["collections"].append(collection_id)

    with open(os.path.join(ROOT, "catalog", "instances.json"), "w") as f:
        json.dump(instances, f, indent=2)
    with open(os.path.join(ROOT, "catalog", "collections.json"), "w") as f:
        json.dump(sorted(collections.values(), key=lambda c: c["id"]), f, indent=2)
    with open(os.path.join(ROOT, "catalog", "families.json"), "w") as f:
        json.dump(sorted(families.values(), key=lambda c: c["id"]), f, indent=2)
    with open(os.path.join(ROOT, "catalog", "problems.json"), "w") as f:
        json.dump(sorted(problems.values(), key=lambda c: c["id"]), f, indent=2)

    matched_legacy = sum(1 for i in instances if i["legacy_metadata"])
    print(
        f"Built catalog: {len(instances)} instances, {len(collections)} collections, "
        f"{len(families)} families, {len(problems)} problems.",
        file=sys.stderr,
    )
    print(f"Legacy metadata matched for {matched_legacy}/{len(instances)} instances.",
          file=sys.stderr)
    if unmatched_dirs:
        print(f"Unmatched directories (fell back to 'uncategorized'): {sorted(unmatched_dirs)}",
              file=sys.stderr)


if __name__ == "__main__":
    main()
