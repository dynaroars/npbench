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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_dcst import parse_dcst_file  # noqa: E402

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
    ("instances/coloring/dimacs_volume_color", "dimacs-ii-volume-color",
     "DIMACS Vol. 26 companion Coloring instances (volume/Color)", ["graph-coloring"]),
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


def display_name(filename):
    """Strip the full extension, including the DIMACS binary '.b' suffix
    on top of '.clq'/'.col' (os.path.splitext only strips the outermost
    one, which would otherwise leave e.g. 'brock200_1.clq' for
    'brock200_1.clq.b')."""
    for ext in (".clq.b", ".col.b"):
        if filename.endswith(ext):
            return filename[: -len(ext)]
    return os.path.splitext(filename)[0]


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


COLLECTION_NAMES = {cid: cname for _, cid, cname, _ in DIR_RULES}

# TODO §39: "every collection page should expose how to cite this benchmark."
# Sourced from reports/benchmark-scouting.md and reports/reconciliation-phase3.md
# research; left absent (not guessed) for collections without a verified source.
COLLECTION_CITATIONS = {
    "dimacs-ii-clique": {
        "citation": "D. S. Johnson and M. A. Trick (eds.), Cliques, Coloring, and "
                     "Satisfiability: Second DIMACS Implementation Challenge, "
                     "DIMACS Series in Discrete Mathematics and Theoretical "
                     "Computer Science, vol. 26, American Mathematical Society, 1996.",
        "source_url": "https://archive.dimacs.rutgers.edu/pub/challenge/graph/benchmarks/clique/",
    },
    "dimacs-ii-clique-ftp-mirror": {
        "citation": "D. S. Johnson and M. A. Trick (eds.), Cliques, Coloring, and "
                     "Satisfiability: Second DIMACS Implementation Challenge, "
                     "DIMACS Series in Discrete Mathematics and Theoretical "
                     "Computer Science, vol. 26, American Mathematical Society, 1996.",
        "source_url": "https://archive.dimacs.rutgers.edu/pub/challenge/graph/benchmarks/clique/",
    },
    "dimacs-ii-volume-color": {
        "citation": "D. S. Johnson and M. A. Trick (eds.), Cliques, Coloring, and "
                     "Satisfiability: Second DIMACS Implementation Challenge, "
                     "DIMACS Series in Discrete Mathematics and Theoretical "
                     "Computer Science, vol. 26, American Mathematical Society, 1996.",
        "source_url": "https://archive.dimacs.rutgers.edu/pub/challenge/graph/benchmarks/volume/Color/",
    },
    "dimacs-color-coloring": {
        "citation": "D. S. Johnson and M. A. Trick (eds.), DIMACS Series vol. 26 "
                     "(1996); extended by M. Trick's COLOR02/03/04 collections "
                     "(CP2002, ISMP2003, and Discrete Applied Mathematics special "
                     "issue, 2004). Please check the individual instance's own "
                     "header comments for per-family attribution.",
        "source_url": "https://mat.tepper.cmu.edu/COLOR02/",
    },
    "color-fixed-set-coloring": {
        "citation": "M. Trick's COLOR02/03/04 collections "
                     "(CP2002 / ISMP2003 / Discrete Applied Mathematics 2004).",
        "source_url": "https://mat.tepper.cmu.edu/COLOR02/",
    },
    "color-bandwidth-multicoloring": {
        "citation": "M. Trick's COLOR02/03/04 collections "
                     "(CP2002 / ISMP2003 / Discrete Applied Mathematics 2004).",
        "source_url": "https://mat.tepper.cmu.edu/COLOR02/",
    },
    "color-additional-cliques": {
        "citation": "M. Trick's COLOR02 clique page.",
        "source_url": "http://mat.gsia.cmu.edu/COLOR02/clq.html",
    },
    "bhoslib-clique": {
        "citation": "K. Xu, F. Boussemart, F. Hemery, and C. Lecoutre, "
                     "\"Random Constraint Satisfaction: Easy Generation of Hard "
                     "(Satisfiable) Instances,\" Artificial Intelligence, 171 "
                     "(2007), pp. 514-534.",
        "source_url": "http://www.nlsde.buaa.edu.cn/~kexu/benchmarks/graph-benchmarks.htm",
    },
    "bhoslib-mis": {
        "citation": "K. Xu, F. Boussemart, F. Hemery, and C. Lecoutre, "
                     "\"Random Constraint Satisfaction: Easy Generation of Hard "
                     "(Satisfiable) Instances,\" Artificial Intelligence, 171 "
                     "(2007), pp. 514-534.",
        "source_url": "http://www.nlsde.buaa.edu.cn/~kexu/benchmarks/graph-benchmarks.htm",
    },
    "shrd-dcst": {
        "citation": "A. T. Ernst, M. Krishnamoorthy, and R. H. Sharaiha, "
                     "\"Comparison of algorithms for the degree constrained "
                     "minimum spanning tree.\" CRD/SYM instance sets originally "
                     "from A. Volgenant.",
        "source_url": None,
    },
    "clique-complement-derived": {
        "citation": "Derived from the DIMACS-II clique instances (see "
                     "dimacs-ii-clique citation) via graph complementation, per "
                     "Muthubharathi Periannan's MS thesis, Penn State Harrisburg.",
        "source_url": None,
    },
}


