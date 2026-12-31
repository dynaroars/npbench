#!/usr/bin/env python3
"""npbench command-line interface.

    npbench search DSJC
    npbench search --problem graph-coloring
    npbench info dimacs-color-coloring-dsjc1000-dsjc1000-5-col
    npbench download dimacs-color-coloring-dsjc1000-dsjc1000-5-col [--to PATH]
    npbench verify dimacs-color-coloring-dsjc1000-dsjc1000-5-col mysolution.sol --problem coloring
    npbench convert dimacs-color-coloring-dsjc1000-dsjc1000-5-col --to edgelist [--out PATH]

Run as `python3 -m npbench.cli ...` (not yet published as a pip package;
see TODO.md Task 34).
"""
import argparse
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import npbench  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cmd_search(args):
    results = npbench.search(
        query=args.query, problem=args.problem, collection=args.collection,
        family=args.family, status=args.status,
        min_vertices=args.min_vertices, max_vertices=args.max_vertices,
    )
    if not results:
        print("No matches.", file=sys.stderr)
        return 1
    for inst in results[: args.limit]:
        v = inst.get("graph", {}).get("vertices_declared")
        e = inst.get("graph", {}).get("edges_declared")
        print(f"{inst['id']:<55} {','.join(inst['problem']):<30} "
              f"V={v!s:<8} E={e!s:<10} {inst['collection']}")
    if len(results) > args.limit:
        print(f"... {len(results) - args.limit} more (use --limit to see more)", file=sys.stderr)
    return 0


def cmd_info(args):
    try:
        inst = npbench.get(args.name)
    except (KeyError, ValueError, OSError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print(json.dumps(inst, indent=2))
    return 0


def cmd_download(args):
    if args.suite or args.manifest:
        from npbench.bundle import materialize
        try:
            if args.suite:
                manifest = npbench.suite(args.suite)
            else:
                with open(args.manifest) as stream:
                    manifest = json.load(stream)
            dest = args.to or args.suite or "selection"
            count = materialize(manifest, dest)
        except (KeyError, ValueError, OSError, TypeError, AttributeError) as exc:
            print(f"Cannot download selection: {exc}", file=sys.stderr)
            return 1
        print(f"Verified {count} files in {dest}")
        return 0
    try:
        src = npbench.path(args.name)
    except (KeyError, ValueError, OSError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    dest = args.to or os.path.basename(src)
    shutil.copy2(src, dest)
    print(f"Copied {src} -> {dest}")
    return 0


def cmd_verify(args):
    try:
        inst = npbench.get(args.name)
        objective = {"clique":"maximum-clique", "coloring":"graph-coloring",
                     "vertex-cover":"minimum-vertex-cover", "independent-set":"maximum-independent-set"}
        if inst["format"]["name"] != "DIMACS" or objective[args.problem] not in inst["problem"]:
            raise ValueError("The selected objective is unsupported for this instance.")
        graph_path = npbench.path(args.name)
    except (KeyError, ValueError, OSError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    verify_script = os.path.join(ROOT, "scripts", "verify_solution.py")
    os.execv(sys.executable, [sys.executable, verify_script, graph_path,
                              args.solution_file, "--problem", args.problem, "--shift", str(args.shift)])


def cmd_convert(args):
    try:
        num_vertices, edges, self_loops = npbench.load(args.name)
    except (KeyError, ValueError, OSError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    count = len(edges)
    if args.complement:
        from itertools import combinations
        count = num_vertices * (num_vertices - 1) // 2 - count
        pairs = (pair for pair in combinations(range(1, num_vertices + 1), 2)
                 if frozenset(pair) not in edges)
    else:
        pairs = sorted(tuple(sorted(e)) for e in edges)
    out = open(args.out, "w") if args.out else sys.stdout
    try:
        prefix = ""
        if args.to == "dimacs":
            out.write(f"p edge {num_vertices} {count}\n")
            prefix = "e "
        for u, v in pairs:
            out.write(f"{prefix}{u} {v}\n")
    finally:
        if args.out:
            out.close()
    return 0


def main():
    ap = argparse.ArgumentParser(prog="npbench", description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("search", help="search the catalog")
    sp.add_argument("query", nargs="?")
    sp.add_argument("--problem")
    sp.add_argument("--collection")
    sp.add_argument("--family")
    sp.add_argument("--status")
    sp.add_argument("--min-vertices", type=int, dest="min_vertices")
    sp.add_argument("--max-vertices", type=int, dest="max_vertices")
    sp.add_argument("--limit", type=int, default=50)
    sp.set_defaults(func=cmd_search)

    sp = sub.add_parser("info", help="show the full catalog record for an instance")
    sp.add_argument("name")
    sp.set_defaults(func=cmd_info)

    sp = sub.add_parser("download", help="copy a hosted or linked instance to a local path")
    source = sp.add_mutually_exclusive_group(required=True)
    source.add_argument("name", nargs="?")
    source.add_argument("--suite")
    source.add_argument("--manifest", help="JSON selection exported by the catalog")
    sp.add_argument("--to")
    sp.set_defaults(func=cmd_download)

    sp = sub.add_parser("verify", help="check a candidate solution's feasibility")
    sp.add_argument("name")
    sp.add_argument("solution_file")
    sp.add_argument("--problem", required=True,
                     choices=["clique", "independent-set", "vertex-cover", "coloring"])
    sp.add_argument("--shift", type=int, choices=(-1, 0, 1), default=0, help="Offset candidate vertex IDs")
    sp.set_defaults(func=cmd_verify)

    sp = sub.add_parser("convert", help="convert a hosted instance to another format")
    sp.add_argument("name")
    sp.add_argument("--to", required=True, choices=["edgelist", "dimacs"])
    sp.add_argument("--complement", action="store_true", help="write the simple graph complement")
    sp.add_argument("--out")
    sp.set_defaults(func=cmd_convert)

    sp = sub.add_parser("suites", help="list the v1 benchmark suites")
    sp.set_defaults(func=lambda _: print("\n".join(
        f"{name:20} {len(s['instances']):2}  {s['description']}" for name, s in npbench.suites().items()
    )))
    from npbench import experiments
    experiments.register(sub)
    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
