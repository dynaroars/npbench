"""Generate and check feasible NPBench solutions separately from cited results."""

import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog"
VALUES = CATALOG / "baselines.json"
WITNESSES = CATALOG / "baseline-witnesses.json.gz"
DS = "dominating-set"
MULTI = "multicoloring"
BAND = "bandwidth-coloring"
FIXED = "fixed-set-coloring"


def graph(data, n, m, pace):
    adj = [[] for _ in range(n)]
    demands = [0] * n
    fixed = {}
    edges = 0
    for line in data.splitlines():
        row = line.split()
        if not row or row[0] in (b"c", b"p"):
            continue
        if row[0] in (b"n", b"f"):
            v, k = map(int, row[1:])
            if not (1 <= v <= n and k > 0):
                raise ValueError(line)
            if row[0] == b"n":
                demands[v - 1] = k
            else:
                fixed[v - 1] = k
            continue
        if pace:
            u, v = map(int, row)
            d = 1
        elif row[0] == b"e" and len(row) in (3, 4):
            u, v = map(int, row[1:3])
            d = int(row[3]) if len(row) == 4 else 1
        else:
            raise ValueError(line)
        if not (1 <= u <= n and 1 <= v <= n and d > 0):
            raise ValueError(line)
        edges += 1
        if u == v and len(row) == 4:
            continue  # GEOM intravertex separations apply only to combined coloring.
        if u == v:
            raise ValueError(line)
        adj[u - 1].append((v - 1, d))
        adj[v - 1].append((u - 1, d))
    if edges != m:
        raise ValueError("Edge count mismatch")
    return adj, demands, fixed


def dominate(adj):
    covered = bytearray(len(adj))
    chosen = []
    for v in sorted(range(len(adj)), key=lambda i: len(adj[i])):
        if covered[v]:
            continue
        best = v
        for w, _ in adj[v]:
            if len(adj[w]) > len(adj[best]):
                best = w
        chosen.append(best + 1)
        covered[best] = 1
        for w, _ in adj[best]:
            covered[w] = 1
    return sorted(chosen)


def color(adj, demands, fixed, problem):
    colors = [0] * len(adj)
    for v, c in fixed.items():
        colors[v] = 1 << (c - 1)
    for v in sorted(range(len(adj)), key=lambda i: -len(adj[i])):
        if v in fixed:
            continue
        banned = 0
        for w, d in adj[v]:
            mask = colors[w]
            if problem == BAND and d > 1 and mask:
                # Block labels c-d+1 through c+d-1, clipping below one.
                banned |= ((1 << (2 * d - 1)) - 1) << (mask.bit_length() - 1) >> (d - 1)
            else:
                banned |= mask
        for _ in range(demands[v] if problem == MULTI else 1):
            # Carry through the low run of ones to find the first free color.
            bit = (banned + 1) & ~banned
            colors[v] |= bit
            banned |= bit
    if problem != MULTI:
        return [mask.bit_length() for mask in colors]
    result = []
    for mask in colors:
        row = []
        while mask:
            bit = mask & -mask
            row.append(bit.bit_length())
            mask ^= bit
        result.append(row)
    return result


def check(adj, demands, fixed, problem, witness):
    """Compute the objective independently from the explicit assignment."""
    n = len(adj)
    if problem == DS:
        if any(type(v) != int or not 1 <= v <= n for v in witness) or len(
            set(witness)
        ) != len(witness):
            raise ValueError("Invalid dominating set")
        chosen = {v - 1 for v in witness}
        for v, neighbors in enumerate(adj):
            if v not in chosen and not any(w in chosen for w, _ in neighbors):
                raise ValueError("Undominated vertex")
        return len(chosen)
    if len(witness) != n:
        raise ValueError("Missing vertices")
    if problem == MULTI:
        sets = []
        for k, row in zip(demands, witness):
            if (
                k <= 0
                or len(row) != k
                or len(set(row)) != k
                or any(type(c) != int or c < 1 for c in row)
            ):
                raise ValueError("Invalid demand or colors")
            sets.append(set(row))
        for v, neighbors in enumerate(adj):
            if any(v < w and not sets[v].isdisjoint(sets[w]) for w, _ in neighbors):
                raise ValueError("Shared color")
        return len(set().union(*sets))
    if any(type(c) != int or c < 1 for c in witness) or any(
        witness[v] != c for v, c in fixed.items()
    ):
        raise ValueError("Invalid color")
    for v, neighbors in enumerate(adj):
        if any(v < w and abs(witness[v] - witness[w]) < d for w, d in neighbors):
            raise ValueError("Color conflict")
    return max(witness)


def objectives(item):
    if item["collection"] == "pace-ds":
        return [DS]
    if item["collection"] == "color-fixed-set-coloring" and item["name"].startswith(
        "qwhopt"
    ):
        return [FIXED]
    if item["collection"] == "color-bandwidth-multicoloring":
        if (
            item["name"].startswith(("wap", "homer"))
            or "edge_record_count_mismatch" in item["issues"]
        ):
            return []
        return [MULTI, BAND]
    return []


def build(download=False, verify=False):
    previous = json.loads(gzip.decompress(WITNESSES.read_bytes())) if verify else {}
    summary, solutions = {}, {}
    for item in json.loads((CATALOG / "instances.json").read_text()):
        problems = objectives(item)
        if not problems:
            continue
        key = item["id"]
        files = item["files"]
        if download and "url" in files:
            from npbench.fetch import fetch

            fetch(files, ROOT)
        data = (ROOT / files["path"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != files["sha256"]:
            raise ValueError(key)
        g = item["graph"]
        adj, demands, fixed = graph(
            data, g["vertices_declared"], g["edges_declared"], DS in problems
        )
        summary[key], solutions[key] = {}, {}
        for p in problems:
            if verify:
                witness = previous[key][p]
            elif p == DS:
                witness = dominate(adj)
            else:
                witness = color(adj, demands, fixed, p)
            value = check(adj, demands, fixed, p, witness)
            summary[key][p] = {"value": value, "sha256": files["sha256"]}
            solutions[key][p] = witness
        del adj
    if verify:
        if summary != json.loads(VALUES.read_text()) or previous != solutions:
            raise ValueError("Stale baselines")
    else:
        VALUES.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
        raw = json.dumps(solutions, sort_keys=True, separators=(",", ":")).encode()
        WITNESSES.write_bytes(gzip.compress(raw, compresslevel=6, mtime=0))
    print(
        f"Checked {sum(map(len, summary.values()))} solutions for {len(summary)} inputs."
    )


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--download", action="store_true", help="Fetch uncached PACE files"
    )
    parser.add_argument(
        "--check", action="store_true", help="Verify archived witnesses only"
    )
    args = parser.parse_args()
    build(args.download, args.check)
