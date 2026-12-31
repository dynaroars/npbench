#!/usr/bin/env python3
"""Phase 0: inventory every file under instances/ with hash, size, path."""
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTANCES = os.path.join(ROOT, "instances")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_blob_sha(path):
    rel = os.path.relpath(path, ROOT)
    try:
        out = subprocess.run(
            ["git", "ls-files", "-s", "--", rel],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.strip()
        if not out:
            return subprocess.check_output(["git", "hash-object", "--", rel], cwd=ROOT, text=True).strip()
        # format: <mode> <sha> <stage>\t<path>
        return out.split()[1]
    except subprocess.CalledProcessError:
        return None


def main():
    records = []
    for dirpath, dirnames, filenames in os.walk(INSTANCES):
        dirnames.sort()
        for name in sorted(filenames):
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, ROOT)
            size = os.path.getsize(path)
            sha = sha256_of(path)
            git_sha = git_blob_sha(path)
            records.append({
                "path": rel,
                "filename": name,
                "size_bytes": size,
                "sha256": sha,
                "git_blob_sha1": git_sha,
            })

    out_path = os.path.join(ROOT, "catalog", "inventory.json")
    with open(out_path, "w") as f:
        json.dump(records, f, indent=2)

    print(f"Inventoried {len(records)} files -> {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
