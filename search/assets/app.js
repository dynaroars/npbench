"use strict";

const el = id => document.getElementById(id);
const form = el("filters");
const fields = form.elements;
const pageSize = 50;
const number = new Intl.NumberFormat("en-US");
const collator = new Intl.Collator("en", {numeric: true});
const labels = {
  "0-1-knapsack": "0–1 Knapsack",
  "bandwidth-coloring": "Bandwidth Coloring",
  "degree-constrained-spanning-tree": "Degree-Constrained Spanning Tree",
  "dominating-set": "Minimum Dominating Set",
  "fixed-set-coloring": "Fixed-Set Coloring",
  "graph-coloring": "Graph Coloring",
  "maximum-clique": "Maximum Clique",
  "maximum-cut": "Max-Cut",
  "maximum-independent-set": "Maximum Independent Set",
  "minimum-vertex-cover": "Minimum Vertex Cover",
  "multicoloring": "Multicoloring",
  "traveling-salesman-problem": "Traveling Salesman (TSP)",
};
const aliases = {
  mis: "maximum-independent-set", mvc: "minimum-vertex-cover",
  coloring: "graph-coloring", gc: "graph-coloring", maxcut: "maximum-cut", tsp: "traveling-salesman-problem",
};
const columns = {
  name: "Instance", problem: "Problem", size: "Size", bks: "Best known",
  bound: "Proven bound", gap: "Gap", optimal: "Optimal?", solver: "Solver", proof: "Proof Solver",
};
const numeric = new Set(["size", "bks", "bound", "gap"]);
const warnings = [];
const params = new URLSearchParams(location.search);
let detailed = params.get("view") === "results";
let page = Math.max(1, parseInt(params.get("page"), 10) || 1);
let sort = params.get("sort") || "";
let dir = params.get("dir") === "-1" ? -1 : 1;
let rows = [];
let suites, citations;
const selected = new Map();
const rowKey = r => r.id + ":" + r.problem;

function normalize(value) {
  return value.toLowerCase().replace(/[-–_]+/g, " ").trim();
}

function addOptions(key, choices) {
  const select = fields[key];
  const old = (params.get(key) || "").split(",").filter(id => Object.hasOwn(choices, id));
  if (old.length && old.join(",") !== params.get(key)) {
    warnings.push(key);
    params.set(key, old.join(","));
  }
  if (old.length > 1 && !["family", "suite"].includes(key)) select.add(new Option(old.map(id => choices[id]).join(", "), old.join(",")));
  for (const [id, label] of Object.entries(choices)) select.add(new Option(label, id));
}

function url(view) {
  const query = new URLSearchParams();
  for (const [key, value] of new FormData(form)) if (value) query.set(key, value);
  if (view) {
    query.set("view", "results");
    if (query.get("status") === "unknown") query.delete("status");
  }
  if (selected.size && selected.size <= 20) query.set("pick", Array.from(selected.keys()).join(","));
  if (sort) query.set("sort", sort);
  if (dir < 0) query.set("dir", "-1");
  if (page > 1 && view === detailed) query.set("page", page);
  return location.pathname + (query.size ? "?" + query : "");
}

