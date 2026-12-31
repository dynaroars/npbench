#!/usr/bin/env python3
"""Task 44/45: CI validation for the catalog. Checks:

  - every catalog/*.json file is valid JSON with the expected shape
  - every instance id is unique
  - every instance's files.path exists on disk and its files.sha256
    still matches the current file content (guards against accidental
    modification of an archived original, TODO §44)
  - every instance.collection id exists in collections.json
  - every instance.problem id exists in problems.json
  - every instance.family exists in families.json

Exits non-zero (and prints every failure, not just the first) if any
check fails, so it is suitable for a CI job / pre-merge gate.
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, "catalog")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(name):
    path = os.path.join(CATALOG, name)
    with open(path) as f:
        return json.load(f)


def main():
    errors = []

    try:
        instances = load("instances.json")
        collections = load("collections.json")
        families = load("families.json")
        problems = load("problems.json")
    except (OSError, json.JSONDecodeError) as e:
        print(f"FATAL: could not load catalog files: {e}", file=sys.stderr)
        return 1

    collection_ids = {c["id"] for c in collections}
    family_names = {f["name"] for f in families}
    problem_ids = {p["id"] for p in problems}

    linked = {c["id"] for c in collections if not c["hosted"]}
    seen_ids = set()
    seen_paths = set()

    for inst in instances:
        label = inst.get("id", "<no id>")

        inst_id = inst.get("id")
        if not inst_id:
            errors.append(f"{label}: missing 'id'")
        elif inst_id in seen_ids:
            errors.append(f"{inst_id}: duplicate instance id")
        else:
            seen_ids.add(inst_id)

        path = inst.get("files", {}).get("path")
        if not path:
            errors.append(f"{label}: missing files.path")
            continue
        seen_paths.add(path)

        abspath = os.path.join(ROOT, path)
        if inst.get("collection") in linked:
            if (not path.startswith("build/benchmarks/") or ".." in path.split("/")
                    or not inst["files"].get("url", "").startswith("https://")
                    or len(inst["files"].get("sha256", "")) != 64):
                errors.append(f"{label}: invalid on-demand metadata")
        elif not os.path.isfile(abspath):
            errors.append(f"{label}: files.path does not exist on disk: {path}")
            continue

        expected_sha = inst.get("files", {}).get("sha256")
        if expected_sha and os.path.isfile(abspath):
            actual_sha = sha256_of(abspath)
            if actual_sha != expected_sha:
                errors.append(
                    f"{label}: SHA-256 mismatch for {path} "
                    f"(catalog: {expected_sha}, actual: {actual_sha}) "
                    f"-- an archived original may have been modified"
                )

        collection_id = inst.get("collection")
        if collection_id and collection_id not in collection_ids:
            errors.append(f"{label}: unknown collection id '{collection_id}'")

        family = inst.get("family")
        if family and family not in family_names:
            errors.append(f"{label}: family '{family}' not found in families.json")

        for p in inst.get("problem", []):
            if p not in problem_ids:
                errors.append(f"{label}: unknown problem id '{p}'")

    for records, field in ((families, "family"), (collections, "collection"), (problems, "problem")):
        if len({r["id"] for r in records}) != len(records):
            errors.append(f"Duplicate {field} ID")
        for record in records:
            if field == "collection":
                continue
            count = sum(record["id"] in i["problem"] if field == "problem"
                        else record["name"] == i["family"] for i in instances)
            if count != record["instance_count"]:
                errors.append(f"Incorrect count for {field} {record['id']}")
    for c in collections:
        if c.get("instance_count", 0) != sum(1 for i in instances if i.get("collection") == c["id"]):
            errors.append(
                f"collections.json: '{c['id']}' instance_count "
                f"({c.get('instance_count')}) does not match actual count in instances.json"
            )

    if errors:
        print(f"FAILED: {len(errors)} validation error(s):\n", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(
        f"OK: {len(instances)} instances, {len(collections)} collections, "
        f"{len(families)} families, {len(problems)} problems validated.",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
