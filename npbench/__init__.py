"""npbench: programmatic access to the NPBench catalog.

    import npbench
    hits = npbench.search(problem="maximum-clique")
    inst = npbench.get("DSJC500.5")
    path = npbench.path("DSJC500.5")  # absolute path to the hosted file

This reads directly from catalog/instances.json in the repository this
package lives in -- it is not (yet) a standalone installable data
package; see TODO.md Task 34.
"""
import json
import os

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CATALOG_PATH = os.path.join(_ROOT, "catalog", "instances.json")

_cache = None


def _load():
    global _cache
    if _cache is None:
        with open(_CATALOG_PATH) as f:
            _cache = json.load(f)
    return _cache


def _matches_name(inst, name):
    name_l = name.lower()
    return (
        inst["id"] == name
        or inst["name"].lower() == name_l
        or inst["filename"].lower() == name_l
        or inst["name"].lower().startswith(name_l)
    )


def search(query=None, problem=None, collection=None, family=None,
           status=None, min_vertices=None, max_vertices=None):
    """Return a list of catalog instance records matching the given filters."""
    results = []
    for inst in _load():
        if query and query.lower() not in json.dumps(inst).lower():
            continue
        if problem and problem not in inst["problem"]:
            continue
        if collection and inst["collection"] != collection:
            continue
        if family and inst["family"] != family:
            continue
        if status:
            solution = inst["solution"]
            statuses = [solution.get("results", {}).get(p, {}).get("status", "unknown")
                        for p in ([problem] if problem else inst["problem"])]
            target = status.split("-", 1)[1] if status.startswith(("verified-", "sourced-")) else status
            groups = {
                "proven": {"proven-optimum", "matching-bounds"},
                "reported": {"author-reported-optimum"},
                "unproven": {"bounded", "lower-bound", "upper-bound"},
            }
            if not groups.get(target, {target}).intersection(statuses) and (
                    problem or solution.get("status") != status or not statuses):
                continue
        v = inst.get("graph", {}).get("vertices_declared")
        if min_vertices is not None and (v is None or v < min_vertices):
            continue
        if max_vertices is not None and (v is None or v > max_vertices):
            continue
        results.append(inst)
    return results


def get(name):
    """Return the single catalog record matching `name` (id, exact name,
    filename, or unambiguous name prefix). Raises KeyError if zero or
    more than one match."""
    matches = [inst for inst in _load() if _matches_name(inst, name)]
    exact = [m for m in matches if m["id"] == name or m["name"].lower() == name.lower()
             or m["filename"].lower() == name.lower()]
    if len(exact) == 1:
        return exact[0]
    if len(matches) == 1:
        return matches[0]
    if not matches:
        raise KeyError(f"no instance matching {name!r}")
    raise KeyError(
        f"{name!r} is ambiguous, matches: {[m['id'] for m in matches[:10]]}"
    )


def path(name):
    """Return the absolute filesystem path to the hosted file for `name`."""
    inst = get(name)
    if "url" in inst["files"]:
        from .fetch import fetch
        return fetch(inst["files"], _ROOT)
    return os.path.join(_ROOT, inst["files"]["path"])


def load(name):
    """Return (num_vertices, edges, self_loop_vertices) for `name`, using
    scripts/parse_graph.py's loaders. Only applies to DIMACS graph
    instances (not DCST, which is not an edge-list format)."""
    import sys
    sys.path.insert(0, os.path.join(_ROOT, "scripts"))
    from parse_graph import load_graph_edges  # noqa: E402
    inst = get(name)
    if inst["format"]["name"] != "DIMACS" or set(inst["problem"]).intersection(
            {"fixed-set-coloring", "bandwidth-coloring", "multicoloring"}):
        raise ValueError("This benchmark uses its own format. Use npbench download for the original file.")
    return load_graph_edges(path(name), strict=True)
