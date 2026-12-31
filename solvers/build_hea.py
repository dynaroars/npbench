#!/usr/bin/env python3
"""Build Rhyd Lewis's published HybridEA with incumbent checkpointing."""

import hashlib
import shutil
import subprocess
import urllib.request
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
ARCHIVE = BUILD / "gCol.zip"
SOURCE = "https://rhydlewis.eu/resources/gCol.zip"
SHA256 = "e12e365e5c80f4073f0a74960ca9694bfb630b814d78dcceed2bcffdd329c0ff"
SOURCE_DIR = BUILD / "gCol" / "HybridEA"
OUTPUT = BUILD / "HybridEA"


def checked_archive():
    BUILD.mkdir(exist_ok=True)
    if not ARCHIVE.exists():
        temporary = ARCHIVE.with_suffix(".zip.tmp")
        try:
            with urllib.request.urlopen(SOURCE) as response, temporary.open("wb") as stream:
                shutil.copyfileobj(response, stream)
            temporary.replace(ARCHIVE)
        finally:
            temporary.unlink(missing_ok=True)
    actual = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    if actual != SHA256:
        raise ValueError(f"gCol.zip SHA-256 mismatch: {actual}")


def extract_hea():
    with zipfile.ZipFile(ARCHIVE) as archive:
        for member in archive.infolist():
            parts = Path(member.filename).parts
            if parts[:2] != ("gCol", "HybridEA") or ".." in parts:
                continue
            archive.extract(member, BUILD)


def patch_checkpointing():
    path = SOURCE_DIR / "main.cpp"
    source = path.read_bytes()
    newline = b"\r\n" if b"\r\n" in source else b"\n"

    def replace_once(old, new):
        nonlocal source
        old = old.replace(b"\n", newline)
        new = new.replace(b"\n", newline)
        if source.count(old) != 1:
            raise ValueError(f"upstream main.cpp changed near {old[:60]!r}")
        source = source.replace(old, new)

    replace_once(b"unsigned long long numConfChecks;\n", b'''unsigned long long numConfChecks;

// Persist each complete coloring before starting the next search stage.
void saveIncumbent(const vector<int>& colors) {
    ofstream output("solution.txt.tmp");
    output << colors.size() << "\\n";
    for (size_t i = 0; i < colors.size(); ++i) output << colors[i] << "\\n";
    output.close();
    if (!output || rename("solution.txt.tmp", "solution.txt") != 0)
        logAndExitNow("Could not save incumbent coloring\\n");
}
''')
    replace_once(b"k = generateInitialK(g, constructiveAlg, bestColouring);\n",
                 b"k = generateInitialK(g, constructiveAlg, bestColouring);\n\tsaveIncumbent(bestColouring);\n")
    replace_once(b"for (int i = 0; i < g.n; i++) bestColouring[i] = osp[i] - 1;\n",
                 b"for (int i = 0; i < g.n; i++) bestColouring[i] = osp[i] - 1;\n\t\t\tsaveIncumbent(bestColouring);\n")
    path.write_bytes(source)


def main():
    checked_archive()
    extract_hea()
    patch_checkpointing()
    subprocess.run(["make", "-C", str(SOURCE_DIR), "-B", "-j4", "GFLAGS=-march=native"], check=True)
    shutil.copy2(SOURCE_DIR / "HybridEA", OUTPUT)
    print(f"Built {OUTPUT}")


if __name__ == "__main__":
    main()
