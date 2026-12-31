#!/usr/bin/env python3
"""Build static directories, problem and collection pages, and the sitemap.

Instance and evidence links use fragments within the collection page.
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
<link rel="stylesheet" href="{css_path}assets/app.css?v=topics1">
</head>
<body>
<header>{navigation}</header>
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
    section = canonical[len(SITE_BASE) + 1:].split("/")[0]
    current = "coverage" if section in RESULT_PAGES else section
    navigation = mast(css_path, current if current in TOPICS else "")
    if section in RESULT_PAGES:
        navigation += '<nav class="subnav" aria-label="Results">'
        for slug, label in RESULT_PAGES.items():
            active = ' aria-current="page"' if section == slug else ""
            navigation += f'<a href="../{slug}/"{active}>{label}</a>'
        navigation += '</nav>'
    metadata = ""
    if dataset is not None:
        metadata = structured_data({
            "@type": "Dataset", "@id": canonical, "url": canonical, "description": description,
            "includedInDataCatalog": {"@type": "DataCatalog", "name": "NPBench", "url": SITE_ROOT + "/"},
            **dataset,
        })
    content = (
        PAGE_HEAD.format(title=esc(title), description=esc(description),
                          canonical=esc(canonical), css_path=css_path, navigation=navigation, metadata=metadata)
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


def instance_link(inst):
    return f'collection/{inst["collection"]}/#{inst["id"]}'


def result_pages(instances_by_id):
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
            target = instance_link(instances_by_id[r["instances"][0]])
            link = f'<a href="../{target}">{esc(r["name"])}</a>'
            cells = []
            for key, value in zip(
                ("best", "bound", "gap", "optimal", "solver", "proof"),
                (*result_summary(r), *names),
            ):
                text = esc(value) or "—"
                if text != "—" and key != "gap":
                    href = f'../{target}--sources-{problem}'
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


def result_detail(instance_id, r, runs):
    if not r["history"] and not runs:
        return f"<p>{esc(PROBLEM_NAMES[r['problem']])} · No sourced result recorded.</p>"
    p = r["problem"]
    out = f'<h3 id="{instance_id}--sources-{p}"><a href="../../results/#{p}">{esc(PROBLEM_NAMES[p])}</a></h3>'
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


def instance_section(inst, families_by_name, family_id_by_name, instances_by_id, results):
    root_rel = "../../"
    repo_root_rel = "../../../"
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
    rows.append(("Family", f'<a href="{root_rel}family/#{esc(family_id)}">{esc(inst["family"])}</a>'))
    for p in inst["problem"]:
        rows.append(("Problem", f'<a href="{root_rel}problem/{p}/">{esc(PROBLEM_NAMES[p])}</a>'))

    key_facts = "\n".join(f"<tr><th>{esc(k)}</th><td>{v}</td></tr>" for k, v in rows)

    solution_html = ''.join(result_detail(inst["id"], r, runs) for r, runs in results)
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
            f'<li><a href="../../{instance_link(r)}">{esc(r["name"])}</a> ({esc(r["collection"])})</li>'
            for r in related
        ) + "</ul>"
        if related else "<p>None.</p>"
    )

    relationships = inst.get("relationships") or []
    if relationships:
        rel_items = []
        for r in relationships:
            targets_html = ", ".join(
                f'<a href="../../{instance_link(instances_by_id[tid])}">{esc(instances_by_id[tid]["name"])}</a>'
                for tid in r["target_ids"] if tid in instances_by_id
            )
            rel_items.append(f"<li><strong>{esc(r['type'])}</strong>: {targets_html}<br>"
                              f"<small>{esc(r['note'])}</small></li>")
        relationships_html = "<ul>" + "".join(rel_items) + "</ul>"
    else:
        relationships_html = "<p>None recorded.</p>"

    return f"""
