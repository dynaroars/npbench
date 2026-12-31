#!/usr/bin/env python3
"""Build and run the published AHEAD graph-coloring heuristic at fixed k."""

import argparse
import hashlib
import os
import shutil
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
SOURCE = BUILD / "thirdcolor_ahead"
COMMIT = "04da9dd489f6e8e76fa3504d105c137bdf9ea323"
REPOSITORY = "https://github.com/Cyril-Grelier/gcp_ahead.git"
TORCH_URL = "https://download.pytorch.org/libtorch/cpu/libtorch-shared-with-deps-1.13.0%2Bcpu.zip"
TORCH_ZIP = BUILD / "thirdcolor-libtorch.zip"
TORCH_SHA256 = "bee1b7be308792aa60fc95a4f5274d9658cb7248002d0e333d49eb81ec88430c"
TORCH = BUILD / "thirdcolor-torch" / "libtorch"
BINARY = BUILD / "thirdcolor-gc"
PARAMETERS = SOURCE / "parameters" / "memetic" / "ahead_deleter.json"


def checked_torch():
    if not TORCH_ZIP.exists():
        import urllib.request
        temporary = TORCH_ZIP.with_suffix(".zip.tmp")
        try:
            with urllib.request.urlopen(TORCH_URL) as response, temporary.open("wb") as output:
                shutil.copyfileobj(response, output)
            temporary.replace(TORCH_ZIP)
        finally:
            temporary.unlink(missing_ok=True)
    digest = hashlib.sha256()
    with TORCH_ZIP.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != TORCH_SHA256:
        raise ValueError("CPU libtorch archive SHA-256 mismatch")
    if not (TORCH / "share" / "cmake" / "Torch" / "TorchConfig.cmake").exists():
        with zipfile.ZipFile(TORCH_ZIP) as archive:
            for member in archive.infolist():
                parts = Path(member.filename).parts
                if parts[0] != "libtorch" or ".." in parts:
                    raise ValueError("unsafe CPU libtorch archive path")
            archive.extractall(BUILD / "thirdcolor-torch")


def build():
    BUILD.mkdir(exist_ok=True)
    if not (SOURCE / ".git").exists():
        subprocess.run(["git", "clone", "--filter=blob:none", "--no-checkout",
                        REPOSITORY, str(SOURCE)], check=True)
    subprocess.run(["git", "-C", str(SOURCE), "sparse-checkout", "init", "--cone"], check=True)
    subprocess.run(["git", "-C", str(SOURCE), "sparse-checkout", "set", "src",
                    "parameters"], check=True)
    subprocess.run(["git", "-C", str(SOURCE), "checkout", COMMIT], check=True)
    actual = subprocess.check_output(["git", "-C", str(SOURCE), "rev-parse", "HEAD"],
                                     text=True).strip()
    if actual != COMMIT:
        raise ValueError(f"unexpected AHEAD source commit: {actual}")
    checked_torch()
    cmake_build = SOURCE / "cmake-build"
    subprocess.run(["cmake", "-S", str(SOURCE), "-B", str(cmake_build),
                    "-DCMAKE_BUILD_TYPE=Release", f"-DCMAKE_PREFIX_PATH={TORCH}",
                    "-DCMAKE_POLICY_VERSION_MINIMUM=3.5",
                    "-DCMAKE_CXX_FLAGS=-include cstdint"], check=True)
    subprocess.run(["cmake", "--build", str(cmake_build), "--target", "gc", "-j4"],
                   check=True)
    temporary_binary = BUILD / "thirdcolor-gc.tmp"
    shutil.copy2(cmake_build / "gc", temporary_binary)
    temporary_binary.replace(BINARY)
    print(BINARY)


def read_graph(path):
    n = None
    edges = []
    with path.open() as stream:
        for line in stream:
            parts = line.split()
            if not parts or parts[0] == "c":
                continue
            if parts[0] == "p":
                n = int(parts[2])
            elif parts[0] == "e":
                edges.append((int(parts[1]) - 1, int(parts[2]) - 1))
    if n is None:
        raise ValueError("missing DIMACS p line")
    return n, edges


def valid_row(line, n, edges, k):
    fields = line.rstrip().split(",", 5)
    if len(fields) != 6 or not all(field.isdigit() for field in fields[:5]):
        return None
    if int(fields[2]) != 0 or int(fields[3]) != 0 or int(fields[4]) > k:
        return None
    try:
        colors = [int(color) for color in fields[5].split(":")]
    except ValueError:
        return None
    if len(colors) != n or any(color < 0 or color >= k for color in colors):
        return None
    if any(colors[u] == colors[v] for u, v in edges):
        return None
    return colors


def run_fixed(graph_path, seconds, seed, k):
    """Return a validated k-coloring list, or None if no feasible one is found."""
    graph_path = Path(graph_path).resolve()
    n, edges = read_graph(graph_path)
    if not BINARY.is_file():
        raise FileNotFoundError(f"build the solver first: {BINARY}")
    if seconds <= 0 or k <= 0:
        raise ValueError("seconds and k must be positive")
    with tempfile.TemporaryDirectory(prefix="thirdcolor-run-", dir=BUILD) as directory:
        stage = Path(directory)
        (stage / "instances" / "reduced_gcp").mkdir(parents=True)
        (stage / "instances" / "reduced_gcp" / "input.col").symlink_to(graph_path)
        work = stage / "work"
        work.mkdir()
        output = stage / "output"
        (output / "tbt").mkdir(parents=True)
        command = [str(BINARY), "-i", "input", "-k", str(k), "-T", "true",
                   "-t", str(seconds), "-r", str(seed), "-p", str(PARAMETERS),
                   "-o", str(output)]
        environment = dict(os.environ, OMP_NUM_THREADS="1")
        process = subprocess.Popen(command, cwd=work, env=environment,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            stdout, stderr = process.communicate(timeout=seconds + 2)
        except subprocess.TimeoutExpired:
            process.terminate()
            try:
                stdout, stderr = process.communicate(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                stdout, stderr = process.communicate()
        files = list(output.glob("input_*.csv")) + list(output.glob("input_*.csv.running"))
        for file in files:
            for line in reversed(file.read_text().splitlines()):
                colors = valid_row(line, n, edges, k)
                if colors is not None:
                    return colors
        if process.returncode != 0:
            raise RuntimeError(f"AHEAD exited {process.returncode}: {stderr or stdout}")
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("build")
    run = sub.add_parser("run")
    run.add_argument("graph", type=Path)
    run.add_argument("seconds", type=int)
    run.add_argument("seed", type=int)
    run.add_argument("k", type=int)
    run.add_argument("witness", type=Path)
    args = parser.parse_args()
    if args.action == "build":
        build()
        return
    start = time.monotonic()
    colors = run_fixed(args.graph, args.seconds, args.seed, args.k)
    if colors is None:
        print(f"No feasible {args.k}-coloring found in {time.monotonic() - start:.2f}s")
        return
    args.witness.parent.mkdir(parents=True, exist_ok=True)
    args.witness.write_text("".join(f"{i}:{color}\n" for i, color in
                                    enumerate(colors, start=1)))
    print(f"{len(set(colors))} colors in {time.monotonic() - start:.2f}s; "
          f"witness: {args.witness}")


if __name__ == "__main__":
    main()
