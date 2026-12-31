#!/usr/bin/env python3
"""Task 27-30: generate static permalink pages for every instance,
collection, problem, and family, from the canonical catalog. Plain
server-renderable HTML (no JS required to see the content) so these are
indexable, per TODO §27-30/§47 ("important instance metadata must exist
in generated HTML").

Output layout (mirrors the URL scheme sketched in TODO §27-30):
    search/instance/<id>/index.html
    search/collection/<id>/index.html
    search/problem/<id>/index.html
    search/family/<id>/index.html
plus sitemap.xml and robots.txt.
"""
import csv
from collections import defaultdict
from itertools import groupby
import html
import json
import os
import sys
from urllib.parse import quote

from results import result_credits, result_summary

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEARCH_DIR = os.path.join(ROOT, "search")
SITE_ROOT = "https://npbench.roars.dev"
SITE_BASE = SITE_ROOT + "/search"


def load(name):
    with open(os.path.join(ROOT, "catalog", name)) as f:
        return json.load(f)


PROBLEM_NAMES = {p["id"]: p["name"] for p in load("problems.json")}


def esc(s):
    return html.escape(str(s)) if s is not None else ""


PAGE_HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)" />
<meta name="theme-color" content="#15181c" media="(prefers-color-scheme: dark)" />
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canonical}">
{metadata}
<link rel="stylesheet" href="{css_path}assets/app.css?v=roars1">
</head>
<body>
<header class="hero" style="padding:1.5rem 1rem;">
  <p class="tagline"><a href="{root_path}../">&larr; Back to NPBench search</a></p>
</header>
<main style="display:block; max-width:900px;">
"""

PAGE_FOOT = """</main>
<footer>
  <p>Generated from <code>catalog/instances.json</code> —
     see the <a href="https://github.com/dynaroars/npbench">NPBench repository</a>.</p>
</footer>
</body>
</html>
"""


def structured_data(record):
    payload = json.dumps({"@context": "https://schema.org", **record}, ensure_ascii=False)
    return '<script type="application/ld+json">' + payload.replace("<", r"\u003c") + "</script>"


def write_page(path, title, description, canonical, depth, body, dataset=None):
    css_path = "../" * depth
    root_path = "../" * depth
    metadata = ""
    if dataset is not None:
        metadata = structured_data({
            "@type": "Dataset", "@id": canonical, "url": canonical, "description": description,
            "includedInDataCatalog": {"@type": "DataCatalog", "name": "NPBench", "url": SITE_ROOT + "/"},
            **dataset,
        })
    content = (
        PAGE_HEAD.format(title=esc(title), description=esc(description),
                          canonical=esc(canonical), css_path=css_path, root_path=root_path, metadata=metadata)
        + body
        + PAGE_FOOT
    )
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)


def table(head, rows):
    headers = "".join(f"<th>{esc(h)}</th>" for h in head)
    return (
        f'<div class="table-wrap"><table><thead><tr>{headers}</tr></thead>'
        f"<tbody>{''.join(rows)}</tbody></table></div>"
    )


def result_pages():
    results = load("results.json")
    by_instance = defaultdict(list)
    with open(os.path.join(ROOT, "reports", "comparisons.csv")) as stream:
        trials = defaultdict(list)
        for row in csv.DictReader(stream):
            trials[row["problem"], row["sha256"]].append(row)
    parts = [
        """<h1>Benchmark results</h1>