<section class="record" id="{inst['id']}">
<a href="#overview">&larr; All instances in this collection</a>
<h2>{esc(inst['name'])} <small>{esc(inst["filename"])}</small></h2>
<p>{esc(', '.join(PROBLEM_NAMES[p] for p in inst['problem']) or 'CPU benchmark')} &middot; {esc(inst['collection'])}</p>

<h3>Downloads</h3>
<p><a href="{file_rel}">{file_label}</a> ({inst['files']['size_bytes']} bytes)
&middot; <a href="{root_rel}api/instance/{esc(inst['id'])}.json">Metadata JSON</a></p>

<h3>Known results</h3>
{solution_html}

<h3>Key facts</h3>
<table>{key_facts}</table>

<h3>Integrity</h3>
<p>SHA-256: <code style="word-break:break-all;">{esc(inst['files']['sha256'])}</code></p>

<h3>Known issues</h3>
{issues_html}

<h3>Related transformations</h3>
{relationships_html}

<h3>Related instances (same family)</h3>
{related_html}
</section>
"""


def listing_page(kind, item_id, item_name, instances, sections="", citation=None, source_url=None):
    depth = 2
    rows = "".join(
        f'<tr><td><a href="../../{instance_link(i)}">{esc(i["name"])}</a></td>'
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
<div id="overview">
<h1>{esc(item_name)}</h1>
<p>{len(instances)} instances</p>
<p><a href="../../?{kind}={item_id}">Open in interactive search &rarr;</a></p>
{citation_html}
<table>
<thead><tr><th>Instance</th><th>Problem</th><th>Size</th><th>Edges</th></tr></thead>
<tbody>{rows}</tbody>
</table>
</div>
{sections}
"""
    title = f"{item_name} benchmarks | NPBench"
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


def family_directory(families, by_family):
    sections = []
    for family in sorted(families, key=lambda f: f["name"].casefold()):
        name = family["name"]
        links = "".join(
            f'<li><a href="../{instance_link(i)}">{esc(i["name"])}</a> · {esc(i["filename"])}</li>'
            for i in by_family[name]
        )
        sections.append(
            f'<details id="{family["id"]}"><summary>{esc(name)} ({family["instance_count"]})</summary>'
            f'<a href="../?family={quote(name, safe="")}">Filter in search</a><ul>{links}</ul></details>'
        )
    body = """<h1>Benchmark families</h1>
<script>
function openFamily() {
  const group = document.getElementById(location.hash.slice(1));
  if (group instanceof HTMLDetailsElement) group.open = true;
}
window.addEventListener("hashchange", openFamily);
window.addEventListener("DOMContentLoaded", openFamily);
</script>""" + "".join(sections)
    write_page(os.path.join(SEARCH_DIR, "family", "index.html"), "Benchmark families | NPBench",
               "Find benchmark instances by family and collection.", SITE_BASE + "/family/", 1, body)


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
    plural = kind + "s"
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
                f'<tr><td><a href="../{instance_link(inst)}">{esc(inst["name"])}</a></td>'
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


TOPICS = {"suites": "Suites", "coverage": "Results", "experiments": "Experiments", "graphs": "Graphs"}
RESULT_PAGES = {"coverage": "Overview", "gaps": "Open bounds", "results": "All results", "open": "Missing results"}


def mast(prefix="", current=""):
    with open(os.path.join(ROOT, "scripts", "mast.html")) as source:
        template = source.read()
    links = []
    for slug, label in {"": "Browse", **TOPICS}.items():
        href = prefix + (slug + "/" if slug else "../")
        active = ' aria-current="page"' if slug == current else ""
        links.append(f'<a href="{href}"{active}>{label}</a>')
    return template.format(prefix=prefix, links="".join(links))