def _register(collections, families, problems, collection_id, collection_name,
               probs, family):
    if collection_id not in collections:
        citation_info = COLLECTION_CITATIONS.get(collection_id, {})
        collections[collection_id] = {
            "id": collection_id,
            "name": collection_name,
            "problems": probs,
            "instance_count": 0,
            "hosted": True,
            "citation": citation_info.get("citation"),
            "source_url": citation_info.get("source_url"),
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


DCST_FAMILY_PATTERNS = [
    r"^crd", r"^sym", r"^shrd", r"^str",
    r"^zhou-gen", r"^R\d+n\d+", r"^m\d+n\d+",
]


def guess_dcst_family(name):
    for pat in DCST_FAMILY_PATTERNS:
        m = re.match(pat, name)
        if m:
            return m.group(0)
    return name


def apply_result_sources(instances):
    """TODO §38: merge literature-verified solution status from
    catalog/result-sources.json (a curated, cited, human/agent-researched
    side file -- see reports/result-sources.md) into each matching
    instance as `solution.verified`, kept explicitly separate from
    `solution.legacy` rather than overwriting it. Only a sample of
    instances have an entry; absence means 'not yet researched', not
    'no solution'."""
    path = os.path.join(ROOT, "catalog", "result-sources.json")
    if not os.path.exists(path):
        return 0
    with open(path) as f:
        sources = json.load(f)

    by_id = {}
    for inst in instances:
        by_id[inst["id"]] = inst

    applied = 0
    for src in sources:
        inst = by_id.get(src["instance_id"])
        if inst is None:
            continue  # stale reference; instance_id no longer exists in this build
        inst["solution"]["verified"] = {
            "value": src["claimed_value"],
            "value_type": src["value_type"],
            "citation": src["citation"],
            "citation_url": src.get("citation_url"),
            "year": src.get("year"),
            "agrees_with_legacy_value": src.get("agrees_with_legacy_value"),
            "notes": src.get("notes"),
        }
        inst["solution"]["status"] = f"verified-{src['value_type']}"
        applied += 1
    return applied


def link_complement_relationships(instances):
    """TODO §52: record known mathematical relationships explicitly
    instead of duplicating graph data. clique_complement/*.txt files are
    the graph-complement of an existing hosted clique instance
    (alpha(G) = omega(complement(G)), tau(G) = |V| - alpha(G)); link them
    both ways rather than treating them as unrelated instances."""
    def normalize(name):
        # binary files (*.clq.b) only have their outer ".b" stripped by
        # splitext, leaving a trailing ".clq" that ascii names don't have.
        return re.sub(r"\.clq$", "", name)

    clique_by_name = {}
    for inst in instances:
        if "maximum-clique" in inst["problem"]:
            clique_by_name.setdefault(normalize(inst["name"]), []).append(inst["id"])

    linked = 0
    for inst in instances:
        inst.setdefault("relationships", [])
        if inst["collection"] != "clique-complement-derived":
            continue
        base_name = re.sub(r"\.clq-compliment$", "", inst["name"])
        targets = clique_by_name.get(base_name, [])
        if not targets:
            continue
        inst["relationships"].append({
            "type": "complement_of",
            "target_ids": targets,
            "note": ("This graph is the complement of the named clique instance(s): "
                     "alpha(G) = omega(complement(G)) and "
                     "tau(G) = |V| - alpha(G) (TODO.md §10/§52)."),
        })
        linked += 1
        for tid in targets:
            target = next(i for i in instances if i["id"] == tid)
            target.setdefault("relationships", [])
            target["relationships"].append({
                "type": "complement_has_vertex_cover_instance",
                "target_ids": [inst["id"]],
                "note": "The complement of this graph is hosted as a vertex-cover/"
                        "independent-set instance.",
            })
    return linked


def build_dcst_instances(current, legacy_index):
    """Degree-Constrained Spanning Tree instances (custom dense-matrix /
    coordinate formats, not DIMACS sparse-edge-list -- see
    scripts/parse_dcst.py and reports/catalog-migration.md)."""
    records = []
    for entry in current:
        rel = entry["path"]
        if "instances/spanning_tree/" not in rel:
            continue
        filename = entry["filename"]

        rule = match_dir_rule(rel)
        if rule is None:
            continue
        _, collection_id, _, probs = rule
        if collection_id not in ("shrd-dcst", "ieee-dcst"):
            continue

        abspath = os.path.join(ROOT, rel)
        parsed = parse_dcst_file(abspath)
        if parsed is None:
            continue  # docs/generators: README, *.c, bestSolutions.txt, etc.

        family = guess_dcst_family(filename)
        graph = {
            "vertices_declared": parsed["vertices"],
            "edges_declared": (
                parsed["vertices"] * (parsed["vertices"] - 1) // 2
                if parsed["vertices"] else None
            ),
            "format_detail": parsed["format"],
            "parse_consistent": parsed["consistent"],
        }
        fmt = {"name": "DCST-dense", "variant": parsed["format"], "encoding": "ascii"}
        files_meta = {"path": rel, "sha256": entry["sha256"], "size_bytes": entry["size_bytes"]}
        issues = list(entry.get("issues", []))
        if not parsed["consistent"]:
            issues.append("dcst_vertex_count_inconsistent")

        legacy_rows = legacy_index.get(filename, [])
        legacy_rows = [r for r in legacy_rows if r["source_org_file"] == "spanningtree.org"]

        if not legacy_rows:
            inst_id = slugify(collection_id, family, filename.replace(".", "-"))
            records.append({
                "id": inst_id, "name": filename, "filename": filename,
                "problem": probs, "collection": collection_id, "family": family,
                "graph": dict(graph, degree_bound=None), "format": fmt,
                "files": files_meta, "issues": issues, "legacy_metadata": None,
                "solution": {"legacy": None, "optimum": None, "lower_bound": None,
                             "upper_bound": None, "status": "not_researched",
                             "solution_source": None, "last_verified": None},
                "tags": [],
            })
            continue

        for legacy_metadata in legacy_rows:
            row = legacy_metadata["row"]
            deg_raw = row.get("Deg", "").strip()
            sol_raw = row.get("Sol[fn:1]", "").strip()
            try:
                degree_bound = int(deg_raw)
            except ValueError:
                degree_bound = None
            is_optimal = sol_raw.startswith("*") and sol_raw.endswith("*")
            sol_num_match = re.search(r"-?\d+", sol_raw)
            sol_value = int(sol_num_match.group(0)) if sol_num_match else None
            legacy_solution = {
                "column": "Sol[fn:1]", "raw": sol_raw, "value": sol_value,
                "is_lower_bound": False,
                "status": "historical-unverified-optimal" if is_optimal else "historical-unverified",
            }
            inst_id = slugify(collection_id, family, filename.replace(".", "-"),
                               f"deg{degree_bound}" if degree_bound is not None else "deg-unknown")
            records.append({
                "id": inst_id, "name": f"{filename} (degree ≤ {degree_bound})",
                "filename": filename,
                "problem": probs, "collection": collection_id, "family": family,
                "graph": dict(graph, degree_bound=degree_bound), "format": fmt,
                "files": files_meta, "issues": issues,
                "legacy_metadata": legacy_metadata,
                "solution": {
                    "legacy": legacy_solution, "optimum": None, "lower_bound": None,
                    "upper_bound": None, "status": legacy_solution["status"],
                    "solution_source": "legacy npbench table (uncited)",
                    "last_verified": None,
                },
                "tags": [],
            })

    return records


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
            "name": display_name(filename),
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
        _register(collections, families, problems, collection_id, collection_name,
                   probs, family)

    dcst_records = build_dcst_instances(current, legacy_index)
    for record in dcst_records:
        instances.append(record)
        _register(collections, families, problems, record["collection"],
                   COLLECTION_NAMES[record["collection"]], record["problem"],
                   record["family"])

    for inst in instances:
        inst["solution"].setdefault("verified", None)
    verified_count = apply_result_sources(instances)

    linked = link_complement_relationships(instances)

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
    print(f"Applied literature-verified solution status to {verified_count} instances.",
          file=sys.stderr)
    print(f"Linked {linked} clique-complement instances to their source clique instance(s).",
          file=sys.stderr)
    if unmatched_dirs:
        print(f"Unmatched directories (fell back to 'uncategorized'): {sorted(unmatched_dirs)}",
              file=sys.stderr)


if __name__ == "__main__":
    main()
