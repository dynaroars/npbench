#!/usr/bin/env python3
"""Build a pinned StableSolver local-search clique baseline."""

import os
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build" / "thirdclique"
SOURCE = WORK / "stablesolver"
BUILD = WORK / "cmake"
BINARY = BUILD / "src" / "clique" / "stablesolver_clique"
REPOSITORY = "https://github.com/fontanf/stablesolver.git"
COMMIT = "27153f1424eed8809cd226de9fb135905cbfcfc1"


def build() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    if not SOURCE.exists():
        subprocess.run(["git", "clone", REPOSITORY, str(SOURCE)], check=True)
    subprocess.run(["git", "-C", str(SOURCE), "checkout", COMMIT], check=True)
    subprocess.run(
        [
            "cmake", "-S", str(SOURCE), "-B", str(BUILD),
            "-DCMAKE_BUILD_TYPE=Release", "-DSTABLESOLVER_BUILD_TEST=OFF",
            "-DSTABLESOLVER_USE_CBC=OFF", "-DSTABLESOLVER_USE_HIGHS=OFF",
        ],
        check=True,
    )
    subprocess.run(
        ["cmake", "--build", str(BUILD), "--target", "StableSolver_clique_main",
         "--parallel", str(min(os.cpu_count() or 1, 8))],
        check=True,
    )
    print(BINARY)


if __name__ == "__main__":
    build()
