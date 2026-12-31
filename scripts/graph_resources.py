"""Build graph statistics, feasible assignments and family-disjoint partitions."""

import argparse
import hashlib
import json
import re
from array import array
from collections import defaultdict
from itertools import combinations

from compare_results import trials, verify
from graph_identity import adjacency
from results import CAT, CLIQUE, COLOR, COVER, MIS, ROOT, read

OUTPUT = CAT / "graph-resources.json"


def neighbors(rows):
    graph = [array("I") for _ in rows]
    for u, row in enumerate(rows):
        for v, bit in enumerate(row):
            if bit:
                graph[u].append(v)
                graph[v].append(u)
    return graph


def degeneracy(graph):
    # Peel vertices in nondecreasing core number, keeping degrees above the floor.
    degree = list(map(len, graph))
    bins = [set() for _ in graph]
    for u in range(1, len(graph)):
        bins[degree[u]].add(u)
    result = 0
    for k, bucket in enumerate(bins):
        while bucket:
            u = bucket.pop()
            result = k
            for v in graph[u]:
                if degree[v] > k:
                    bins[degree[v]].remove(v)
                    degree[v] -= 1
                    bins[degree[v]].add(v)
    return result


def structure(graph):
    n = len(graph) - 1
    degrees = [len(row) for row in graph[1:]]
    m = sum(degrees) // 2
    sides = {}
    components = 0
    bipartite = True
    for start in range(1, n + 1):
        if start in sides:
            continue
        components += 1
        sides[start] = False
        stack = [start]
        while stack:
            u = stack.pop()
            for v in graph[u]:
                if v not in sides:
                    sides[v] = not sides[u]
                    stack.append(v)
                elif sides[v] == sides[u]:
                    bipartite = False
    return {
        "vertices": n,
        "edges": m,
        "density": round(2 * m / (n * (n - 1)), 9) if n > 1 else 0,
        "min_degree": min(degrees),
        "max_degree": max(degrees),
        "isolated": degrees.count(0),
        "components": components,
        "bipartite": bipartite,
        "degeneracy": degeneracy(graph),
    }


def greedy(graph):
    colors = [0] * len(graph)
    for u in sorted(range(1, len(graph)), key=lambda v: -len(graph[v])):
        used = {colors[v] for v in graph[u]}
        color = 1
        while color in used:
            color += 1
        colors[u] = color
    return colors[1:]


def clique(rows, graph, complement=False):
    chosen = []
    for v in sorted(
        range(1, len(rows)), key=lambda v: len(graph[v]), reverse=not complement
    ):
        if all(rows[min(u, v)][max(u, v)] != complement for u in chosen):
            chosen.append(v)
    return sorted(chosen)


def offer(choices, identity, problem, assignment, source):
    key = identity, problem
    value = len(set(assignment))
    if key not in choices or (
        value > choices[key]["value"]
        if problem == CLIQUE
        else value < choices[key]["value"]
    ):
        choices[key] = {"value": value, "assignment": assignment, "source": source}


def candidate_assignments(hashes):
    choices = {}
    for cert in read("clique-witnesses.json")["witnesses"]:
        if cert["verified"]:
            offer(
                choices,
                hashes[cert["graph_sha256"]],
                CLIQUE,
                cert["vertices"],
                cert["certificate"],
            )
    for trial in trials():
        problem = CLIQUE if trial["problem"] == "clique" else COLOR
        offer(
            choices,
            trial["sha256"],
            problem,
            trial["witness"],
            f"{trial['file']}#L{trial['line']}",
        )
    return choices


def partitions(groups, complements):
    # A family can overlap multiple other families through copies and complements.
    links = defaultdict(set)
    for identity, records in groups.items():
        for x in records:
            family = re.sub(r"[0-9.]+", "", x["family"].lower())
            links[identity].add(family)
            links[family].add(identity)
        if identity in complements:
            links[identity].add(complements[identity])
    assigned = {}
    for identity in sorted(groups):
        if identity in assigned:
            continue
        # Stable ordering and deterministic 70/15/15 allocation by connected group.
        bucket = int(identity[:8], 16) % 100
        split = "train" if bucket < 70 else "validation" if bucket < 85 else "test"
        stack = [identity]
        while stack:
            node = stack.pop()
            if node not in assigned:
                assigned[node] = split
                stack.extend(links[node])
    return {identity: assigned[identity] for identity in groups}


