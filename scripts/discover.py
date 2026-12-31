"""Collect DOI metadata for human review, independently of the curated catalog."""

import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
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
    text = re.sub(r"[^a-z0-9]+", " ", title.lower())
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
    for retry in range(3):
        try:
            with urlopen(req, timeout=75) as response:
                return json.load(response)
        except (OSError, ValueError):
            if retry == 2:
                raise
            time.sleep(5 * (retry + 1))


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
        item = entry["attributes"]
        yield item["doi"], item["titles"][0]["title"], item["created"][:10]


def papers():
    for words in TOPICS.values():
        data = request(
            "https://api.crossref.org/works",
            {
                "query.title": " OR ".join(f'"{word}"' for word in words),
                "rows": 40,
                "select": "DOI,title,created",
                "filter": "from-created-date:"
                + str(datetime.now(timezone.utc).date() - timedelta(days=90)),
            },
        )
        for item in data["message"]["items"]:
            if item.get("title"):
                yield item["DOI"], item["title"][0], item["created"]["date-time"][:10]
        time.sleep(1)


def collect(source):
    found = {}
    for doi, title, created in source():
        title = " ".join(re.sub("<[^>]*>", "", title).split())
        topics = matches(title)
        if topics and re.fullmatch(r"10\.\d{4,9}/\S+", doi):
            found[doi.lower()] = {
                "doi": doi.lower(),
                "title": title,
                "registered": created,
                "topics": topics,
            }
    if not found:
        raise ValueError("No matching records")
    return found


SOURCES = {"DataCite": datasets, "Crossref": papers}


def merge(old, new):
    # Keep the newest registration per title, including repository version pairs.
    titles = {}
    for item in sorted(
        {**{r["doi"]: r for r in old}, **new}.values(),
        key=lambda r: (r["registered"], r["doi"]),
        reverse=True,
    ):
        if topics := matches(item["title"]):
            titles.setdefault(item["title"].casefold(), {**item, "topics": topics})
    return list(titles.values())[:500]


def refresh(path):
    feed = json.loads(path.read_text()) if path.exists() else {}
    failed = []
    for name, source in SOURCES.items():
        try:
            rows = collect(source)
        except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
            print(f"Unable to refresh {name}: {exc}", file=sys.stderr)
            failed.append(name)
            continue
        previous = feed.get(name, {}).get("items", [])
        items = merge(previous, rows)
        feed[name] = {
            "checked": datetime.now(timezone.utc).date().isoformat(),
            "items": items,
        }
        print(
            f"{name}: {len(items)} titles, {len({r['doi'] for r in items} - {r['doi'] for r in previous})} new DOIs"
        )
    if feed:
        path.write_text(json.dumps(feed, ensure_ascii=False, indent=2) + "\n")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(refresh(Path(sys.argv[1])))