def topic_pages(instances_by_id):
    def publish(slug, title, description, content):
        body = f'<h1>{esc(title)}</h1>\n<p>{esc(description)}</p>\n' + content
        write_page(os.path.join(SEARCH_DIR, slug, "index.html"), title + " | NPBench",
                   description, f"{SITE_BASE}/{slug}/", 1, body)

    suites = load("suites-v1.json")
    groups = {"clique": "Maximum clique", "coloring": "Graph coloring", "": "Applications and teaching"}
    content = ['''<p><a href="#clique">Maximum clique</a> · <a href="#coloring">Graph coloring</a> · <a href="#teaching-suites">Applications and teaching</a></p>
<p>Start with a tiny suite to check your solver or a standard suite to compare several graph families.
<a href="../experiments/">Run your first experiment</a> or <a href="../../catalog/suites-v1.json" download>download all v1 manifests</a>.</p>''']
    grouped = defaultdict(list)
    for name, suite in suites.items():
        category = name.split("-", 1)[0]
        grouped[category if category in groups else ""].append((name, suite))
    for prefix, heading in groups.items():
        content.append(f'<h2 id="{prefix or "teaching-suites"}">{heading}</h2>')
        for name, suite in grouped[prefix]:
            count = len(suite["instances"])
            content.append(f'''<section class="suite" id="{name}">
<h3><a href="../?suite={name}">{name}</a> <small>{count} graphs</small></h3>
<p>{esc(suite["description"])}</p>
<details><summary>Files and download command</summary>
<p>{", ".join(f'<a href="../{instance_link(instances_by_id[item["id"]])}">{esc(instances_by_id[item["id"]]["filename"])}</a>' for item in suite["instances"])}</p>
<pre>./bin/npbench download --suite {name}</pre></details></section>''')
    publish("suites", "Benchmark suites", "Choose a set of graphs to browse or run. Version 1 fixes the input files, checksums and targets.", "".join(content))

    publish("experiments", "Run an experiment", "Try a greedy solver on two small coloring graphs, then run your own solver on the same inputs.", """
<h2>1. Get NPBench</h2>
<p>Use Git and Python 3. Clone the repository once, or start in your existing checkout.</p>
<pre>git clone https://github.com/dynaroars/npbench.git
cd npbench</pre>
<h2>2. Choose inputs</h2>
<p>Browse the <a href="../suites/">versioned suites</a> or choose files in <a href="../../">Browse</a>.
For a custom set, check the rows you want and choose <strong>Export or compare → Download manifest</strong>.
With no boxes checked, the export includes all matches across pages.</p>
<details><summary>Download a custom selection</summary>
<p>Save <code>npbench.json</code> in the checkout and choose a new destination directory.
Linked inputs need a network connection the first time.</p>
<pre>./bin/npbench download --manifest npbench.json --to inputs</pre>
<p>The directory includes the checked files, manifest, collection references and a blank CSV.</p></details>
<h2>3. Run and verify</h2>
<p>Run five seeds on <a href="../?suite=coloring-tiny">coloring-tiny</a>.
The runner checks each coloring and saves the trials in a new CSV.</p>
<pre>./bin/npbench run --suite coloring-tiny --seeds 5 --out trials.csv
./bin/npbench report trials.csv</pre>
<p>For your own selection replace <code>--suite coloring-tiny</code> with <code>--manifest npbench.json</code>.
The runner accepts one objective per experiment, either maximum clique or graph coloring on simple DIMACS graphs.</p>
<details><summary>Use another solver or generate a LaTeX table</summary>
<p>Read the <a href="https://github.com/dynaroars/npbench/blob/master/docs/experiments.md">solver interface</a> for the JSON output format, time limits and seed handling.</p>
<pre>./bin/npbench run --suite clique-tiny --solver './solver {instance} {seed}' --out clique.csv
./bin/npbench report clique.csv --format latex &gt; clique.tex</pre></details>
<h2 id="difficulty">Compare difficulty</h2>
<p>The <a href="https://github.com/dynaroars/npbench/blob/master/reports/heuristics.md">five-seed study</a> gave CliqueFox and ColorBee one second per run on one thread.
A hit means the solver reached the recorded target.
Open Details on a graph to compare budgets and thread counts.</p>
<p><a href="../?difficulty=hard&amp;copies=unique">No hits</a> · <a href="../?difficulty=mixed&amp;copies=unique">Some hits</a> · <a href="../?difficulty=easy&amp;copies=unique">Five hits</a></p>""")

    graphs = load("graph-resources.json")
    splits = {g["identity"]: g["split"] for g in graphs.values()}
    links = "".join(f'<li><a href="../?split={key}&amp;copies=unique">{label}</a> · {list(splits.values()).count(key)} graphs</li>'
                    for key, label in [("train", "Training"), ("validation", "Validation"), ("test", "Test")])
    publish("graphs", "Graphs and ML splits", f"Explore {len(splits)} distinct labeled graphs across {len(graphs)} files. Open Details in Browse to see similar graphs, complements and checked assignments.", f"""
<h2>Find a graph</h2>
<ul>
<li><a href="../?graph=connected&amp;density=0.1&amp;copies=unique">Connected graphs with density at most 0.1</a></li>
<li><a href="../?graph=paired&amp;copies=unique">Graphs with archived complements</a></li>
<li><a href="../?suite=pathological">Triangle-free graphs with increasing chromatic number</a></li>
<li><a href="../?vmax=50&amp;copies=unique&amp;graph=connected">Small connected graphs with previews</a></li>
</ul>
<h2>Choose a machine learning split</h2>
<p>Copies, labeled complements and members of the same normalized family stay together.
Each link keeps one encoding per graph and objective, so a graph with two objectives can appear twice.</p>
<ul>{links}</ul>
<p>The grouping cannot detect every vertex relabeling.
Keep assignments and target values out of model inputs.</p>
<h2>Work with the data</h2>
<p><a href="../../catalog/graph-resources.json" download>Download properties, splits and witnesses</a> · <a href="https://github.com/dynaroars/npbench/blob/master/docs/graph-resources.md">Read the definitions</a></p>
<pre>import npbench
graph = npbench.resources("dimacs-color-coloring-myciel3-myciel3-col")
print(graph["degeneracy"], graph["split"])</pre>""")

    baselines = load("baselines.json")
    weighted = load("weighted-witnesses.json")
    totals = defaultdict(lambda: [0, 0, 0, 0])
    for key, item in instances_by_id.items():
        for p in item["problem"]:
            result = item["solution"].get("results", {}).get(p, {})
            counts = totals[p]
            counts[0] += 1
            counts[1] += result.get("status") in {"proven-optimum", "matching-bounds"}
            counts[2] += not result
            counts[3] += (p in graphs.get(key, {}).get("witnesses", {}) or
                          p in baselines.get(key, {}) or key in weighted)
    rows = []
    def cell(problem, count, query):
        return f'<td><a href="../?problem={problem}&amp;{query}">{count}</a></td>' if count else '<td>0</td>'

    for problem, label in PROBLEM_NAMES.items():
        total, proven, missing, verified = totals[problem]
        rows.append(f'<tr><td><a href="../results/#{problem}">{esc(label)}</a></td><td>{total}</td>'
                    + cell(problem, proven, "status=proven") + cell(problem, missing, "status=unknown") + cell(problem, verified, "witness=yes") + "</tr>")
    publish("coverage", "Results and solutions", "Choose a problem to read the results or a count to browse the corresponding files.", """
<p><a href="../?view=results">Search results by solver</a> · <a href="../api/results.csv" download>Download results CSV</a> · <a href="../api/results.json">Source history</a></p>
<h2>Coverage by problem</h2>
<p>Each encoding counts as one file.
Missing means no cited result.
A witness is a checked feasible solution and can exist even when a citation is missing.</p>"""
            + table(["Problem", "Files", "Proven", "Missing", "Witnesses"], rows) + """
<h2>Download a solution</h2>
<p>Choose a count under Witnesses, open <strong>Details</strong> on a row, then select <strong>Download checked witness</strong>.
The witness can differ from the best published result.
Select a best known value to read its sources.</p>
<p><a href="../submit/">Submit a source</a> · <a href="https://github.com/dynaroars/npbench/blob/master/docs/coverage.md">Baseline methods and related collections</a></p>""")

    bounded = []
    one_sided = defaultdict(int)
    for r in load("results.json"):
        if r["status"] == "bounded":
            gap = r["upper_bound"] - r["lower_bound"]
            target = instance_link(instances_by_id[r["instances"][0]])
            row = (f'<tr><td><a href="../{target}--sources-{r["problem"]}">{esc(r["name"])}</a></td>'
                   f'<td>{esc(PROBLEM_NAMES[r["problem"]])}</td><td>{r["lower_bound"]}</td>'
                   f'<td>{r["upper_bound"]}</td><td>{gap}</td></tr>')
            bounded.append((gap, r["name"], row))
        elif r["status"] in {"lower-bound", "upper-bound"}:
            one_sided[r["problem"], r["status"]] += 1
    links = "".join(f'<li><a href="../?view=results&amp;problem={p}&amp;status={status}&amp;copies=unique">{esc(PROBLEM_NAMES[p])}</a> · {n} with only {"an upper bound" if status == "upper-bound" else "a lower bound"}</li>'
                    for (p, status), n in sorted(one_sided.items()))
    publish("gaps", "Open bounds", "These gaps reflect the sources in NPBench. Check newer papers before claiming an improvement.",
            """<p><a href="../?view=results&amp;gap=one&amp;copies=unique">Browse gaps of one</a> · <a href="../submit/">Submit a better bound</a></p>
<h2>Both bounds known</h2>
<p>Gap is the upper bound minus the lower bound. Select an instance to see the evidence.</p>"""
            + table(["Instance", "Problem", "Lower", "Upper", "Gap"], [entry[2] for entry in sorted(bounded)])
            + f'<h2>One bound known</h2><ul>{links}</ul>'
            + '<p><a href="../?q=crd300">Review the disputed crd300 optimum</a> or <a href="../open/">browse files without a cited result</a>.</p>')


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
    page = (template.replace("<!-- mast -->", mast())
            .replace("<!-- counts -->", counts)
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

    family_ids = {f["name"]: f["id"] for f in families}
    instances_by_id = {i["id"]: i for i in instances}
    topic_pages(instances_by_id)
    results = result_pages(instances_by_id)
    by_collection = {}
    by_problem = {}
    by_family = {}
    for inst in instances:
        by_collection.setdefault(inst["collection"], []).append(inst)
        for p in inst["problem"]:
            by_problem.setdefault(p, []).append(inst)
        by_family.setdefault(inst["family"], []).append(inst)

    for c in collections:
        group = by_collection.get(c["id"], [])
        sections = "".join(instance_section(i, by_family, family_ids, instances_by_id, results[i["id"]])
                           for i in group)
        listing_page("collection", c["id"], c["name"], group, sections,
                      citation=c.get("citation"), source_url=c.get("source_url"))
    for p in problems:
        listing_page("problem", p["id"], p["name"], by_problem.get(p["id"], []))
    browse_index_page("collection", collections)
    browse_index_page("problem", problems)
    family_directory(families, by_family)
    open_problems_page(instances)

    # sitemap.xml + robots.txt
    urls = [SITE_ROOT + "/", SITE_BASE + "/updates/", SITE_BASE + "/submit/", f"{SITE_BASE}/collection/", f"{SITE_BASE}/problem/",
            f"{SITE_BASE}/family/", f"{SITE_BASE}/open/", f"{SITE_BASE}/results/"]
    urls += [f"{SITE_BASE}/{slug}/" for slug in [*TOPICS, "gaps"]]
    urls += [f"{SITE_BASE}/collection/{c['id']}/" for c in collections]
    urls += [f"{SITE_BASE}/problem/{p['id']}/" for p in problems]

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
        f"Generated {len(instances)} instances, {len(collections)} collection pages, "
        f"{len(problems)} problem pages, {len(families)} families, "
        f"sitemap.xml ({len(urls)} urls), robots.txt.",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
