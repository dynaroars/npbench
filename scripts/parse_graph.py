#!/usr/bin/env python3
"""Parse DIMACS ascii/binary graph files and report structural facts/issues."""
import io


def parse_ascii_dimacs(path):
    """Parse a DIMACS ascii graph file with 'p edge|col N M' and 'e u v' lines."""
    declared_v = declared_m = None
    problem_type = None
    edges = []
    malformed = []
    max_vertex = 0
    min_vertex = None
    line_no = 0
    header_seen = False
    nonstandard_p_edges = 0
    with open(path, "r", errors="replace") as f:
        for line in f:
            line_no += 1
            line = line.rstrip("\n")
            if not line or line.startswith("c"):
                continue
            if line.startswith("p"):
                parts = line.split()
                if not header_seen and len(parts) >= 4 and parts[1].isalpha():
                    problem_type = parts[1]
                    try:
                        declared_v = int(parts[2])
                        declared_m = int(parts[3])
                        header_seen = True
                    except ValueError:
                        malformed.append((line_no, line))
                elif header_seen and len(parts) == 3:
                    # nonstandard variant (e.g. clique-complement generator)
                    # that reuses 'p' as the edge-line prefix instead of 'e'.
                    try:
                        u, v = int(parts[1]), int(parts[2])
                        edges.append((u, v))
                        max_vertex = max(max_vertex, u, v)
                        min_vertex = u if min_vertex is None else min(min_vertex, u, v)
                        nonstandard_p_edges += 1
                    except ValueError:
                        malformed.append((line_no, line))
                else:
                    malformed.append((line_no, line))
            elif line.startswith("e"):
                parts = line.split()
                if len(parts) >= 3:
                    try:
                        u, v = int(parts[1]), int(parts[2])
                        edges.append((u, v))
                        max_vertex = max(max_vertex, u, v)
                        min_vertex = u if min_vertex is None else min(min_vertex, u, v)
                    except ValueError:
                        malformed.append((line_no, line))
                else:
                    malformed.append((line_no, line))
            # ignore other line types (n, x, etc.) for now

    self_loops = sum(1 for (u, v) in edges if u == v)
    directed_pairs = set(edges)
    undirected = set()
    duplicate_reverse = 0
    for (u, v) in edges:
        if u == v:
            continue
        key = (min(u, v), max(u, v))
        if key in undirected:
            pass
        undirected.add(key)
    # detect (u,v) and (v,u) both present
    both_dirs = 0
    seen = set()
    for (u, v) in directed_pairs:
        if u == v:
            continue
        if (v, u) in directed_pairs and (v, u) not in seen:
            both_dirs += 1
            seen.add((u, v))

    raw_duplicate_edges = len(edges) - len(directed_pairs)

    return {
        "problem_type": problem_type,
        "declared_vertices": declared_v,
        "declared_edges": declared_m,
        "edge_records": len(edges),
        "unique_directed_edge_records": len(directed_pairs),
        "raw_duplicate_edge_records": raw_duplicate_edges,
        "unique_undirected_edges": len(undirected),
        "self_loops": self_loops,
        "both_directions_present": both_dirs,
        "max_vertex_id": max_vertex,
        "min_vertex_id": min_vertex,
        "malformed_lines": len(malformed),
        "malformed_sample": malformed[:5],
        "nonstandard_p_prefixed_edges": nonstandard_p_edges,
    }