<p>Best known shows the best feasible value in the cited sources or an author report when no feasible value is documented.
The proven bound limits how low (≥) or high (≤) the optimum can be.
Gap is the difference between these values in objective units.</p>
<p>A zero gap proves optimality.
Reported means the author gives an optimum without a proof in the catalog.
A dash marks missing evidence.</p>
<p><a href="../api/results.csv">Results CSV</a> · <a href="../api/results.json">Full history JSON</a> ·
<a href="../../reports/comparisons.csv">Solver comparisons CSV</a></p>"""
    ]
    sections = []
    for problem, group in groupby(results, key=lambda r: r["problem"]):
        rows = []
        count = 0
        for r in group:
            runs = trials[problem, r["identity"]]
            for i in r["instances"]:
                by_instance[i].append((r, runs))
            count += bool(r["history"])
            names = result_credits(r)
            link = f'<a href="../instance/{r["instances"][0]}/">{esc(r["name"])}</a>'
            cells = []
            for key, value in zip(
                ("best", "bound", "gap", "optimal", "solver", "proof"),
                (*result_summary(r), *names),
            ):
                text = esc(value) or "—"
                if text != "—" and key != "gap":
                    href = f'../instance/{r["instances"][0]}/#sources-{problem}'
                    text = f'<a href="{href}" title="View sources and solver credits">{text}</a>'
                cells.append(f"<td>{text}</td>")
            rows.append(f"<tr><td>{link}</td>{''.join(cells)}</tr>")
        label = esc(PROBLEM_NAMES[problem])
        parts.append(f'<a href="#{problem}">{label} ({count}/{len(rows)})</a> ')
        sections.append(
            f'<h2 id="{problem}">{label}</h2>'
            + table(
                [
                    "Instance",
                    "Best known",
                    "Proven bound",
                    "Gap",
                    "Optimal?",
                    "Solver",
                    "Proof Solver",
                ],
                rows,
            )
        )
    parts.append("""<p>Counts show sourced results out of distinct inputs for each problem.
