#!/usr/bin/env python3
"""Task 33: static "API" -- plain JSON files, no server. Mirrors the
canonical catalog under search/api/ so it's reachable at predictable
paths alongside the generated site, and additionally exposes every
instance's record individually for direct download."""
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG_DIR = os.path.join(ROOT, "catalog")
API_DIR = os.path.join(ROOT, "search", "api")


def main():
    os.makedirs(API_DIR, exist_ok=True)
    for name in ("instances.json", "collections.json", "problems.json", "families.json", "results.json", "results.csv"):
        shutil.copy2(os.path.join(CATALOG_DIR, name), os.path.join(API_DIR, name))

    with open(os.path.join(CATALOG_DIR, "instances.json")) as f:
        instances = json.load(f)

    instance_dir = os.path.join(API_DIR, "instance")
    os.makedirs(instance_dir, exist_ok=True)
    for inst in instances:
        with open(os.path.join(instance_dir, f"{inst['id']}.json"), "w") as f:
            json.dump(inst, f, indent=2)

    print(f"Wrote search/api/{{instances,collections,problems,families}}.json and "
          f"{len(instances)} individual search/api/instance/<id>.json files.", file=sys.stderr)


if __name__ == "__main__":
    main()
