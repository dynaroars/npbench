"""Collect DOI metadata for human review, independently of the curated catalog."""

import html
import json
import re
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

TOPICS = {
    "Graph coloring": [
        "graph coloring",
        "graph colouring",
        "vertex coloring",
        "vertex colouring",
    ],
    "Bandwidth coloring": ["bandwidth coloring", "bandwidth colouring"],
    "Fixed-set coloring": ["fixed set coloring", "fixed set colouring"],
    "Multicoloring": ["graph multicoloring", "graph multicolouring"],
    "Maximum clique": ["maximum clique", "max clique"],
    "Maximum independent set": ["maximum independent set"],
    "Minimum vertex cover": ["minimum vertex cover"],
    "Degree-constrained spanning tree": ["degree constrained spanning tree"],
    "Max-Cut": ["max cut", "maxcut", "maximum cut"],
    "Minimum dominating set": ["dominating set"],
    "0–1 knapsack": ["knapsack"],
    "Traveling salesman": ["traveling salesman", "travelling salesman"],
}


def matches(title):
    text = re.sub(r"[^a-z0-9]+", " ", html.unescape(title).lower())
    if re.search(
        r"\b(?:sat|unsat|satisfiability|cryptosystems?|knapsack database)\b", text
    ):
        return []
    return [
        topic
        for topic, words in TOPICS.items()
        if any(re.search(rf"\b{word}s?\b", text) for word in words)
    ]


def request(url, params):
    req = Request(
        url + "?" + urlencode(params),
        headers={"User-Agent": "NPBench/1.0 (https://npbench.roars.dev/)"},
    )
    for retry in range(2):
        try:
            with urlopen(req, timeout=30) as response:
                return json.load(response)
        except (OSError, ValueError):
            if retry == 1:
                raise
            time.sleep(5)


def datasets():
    terms = " OR ".join(f'"{term}"' for words in TOPICS.values() for term in words)
    data = request(
        "https://api.datacite.org/dois",
        {
            "query": f"titles.title:({terms})",
            "resource-type-id": "dataset",
            "sort": "-created",
            "page[size]": 100,
        },
    )
    for entry in data["data"]:
        try:
            item = entry["attributes"]
            yield item["doi"], item["titles"][0]["title"], item["created"][:10]
        except (IndexError, KeyError, TypeError):
            yield None


def papers():
    failed = []
    for topic, words in TOPICS.items():
        try:
            data = request(
                "https://api.crossref.org/works",
                {
                    "query.title": " OR ".join(f'"{word}"' for word in words),
                    "rows": 100,
                    "sort": "created",
                    "order": "desc",
                    "select": "DOI,title,created",
                    "filter": "from-created-date:"
                    + str(datetime.now(timezone.utc).date() - timedelta(days=90)),
                },
            )
            for item in data["message"]["items"]:
                try:
                    yield item["DOI"], item["title"][0], item["created"]["date-time"][:10]
                except (IndexError, KeyError, TypeError):
                    yield None
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print(f"Unable to check {topic}: {exc}", file=sys.stderr)
            failed.append(topic)
        time.sleep(1)
    if failed:
        raise ValueError("Missing topics " + ", ".join(failed))


def collect(source, errors=None):
    found = {}
    skipped = 0
    try:
        for row in source():
            if not row or not all(isinstance(field, str) for field in row):
                skipped += 1
                continue
            doi, title, created = row
            title = " ".join(re.sub("<[^>]*>", "", html.unescape(title)).split())
            try:
                date.fromisoformat(created)
            except ValueError:
                skipped += 1
                continue
            if not title or not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
                skipped += 1
                continue
            if topics := matches(title):
                found[doi.lower()] = {
                    "doi": doi.lower(),
                    "title": title,
                    "registered": created,
                    "topics": topics,
                }
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        if errors is None or not found:
            raise
        errors.append(str(exc))
    if skipped:
        print(f"Skipped {skipped} malformed records", file=sys.stderr)
    if not found:
        raise ValueError("No matching records")
    return found


SOURCES = {"DataCite": datasets, "Crossref": papers}


def merge(old, new):
    # Retain every DOI for each title, even when the newest registration changes.
    records = {}
    for row in old:
        item = row.copy()
        for other in item.pop("related", []):
            records[other["doi"]] = {**item, **other}
        records[row["doi"]] = item
    records.update(new)
    titles = {}
    for item in sorted(
        records.values(),
        key=lambda r: (r["registered"], r["doi"]),
        reverse=True,
    ):
        if topics := matches(item["title"]):
            key = item["title"].casefold()
            if key in titles:
                titles[key].setdefault("related", []).append(
                    {k: item[k] for k in ("doi", "registered")}
                )
            else:
                titles[key] = {**item, "topics": topics}
    return list(titles.values())[:500]


def refresh(path):
    feed = json.loads(path.read_text()) if path.exists() else {}
    failed = []
    for name, source in SOURCES.items():
        try:
            errors = []
            rows = collect(source, errors)
            if errors:
                print(f"Partial update for {name}: {errors}", file=sys.stderr)
                failed.append(name)
        except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
            print(f"Unable to refresh {name}: {exc}", file=sys.stderr)
            failed.append(name)
            continue
        previous = feed.get(name, {}).get("items", [])
        items = merge(previous, rows)
        feed[name] = {
            "checked": datetime.now(timezone.utc).date().isoformat(),
            "items": items,
            "partial": bool(errors),
        }
        known = {r["doi"] for row in previous for r in [row, *row.get("related", [])]}
        print(f"{name}: {len(items)} titles, {len(rows.keys() - known)} new DOIs")
    if feed:
        path.write_text(json.dumps(feed, ensure_ascii=False, indent=2) + "\n")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(refresh(Path(sys.argv[1])))
