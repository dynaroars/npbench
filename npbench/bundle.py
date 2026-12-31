"""Materialize pinned selections using only trusted catalog paths."""

import csv
import hashlib
import json
import tempfile
from pathlib import Path

import npbench


def resolve(manifest):
    if not isinstance(manifest, dict) or manifest.get("version") != 1:
        raise ValueError("Expected a version 1 manifest")
    records = {i["id"]: i for i in npbench.search()}
    rows = manifest["instances"]
    if not rows or not isinstance(rows, list):
        raise ValueError("Expected a nonempty list of instances")
    for row in rows:
        if not isinstance(row, dict):
            raise TypeError("Expected an instance record")
        item = records[row["id"]]
        if row["sha256"] != item["files"]["sha256"]:
            raise ValueError(f"Catalog checksum mismatch for {item['id']}")
        problem = row.get("problem", manifest.get("problem"))
        if problem not in (item["problem"] or [""]):
            raise ValueError(f"Invalid objective for {item['id']}")
        yield item, problem


def materialize(manifest, destination):
    entries = list(resolve(manifest))
    dest = Path(destination)
    if dest.exists():
        raise FileExistsError(f"Choose a new directory, {dest} already exists")
    dest.parent.mkdir(parents=True, exist_ok=True)
    collections = {c["id"]: c for c in npbench._catalog("collections")}
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        root = Path(tmp)
        sources = {}
        paths = {}
        with (root / "results.csv").open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(
                ["id", "problem", "path", "solver", "seed", "seconds", "value"]
            )
            for item, problem in entries:
                key = item["id"]
                if key not in paths:
                    data = Path(npbench.path(key)).read_bytes()
                    if hashlib.sha256(data).hexdigest() != item["files"]["sha256"]:
                        raise ValueError(f"Input checksum mismatch for {key}")
                    paths[key] = key + "/" + item["filename"]
                    (root / key).mkdir()
                    (root / paths[key]).write_bytes(data)
                    sources[item["collection"]] = collections[item["collection"]]
                writer.writerow([key, problem, paths[key], "", "", "", ""])
        (root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        (root / "sources.json").write_text(json.dumps(sources, indent=2) + "\n")
        root.rename(dest)
    return len(paths)