def _binary_body(preamble, body, n):
    # Some Insertions headers count the zero byte for row 1 as a terminator.
    # Require both the trailing NUL and the exact one-byte deficit.
    if n and preamble.endswith("\n\x00") and len(body) + 1 == sum(
            (i + 7) // 8 for i in range(1, n + 1)):
        return b"\x00" + body
    return body


def parse_binary_dimacs(path):
    """Parse the DIMACS II binary graph format (preamble length, preamble, bit matrix)."""
    with open(path, "rb") as f:
        data = f.read()

    # first line: ascii integer giving preamble length in chars, then '\n'
    nl = data.find(b"\n")
    if nl == -1:
        return {"error": "no newline found for preamble-length header"}
    try:
        preamble_len = int(data[:nl].decode("ascii").strip())
    except ValueError:
        return {"error": "preamble length header not an integer"}

    preamble_start = nl + 1
    preamble = data[preamble_start:preamble_start + preamble_len].decode("ascii", errors="replace")
    body = data[preamble_start + preamble_len:]

    declared_v = declared_m = None
    problem_type = None
    for line in preamble.splitlines():
        line = line.strip()
        if line.startswith("p"):
            parts = line.split()
            if len(parts) >= 4:
                problem_type = parts[1]
                try:
                    declared_v = int(parts[2])
                    declared_m = int(parts[3])
                except ValueError:
                    pass

    body = _binary_body(preamble, body, declared_v)
    edge_count = 0
    self_loops = 0
    if declared_v:
        # Lower triangular bit matrix, one row per vertex i (1-indexed),
        # row i has ceil(i/8) bytes, bits cover columns 1..i (j <= i).
        pos = 0
        for i in range(1, declared_v + 1):
            row_bytes = (i + 7) // 8
            row = body[pos:pos + row_bytes]
            pos += row_bytes
            for j in range(1, i + 1):
                byte_idx = (j - 1) // 8
                if byte_idx >= len(row):
                    continue
                bit_idx = 7 - ((j - 1) % 8)
                if (row[byte_idx] >> bit_idx) & 1:
                    if i == j:
                        self_loops += 1
                    else:
                        edge_count += 1
        expected_body_len = sum((i + 7) // 8 for i in range(1, declared_v + 1))
    else:
        expected_body_len = None

    return {
        "problem_type": problem_type,
        "declared_vertices": declared_v,
        "declared_edges": declared_m,
        "decoded_undirected_edges": edge_count,
        "decoded_self_loops": self_loops,
        "expected_body_bytes": expected_body_len,
        "actual_body_bytes": len(body),
    }


def parse_sol(path):
    """Parse a DIMACS-style .sol certificate file: 's cqu N' + 'v idx' lines."""
    status_line = None
    vertices = []
    with open(path, "r", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("c"):
                continue
            if line.startswith("s"):
                status_line = line
            elif line.startswith("v"):
                parts = line.split()
                if len(parts) >= 2:
                    try:
                        vertices.append(int(parts[1]))
                    except ValueError:
                        pass
    declared_size = None
    if status_line:
        parts = status_line.split()
        if len(parts) >= 3:
            try:
                declared_size = int(parts[2])
            except ValueError:
                pass
    return {
        "status_line": status_line,
        "declared_size": declared_size,
        "actual_vertex_count": len(vertices),
        "unique_vertex_count": len(set(vertices)),
        "vertices": vertices,
    }


def load_ascii_edges(path, *, strict=False):
    """Return (num_vertices, set of frozenset({u, v}) undirected edges,
    self_loop_vertices) for a DIMACS ascii graph file."""
    num_vertices = None
    edges = set()
    self_loops = set()
    records = 0
    with open(path, "r", errors="replace") as f:
        for line in f:
            parts = line.split()
            if not parts or parts[0] == "c":
                continue
            if num_vertices is None and parts[0] == "p" and len(parts) >= 4:
                if strict and (len(parts) != 4 or parts[1] not in {"edge", "edges", "col"}):
                    raise ValueError("Unsupported DIMACS header")
                try:
                    num_vertices, declared = map(int, parts[2:4])
                except ValueError:
                    if strict:
                        raise
                    continue
                continue
            if strict and (num_vertices is None or len(parts) != 3 or parts[0] not in ("e", "p")):
                raise ValueError("Expected an unweighted DIMACS edge after the header")
            if parts[0] not in ("e", "p") or len(parts) < 3:
                continue
            try:
                u, v = map(int, parts[1:3])
            except ValueError:
                if strict:
                    raise
                continue
            records += 1
            if strict and not (1 <= u <= num_vertices and 1 <= v <= num_vertices):
                raise ValueError("Expected vertex IDs from 1 through n")
            if u == v:
                self_loops.add(u)
            else:
                edges.add(frozenset((u, v)))
    if strict and (not num_vertices or num_vertices < 1 or declared not in (records, len(edges))):
        raise ValueError("Missing header or inconsistent DIMACS counts")
    return num_vertices, edges, self_loops


def load_binary_edges(path, *, strict=False):
    """Return (num_vertices, set of frozenset({u, v}) undirected edges,
    self_loop_vertices) for a DIMACS-II binary graph file."""
    with open(path, "rb") as f:
        data = f.read()
    nl = data.find(b"\n")
    if nl < 0:
        raise ValueError("Missing binary header")
    preamble_len = int(data[:nl].decode("ascii").strip())
    if strict and not 0 < preamble_len <= len(data) - nl - 1:
        raise ValueError("Invalid binary DIMACS header length")
    preamble = data[nl + 1: nl + 1 + preamble_len].decode("ascii", errors="replace")
    body = data[nl + 1 + preamble_len:]

    num_vertices = None
    for line in preamble.splitlines():
        line = line.strip()
        if line.startswith("p"):
            parts = line.split()
            if strict and (num_vertices is not None or len(parts) != 4 or parts[1] not in {"edge","edges","col"}):
                raise ValueError("Unsupported binary DIMACS header")
            if len(parts) >= 3:
                num_vertices = int(parts[2])
                if strict:
                    declared = int(parts[3])
    if strict and (not num_vertices or num_vertices < 1 or num_vertices > 8 * len(body) + 1):
        raise ValueError("Invalid binary DIMACS vertex count")

    edges = set()
    self_loops = set()
    if num_vertices:
        body = _binary_body(preamble, body, num_vertices)
        if strict and len(body) != sum((i+7)//8 for i in range(1,num_vertices+1)):
            raise ValueError("Incorrect binary DIMACS body length")
        pos = 0
        for i in range(1, num_vertices + 1):
            row_bytes = (i + 7) // 8
            row = body[pos:pos + row_bytes]
            pos += row_bytes
            for j in range(1, i + 1):
                byte_idx = (j - 1) // 8
                if byte_idx >= len(row):
                    continue
                bit_idx = 7 - ((j - 1) % 8)
                if (row[byte_idx] >> bit_idx) & 1:
                    if i == j:
                        self_loops.add(i)
                    else:
                        edges.add(frozenset((i, j)))
    # Some legacy headers count both directions of each undirected edge.
    if strict and declared not in (len(edges), 2 * len(edges)):
        raise ValueError("Incorrect binary DIMACS edge count")
    return num_vertices, edges, self_loops


def load_graph_edges(path, *, strict=False):
    """Use strict mode for verification and lossless unweighted conversion."""
    loader = load_binary_edges if str(path).endswith(".b") else load_ascii_edges
    graph = loader(path, strict=strict)
    if strict and graph[2]:
        raise ValueError("Self-loops are unsupported for simple graph verification or conversion")
    return graph
