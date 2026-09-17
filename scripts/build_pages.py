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
plus search/sitemap.xml and search/robots.txt.
"""
import html
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEARCH_DIR = os.path.join(ROOT, "search")
SITE_BASE = "https://dynaroars.github.io/npbench/search"  # best-known current deploy base


def load(name):
    with open(os.path.join(ROOT, "catalog", name)) as f:
        return json.load(f)


def esc(s):
    return html.escape(str(s)) if s is not None else ""


PAGE_HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canonical}">
<link rel="stylesheet" href="{css_path}assets/app.css">
</head>
<body>
<header class="hero" style="padding:1.5rem 1rem;">
  <p class="tagline"><a href="{root_path}index.html">&larr; Back to NPBench search</a></p>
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


def write_page(path, title, description, canonical, depth, body):
    css_path = "../" * depth
    root_path = "../" * depth
    content = (
        PAGE_HEAD.format(title=esc(title), description=esc(description),
                          canonical=canonical, css_path=css_path, root_path=root_path)
        + body
        + PAGE_FOOT
    )
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)


def instance_page(inst, families_by_name, collections_by_id, family_id_by_name, instances_by_id):
    depth = 2  # search/instance/<id>/index.html -- relative to search/
    root_rel = "../../"  # search/instance/<id>/ -> search/
    repo_root_rel = "../../../"  # search/instance/<id>/ -> repo root (instances/ lives there)
    graph = inst.get("graph", {})
    sol = inst.get("solution", {}) or {}
    legacy = sol.get("legacy")
    file_rel = repo_root_rel + inst["files"]["path"]

    rows = []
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
    rows.append(("Collection", f'<a href="{root_rel}collection/{inst["collection"]}/index.html">{esc(inst["collection"])}</a>'))
    rows.append(("Family", f'<a href="{root_rel}family/{esc(family_id)}/index.html">{esc(inst["family"])}</a>'))
    for p in inst["problem"]:
        rows.append(("Problem", f'<a href="{root_rel}problem/{p}/index.html">{esc(p)}</a>'))

    key_facts = "\n".join(f"<tr><th>{esc(k)}</th><td>{v}</td></tr>" for k, v in rows)

    verified = sol.get("verified")
    solution_html = f"<p>Status: <strong>{esc(sol.get('status'))}</strong></p>"
    if verified:
        agree = verified.get("agrees_with_legacy_value")
        agree_note = {
            True: "matches the legacy table value",
            False: "<strong>differs from the legacy table value above</strong> — the legacy value is outdated",
            None: "",
        }.get(agree, "")
        solution_html += (
            f'<div style="border-left:3px solid #5b8def;padding-left:0.75rem;margin:0.5rem 0;">'
            f"<p><strong>Literature-verified ({verified.get('year')}): {esc(verified.get('value'))} "
            f"({esc(verified.get('value_type'))})</strong>{f' &mdash; {agree_note}' if agree_note else ''}</p>"
            f"<p>{esc(verified.get('citation'))}"
            + (f' <a href="{esc(verified["citation_url"])}">{esc(verified["citation_url"])}</a>'
               if verified.get("citation_url") else "")
            + "</p>"
            + (f"<p><small>{esc(verified.get('notes'))}</small></p>" if verified.get("notes") else "")
            + "</div>"
        )
    if legacy:
        solution_html += (
            f"<p>Legacy value ({esc(legacy.get('column'))}): <code>{esc(legacy.get('raw'))}</code> "
            f"&mdash; carried over from a prior NPBench table"
            + ("." if verified else ", <strong>not independently verified</strong>. See <code>TODO.md</code> §38.")
            + "</p>"
        )
    if not legacy and not verified:
        solution_html += "<p>No legacy or verified solution value recorded.</p>"

    issues = inst.get("issues", [])
    issues_html = (
        "<ul>" + "".join(f"<li><code>{esc(i)}</code></li>" for i in issues) + "</ul>"
        if issues else "<p>None recorded.</p>"
    )

    related = [i for i in families_by_name.get(inst["family"], []) if i["id"] != inst["id"]][:10]
    related_html = (
        "<ul>" + "".join(
            f'<li><a href="../{r["id"]}/index.html">{esc(r["name"])}</a> ({esc(r["collection"])})</li>'
            for r in related
        ) + "</ul>"
        if related else "<p>None.</p>"
    )

    relationships = inst.get("relationships") or []
    if relationships:
        rel_items = []
        for r in relationships:
            targets_html = ", ".join(
                f'<a href="../{tid}/index.html">{esc(instances_by_id[tid]["name"])}</a>'
                for tid in r["target_ids"] if tid in instances_by_id
            )
            rel_items.append(f"<li><strong>{esc(r['type'])}</strong>: {targets_html}<br>"
                              f"<small>{esc(r['note'])}</small></li>")
        relationships_html = "<ul>" + "".join(rel_items) + "</ul>"
    else:
        relationships_html = "<p>None recorded.</p>"

    body = f"""
