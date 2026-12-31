"""Hash simple labeled graphs using the DIMACS serialization used by solver trials."""

import hashlib
import json
from pathlib import Path

from parse_graph import _binary_body

ROOT = Path(__file__).resolve().parents[1]


def adjacency(path, n, m):
    # Store only forward neighbors. Dense inputs can have millions of edges.
    rows = [bytearray(n + 1) for _ in range(n + 1)]
    with path.open("rb") as stream:
        if path.suffix == ".b":
            preamble = stream.read(int(stream.readline())).decode("ascii", "replace")
            data = _binary_body(preamble, stream.read(), n)
            offset = 0
            for v in range(1, n + 1):
                for j in range(v):
                    if data[offset + j // 8] & (128 >> (j % 8)):
                        rows[j + 1][v] = 1
                offset += (v + 7) // 8
        else:
            for line in stream:
                parts = line.split()
                if parts[:1] == [b"e"] or (len(parts) == 3 and parts[0] == b"p"):
                    u, v = int(parts[1]), int(parts[2])
                    if not 1 <= u <= n or not 1 <= v <= n:
                        return None
                    rows[min(u, v)][max(u, v)] = 1
    if any(row[u] for u, row in enumerate(rows)) or sum(map(sum, rows)) != m:
        return None
    return rows


def normalized(path, n, m, complement=False):
    rows = adjacency(path, n, m)
    if rows is None:
        return None
    if complement:
        m = n * (n - 1) // 2 - m
        for u, row in enumerate(rows):
            if u:
                row[u + 1 :] = row[u + 1 :].translate(
                    bytes.maketrans(b"\x00\x01", b"\x01\x00")
                )
    digest = hashlib.sha256(f"p edge {n} {m}\n".encode())
    for u, row in enumerate(rows):
        digest.update(
            "".join(f"e {u} {v}\n" for v, bit in enumerate(row) if bit).encode()
        )
    return digest.hexdigest()


def identities(instances, complement=False):
    output = ROOT / (
        "catalog/complements.json" if complement else "catalog/graph-identities.json"
    )
    results = {}
    for x in instances:
        if not set(x["problem"]).intersection(
            {"maximum-clique", "graph-coloring", "maximum-independent-set"}
        ):
            continue
        if complement and "maximum-independent-set" not in x["problem"]:
            continue
        graph = x["graph"]
        sha = x["files"]["sha256"]
        if sha in results or graph.get("self_loops"):
            continue
        n, m = graph.get("vertices_declared"), graph.get("unique_undirected_edges")
        if n and m is not None:
            path = ROOT / x["files"]["path"]
            results[sha] = normalized(path, n, m, complement)
    output.write_text(json.dumps(results, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    for complement in (False, True):
        identities(
            json.loads((ROOT / "catalog/instances.json").read_text()), complement
        )