function filterRows() {
  const q = fields.q.value.trim().toLowerCase();
  if (q && !/[\p{L}\p{N}]/u.test(q)) return [];
  const terms = normalize(q).split(/\s+/);
  const problems = fields.problem.value.split(",");
  const collections = fields.collection.value.split(",");
  const min = fields.vmin.valueAsNumber;
  const max = fields.vmax.valueAsNumber;
  const suite = suites[fields.suite.value];
  const ids = new Set(suite?.instances.map(x => x.id));
  const density = fields.density.valueAsNumber, core = fields.core.valueAsNumber;
  const seen = new Set();
  return rows.filter(r => {
    if (fields.difficulty.value && (r.hits == null || fields.difficulty.value !==
      (r.hits === 0 ? "hard" : r.hits === 5 ? "easy" : "mixed"))) return false;
    if (fields.year.value && (!r.year || r.year > fields.year.valueAsNumber)) return false;
    if (fields.relative.value && (r.gap == null || !r.bks ||
      100 * r.gap / Math.abs(r.bks) < fields.relative.valueAsNumber)) return false;
    if (suite && (r.problem !== suite.problem || !ids.has(r.id))) return false;
    if (fields.gap.value === "one" && r.gap !== 1) return false;
    if (fields.gap.value === "positive" && !(r.gap > 0)) return false;
    const g = r.features;
    if (fields.split.value && g.split !== fields.split.value) return false;
    if (fields.graph.value === "connected" && g.components !== 1) return false;
    if (fields.graph.value === "bipartite" && !g.bipartite) return false;
    if (fields.graph.value === "paired" && !g.complements?.length) return false;
    if (!isNaN(density) && !(g.density <= density)) return false;
    if (!isNaN(core) && !(g.degeneracy <= core)) return false;
    if (fields.witness.value && (r.witness != null) !== (fields.witness.value === "yes")) return false;
    if (detailed && !r.known) return false;
    if (q && !terms.every(term => Object.hasOwn(aliases, term)
      ? aliases[term] === r.problem : term && r.search.includes(term))) return false;
    if (fields.problem.value && !problems.includes(r.problem)) return false;
    if (fields.collection.value && !collections.includes(r.collection)) return false;
    if (fields.family.value && fields.family.value !== r.family) return false;
    if (fields.status.value && fields.status.value !== r.state && fields.status.value !== r.status) return false;
    if ((!isNaN(min) || !isNaN(max)) && r.size == null) return false;
    if (r.size < min || r.size > max) return false;
    if (fields.copies.value && g.identity) {
      const key = g.identity + r.problem;
      if (seen.has(key)) return false;
      seen.add(key);
    }
    return true;
  });
}

function compare(a, b) {
  const left = a[sort], right = b[sort];
  if (left == null || left === "") return right == null || right === "" ? 0 : 1;
  if (right == null || right === "") return -1;
  if (sort === "problem") return dir * collator.compare(a.label, b.label);
  if (sort === "bound") return dir * (Number(left.slice(1)) - Number(right.slice(1)));
  return dir * (numeric.has(sort) ? left - right : collator.compare(left, right));
}

function header(key) {
  const th = document.createElement("th");
  th.scope = "col";
  th.className = cellClass(key);
  if (key === sort) th.setAttribute("aria-sort", dir === 1 ? "ascending" : "descending");
  const button = document.createElement("button");
  button.textContent = columns[key];
  button.onclick = () => {
    dir = sort === key ? -dir : 1;
    sort = key;
    page = 1;
    render();
    el("columns").querySelector('[aria-sort] button').focus({preventScroll: true});
  };
  th.append(button);
  return th;
}

function cellClass(key) {
  if (key === "problem" || key === "size") return key === "size" ? "secondary num" : "secondary";
  return numeric.has(key) ? "num" : "";
}

async function showSources(link, r) {
  const dialog = el("citations");
  const content = el("citation-content");
  const href = link.href;
  el("citation-title").textContent = r.name + " · " + r.label;
  el("citation-page").href = href;
  content.textContent = "Loading sources…";
  dialog.showModal();
  dialog.scrollTop = 0;
  try {
    // Reuse the static, problem-specific citations instead of downloading all histories.
    const response = await fetch(href);
    if (!response.ok) throw Error(response.status);
    const doc = new DOMParser().parseFromString(await response.text(), "text/html");
    const section = doc.getElementById(link.hash.slice(1))?.nextElementSibling;
    if (!section?.classList.contains("evidence")) throw Error("Missing sources");
    if (el("citation-page").href === href) content.replaceChildren(section);
  } catch {
    if (el("citation-page").href === href) content.textContent = "Open the instance page below to see its sources.";
  }
}

function sourceLink(r, key, path, value) {
  const link = document.createElement("a");
  link.href = path + "--sources-" + r.problem;
  link.className = "source-link";
  link.setAttribute("aria-haspopup", "dialog");
  link.textContent = value;
  link.title = "View citations and solver credits for " + r.name + " · " + r.label;
  if (key === "bks") link.classList.add("book");
  if (key === "optimal" && value === "Yes") link.classList.add("optimal");
  link.onclick = event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    showSources(link, r);
  };
  return link;
}