Equivalent graphs share one row here. Interactive search lists each file separately.
Select a value or optimality status for sources and solver credits.
Solver credits the best known solution.
Proof Solver credits the proof of optimality.</p>""")
    write_page(
        os.path.join(SEARCH_DIR, "results", "index.html"),
        "Benchmark results | NPBench",
        "Compare best known solutions, proven bounds, optimality gaps, solvers and cited sources for optimization benchmarks. Download results as CSV or JSON.",
        SITE_BASE + "/results/",
        1,
        "".join(parts + sections),
        dataset={
            "name": "NPBench benchmark results",
            "distribution": [
                {"@type": "DataDownload", "contentUrl": SITE_BASE + "/api/results." + ext,
                 "encodingFormat": mime}
                for ext, mime in (("csv", "text/csv"), ("json", "application/json"))
            ],
        },
    )
    return by_instance


def result_detail(r, runs):
    if not r["history"] and not runs:
        return f"<p>{esc(PROBLEM_NAMES[r['problem']])} · No sourced result recorded.</p>"
    p = r["problem"]
    out = f'<h3 id="sources-{p}"><a href="../../results/#{p}">{esc(PROBLEM_NAMES[p])}</a></h3>'
    best, limit, gap, optimal = result_summary(r)
    out += '<div class="evidence">'
    out += f'<p>Best known <strong>{esc(best) or "—"}</strong>'
    if limit:
        out += f' · Proven bound <strong>{limit}</strong> · Gap <strong>{esc(gap) or "—"}</strong>'
    out += '</p>'
    solver, proof = result_credits(r)
    out += f'<p>Solver <strong>{esc(solver) or "Not identified in the catalog"}</strong><br>'
    if optimal == "Yes":
        out += f'Proof Solver <strong>{esc(proof) or "Not identified in the catalog"}</strong>'
    elif optimal == "Reported":
        out += 'The author reports an optimum. The catalog has no proof for this value.'
    else:
        out += 'Optimality is unproven in the catalog.'
    out += '</p>'
    labels = {
        "proven-optimum": "Optimality source",
        "author-reported-optimum": "Author-reported optimum",
        "lower-bound": "Lower bound",
        "upper-bound": "Upper bound",
    }

    def priority(claim):
        if claim["claimed_value"] == best and (
            claim.get("solver") or claim["value_type"] == "proven-optimum"
        ):
            return 0
        if claim["claimed_value"] in (r["lower_bound"], r["upper_bound"]):
            return 1 if claim["claimed_value"] != best else 2
        return 3

    for s in sorted(r["history"], key=priority):
        label = labels[s["value_type"]]
        out += f'<article><strong>{label} · {s["claimed_value"]}</strong>'
        if s.get("solver") and not s.get("derived_from"):
            out += " · solution by " + esc(s["solver"])
        if s.get("proof_solver") and not s.get("derived_from"):
            out += " · proof by " + esc(s["proof_solver"])
        out += f'<br><a href="{esc(s["citation_url"])}">{esc(s["citation"])}</a>'
        if s.get("year") and str(s["year"]) not in s["citation"]:
            out += f" ({s['year']})"
        if s.get("derived_from"):
            out += " · derived from " + esc(s["derived_from"])
            if s.get("solver"):
                out += " · original solver " + esc(s["solver"])
            if s.get("proof_solver"):
                out += " · original proof solver " + esc(s["proof_solver"])
        if s["evidence"] == "checked-witness":
            out += " · checked feasible solution"
        elif s["evidence"] == "exact-computation":
            out += " · exact computation"
        if s.get("checked_on"):
            out += " · source reviewed " + esc(s["checked_on"])
        if s.get("selected_items"):
            out += " · selected items (one-based) " + ", ".join(map(str, s["selected_items"]))
        if s.get("witness_url"):
            out += f' · <a href="{esc(s["witness_url"])}">certificate</a>'
        if "cover_vertices" in s:
            shift = s.get("source_vertex_shift", 0)
            if shift:
                out += f" · add {shift} to each source vertex ID"
            out += " · take all vertices outside this independent set to obtain the cover"
            vertices = s["cover_vertices"]
            out += (f"<details><summary>Checked cover ({len(vertices)} vertices)</summary>"
                    + "<pre>" + "\n".join(map(str, vertices)) + "</pre></details>")
        if s.get("witness"):
            out += f" · add {s['vertex_shift']} to each certificate ID"
        if s.get("notes"):
            out += (
                f"<details><summary>Source notes</summary>{esc(s['notes'])}</details>"
            )
        out += "</article>"
    out += "</div>"
    if runs:
        rows = []
        for t in runs:
            link = f'<a href="../../../{esc(t["file"])}">{esc(t["file"].split("/")[-1])}, line {t["line"]}</a>'
            cells = [
                t[k]
                for k in (
                    "solver",
                    "mode",
                    "threads",
                    "budget_s",
                    "best",
                    "median",
                    "gap",
                )
            ]
            cells += [
                t["hits"] + "/" + t["runs"] if t["hits"] else "",
                t["fastest_hit_s"],
                t["seed"],
                t["elapsed_s"],
                t["review"],
            ]
            rows.append(
                "<tr>"
                + "".join(f"<td>{esc(c) or '—'}</td>" for c in cells)
                + f"<td>{link}</td></tr>"
            )
        out += "<h4>Archived trials</h4><p>Gap counts vertices short or extra colors. A negative gap needs review. Hit times require a trace.</p>"
        out += table(
            [
                "Solver",
                "Mode",
                "Threads",
                "Budget (s)",
                "Best",
                "Median",
                "Gap",
                "Hits",
                "First hit (s)",
                "Best seed",
                "Elapsed (s)",
                "Review",
                "Witness",
            ],
            rows,
        )
    return out


def instance_page(inst, families_by_name, collections_by_id, family_id_by_name, instances_by_id, results):
    depth = 2  # search/instance/<id>/index.html -- relative to search/
    root_rel = "../../"  # search/instance/<id>/ -> search/
    repo_root_rel = "../../../"  # search/instance/<id>/ -> repo root (instances/ lives there)
    graph = inst.get("graph", {})
    legacy = inst["solution"].get("legacy")
    file_rel = repo_root_rel + inst["files"]["path"]
    derived = inst["collection"] == "bhoslib-clique" and inst["filename"].endswith(".clq.b")
    file_label = "Derived DIMACS binary" if derived else "Original file"

    if "url" in inst["files"]:
        file_rel = esc(inst["files"]["url"])
        file_label = "Upstream download"
        if file_rel.endswith(".gz"):
            file_label += " (gzip, size and hash refer to the extracted file)"
    rows = []
    for key, label in (("edge_weight_type", "Distance rule"), ("items", "Items"), ("capacity", "Capacity")):
        if key in graph:
            rows.append((label, esc(graph[key])))
    if graph.get("vertices_declared") is not None:
        rows.append(("Vertices", graph["vertices_declared"]))
    if graph.get("edges_declared") is not None:
        rows.append(("Edges (declared)", graph["edges_declared"]))
    if graph.get("unique_undirected_edges") is not None:
        rows.append(("Unique undirected edges", graph["unique_undirected_edges"]))
    if graph.get("self_loops"):
        rows.append(("Self-loops", graph["self_loops"]))
    if graph.get("degree_bound") is not None:
        rows.append(("Degree bound", graph["degree_bound"]))
    rows.append(("Format", f"{inst['format']['name']} ({inst['format']['variant']}, {inst['format']['encoding']})"))
    family_id = family_id_by_name.get(inst["family"], inst["family"])
    rows.append(("Collection", f'<a href="{root_rel}collection/{inst["collection"]}/">{esc(inst["collection"])}</a>'))
    rows.append(("Family", f'<a href="{root_rel}family/{esc(family_id)}/">{esc(inst["family"])}</a>'))
    for p in inst["problem"]:
        rows.append(("Problem", f'<a href="{root_rel}problem/{p}/">{esc(PROBLEM_NAMES[p])}</a>'))

    key_facts = "\n".join(f"<tr><th>{esc(k)}</th><td>{v}</td></tr>" for k, v in rows)

    solution_html = ''.join(result_detail(r, runs) for r, runs in results)
    if not solution_html:
        solution_html = '<p>No sourced result recorded.</p>'
    if legacy:
        solution_html += f'<p>Historical table entry (unverified) <code>{esc(legacy["raw"])}</code></p>'

    issues = inst.get("issues", [])
    issues_html = (
        "<ul>" + "".join(f"<li><code>{esc(i)}</code></li>" for i in issues) + "</ul>"
        if issues else "<p>None recorded.</p>"
    )

    related = [i for i in families_by_name.get(inst["family"], []) if i["id"] != inst["id"]][:10]
    related_html = (
        "<ul>" + "".join(
            f'<li><a href="../{r["id"]}/">{esc(r["name"])}</a> ({esc(r["collection"])})</li>'
            for r in related
        ) + "</ul>"
        if related else "<p>None.</p>"
    )

    relationships = inst.get("relationships") or []
    if relationships:
        rel_items = []
        for r in relationships:
            targets_html = ", ".join(
                f'<a href="../{tid}/">{esc(instances_by_id[tid]["name"])}</a>'
                for tid in r["target_ids"] if tid in instances_by_id
            )
            rel_items.append(f"<li><strong>{esc(r['type'])}</strong>: {targets_html}<br>"
                              f"<small>{esc(r['note'])}</small></li>")
        relationships_html = "<ul>" + "".join(rel_items) + "</ul>"
    else:
        relationships_html = "<p>None recorded.</p>"

    body = f"""
