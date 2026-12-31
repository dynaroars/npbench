#!/usr/bin/env python3
"""Fetch pinned SNAP graphs and convert edge lists to DIMACS edge format.

SNAP datasets are often directed. This exporter treats every listed arc as
an undirected edge, drops self loops, and deduplicates reciprocal/duplicate
edges. Vertex identifiers are sorted lexicographically and relabeled 1..n.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import os
from pathlib import Path
import tempfile
import urllib.request


GRAPHS = {
    "ca-GrQc": ("https://snap.stanford.edu/data/ca-GrQc.txt.gz", "a254442cdf5d684712578b630c2e0d7543518ab154ef2341cabb607572ce7230"),
    "email-Enron": ("https://snap.stanford.edu/data/email-Enron.txt.gz", "55cfead79b1f0161786179a48796c2a119bd7026a246238b257b6be9d8b69b68"),
    "p2p-Gnutella31": ("https://snap.stanford.edu/data/p2p-Gnutella31.txt.gz", "20cf3b0642718e7628c7aa15a41b21e663aea872946878d5b9abc80ee360f869"),
    "soc-Epinions1": ("https://snap.stanford.edu/data/soc-Epinions1.txt.gz", "69a2dab71fa5e3a0715487599fc16ca17ddc847379325a6c765bbad6e3e36938"),
    "web-Stanford": ("https://snap.stanford.edu/data/web-Stanford.txt.gz", "49bfc0e366c3028dbd84e8557b09287cbd61051bde29d160c277688c727cb679"),
}


def fetch(name: str, cache: Path) -> Path:
    url, expected = GRAPHS[name]
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / f"{name}.txt.gz"
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == expected:
        return target
    with urllib.request.urlopen(url, timeout=120) as response:
        data = response.read()
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {name}: expected {expected}, got {actual}")
    target.write_bytes(data)
    return target


def convert(source: Path, output: Path) -> tuple[int, int]:
    edges: set[tuple[str, str]] = set()
    vertices: set[str] = set()
    with gzip.open(source, "rt", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            fields = line.split()
            if len(fields) < 2:
                raise ValueError(f"{source}:{line_no}: expected two vertex IDs")
            a, b = fields[:2]
            vertices.update((a, b))
            if a != b:
                edges.add((a, b) if a < b else (b, a))
    ordered = sorted(vertices)
    ids = {vertex: index for index, vertex in enumerate(ordered, 1)}
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{output.name}.", dir=output.parent)
    try:
        with os.fdopen(fd, "w", encoding="ascii", newline="\n") as stream:
            stream.write(f"p edge {len(ordered)} {len(edges)}\n")
            for a, b in sorted(edges):
                stream.write(f"e {ids[a]} {ids[b]}\n")
        os.replace(temporary, output)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise
    return len(ordered), len(edges)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", choices=[*GRAPHS, "all"], help="SNAP graph to export")
    parser.add_argument("--cache", type=Path, default=Path("build/cache/snap"), help="archive cache directory")
    parser.add_argument("--output-dir", type=Path, default=Path("build/snap"), help="DIMACS output directory")
    args = parser.parse_args()
    names = GRAPHS if args.graph == "all" else [args.graph]
    for name in names:
        archive = fetch(name, args.cache)
        output = args.output_dir / f"{name}.dimacs"
        vertices, edges = convert(archive, output)
        print(f"{name}: {vertices} vertices, {edges} edges -> {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
