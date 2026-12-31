"""Fetch linked benchmark files and authenticate the uncompressed bytes."""

import gzip
import hashlib
import tempfile
from pathlib import Path
from urllib.request import urlopen


def fetch(files, root):
    target = Path(root) / files["path"]
    if target.exists():
        data = target.read_bytes()
    else:
        with urlopen(files["url"], timeout=90) as response:
            data = response.read()
        if files["url"].endswith(".gz"):
            data = gzip.decompress(data)
    if (
        len(data) != files["size_bytes"]
        or hashlib.sha256(data).hexdigest() != files["sha256"]
    ):
        raise ValueError(f"Unexpected content for {target}")
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as stream:
            stream.write(data)
        Path(stream.name).replace(target)
    return str(target)
