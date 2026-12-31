"""Build metadata for linked collections from their cached upstream inputs."""

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "build/benchmarks"
MANIFEST = ROOT / "catalog/on-demand.json"
TSP = "https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/"
BIQ = "https://biqmac.aau.at/"
KP = "https://raw.githubusercontent.com/likr/kplib/c5bea0df8169749caaba5ce7dfcf21437aa1ca5c/"
DS = "https://raw.githubusercontent.com/MarioGrobler/PACE2025-instances/e0bff608037db1f2b9eec7a7963e31b86663e1ed/"
SOURCES = {
    "biqmac": (
        "maximum-cut",
        "Biq Mac · Max-Cut",
        "Rudy",
        "A. Wiegele, Biq Mac Library (2007), Max-Cut tables",
        BIQ + "biqmaclib.html",
    ),
    "tsplib": (
        "traveling-salesman-problem",
        "TSPLIB95 · symmetric TSP",
        "TSPLIB",
        "G. Reinelt, TSPLIB, symmetric traveling salesman instances and optimal values",
        TSP + "TSP-BEST.html",
    ),
    "pace-ds": (
        "dominating-set",
        "PACE 2025 · public exact track",
        "PACE",
        "PACE 2025, Dominating Set, public exact-track graphs",
        "https://pacechallenge.org/2025/ds/",
    ),
    "kplib": (
        "0-1-knapsack",
        "KPLIB · 50 items",
        "KPLIB",
        "likr/kplib, 0–1 knapsack instances, CC BY 4.0, n=50, R=1000, seeds 0–9",
        "https://github.com/likr/kplib",
    ),
}


def knapsack(items, capacity):
    """Retain only nondominated weight/profit pairs after each item."""
    best, chosen = 0, 0
    states = {0: (0, 0)}
    for i, (profit, weight) in enumerate(items):
        candidates = states.copy()
        for w, (v, mask) in states.items():
            new = w + weight
            if new <= capacity and v + profit > candidates.get(new, (-1, 0))[0]:
                candidates[new] = v + profit, mask | (1 << i)
        states = {}
        best = -1
        for w in sorted(candidates):
            if candidates[w][0] > best:
                states[w] = candidates[w]
                best, chosen = candidates[w]
    return best, [i + 1 for i in range(len(items)) if chosen >> i & 1]


def describe(collection, path, data):
    relative = path.relative_to(CACHE / collection).as_posix()
    if collection == "tsplib":
        header = dict(re.findall(r"(?m)^\s*(\w+)\s*:\s*(\w+)", data.decode("latin1")))
        if header["TYPE"] != "TSP":
            raise ValueError(path)
        metric = header["EDGE_WEIGHT_TYPE"]
        return (
            path.stem,
            metric,
            TSP + relative + ".gz",
            {"vertices_declared": int(header["DIMENSION"]), "edge_weight_type": metric},
        )
    if collection == "kplib":
        n, c, *rest = map(int, data.split())
        if n != 50 or len(rest) != 2 * n:
            raise ValueError(path)
        family = relative.split("/")[0]
        return (
            f"{family}-{path.stem}",
            family,
            KP + relative,
            {"items": n, "capacity": c},
        )
    first, body = data.split(b"\n", 1)
    n, m = map(int, first.split()[-2:])
    if body.count(b"\n") + int(not body.endswith(b"\n")) != m:
        raise ValueError(path)
    graph = {"vertices_declared": n, "edges_declared": m}
    if collection == "pace-ds":
        return path.stem, "PACE 2025 exact", DS + relative, graph
    return path.name, path.name.split("_")[0], BIQ + "library/mac/" + relative, graph


def identifier(item):
    return (
        item["collection"]
        + "-"
        + item["name"].lower().replace("_", "-").replace(".", "-")
    )


def records():
    for item in json.loads(MANIFEST.read_text()):
        cid = item["collection"]
        p, _, fmt, _, _ = SOURCES[cid]
        files = item["files"]
        name = item["name"]
        yield {
            "id": identifier(item),
            "name": name,
            "filename": Path(files["path"]).name,
            "problem": [p],
            "collection": cid,
            "family": item["family"],
            "graph": item["graph"],
            "format": {"name": fmt, "variant": fmt, "encoding": "ascii"},
            "files": files,
            "issues": [],
            "tags": ["on-demand"],
            "relationships": [],
            "legacy_metadata": None,
            "solution": {
                "legacy": None,
                "lower_bound": None,
                "upper_bound": None,
                "optimum": None,
                "status": "not_researched",
                "solution_source": None,
                "last_verified": None,
            },
        }


def claims():
    for item in json.loads(MANIFEST.read_text()):
        if "optimum" not in item:
            continue
        cid = item["collection"]
        p, _, _, citation, url = SOURCES[cid]
        claim = {
            "instance_id": identifier(item),
            "problem": p,
            "claimed_value": item["optimum"],
            "value_type": "proven-optimum",
            "citation": citation,
            "citation_url": url,
        }
        if cid == "kplib":
            claim.update(
                solver="NPBench dynamic programming",
                proof_solver="NPBench dynamic programming",
                selected_items=item["selected_items"],
                citation="NPBench dynamic programming on KPLIB (one-based item indices)",
                citation_url="https://github.com/dynaroars/npbench/blob/master/scripts/on_demand.py",
            )
        elif cid == "biqmac":
            claim.update(citation_url=BIQ + "biqmaclib.pdf", year=2007)
        yield claim


def rebuild():
    from urllib.request import urlopen

    mac = (
        urlopen(BIQ + "biqmaclib.tex", timeout=30)
        .read()
        .decode("latin1")
        .replace(r"\_", "_")
    )
    values = dict(re.findall(r"([\w.\-]+)\s*&\s*(\d+)\s*\\\\", mac))
    tsp = urlopen(TSP + "TSP-BEST.html", timeout=30).read().decode("latin1")
    tours = re.findall(r"(\w+)\s*:\s*(\d+)(?:\s*\((\w+)\))?", tsp)
    manifest = []
    for cid, count in [
        ("tsplib", 111),
        ("biqmac", 178),
        ("pace-ds", 100),
        ("kplib", 130),
    ]:
        files = sorted(p for p in (CACHE / cid).rglob("*") if p.is_file())
        if len(files) != count:
            raise ValueError(
                f"Expected {count} cached inputs for {cid}, found {len(files)}"
            )
        for path in files:
            data = path.read_bytes()
            name, family, url, graph = describe(cid, path, data)
            row = {
                "collection": cid,
                "name": name,
                "family": family,
                "graph": graph,
                "files": {
                    "path": path.relative_to(ROOT).as_posix(),
                    "url": url,
                    "size_bytes": len(data),
                    "sha256": hashlib.sha256(data).hexdigest(),
                },
            }
            if cid == "biqmac":
                row["optimum"] = int(values[name])
            elif cid == "tsplib":
                (value,) = [
                    int(v)
                    for key, v, metric in tours
                    if key == name and (not metric or metric == family)
                ]
                row["optimum"] = value
            elif cid == "kplib":
                _, c, *rest = map(int, data.split())
                items = list(zip(rest[::2], rest[1::2]))
                row["optimum"], row["selected_items"] = knapsack(items, c)
            manifest.append(row)
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    rebuild()
