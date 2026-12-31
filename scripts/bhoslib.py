"""Build binary DIMACS graphs from the archived BHOSLIB independent-set graphs."""
import argparse
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parents[1] / "instances"
FAMILIES = [(30, 15), (35, 17), (40, 19), (45, 21),
            (50, 23), (53, 24), (56, 25), (59, 26)]


def matrix(stream, n, complement=False):
    """Store row i in MSB-first order, with diagonal and padding bits clear."""
    rows = [bytearray((i + 7) // 8) for i in range(n + 1)]
    count = 0
    declared = None
    for line in stream:
        fields = line.split()
        if not fields or fields[0] == b'c':
            continue
        if fields[0] == b'p' and declared is None and int(fields[2]) == n:
            declared = int(fields[3])
            continue
        if fields[0] != b'e':
            raise ValueError(line)
        u, v = sorted(map(int, fields[1:]))
        if not 1 <= u < v <= n:
            raise ValueError(line)
        col, bit = divmod(u - 1, 8)
        mask = 128 >> bit
        if rows[v][col] & mask:
            raise ValueError(f"duplicate edge {u} {v}")
        rows[v][col] |= mask
        count += 1
    if declared != count:
        raise ValueError(f"expected {declared} edges, found {count}")
    if complement:
        for i in range(1, n + 1):
            size = len(rows[i])
            mask = ((1 << (i - 1)) - 1) << (8 * size - i + 1)
            rows[i] = (int.from_bytes(rows[i], "big") ^ mask).to_bytes(size, "big")
        count = n * (n - 1) // 2 - count
    header = f"p edge {n} {count}\n".encode()
    return f"{len(header)}\n".encode() + header + b"".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with checked-in binaries")
    parser.add_argument("--archives", type=Path, help="also compare with Xu's *-clq.tar.gz archives")
    args = parser.parse_args()
    for k, width in FAMILIES:
        family = f"frb{k}-{width}"
        graphs = {}
        for index in range(1, 6):
            name = f"{family}-{index}"
            source = ROOT / "vertex_cover/benchmarks" / (family + "-mis") / (name + ".mis")
            with source.open("rb") as stream:
                graphs[name] = matrix(stream, k * width, complement=True)
        if args.archives:
            with tarfile.open(args.archives / (family + "-clq.tar.gz")) as archive:
                files = {Path(m.name).stem: m for m in archive if m.isfile() and m.name.endswith(".clq")}
                if graphs.keys() != files.keys():
                    raise ValueError(f"unexpected archive contents for {family}")
                for name, member in files.items():
                    with archive.extractfile(member) as stream:
                        if matrix(stream, k * width) != graphs[name]:
                            raise ValueError(f"upstream mismatch for {name}")
        for name, data in graphs.items():
            dest = ROOT / "clique/benchmarks" / (name + ".clq.b")
            if args.check:
                if dest.read_bytes() != data:
                    raise ValueError(f"incorrect complement {dest}")
            else:
                dest.write_bytes(data)
        print(f"{family}: {len(graphs)} graphs")


if __name__ == "__main__":
    main()