<h1>{esc(inst['name'])}</h1>
<p>{esc(', '.join(inst['problem']))} &middot; {esc(inst['collection'])}</p>

<h2>Key facts</h2>
<table>{key_facts}</table>

<h2>Downloads</h2>
<p><a href="{file_rel}">Original file</a> ({inst['files']['size_bytes']} bytes)
&middot; <a href="{root_rel}api/instance/{esc(inst['id'])}.json">Metadata JSON</a></p>

<h2>Integrity</h2>
<p>SHA-256: <code style="word-break:break-all;">{esc(inst['files']['sha256'])}</code></p>

<h2>Known results</h2>
{solution_html}

<h2>Known issues</h2>
{issues_html}

<h2>Related transformations</h2>
{relationships_html}

<h2>Related instances (same family)</h2>
{related_html}
"""
    title = f"{inst['name']} — {inst['problem'][0] if inst['problem'] else 'NPBench'} Benchmark | NPBench"
    v = graph.get("vertices_declared")
    e = graph.get("edges_declared")
    description = (
        f"{inst['name']} {', '.join(inst['problem'])} benchmark from {inst['collection']}"
        + (f": {v} vertices, {e} edges." if v and e else ".")
    )
    canonical = f"{SITE_BASE}/instance/{inst['id']}/"
    write_page(os.path.join(SEARCH_DIR, "instance", inst["id"], "index.html"),
               title, description, canonical, depth, body)


def listing_page(kind, item_id, item_name, instances, extra_note="", citation=None, source_url=None):
    depth = 2
    rows = "".join(
        f'<tr><td><a href="../../instance/{i["id"]}/index.html">{esc(i["name"])}</a></td>'
        f'<td>{esc(", ".join(i["problem"]))}</td>'
        f'<td>{i.get("graph", {}).get("vertices_declared") or ""}</td>'
        f'<td>{i.get("graph", {}).get("edges_declared") or ""}</td></tr>'
        for i in instances[:2000]
    )
    citation_html = ""
    if citation:
        citation_html = f"<h2>How to cite this benchmark</h2><p>{esc(citation)}</p>"
        if source_url:
            citation_html += f'<p>Source: <a href="{esc(source_url)}">{esc(source_url)}</a></p>'
    body = f"""
<h1>{esc(item_name)}</h1>
<p>{len(instances)} instance(s). {extra_note}</p>
<p><a href="../../index.html?{kind}={item_id}">Open in interactive search &rarr;</a></p>
{citation_html}
<table>
<thead><tr><th>Instance</th><th>Problem</th><th>|V|</th><th>|E|</th></tr></thead>
<tbody>{rows}</tbody>
</table>
"""
    title = f"{item_name} | NPBench"
    description = f"{len(instances)} NPBench instances in {item_name}."
    canonical = f"{SITE_BASE}/{kind}/{item_id}/"
    write_page(os.path.join(SEARCH_DIR, kind, item_id, "index.html"),
               title, description, canonical, depth, body)


def browse_index_page(kind, items, count_key="instance_count"):
    """search/<kind>/index.html -- 'Browse by Problem/Collection/Family'."""
    depth = 1
    rows = "".join(
        f'<li><a href="{esc(it["id"])}/index.html">{esc(it["name"])}</a> '
        f'({it.get(count_key, 0)} instances)</li>'
        for it in sorted(items, key=lambda x: x["name"].lower())
    )
    body = f"""
