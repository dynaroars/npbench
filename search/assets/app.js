(function () {
  "use strict";

  const ALIASES = {
    "max-cut": "maximum-cut",
    "maxcut": "maximum-cut",
    "biq mac": "maximum-cut",
    "minimum dominating set": "dominating-set",
    "dominating set": "dominating-set",
    "tsp": "traveling-salesman-problem",
    "traveling salesman": "traveling-salesman-problem",
    "0-1 knapsack": "0-1-knapsack",
    "0–1 knapsack": "0-1-knapsack",
    "mis": "maximum-independent-set",
    "independent set": "maximum-independent-set",
    "mvc": "minimum-vertex-cover",
    "vertex cover": "minimum-vertex-cover",
    "gc": "graph-coloring",
    "coloring": "graph-coloring",
    "clique": "maximum-clique",
    "dimacs": null, // handled as free-text, not a problem alias
  };

  const state = {
    q: "",
    problem: new Set(),
    collection: new Set(),
    family: "",
    vmin: null,
    vmax: null,
    status: "",
    sort: "name",
    dir: 1,
  };

  let DATA = [];

  function parseUrl() {
    const p = new URLSearchParams(location.search);
    state.q = p.get("q") || "";
    state.problem = new Set((p.get("problem") || "").split(",").filter(Boolean));
    state.collection = new Set((p.get("collection") || "").split(",").filter(Boolean));
    state.family = p.get("family") || "";
    state.vmin = p.get("vmin") ? Number(p.get("vmin")) : null;
    state.vmax = p.get("vmax") ? Number(p.get("vmax")) : null;
    state.status = p.get("status") || "";
    state.sort = p.get("sort") || "name";
    state.dir = p.get("dir") === "-1" ? -1 : 1;
  }

  function syncUrl() {
    const p = new URLSearchParams();
    if (state.q) p.set("q", state.q);
    if (state.problem.size) p.set("problem", [...state.problem].join(","));
    if (state.collection.size) p.set("collection", [...state.collection].join(","));
    if (state.family) p.set("family", state.family);
    if (state.vmin != null) p.set("vmin", state.vmin);
    if (state.vmax != null) p.set("vmax", state.vmax);
    if (state.status) p.set("status", state.status);
    if (state.sort !== "name") p.set("sort", state.sort);
    if (state.dir !== 1) p.set("dir", state.dir);
    const qs = p.toString();
    history.replaceState(null, "", qs ? "?" + qs : location.pathname);
  }

  function resolveQuery(raw) {
    const q = raw.trim().toLowerCase();
    return { text: q, aliasProblem: ALIASES.hasOwnProperty(q) ? ALIASES[q] : null };
  }

  function matches(item, q) {
    if (!q.text) return true;
    if (q.aliasProblem && item.problem.includes(q.aliasProblem)) return true;
    const hay = [
      item.name, item.filename, item.family, item.collection,
      ...item.problem,
    ].join(" ").toLowerCase();
    return hay.includes(q.text);
  }

  function applyFilters() {
    const q = resolveQuery(state.q);
    return DATA.filter((item) => {
      if (!matches(item, q)) return false;
      if (state.problem.size && !item.problem.some((p) => state.problem.has(p))) return false;
      if (state.collection.size && !state.collection.has(item.collection)) return false;
      if (state.family && item.family !== state.family) return false;
      if (state.vmin != null && (item.vertices == null || item.vertices < state.vmin)) return false;
      if (state.vmax != null && (item.vertices == null || item.vertices > state.vmax)) return false;
      if (state.status && item.status !== state.status) return false;
      return true;
    });
  }

  function sortRows(rows) {
    const { sort, dir } = state;
    return rows.slice().sort((a, b) => {
      let av = a[sort];
      let bv = b[sort];
      if (Array.isArray(av)) av = av.join(",");
      if (Array.isArray(bv)) bv = bv.join(",");
      if (av == null) av = "";
      if (bv == null) bv = "";
      if (typeof av === "number" && typeof bv === "number") return (av - bv) * dir;
      return String(av).localeCompare(String(bv), undefined, {numeric: true}) * dir;
    });
  }

  function render() {
    const rows = sortRows(applyFilters());
    document.getElementById("result-count").textContent =
      `${rows.length.toLocaleString()} of ${DATA.length.toLocaleString()} instances`;

    const tbody = document.getElementById("results-body");
    const MAX_RENDER = 500;
    const frag = document.createDocumentFragment();
    rows.slice(0, MAX_RENDER).forEach((item) => {
      const tr = document.createElement("tr");
      const statusClass = (item.status || "not_researched").replace(/[^a-z0-9_-]/gi, "");
      tr.innerHTML = `
        <td><a href="instance/${encodeURIComponent(item.id)}/index.html">${escapeHtml(item.name)}</a></td>
        <td>${item.bks ? `<a href="instance/${encodeURIComponent(item.id)}/index.html#results">${escapeHtml(item.bks)}</a>` : "—"}</td>
        <td>${item.problem.map(escapeHtml).join(", ")}</td>
        <td>${escapeHtml(item.collection)}</td>
        <td>${escapeHtml(item.family)}</td>
        <td class="num">${item.vertices ?? ""}</td>
        <td class="num">${item.edges ?? ""}</td>
        <td><span class="badge ${statusClass}">${escapeHtml(item.status || "not researched")}</span></td>
        <td>${escapeHtml(item.format)}</td>
      `;
      frag.appendChild(tr);
    });
    tbody.innerHTML = "";
    tbody.appendChild(frag);
    if (rows.length > MAX_RENDER) {
      const tr = document.createElement("tr");
      tr.innerHTML = `<td colspan="9" style="text-align:center;color:var(--muted)">
        Showing first ${MAX_RENDER.toLocaleString()} of ${rows.length.toLocaleString()} matches — narrow your search or filters to see more.</td>`;
      tbody.appendChild(tr);
    }
    syncUrl();
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));
  }

  function buildChipList(containerId, values, activeSet, onToggle) {
    const container = document.getElementById(containerId);
    container.innerHTML = "";
    values.forEach((v) => {
      const chip = document.createElement("button");
      chip.className = "chip" + (activeSet.has(v) ? " active" : "");
      chip.textContent = v;
      chip.type = "button";
      chip.addEventListener("click", () => {
        onToggle(v);
        render();
        refreshChipStates();
      });
      container.appendChild(chip);
    });
  }

  let FACETS = { problems: [], collections: [], families: [] };

  function refreshChipStates() {
    document.querySelectorAll("#f-problem .chip").forEach((el) => {
      el.classList.toggle("active", state.problem.has(el.textContent));
    });
    document.querySelectorAll("#f-collection .chip").forEach((el) => {
      el.classList.toggle("active", state.collection.has(el.textContent));
    });
  }

  function setupFilters() {
    buildChipList("f-problem", FACETS.problems, state.problem, (v) => {
      state.problem.has(v) ? state.problem.delete(v) : state.problem.add(v);
    });
    buildChipList("f-collection", FACETS.collections, state.collection, (v) => {
      state.collection.has(v) ? state.collection.delete(v) : state.collection.add(v);
    });

    const familySelect = document.getElementById("f-family");
    FACETS.families.forEach((fam) => {
      const opt = document.createElement("option");
      opt.value = fam;
      opt.textContent = fam;
      if (fam === state.family) opt.selected = true;
      familySelect.appendChild(opt);
    });
    familySelect.addEventListener("change", () => {
      state.family = familySelect.value;
      render();
    });

    document.getElementById("f-vmin").value = state.vmin ?? "";
    document.getElementById("f-vmax").value = state.vmax ?? "";
    document.getElementById("f-vmin").addEventListener("input", (e) => {
      state.vmin = e.target.value ? Number(e.target.value) : null;
      render();
    });
    document.getElementById("f-vmax").addEventListener("input", (e) => {
      state.vmax = e.target.value ? Number(e.target.value) : null;
      render();
    });

    document.getElementById("clear-filters").addEventListener("click", () => {
      state.problem.clear();
      state.collection.clear();
      state.family = "";
      state.vmin = state.vmax = null;
      state.status = "";
      familySelect.value = "";
      document.getElementById("f-vmin").value = "";
      document.getElementById("f-vmax").value = "";
      render();
      refreshChipStates();
    });

    document.querySelectorAll("#results-table thead th").forEach((th) => {
      th.addEventListener("click", () => {
        const key = th.dataset.sort;
        if (state.sort === key) {
          state.dir *= -1;
        } else {
          state.sort = key;
          state.dir = 1;
        }
        render();
      });
    });

    const q = document.getElementById("q");
    q.value = state.q;
    q.addEventListener("input", () => {
      state.q = q.value;
      render();
    });

    const quickFilters = [
      ["Classic DIMACS", () => { state.collection = new Set(["dimacs-ii-clique", "dimacs-color-coloring"]); } ],
      ["Graph Coloring", () => { state.problem = new Set(["graph-coloring"]); } ],
      ["Maximum Clique", () => { state.problem = new Set(["maximum-clique"]); } ],
      ["Vertex Cover", () => { state.problem = new Set(["minimum-vertex-cover"]); } ],
      ["Independent Set", () => { state.problem = new Set(["maximum-independent-set"]); } ],
      ["Unresolved (?)", () => { state.q = ""; state.status = "unknown"; document.getElementById("q").value = ""; } ],
    ];
    const qfContainer = document.getElementById("quick-filters");
    quickFilters.forEach(([label, apply]) => {
      const btn = document.createElement("button");
      btn.textContent = label;
      btn.addEventListener("click", () => {
        apply();
        render();
        refreshChipStates();
      });
      qfContainer.appendChild(btn);
    });
  }

  function renderStats(stats) {
    const el = document.getElementById("stats");
    el.innerHTML = `
      <div><strong>${stats.instance_count.toLocaleString()}</strong>instances</div>
      <div><strong>${stats.problem_count}</strong>problems</div>
      <div><strong>${stats.family_count}</strong>families</div>
      <div><strong>${stats.collection_count}</strong>collections</div>
    `;
  }

  async function init() {
    parseUrl();
    const [data, facets, stats] = await Promise.all([
      fetch("assets/search-index.json?v=6a99dd33").then((r) => r.json()),
      fetch("assets/facets.json?v=6a99dd33").then((r) => r.json()),
      fetch("assets/stats.json?v=6a99dd33").then((r) => r.json()),
    ]);
    DATA = data;
    FACETS = facets;
    renderStats(stats);
    setupFilters();
    render();
  }

  init();
})();