<h1>{esc(inst['name'])}</h1>
<p>{esc(', '.join(PROBLEM_NAMES[p] for p in inst['problem']) or 'CPU benchmark')} &middot; {esc(inst['collection'])}</p>

<h2>Downloads</h2>
<p><a href="{file_rel}">{file_label}</a> ({inst['files']['size_bytes']} bytes)
&middot; <a href="{root_rel}api/instance/{esc(inst['id'])}.json">Metadata JSON</a></p>

<h2 id="results">Known results</h2>
{solution_html}

<h2>Key facts</h2>
<table>{key_facts}</table>

<h2>Integrity</h2>
<p>SHA-256: <code style="word-break:break-all;">{esc(inst['files']['sha256'])}</code></p>

<h2>Known issues</h2>
{issues_html}

<h2>Related transformations</h2>
{relationships_html}

<h2>Related instances (same family)</h2>
{related_html}
"""
    objectives = ", ".join(PROBLEM_NAMES[p] for p in inst["problem"]) or "CPU"
    collection = collections_by_id[inst["collection"]]["name"]
    label = inst["filename"] if inst["filename"].startswith(inst["name"]) else inst["name"]
    if inst["collection"] == "dimacs-ii-clique-ftp-mirror":
        label += " (FTP mirror)"
    title = f"{label} — {objectives} benchmark | NPBench"
    description = f"{inst['filename']} from {collection}. {objectives} benchmark."
    if graph.get("items"):
        description += f" {graph['items']} items."
    elif graph.get("vertices_declared"):
        unit = "cities" if inst["format"]["name"] == "TSPLIB" else "vertices"
        description += f" {graph['vertices_declared']} {unit}."
    for result, _ in results:
        best, _, _, optimal = result_summary(result)
        if best is not None:
            label = {"Reported": "reported optimum", "Yes": "optimum"}.get(optimal, "best known")
            description += f" {PROBLEM_NAMES[result['problem']]} {label} {best}."
    canonical = f"{SITE_BASE}/instance/{inst['id']}/"
    write_page(os.path.join(SEARCH_DIR, "instance", inst["id"], "index.html"),
               title, description, canonical, depth, body)


def listing_page(kind, item_id, item_name, instances, extra_note="", citation=None, source_url=None):
    depth = 2
    rows = "".join(
        f'<tr><td><a href="../../instance/{i["id"]}/">{esc(i["name"])}</a></td>'
        f'<td>{esc(", ".join(PROBLEM_NAMES[p] for p in i["problem"]) or "CPU benchmark")}</td>'
        f'<td>{i.get("graph", {}).get("vertices_declared") or i.get("graph", {}).get("items") or ""}</td>'
        f'<td>{i.get("graph", {}).get("edges_declared") or ""}</td></tr>'
        for i in instances
    )
    citation_html = ""
    if citation:
        citation_html = f"<h2>How to cite this benchmark</h2><p>{esc(citation)}</p>"
        if source_url:
            citation_html += f'<p>Source: <a href="{esc(source_url)}">{esc(source_url)}</a></p>'
    body = f"""
