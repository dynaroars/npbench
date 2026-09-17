#!/usr/bin/env python3
"""Scrape the legacy *.org benchmark tables (clique.org, graphcoloring.org,
vertexcovering.org, spanningtree.org) into structured JSON, so that no
existing solution-value / category / note information is lost when the
canonical catalog replaces these hand-maintained pages (TODO §3, §10).

This is a best-effort generic org-table scraper: it does not interpret
column semantics (that happens later when merging into the catalog); it
just faithfully captures header -> cell text per row, plus the link URL
and label for any [[url][label]] cell (most importantly the "File" column),
so the mapping from legacy table row -> physical instance file is explicit.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ORG_FILES = ["clique.org", "graphcoloring.org", "vertexcovering.org", "spanningtree.org"]

LINK_RE = re.compile(r"\[\[([^\]]*)\]\[([^\]]*)\]\]")
BARE_LINK_RE = re.compile(r"\[\[([^\]]*)\]\]")


def strip_links(cell):
    """Return (display_text, first_link_url_or_None, first_link_label_or_None)."""
    m = LINK_RE.search(cell)
    link_url = link_label = None
    if m:
        link_url, link_label = m.group(1), m.group(2)
    else:
        m2 = BARE_LINK_RE.search(cell)
        if m2:
            link_url = m2.group(1)

    def _sub(mo):
        return mo.group(2) if mo.lastindex and mo.lastindex >= 2 else mo.group(1)

    text = LINK_RE.sub(lambda mo: mo.group(2), cell)
    text = BARE_LINK_RE.sub(lambda mo: mo.group(1), text)
    return text.strip(), link_url, link_label


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def is_separator(line):
    stripped = line.strip()
    return stripped.startswith("|-") or stripped.replace("|", "").replace("-", "").replace("+", "").strip() == ""


def parse_org_file(path):
    with open(path, "r", errors="replace") as f:
        lines = f.readlines()

    section = None
    tables = []
    current_table = None
    table_name = None

    for raw in lines:
        line = raw.rstrip("\n")
        stripped = line.strip()

        if stripped.startswith("* "):
            if current_table:
                tables.append(current_table)
                current_table = None
            section = stripped[2:].strip()
            table_name = None
            continue

        if stripped.startswith("#+NAME:"):
            table_name = stripped.split(":", 1)[1].strip()
            continue

        if stripped.startswith("|"):
            if is_separator(stripped):
                continue
            cells = split_row(stripped)
            if current_table is None:
                current_table = {
                    "section": section,
                    "name": table_name,
                    "header": None,
                    "rows": [],
                }
            if current_table["header"] is None:
                current_table["header"] = [strip_links(c)[0] for c in cells]
            else:
                if len(cells) != len(current_table["header"]):
                    # ragged row (e.g. trailing blank row); keep raw for inspection
                    pass
                row = []
                for c in cells:
                    text, url, label = strip_links(c)
                    row.append({"text": text, "link_url": url, "link_label": label})
                current_table["rows"].append(row)
        else:
            if current_table:
                tables.append(current_table)
                current_table = None
            table_name = None

    if current_table:
        tables.append(current_table)

    return tables


def main():
    all_tables = {}
    for name in ORG_FILES:
        path = os.path.join(ROOT, name)
        if not os.path.exists(path):
            continue
        all_tables[name] = parse_org_file(path)

    out_path = os.path.join(ROOT, "catalog", "legacy-org-tables.json")
    with open(out_path, "w") as f:
        json.dump(all_tables, f, indent=2)

    total_rows = sum(len(t["rows"]) for tables in all_tables.values() for t in tables)
    print(
        f"Parsed {sum(len(v) for v in all_tables.values())} tables, "
        f"{total_rows} data rows -> {out_path}",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
