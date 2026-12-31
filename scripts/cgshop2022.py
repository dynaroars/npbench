#!/usr/bin/env python3
"""Download and convert CG:SHOP 2022 instances to DIMACS conflict graphs.

Graph vertex k+1 represents geometric edge k in the source JSON.
Two graph vertices are adjacent exactly when the corresponding segments
intersect at a point other than a common endpoint.
"""

import argparse
import hashlib
import json
import os
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path


SOURCE_URL = "https://cgshop.ibr.cs.tu-bs.de/static/competitions/cgshop_2022/instances.zip"
SOURCE_SHA256 = "633501897149659a49368399135453c2ef174df4e30cd01eeffcd1e10e87d844"


def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def on_segment(a, b, c):
    return (orient(a, b, c) == 0 and
            min(a[0], b[0]) <= c[0] <= max(a[0], b[0]) and
            min(a[1], b[1]) <= c[1] <= max(a[1], b[1]))


def conflict(a, b, c, d):
    """Apply the challenge's intersection rule using exact integer arithmetic."""
    if (max(a[0], b[0]) < min(c[0], d[0]) or
            max(c[0], d[0]) < min(a[0], b[0]) or
            max(a[1], b[1]) < min(c[1], d[1]) or
            max(c[1], d[1]) < min(a[1], b[1])):
        return False
    o1, o2 = orient(a, b, c), orient(a, b, d)
    o3, o4 = orient(c, d, a), orient(c, d, b)
    if o1 == o2 == o3 == o4 == 0:
        # An overlap of positive length is more than a shared endpoint.
        axis = 0 if a[0] != b[0] else 1
        return max(min(a[axis], b[axis]), min(c[axis], d[axis])) < min(
            max(a[axis], b[axis]), max(c[axis], d[axis]))
    intersects = ((o1 == 0 and on_segment(a, b, c)) or
                  (o2 == 0 and on_segment(a, b, d)) or
                  (o3 == 0 and on_segment(c, d, a)) or
                  (o4 == 0 and on_segment(c, d, b)) or
                  ((o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0)))
    if not intersects:
        return False
    return not ({a, b} & {c, d})


def read_instance(raw):
    data = json.loads(raw)
    if data.get("type") != "Instance_CGSHOP2022":
        raise ValueError("unexpected CG:SHOP instance type")
    n, m = data["n"], data["m"]
    if any(len(data[key]) != length for key, length in
           (("x", n), ("y", n), ("edge_i", m), ("edge_j", m))):
        raise ValueError("coordinate or edge array length disagrees with n or m")
    if not all(isinstance(value, int) and not isinstance(value, bool)
               for key in ("x", "y", "edge_i", "edge_j") for value in data[key]):
        raise ValueError("coordinates and indices must be integers")
    points = list(zip(data["x"], data["y"]))
    edges = []
    seen = set()
    for i, j in zip(data["edge_i"], data["edge_j"]):
        if not (0 <= i < n and 0 <= j < n) or i == j or points[i] == points[j]:
            raise ValueError("invalid geometric edge")
        key = tuple(sorted((i, j)))
        if key in seen:
            raise ValueError("duplicate geometric edge")
        seen.add(key)
        edges.append((points[i], points[j]))
    return data, edges


def convert(raw, output):
    data, segments = read_instance(raw)
    output.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with tempfile.TemporaryFile(mode="w+") as spool:
        for i, (a, b) in enumerate(segments):
            for j in range(i + 1, len(segments)):
                c, d = segments[j]
                if conflict(a, b, c, d):
                    spool.write(f"e {i + 1} {j + 1}\n")
                    count += 1
        spool.seek(0)
        with output.open("w") as stream:
            stream.write("c CG:SHOP 2022 conflict graph; vertex k+1 is source edge k\n")
            stream.write(f"c source_instance {data['id']}\n")
            stream.write(f"p edge {len(segments)} {count}\n")
            shutil.copyfileobj(spool, stream)
    metadata = {
        "source_url": SOURCE_URL,
        "source_instance": data["id"],
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "source_vertices": data["n"],
        "source_edges": data["m"],
        "conflict_vertices": len(segments),
        "conflict_edges": count,
        "vertex_mapping": "DIMACS vertex k+1 represents source edge_i[k], edge_j[k]",
        "intersection_rule": "Common point other than a common endpoint",
    }
    output.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n")
    return metadata


def members(archive):
    return sorted(name for name in archive.namelist()
                  if name.startswith("instances/") and name.endswith(".instance.json"))


def member_id(name):
    return name[len("instances/"):-len(".instance.json")]


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    fetch = sub.add_parser("fetch", help="download the official ZIP archive")
    fetch.add_argument("archive", type=Path)
    for command in ("list", "convert"):
        action = sub.add_parser(command)
        action.add_argument("archive", type=Path)
        if command == "convert":
            action.add_argument("output_dir", type=Path)
            action.add_argument("--id", action="append", dest="ids",
                                help="instance ID; repeat to select several")
            action.add_argument("--max-edges", type=int, default=5000,
                                help="skip larger source instances (default: 5000)")
    args = parser.parse_args()
    if args.command == "fetch":
        args.archive.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=args.archive.parent, delete=False) as stream:
            temporary = Path(stream.name)
        try:
            urllib.request.urlretrieve(SOURCE_URL, temporary)
            actual = sha256_file(temporary)
            if actual != SOURCE_SHA256:
                raise ValueError(f"official archive SHA-256 mismatch: {actual}")
            with zipfile.ZipFile(temporary) as archive:
                count = len(members(archive))
            os.replace(temporary, args.archive)
        finally:
            temporary.unlink(missing_ok=True)
        print(f"Downloaded {count} instances to {args.archive} (SHA-256 verified)")
        return
    with zipfile.ZipFile(args.archive) as archive:
        names = members(archive)
        if args.command == "list":
            for name in names:
                data = json.loads(archive.read(name))
                print(f"{data['id']}\t{data['n']}\t{data['m']}")
            return
        selected = {member_id(name) for name in names}
        if args.ids:
            missing = set(args.ids) - selected
            if missing:
                parser.error(f"unknown instance ID(s): {', '.join(sorted(missing))}")
            selected = set(args.ids)
        for name in names:
            instance_id = member_id(name)
            if instance_id not in selected:
                continue
            raw = archive.read(name)
            data = json.loads(raw)
            if data["m"] > args.max_edges:
                print(f"Skipped {instance_id}: {data['m']} source edges exceed --max-edges")
                continue
            if data["id"] != instance_id:
                raise ValueError(f"archive member and instance ID disagree: {name}")
            metadata = convert(raw, args.output_dir / f"{instance_id}.col")
            print(f"{instance_id}: {metadata['conflict_vertices']} vertices, "
                  f"{metadata['conflict_edges']} edges")


if __name__ == "__main__":
    main()