function tableRow(r, keys) {
  const tr = document.createElement("tr");
  const path = "collection/" + r.collection + "/#" + r.id;
  for (const key of keys) {
    const cell = tr.insertCell();
    cell.className = cellClass(key);
    cell.dataset.label = columns[key];
    const value = key === "problem" ? r.label : r[key];
    if (value == null || value === "") {
      cell.textContent = "—";
      cell.classList.add("missing");
    } else if (["bks", "optimal", "bound", "solver", "proof"].includes(key)) {
      cell.append(sourceLink(r, key, path, value));
    } else if (key === "name") {
      const link = document.createElement("a");
      link.href = path;
      link.textContent = value;
      link.title = r.filename + " · " + r.source;
      const pick = document.createElement("input");
      pick.type = "checkbox";
      pick.className = "pick";
      pick.setAttribute("aria-label", "Select " + r.name + " " + r.label);
      pick.checked = selected.has(rowKey(r));
      pick.onchange = () => {
        if (pick.checked) selected.set(rowKey(r), r);
        else selected.delete(rowKey(r));
        el("selection").open = !!selected.size;
        actions(filterRows());
        history.replaceState(null, "", url(detailed));
      };
      cell.append(pick, link);
      if (r.collection === "dimacs-ii-clique-ftp-mirror") {
        const mirror = document.createElement("small");
        mirror.textContent = " (FTP mirror)";
        cell.append(mirror);
      }
      const text = document.createElement("span");
      text.className = "mobile";
      text.textContent = r.label + (r.size == null ? "" : " · " + number.format(r.size));
      cell.append(text);
      const inspect = document.createElement("button");
      inspect.className = "inspect";
      inspect.textContent = r.witness != null ? "Details · witness " + r.witness : "Details";
      inspect.onclick = () => inspectRow(r);
      cell.append(inspect);
    } else {
      cell.textContent = key === "size" ? number.format(value) : value;
    }
  }
  return tr;
}

function render() {
  const keys = detailed ? Object.keys(columns).filter(k => k !== "size")
    : ["name", "problem", "size", "bks", "optimal"];
  if (!keys.includes(sort)) { sort = ""; dir = 1; }
  el("mobile-sort").replaceChildren(new Option("Default", ""), ...keys.map(k => new Option(columns[k], k)));
  el("mobile-sort").value = sort;
  el("direction").disabled = !sort;
  el("direction").textContent = dir === 1 ? "Ascending ↑" : "Descending ↓";
  const matches = filterRows();
  if (sort) matches.sort(compare);
  else if (fields.q.value.trim()) {
    const term = fields.q.value.trim().toLowerCase();
    matches.sort((a, b) => Number(b.name.toLowerCase() === term) - Number(a.name.toLowerCase() === term));
  }
  actions(matches);
  const pages = Math.max(1, Math.ceil(matches.length / pageSize));
  page = Math.min(page, pages);
  const start = (page - 1) * pageSize;
  const shown = matches.slice(start, start + pageSize);
  el("results-table").classList.toggle("detailed", detailed);
  el("results-table").setAttribute("aria-label", detailed ? "Benchmark results" : "Benchmarks");
  el("columns").replaceChildren(...keys.map(header));
  el("results-body").replaceChildren(...shown.map(r => tableRow(r, keys)));
  el("prev").disabled = page === 1;
  el("next").disabled = page === pages;
  el("page").textContent = page + " / " + pages;
  el("clear").hidden = !Array.from(new FormData(form).values()).some(Boolean) && !sort;
  el("result-count").textContent = matches.length
    ? number.format(start + 1) + "–" + number.format(start + shown.length) + " of " + number.format(matches.length) + (matches.length === 1 ? " row" : " rows")
    : "No matches. Try fewer filters.";
  const files = new Set(matches.map(r => r.id)).size;
  el("file-count").textContent = files && files !== matches.length
    ? " across " + number.format(files) + (files === 1 ? " file" : " files") : "";
  el("note").textContent = detailed
    ? "One row per file and problem with a source. Select a value for citations. Reported optima lack a proof in the catalog."
    : "Each file has one row per problem. CPU benchmarks have no objective. Select a value for citations. Size counts vertices, cities or items.";
  el("view-toggle").textContent = detailed ? "Show all benchmarks" : "Show bounds and solvers";
  history.replaceState(null, "", url(detailed));
}

async function load(name) {
  const response = await fetch("assets/" + name + ".json?v=topics1");
  if (!response.ok) throw Error(response.status);
  return response.json();
}