def fingerprints(rows):
    # Include isolated vertices and compare only the strict upper triangle.
    invert = bytes.maketrans(b"\0\1", b"\1\0")
    regular, opposite = hashlib.sha256(), hashlib.sha256()
    for u in range(1, len(rows)):
        bits = rows[u][u + 1 :]
        regular.update(bits)
        opposite.update(bits.translate(invert))
    return regular.digest(), opposite.digest()


def generate():
    hashes = read("graph-identities.json")
    groups = defaultdict(list)
    for x in read("instances.json"):
        identity = hashes.get(x["files"].get("sha256"))
        if identity and set(x["problem"]) & {CLIQUE, COLOR, MIS, COVER}:
            groups[identity].append(x)
    candidates = candidate_assignments(hashes)
    facts, regular, opposite, independent = {}, {}, {}, {}
    for identity, records in groups.items():
        x = min(records, key=lambda r: r["files"]["size_bytes"])
        g = x["graph"]
        rows = adjacency(
            ROOT / x["files"]["path"],
            g["vertices_declared"],
            g["unique_undirected_edges"],
        )
        if rows is None:
            raise ValueError(x["id"])
        a, b = fingerprints(rows)
        regular[a], opposite[identity] = identity, b
        graph = neighbors(rows)
        colors = greedy(graph)
        facts[identity] = dict(
            identity=identity, **structure(graph), greedy_colors=max(colors)
        )
        problems = {p for record in records for p in record["problem"]}
        if COLOR in problems:
            offer(candidates, identity, COLOR, colors, "NPBench degree-first greedy")
        if CLIQUE in problems:
            offer(
                candidates,
                identity,
                CLIQUE,
                clique(rows, graph),
                "NPBench greedy clique",
            )
        for p in (CLIQUE, COLOR):
            if (identity, p) in candidates:
                item = candidates[identity, p]
                if verify(p, rows, item["assignment"]) != item["value"]:
                    raise ValueError(x["id"])
        if MIS in problems or COVER in problems:
            chosen = clique(rows, graph, True)
            if any(rows[u][v] for u, v in combinations(chosen, 2)):
                raise ValueError(f"Adjacent vertices in independent set for {x['id']}")
            independent[identity] = chosen
    complements = {i: regular[b] for i, b in opposite.items() if b in regular}
    splits = partitions(groups, complements)
    result = {}
    for identity, records in groups.items():
        other = complements.get(identity)
        if identity in independent:
            vs = independent[identity]
            source = "NPBench greedy independent set"
            original = candidates.get((other, CLIQUE))
            if original and original["value"] >= len(vs):
                vs = sorted(original["assignment"])
                source = "Complement of graph from " + original["source"]
            n = facts[identity]["vertices"]
            cover = sorted(set(range(1, n + 1)) - set(vs))
            candidates[identity, MIS] = {
                "value": len(vs),
                "assignment": vs,
                "source": source,
            }
            candidates[identity, COVER] = {
                "value": len(cover),
                "assignment": cover,
                "source": "Remaining vertices / " + source,
            }
        for x in records:
            result[x["id"]] = dict(
                **facts[identity],
                split=splits[identity],
                same=sorted(r["id"] for r in records if r != x),
                complements=sorted(r["id"] for r in groups.get(other, [])),
                witnesses={
                    p: candidates[identity, p]
                    for p in x["problem"]
                    if (identity, p) in candidates
                },
            )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = generate()
    rendered = (
        "{\n"
        + ",\n".join(
            f"  {json.dumps(key)}:{json.dumps(data[key], sort_keys=True, separators=(',', ':'))}"
            for key in sorted(data)
        )
        + "\n}\n"
    )
    if args.check:
        if OUTPUT.read_text() != rendered:
            parser.error("Stale graph resources")
    else:
        OUTPUT.write_text(rendered)
    print(len(data), "graph entries")
