# Contributing to NPBench

NPBench aims to be a curated, verifiable archive — not the largest
possible pile of graphs. Contributions that add clear provenance,
correct metadata, or fill a documented gap are very welcome. Arbitrary
generated benchmark dumps without a stated reason they're an established
benchmark will not be accepted.

## Submit a source

[Submit a public URL or DOI](https://npbench.roars.dev/search/submit/) and confirm the public issue on GitHub.
Keep the generated title prefix and first line so the daily job can find the link.
Add page numbers or instance names below that line for maintainers.
Gemini receives the public link and reads the source.
Relevant sources appear under Community in Discoveries with an unverified summary.
Maintainers check the source and record supported claims in `catalog/result-sources.json` before closing the issue.
Closing the issue removes its lead on the next run unless another open submission cites the same URL.

The discovery workflow uses the repository secret `GEMINI_API_KEY`.
It reviews up to five new or failed URLs per run and skips previously reviewed links.
Maintainers can run the workflow manually to process more submissions.
The workflow only writes to the discovery branch.

## What NPBench is looking for

- Missing instances from a collection NPBench already partially hosts
  (with a link to the authoritative source)
- Corrections to metadata: vertex/edge counts, family/collection
  assignment, broken links, mislabeled files
- Improved bounds or proven optima for existing instances — **with a
  citation** (paper, challenge results page, or reproducible solver run)
- Solution certificates for existing instances
- Provenance corrections (e.g. "this file actually originates from X,
  not Y")
- Proposals for new benchmark collections that are established in the
  literature (cited/reused by multiple independent papers, not just one)

## What NPBench is not looking for

- Large real-world graph dumps (SNAP/Network Repository/SuiteSparse-style)
  without a specific optimization-benchmark use case established in
  the literature
- A single paper's one-off test instances
- Data with unclear or unverifiable redistribution rights

## Proposing a new benchmark collection

Please open an issue using the "New benchmark collection" template, or
include this information in your PR description:

```text
Collection:
Problem:
Source:
Paper:
Original URL:
License:
Instances:
Known solutions:
Why this is an established benchmark:
```

## Making a metadata change

The catalog (`catalog/*.json`) is generated from source, not hand-edited
directly:

- `catalog/inventory.json` / `catalog/current-instances.json` — from
  `scripts/inventory.py` / `scripts/build_audit.py` (structural facts;
  do not hand-edit)
- `catalog/legacy-org-tables.json` — from `scripts/scrape_legacy_org.py`
- `catalog/instances.json`, `collections.json`, `families.json`,
  `problems.json` — from `scripts/build_catalog.py`

If you're correcting a solution value, family assignment, or similar,
change the underlying source (a legacy `.org` table, or the mapping
rules in `scripts/build_catalog.py`) and regenerate, rather than editing
the generated JSON by hand. Before opening a PR, run:

```bash
python3 scripts/build_catalog.py
python3 scripts/build_search_index.py
python3 scripts/validate_catalog.py
```

## Adding or updating a benchmark file

Original benchmark bytes are treated as immutable archival objects —
please don't "fix" a malformed historical file in place. If a file has a
known issue (duplicate edges, self-loops, a header/content mismatch),
note it rather than silently correcting it; a normalized version can be
generated separately if useful.

## Pull requests

- Keep PRs focused — a metadata fix and a new benchmark collection should
  be separate PRs.
- Include citations for any solution value, bound, or provenance claim.
- CI (`.github/workflows/validate.yml`) runs `scripts/validate_catalog.py`
  and checks the search index is in sync with the catalog; please make
  sure both pass locally first.
