#!/usr/bin/env python3
"""Phase 1: parse every graph/solution file, cross-check against declared
headers, and emit reports/audit.md, reports/discrepancies.csv and
catalog/current-instances.json.
"""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_graph import parse_ascii_dimacs, parse_binary_dimacs, parse_sol  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INVENTORY = os.path.join(ROOT, "catalog", "inventory.json")

ASCII_GRAPH_EXTS = {".col", ".clq", ".mis"}
BINARY_GRAPH_EXTS = {".b"}
SOL_EXTS = {".sol"}


def classify(rel_path):
    lower = rel_path.lower()
    _, ext = os.path.splitext(lower)
    if ext in ASCII_GRAPH_EXTS:
        return "ascii_dimacs"
    if ext in BINARY_GRAPH_EXTS:
        return "binary_dimacs"
    if ext in SOL_EXTS:
        return "sol"
    if ext == ".txt":
        # heuristically check for 'p edge'/'p col' header
        try:
            with open(os.path.join(ROOT, rel_path), "r", errors="replace") as f:
                head = f.read(4096)
            if "\np edge" in "\n" + head or head.startswith("p edge") or "\np col" in "\n" + head:
                return "ascii_dimacs"
        except OSError:
            pass
        return "other_txt"
    return "other"


def main():
    with open(INVENTORY) as f:
        records = json.load(f)

    catalog = []
    discrepancies = []
    kind_counts = {}
    issue_counts = {}

    def bump_issue(name):
        issue_counts[name] = issue_counts.get(name, 0) + 1

    for rec in records:
        rel = rec["path"]
        abspath = os.path.join(ROOT, rel)
        kind = classify(rel)
        kind_counts[kind] = kind_counts.get(kind, 0) + 1

        entry = dict(rec)
        entry["kind"] = kind
        issues = []

        if kind == "ascii_dimacs":
            try:
                parsed = parse_ascii_dimacs(abspath)
            except Exception as e:  # noqa: BLE001
                parsed = {"error": str(e)}
            entry["parsed"] = parsed
            if "error" not in parsed:
                dv, dm = parsed["declared_vertices"], parsed["declared_edges"]
                if dv is not None and parsed["max_vertex_id"] > dv:
                    issues.append("vertex_id_exceeds_declared_count")
                if dm is not None and parsed["edge_records"] != dm:
                    issues.append("edge_record_count_mismatch")
                if parsed["self_loops"] > 0:
                    issues.append("self_loops")
                if parsed["both_directions_present"] > 0:
                    issues.append("both_uv_and_vu_present")
                if parsed["raw_duplicate_edge_records"] > 0:
                    issues.append("duplicate_edge_records")
                if parsed["malformed_lines"] > 0:
                    issues.append("malformed_lines")
                if parsed.get("nonstandard_p_prefixed_edges", 0) > 0:
                    issues.append("nonstandard_p_prefixed_edge_lines")
                if dm is not None and parsed["unique_undirected_edges"] != dm and \
                        parsed["unique_undirected_edges"] * 2 != dm:
                    issues.append("declared_edges_disagree_with_unique_undirected")
            else:
                issues.append("parse_error")

        elif kind == "binary_dimacs":
            try:
                parsed = parse_binary_dimacs(abspath)
            except Exception as e:  # noqa: BLE001
                parsed = {"error": str(e)}
            entry["parsed"] = parsed
            if "error" not in parsed:
                if parsed.get("expected_body_bytes") != parsed.get("actual_body_bytes"):
                    issues.append("binary_body_length_mismatch")
                if parsed.get("decoded_self_loops", 0) > 0:
                    issues.append("self_loops")
                dm = parsed.get("declared_edges")
                de = parsed.get("decoded_undirected_edges")
                if dm is not None and de is not None and dm != de:
                    if dm == de * 2:
                        issues.append("declared_edges_is_2x_decoded_directed_count")
                    else:
                        issues.append("declared_edges_disagree_with_decoded")
            else:
                issues.append("parse_error")

        elif kind == "sol":
            try:
                parsed = parse_sol(abspath)
            except Exception as e:  # noqa: BLE001
                parsed = {"error": str(e)}
            entry["parsed"] = parsed
            if "error" not in parsed:
                if parsed["declared_size"] is not None and \
                        parsed["declared_size"] != parsed["actual_vertex_count"]:
                    issues.append("sol_declared_size_mismatch")
                if parsed["actual_vertex_count"] != parsed["unique_vertex_count"]:
                    issues.append("sol_duplicate_vertices")
            else:
                issues.append("parse_error")

        entry["issues"] = issues
        for issue in issues:
            bump_issue(issue)
            discrepancies.append({
                "path": rel,
                "kind": kind,
                "issue": issue,
            })

        catalog.append(entry)

    catalog_path = os.path.join(ROOT, "catalog", "current-instances.json")
    with open(catalog_path, "w") as f:
        json.dump(catalog, f, indent=2)

    csv_path = os.path.join(ROOT, "reports", "discrepancies.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["path", "kind", "issue"])
        writer.writeheader()
        writer.writerows(discrepancies)

    md_path = os.path.join(ROOT, "reports", "audit.md")
    with open(md_path, "w") as f:
        f.write("# NPBench Phase 1 Audit Report\n\n")
        f.write(f"Total files inventoried: {len(records)}\n\n")
        f.write(
            "## Notes on interpreting issues\n\n"
            "- `declared_edges_is_2x_decoded_directed_count` / the ascii "
            "equivalent (declared M matches 2x the unique undirected edge "
            "count) is an **expected historical quirk**, not a bug: several "
            "original DIMACS-era generators counted each undirected edge "
            "twice (once per direction) in the `p` header. Preserved as-is.\n"
            "- `nonstandard_p_prefixed_edge_lines`: the `vertex_cover/"
            "clique_complement/*.txt` files reuse the letter `p` as the "
            "edge-line prefix (`p u v`) instead of the standard `e u v`, "
            "in addition to the normal `p col N M` header line. Handled by "
            "the parser as a documented format variant, not an error.\n"
            "- `binary_body_length_mismatch` (11 files, all under "
            "`coloring/graph_color_bin_format/`): these `.col.b` files are "
            "exactly 1 byte shorter than the byte count implied by the "
            "standard DIMACS-II binary layout (`README.binformat`) applied "
            "literally with rows `i = 1..N`. The discrepancy is consistent "
            "with these encoders omitting the always-trivial row for "
            "vertex 1 (which under the `j <= i` convention only ever "
            "encodes a meaningless self-loop bit), i.e. body rows run "
            "`i = 2..N`. This does not appear to lose any edge information "
            "(edges `(i,1)` for `i>1` are still captured in row `i`), but "
            "it means this subset of files uses a slightly different binary "
            "sub-variant than `clique/DIMACS_cliques/*.clq.b`. Flagged here "
            "rather than silently reinterpreted; a normalized re-decoding "
            "should confirm this before being relied upon.\n\n"
        )
        f.write("## File classification\n\n")
        f.write("| Kind | Count |\n|---|---|\n")
        for k, v in sorted(kind_counts.items(), key=lambda kv: -kv[1]):
            f.write(f"| {k} | {v} |\n")
        f.write("\n## Issue summary\n\n")
        f.write("| Issue | Count |\n|---|---|\n")
        for k, v in sorted(issue_counts.items(), key=lambda kv: -kv[1]):
            f.write(f"| {k} | {v} |\n")
        f.write("\n## Files with issues\n\n")
        by_path = {}
        for d in discrepancies:
            by_path.setdefault(d["path"], []).append(d["issue"])
        for path in sorted(by_path):
            f.write(f"### `{path}`\n\n")
            entry = next(e for e in catalog if e["path"] == path)
            parsed = entry.get("parsed", {})
            f.write(f"- kind: `{entry['kind']}`\n")
            f.write(f"- issues: {', '.join(by_path[path])}\n")
            for key in ("declared_vertices", "declared_edges", "edge_records",
                        "unique_undirected_edges", "self_loops",
                        "both_directions_present", "raw_duplicate_edge_records",
                        "max_vertex_id", "decoded_undirected_edges",
                        "decoded_self_loops", "expected_body_bytes",
                        "actual_body_bytes", "declared_size", "actual_vertex_count"):
                if key in parsed:
                    f.write(f"  - {key}: {parsed[key]}\n")
            f.write("\n")

    print(f"Classified {len(records)} files:", kind_counts, file=sys.stderr)
    print(f"Files with issues: {len(by_path)}", file=sys.stderr)
    print(f"Wrote {catalog_path}, {csv_path}, {md_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