async function init() {
  const [data, facets, definitions] = await Promise.all([load("search-index"), load("facets"), catalog("suites-v1")]);
  suites = definitions;
  citations = facets.citations;
  addOptions("suite", Object.fromEntries(Object.keys(suites).map(key => [key, key + " · v1"])));
  const sources = facets.collections;
  el("stats").innerHTML = `<strong>${number.format(data.length)}</strong> instances · <strong>${facets.problems.length}</strong> problems · <strong>${Object.keys(sources).length}</strong> collections`;
  addOptions("problem", Object.fromEntries(facets.problems.map(id => [id, labels[id] || id])));
  addOptions("collection", sources);
  const family = params.get("family");
  if (!facets.families.includes(family) && Object.hasOwn(facets.familyNames, family))
    params.set("family", facets.familyNames[family]);
  const status = params.get("status")?.replace(/^(verified|sourced)-/, "");
  if (["proven-optimum", "matching-bounds", "author-reported-optimum", "bounded", "lower-bound", "upper-bound"].includes(status)) {
    fields.status.add(new Option(status.replaceAll("-", " "), status));
    params.set("status", status);
  }
  addOptions("family", Object.fromEntries(facets.families.map(f => [f, f])));
  for (const input of form.elements) {
    if (!input.name || !params.has(input.name)) continue;
    input.value = params.get(input.name);
    if (input.value !== params.get(input.name)) warnings.push(input.name);
    if (input.value && input.name !== "suite") {
      for (let group = input.closest("details"); group; group = group.parentElement.closest("details")) group.open = true;
    }
  }
  if (detailed && fields.status.value === "unknown") {
    detailed = false;
    warnings.push("view");
  }
  if (warnings.length) {
    el("filter-warning").hidden = false;
    el("filter-warning").textContent = "Could not apply all bookmarked filters (" + warnings.join(", ") + "). Check the selected filters.";
  }
  el("view-toggle").onclick = event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    detailed = !detailed;
    if (detailed && fields.status.value === "unknown") fields.status.value = "";
    page = 1;
    render();
  };
  const names = new Map();
  for (const item of data) names.set(item.name, (names.get(item.name) || 0) + 1);
  for (const item of data) {
    for (const problem of item.problem.length ? item.problem : [""]) {
      const result = item.results[problem];
      const label = labels[problem] || problem || "CPU benchmark";
      const source = sources[item.collection];
      const name = names.get(item.name) > 1 ? item.filename : item.name;
      const state = !problem ? "reference" : result ? ({Yes: "proven", Reported: "reported"}[result.optimal] || "unproven") : "unknown";
      const search = normalize([item.name, item.filename, source, item.collection, item.family,
        problem, label, result?.solver, result?.proof].join(" "));
      rows.push({...item, ...result, witness: item.verified[problem] ?? item.baselines[problem] ?? item.weighted, name, problem, label, state, source, search, known: !!result});
    }
  }
  const picks = new Set((params.get("pick") || "").split(","));
  for (const row of rows) if (picks.has(rowKey(row))) selected.set(rowKey(row), row);
  el("reset-picks").onclick = () => { selected.clear(); render(); };
  el("selection").open = !!selected.size;
  // Lead with a few familiar examples before the alphabetical list.
  const examples = ["DSJC1000.5.col", "berlin52", "brock200_1.clq.b", "frb30-15-1.mis", "g05_60.0", "myciel3.col"];
  const rank = r => examples.includes(r.name) && r.collection !== "dimacs-ii-clique-ftp-mirror"
    ? examples.indexOf(r.name) : examples.length;
  rows.sort((a,b) => rank(a) - rank(b) || collator.compare(a.name,b.name));
  form.onsubmit = event => event.preventDefault();
  el("mobile-sort").onchange = event => { sort = event.target.value; page = dir = 1; render(); };
  el("direction").onclick = () => { dir *= -1; page = 1; render(); };
  form.oninput = () => { el("filter-warning").hidden = true; page = 1; render(); };
  el("clear").onclick = () => { form.reset(); el("filter-warning").hidden = true; sort = ""; page = dir = 1; render(); };
  el("prev").onclick = () => { page--; render(); };
  el("next").onclick = () => { page++; render(); };
  render();
}

init().catch(error => {
  el("result-count").textContent = "Could not load the catalog. Reload or use the full results table below.";
  console.error(error);
});

async function catalog(name) {
  const response = await fetch("../catalog/" + name + ".json");
  if (!response.ok) throw Error(response.status);
  return response.json();
}

function save(name, data) {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], {type: "application/json"}));
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 30000);
}

async function copy(text) {
  try {
    await navigator.clipboard.writeText(text);
    el("feedback").textContent = "Copied.";
  } catch {
    panel("Copy text").append(node("pre", text));
  }
}