<h1>{esc(item_name)}</h1>
<p>{len(instances)} instance(s). {extra_note}</p>
<p><a href="../../?{kind}={quote(item_name if kind == "family" else item_id, safe="")}">Open in interactive search &rarr;</a></p>
{citation_html}
<table>
<thead><tr><th>Instance</th><th>Problem</th><th>Size</th><th>Edges</th></tr></thead>
<tbody>{rows}</tbody>
</table>
"""
    title = f"{item_name} {kind} benchmarks | NPBench" if kind == "family" else f"{item_name} benchmarks | NPBench"
    description = (f"Browse {len(instances)} {item_name} benchmark inputs on NPBench. "
                   "Find downloads, instance sizes, known results and source references.")
    dataset = None
    if kind == "collection":
        dataset = {"name": item_name}
        if citation:
            dataset["citation"] = citation
        if source_url:
            dataset["isBasedOn"] = source_url
    canonical = f"{SITE_BASE}/{kind}/{item_id}/"
    write_page(os.path.join(SEARCH_DIR, kind, item_id, "index.html"),
               title, description, canonical, depth, body, dataset)


def browse_index_page(kind, items, count_key="instance_count"):
    """search/<kind>/index.html -- 'Browse by Problem/Collection/Family'."""
    depth = 1
    rows = "".join(
        f'<li><a href="{esc(it["id"])}/">{esc(it["name"])}</a> '
        f'({it.get(count_key, 0)} instances)</li>'
        for it in sorted(items, key=lambda x: x["name"].lower())
    )
    body = f"""
<h1>Browse by {esc(kind.title())}</h1>
<ul>{rows}</ul>
"""
    title = f"Browse by {kind.title()} | NPBench"
    plural = "families" if kind == "family" else kind + "s"
    description = f"Browse all {len(items)} NPBench {plural} for optimization benchmark files, results and citations."
    canonical = f"{SITE_BASE}/{kind}/"
    write_page(os.path.join(SEARCH_DIR, kind, "index.html"), title, description,
               canonical, depth, body)


def open_problems_page(instances):
    rows = []
    for inst in sorted(instances, key=lambda i: i["name"].casefold()):
        for problem in inst["problem"]:
            if problem in inst["solution"].get("results", {}):
                continue
            rows.append(
                f'<tr><td><a href="../instance/{inst["id"]}/">{esc(inst["name"])}</a></td>'
                f'<td>{esc(PROBLEM_NAMES[problem])}</td></tr>'
            )
    body = f"""
