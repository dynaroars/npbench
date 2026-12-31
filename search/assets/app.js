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
  if (old.length > 1 && key !== "family") select.add(new Option(old.map(id => choices[id]).join(", "), old.join(",")));
  for (const [id, label] of Object.entries(choices)) select.add(new Option(label, id));
}

function url(view) {
  const query = new URLSearchParams();
  for (const [key, value] of new FormData(form)) if (value) query.set(key, value);
  if (view) {
    query.set("view", "results");
    if (query.get("status") === "unknown") query.delete("status");
  }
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
  return rows.filter(r => {
    if (detailed && !r.known) return false;
    if (q && !terms.every(term => Object.hasOwn(aliases, term)
      ? aliases[term] === r.problem : term && r.search.includes(term))) return false;
    if (fields.problem.value && !problems.includes(r.problem)) return false;
    if (fields.collection.value && !collections.includes(r.collection)) return false;
    if (fields.family.value && fields.family.value !== r.family) return false;
    if (fields.status.value && fields.status.value !== r.state && fields.status.value !== r.status) return false;
    if ((!isNaN(min) || !isNaN(max)) && r.size == null) return false;
    return !(r.size < min || r.size > max);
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
    const section = doc.getElementById("sources-" + r.problem)?.nextElementSibling;
    if (!section?.classList.contains("evidence")) throw Error("Missing sources");
    if (el("citation-page").href === href) content.replaceChildren(section);
  } catch {
    if (el("citation-page").href === href) content.textContent = "Open the instance page below to see its sources.";
  }
}

function sourceLink(r, key, path, value) {
  const link = document.createElement("a");
  link.href = path + "#sources-" + r.problem;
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
  const path = "instance/" + encodeURIComponent(r.id) + "/";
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
      cell.append(link);
      if (r.collection === "dimacs-ii-clique-ftp-mirror") {
        const mirror = document.createElement("small");
        mirror.textContent = " (FTP mirror)";
        cell.append(mirror);
      }
      const text = document.createElement("span");
      text.className = "mobile";
      text.textContent = r.label + (r.size == null ? "" : " · " + number.format(r.size));
      cell.append(text);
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
  for (const [key, view] of [["benchmarks", false], ["results", true]]) {
    const link = el(key);
    link.href = url(view);
    if (view === detailed) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  history.replaceState(null, "", url(detailed));
}

async function load(name) {
  const response = await fetch("assets/" + name + ".json?v=audit1");
  if (!response.ok) throw Error(response.status);
  return response.json();
}

async function init() {
  const [data, facets] = await Promise.all([load("search-index"), load("facets")]);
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
    if (input.closest("details") && input.value) el("advanced").open = true;
  }
  if (detailed && fields.status.value === "unknown") {
    detailed = false;
    warnings.push("view");
  }
  if (warnings.length) {
    el("filter-warning").hidden = false;
    el("filter-warning").textContent = "Could not apply all bookmarked filters (" + warnings.join(", ") + "). Check the selected filters.";
  }
  fields.status.querySelector('[value="unknown"]').disabled = detailed;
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
      rows.push({...item, ...result, name, problem, label, state, source, search, known: !!result});
    }
  }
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