function actions(matches) {
  fields.status.querySelector('[value="unknown"]').disabled = detailed;
  el("view-toggle").href = url(!detailed);
  const chosen = selected.size ? Array.from(selected.values()) : matches;
  const suite = suites[fields.suite.value];
  el("suite-note").replaceChildren();
  if (suite) {
    const link = node("a", fields.suite.value + " · v1");
    link.href = "suites/#" + fields.suite.value;
    el("suite-note").append(link, " · " + suite.description);
  }
  el("selection-title").textContent = selected.size ? selected.size + " selected · Export or compare" : "Export or compare";
  el("feedback").textContent = selected.size
    ? selected.size + " selected across filters" + (selected.size > 20 ? " · export to save" : "")
    : "Using all matches";
  el("reset-picks").hidden = !selected.size;
  for (const button of el("exports").querySelectorAll("button")) button.disabled = !chosen.length;
  el("share").disabled = selected.size > 20;
  el("share").onclick = () => copy(location.href);
  el("compare").disabled = chosen.length < 2 || chosen.length > 20;
  el("compare").title = "Select 2 to 20 rows to compare";
  el("compare").onclick = () => compareRows(chosen);
  el("random").onclick = () => inspectRow(chosen[Math.floor(Math.random() * chosen.length)]);
  el("manifest").onclick = () => save("npbench.json", {
    version: 1,
    instances: chosen.map(({id, sha256, problem, bks, bound, status}) =>
      ({id, sha256, problem, bks: bks ?? null, bound, status})),
  });
  el("python").onclick = () => copy("import npbench\ninstances = [npbench.get(i) for i in " +
    JSON.stringify([...new Set(chosen.map(r => r.id))], null, 2) + "]\n");
  el("bib").onclick = () => {
    const sources = new Map(chosen.map(r => [r.collection, r.source]));
    const escape = s => s.replace(/[&%$#_{}]/g, c => "\\" + c);
    copy(Array.from(sources, ([id, title]) =>
      "@misc{npbench-" + id + ",\n  title = {{" + escape(title) + "}},\n" +
      "  howpublished = {https://npbench.roars.dev/search/collection/" + id + "/}" +
      (citations[id] ? ",\n  note = {" + escape(citations[id]) + "}" : "") + "\n}"
    ).join("\n\n"));
  };
}

function node(tag, text) {
  const result = document.createElement(tag);
  result.textContent = text;
  return result;
}

function panel(title) {
  el("inspect-title").textContent = title;
  const body = node("div", "");
  el("inspect-body").replaceChildren(body);
  el("inspect").showModal();
  el("inspect").scrollTop = 0;
  return body;
}

function table(headings, values) {
  const wrap = node("div", "");
  wrap.className = "table-wrap";
  const grid = document.createElement("table");
  const header = grid.createTHead().insertRow();
  header.append(...headings.map(h => node("th", h)));
  const body = grid.createTBody();
  for (const line of values) body.insertRow().append(...line.map(v => node("td", v ?? "—")));
  wrap.append(grid);
  return wrap;
}

function compareRows(chosen) {
  panel("Compare instances").append(table(["Instance", "Problem", "Size", "Best known", "Witness", "Gap", "Edges", "Density", "Degeneracy", "Split"],
    chosen.map(r => [r.name, r.label, r.size, r.bks, r.witness, r.gap, r.features.edges,
      r.features.density?.toFixed(4), r.features.degeneracy, r.features.split])));
}

function preview(body, n, edges) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 600;
  canvas.setAttribute("aria-label", n + " vertices and " + edges.length + " edges");
  const ctx = canvas.getContext("2d");
  const point = u => {
    const t = 2 * Math.PI * (u - 1) / n - Math.PI / 2;
    return [300 + 263 * Math.cos(t), 300 + 263 * Math.sin(t)];
  };
  ctx.strokeStyle = getComputedStyle(body).color;
  ctx.globalAlpha = .4;
  for (const [u, v] of edges) {
    ctx.beginPath();
    ctx.moveTo(...point(u));
    ctx.lineTo(...point(v));
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
  ctx.font = "17px sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  for (let u = 1; u <= n; u++) {
    ctx.beginPath();
    ctx.arc(...point(u), 15, 0, Math.PI * 2);
    ctx.fillStyle = "#17644f";
    ctx.fill();
    ctx.fillStyle = "white";
    ctx.fillText(u, ...point(u));
  }
  body.append(canvas);
}

async function inspectRow(r) {
  const body = panel(r.name + " · " + r.label);
  const g = r.features;
  const link = node("a", "Instance and references");
  link.href = "collection/" + r.collection + "/#" + r.id;
  const issue = node("a", "Report an error");
  issue.href = "https://github.com/dynaroars/npbench/issues/new?title=" + encodeURIComponent(r.id + " · " + r.problem);
  body.append(link, " · ", issue);
  body.append(node("p", "SHA-256  " + r.sha256));
  if (r.year) body.append(node("p", "Latest dated source " + r.year + (r.gap > 0 && r.bks ?
    " · relative gap " + (100 * r.gap / Math.abs(r.bks)).toFixed(2) + "%" : "")));
  if (r.witness != null) {
    const button = node("button", "Download checked witness");
    const baseline = r.baselines[r.problem] != null;
    body.append(node("p", (baseline ? "Baseline" : "Feasible value") + " " + r.witness + " · Feasibility alone does not prove optimality."), button);
    button.onclick = async () => {
      try {
        let witness;
        if (r.weighted != null) {
          witness = (await catalog("weighted-witnesses"))[r.id];
        } else if (baseline) {
          const response = await fetch("../catalog/baseline-witnesses.json.gz");
          const stream = response.body.pipeThrough(new DecompressionStream("gzip"));
          const data = await new Response(stream).json();
          witness = {assignment: data[r.id][r.problem], source: "NPBench baseline", value: r.witness};
        } else {
          witness = (await catalog("graph-resources"))[r.id].witnesses[r.problem];
        }
        save(r.id + "-" + r.problem + ".json", {id: r.id, problem: r.problem, sha256: r.sha256, ...witness});
      } catch {
        button.textContent = "Download failed. Retry";
      }
    };
  }
  if (r.id === "shrd-dcst-crd-crd300-deg2") {
    body.append(node("p", "Disputed optimum. The archived value of 4472 exceeds a checked path costing 4297 rounded or 4288 truncated."));
  }
  if (!g.identity) return;
  body.append(node("h3", "Graph · " + g.split + " split"),
    node("p", g.vertices + " vertices, " + g.edges + " edges, density " + g.density.toFixed(4) +
      ", degree " + g.min_degree + "–" + g.max_degree + ", degeneracy " + g.degeneracy +
      ", components " + g.components + ", isolated vertices " + g.isolated +
      ", bipartite " + (g.bipartite ? "yes" : "no") + ", greedy colors " + g.greedy_colors + "."));
  const seen = new Set([g.identity]);
  const distance = x => Math.abs(Math.log(x.vertices / g.vertices)) +
    Math.abs(x.density - g.density) + Math.abs(x.degeneracy - g.degeneracy) / Math.max(1, g.degeneracy);
  const similar = rows.filter(x => {
    if (x.problem !== r.problem || !x.features.identity || seen.has(x.features.identity)) return false;
    seen.add(x.features.identity);
    return true;
  }).sort((a, b) => distance(a.features) - distance(b.features)).slice(0, 3);
  for (const [title, group] of [
    ["Same labeled graph", rows.filter(x => x !== r && x.features.identity === g.identity)],
    ["Complement", rows.filter(x => g.complements.includes(x.id))],
    ["Similar size, density and degeneracy", similar],
  ]) {
    if (!group.length) continue;
    body.append(node("h3", title));
    for (const x of group) {
      const button = node("button", x.filename + " · " + x.label);
      button.onclick = () => inspectRow(x);
      body.append(button, document.createElement("br"));
    }
  }
  try {
    if (g.vertices <= 50) preview(body, g.vertices, (await load("previews"))[g.identity]);
    const trials = ((await load("trials"))[g.identity] || []).filter(t => t.problem === r.problem);
    if (trials.length) body.append(node("h3", "Difficulty in archived runs"),
      node("p", "Hits count runs reaching the recorded target. Compare within a report, budget and thread count."),
      table(["Solver", "Mode", "Threads", "Seconds", "Target", "Hits", "Best", "Median", "Report"],
        trials.map(t => [t.solver, t.mode, t.threads, t.budget_s, t.bks, t.hits + "/" + t.runs, t.best, t.median, t.file])));
  } catch {
    body.append(node("p", "Could not load supplementary graph data."));
  }
}