<h1>Benchmarks without a recorded result</h1>
<p>{len(rows)} file and problem pairs lack a cited result in NPBench.
A paper may already report a solution.</p>
<p><a href="../?status=unknown">Filter in search</a></p>
{table(["Instance", "Problem"], rows)}
"""
    write_page(os.path.join(SEARCH_DIR, "open", "index.html"),
               "Missing results | NPBench", "File and problem pairs without a cited result.",
               f"{SITE_BASE}/open/", 1, body)


def homepages(instances, collections, problems):
    with open(os.path.join(ROOT, "scripts", "search.html")) as source:
        template = source.read()
    links = "".join(
        f'<li><a href="problem/{p["id"]}/">{esc(p["name"])}</a> ({p["instance_count"]})</li>'
        for p in problems
    )
    directory = f'<details id="directory"><summary>Browse benchmarks by problem</summary><ul>{links}</ul></details>'
    counts = (f"<strong>{len(instances):,}</strong> instances · <strong>{len(problems)}</strong> problems "
              f"· <strong>{len(collections)}</strong> collections")
    metadata = structured_data({
        "@type": "DataCatalog", "name": "NPBench", "url": SITE_ROOT + "/",
        "description": "Optimization benchmark instances, best known solutions, bounds and solver citations.",
        "dataset": [
            {"@type": "Dataset", "@id": SITE_BASE + "/collection/" + c["id"] + "/",
             "name": c["name"], "url": SITE_BASE + "/collection/" + c["id"] + "/",
             "description": f'{c["instance_count"]} benchmark instances from {c["name"]}.'}
            for c in collections
        ],
    })
    page = (template.replace("<!-- counts -->", counts)
            .replace("<!-- problem directory -->", directory)
            .replace("<!-- catalog metadata -->", metadata))
    for directory, base in ((SEARCH_DIR, ""), (ROOT, '<base href="search/">')):
        with open(os.path.join(directory, "index.html"), "w") as output:
            output.write(page.replace("<head>", "<head>\n" + base, 1))


def main():
    instances = load("instances.json")
    collections = load("collections.json")
    problems = load("problems.json")
    families = load("families.json")
    homepages(instances, collections, problems)

    families_by_name = {}
    for inst in instances:
        families_by_name.setdefault(inst["family"], []).append(inst)

    collections_by_id = {c["id"]: c for c in collections}
    family_id_by_name = {f["name"]: f["id"] for f in families}
    instances_by_id = {i["id"]: i for i in instances}

    results = result_pages()
    for inst in instances:
        instance_page(inst, families_by_name, collections_by_id, family_id_by_name, instances_by_id, results[inst["id"]])

    by_collection = {}
    by_problem = {}
    by_family = {}
    for inst in instances:
        by_collection.setdefault(inst["collection"], []).append(inst)
        for p in inst["problem"]:
            by_problem.setdefault(p, []).append(inst)
        by_family.setdefault(inst["family"], []).append(inst)

    for c in collections:
        listing_page("collection", c["id"], c["name"], by_collection.get(c["id"], []),
                      citation=c.get("citation"), source_url=c.get("source_url"))
    for p in problems:
        listing_page("problem", p["id"], p["name"], by_problem.get(p["id"], []))
    for fam in families:
        listing_page("family", fam["id"], fam["name"], by_family.get(fam["name"], []))

    browse_index_page("collection", collections)
    browse_index_page("problem", problems)
    browse_index_page("family", families)
    open_problems_page(instances)

    # sitemap.xml + robots.txt
    urls = [SITE_ROOT + "/", SITE_BASE + "/updates/", SITE_BASE + "/submit/", f"{SITE_BASE}/collection/", f"{SITE_BASE}/problem/",
            f"{SITE_BASE}/family/", f"{SITE_BASE}/open/", f"{SITE_BASE}/results/"]
    urls += [f"{SITE_BASE}/instance/{i['id']}/" for i in instances]
    urls += [f"{SITE_BASE}/collection/{c['id']}/" for c in collections]
    urls += [f"{SITE_BASE}/problem/{p['id']}/" for p in problems]
    urls += [f"{SITE_BASE}/family/{f['id']}/" for f in families]

    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sitemap.append(f"  <url><loc>{esc(u)}</loc></url>")
    sitemap.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
        f.write("\n".join(sitemap) + "\n")

    with open(os.path.join(ROOT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE_ROOT}/sitemap.xml\n")

    print(
        f"Generated {len(instances)} instance pages, {len(collections)} collection pages, "
        f"{len(problems)} problem pages, {len(families)} family pages, "
        f"sitemap.xml ({len(urls)} urls), robots.txt.",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