<h1>Browse by {esc(kind.title())}</h1>
<ul>{rows}</ul>
"""
    title = f"Browse by {kind.title()} | NPBench"
    description = f"All {len(items)} NPBench {kind}s."
    canonical = f"{SITE_BASE}/{kind}/"
    write_page(os.path.join(SEARCH_DIR, kind, "index.html"), title, description,
               canonical, depth, body)


def open_problems_page(instances):
    """Task 50: /open/ -- instances whose legacy table literally recorded
    '?' (unknown), which is the one status we can assert without doing
    the literature verification of Task 38 ourselves."""
    depth = 1
    open_instances = [i for i in instances if (i.get("solution") or {}).get("status") == "unknown"]
    rows = "".join(
        f'<tr><td><a href="instance/{i["id"]}/index.html">{esc(i["name"])}</a></td>'
        f'<td>{esc(", ".join(i["problem"]))}</td>'
        f'<td>{i.get("graph", {}).get("vertices_declared") or ""}</td>'
        f'<td>{esc(i["collection"])}</td></tr>'
        for i in sorted(open_instances, key=lambda x: x["name"].lower())
    )
    body = f"""
<h1>Unresolved / unknown-status benchmarks</h1>
<p>{len(open_instances)} instance(s) whose legacy NPBench table literally
recorded "?" for the solution value -- i.e. no historical value was ever
recorded, not merely "not yet re-verified". This is <strong>not</strong> a
literature-verified "still open in 2026" list (that is TODO §37/§38,
future work) -- it only reflects what the old table already said.</p>
<table>
<thead><tr><th>Instance</th><th>Problem</th><th>|V|</th><th>Collection</th></tr></thead>
<tbody>{rows}</tbody>
</table>
"""
    write_page(os.path.join(SEARCH_DIR, "open", "index.html"),
               "Unresolved benchmarks | NPBench",
               f"{len(open_instances)} NPBench benchmarks with no recorded historical solution value.",
               f"{SITE_BASE}/open/", depth, body)


def main():
    instances = load("instances.json")
    collections = load("collections.json")
    problems = load("problems.json")
    families = load("families.json")

    families_by_name = {}
    for inst in instances:
        families_by_name.setdefault(inst["family"], []).append(inst)

    collections_by_id = {c["id"]: c for c in collections}
    family_id_by_name = {f["name"]: f["id"] for f in families}
    instances_by_id = {i["id"]: i for i in instances}

    for inst in instances:
        instance_page(inst, families_by_name, collections_by_id, family_id_by_name, instances_by_id)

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
    urls = [f"{SITE_BASE}/", f"{SITE_BASE}/collection/", f"{SITE_BASE}/problem/",
            f"{SITE_BASE}/family/", f"{SITE_BASE}/open/"]
    urls += [f"{SITE_BASE}/instance/{i['id']}/" for i in instances]
    urls += [f"{SITE_BASE}/collection/{c['id']}/" for c in collections]
    urls += [f"{SITE_BASE}/problem/{p['id']}/" for p in problems]
    urls += [f"{SITE_BASE}/family/{f['id']}/" for f in families]

    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sitemap.append(f"  <url><loc>{esc(u)}</loc></url>")
    sitemap.append("</urlset>")
    with open(os.path.join(SEARCH_DIR, "sitemap.xml"), "w") as f:
        f.write("\n".join(sitemap) + "\n")

    with open(os.path.join(SEARCH_DIR, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE_BASE}/sitemap.xml\n")

    print(
        f"Generated {len(instances)} instance pages, {len(collections)} collection pages, "
        f"{len(problems)} problem pages, {len(families)} family pages, "
        f"sitemap.xml ({len(urls)} urls), robots.txt.",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
