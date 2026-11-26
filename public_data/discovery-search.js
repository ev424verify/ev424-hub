"use strict";

(() => {
  const queryInput = document.getElementById("q");
  const list = document.getElementById("entries");
  const elements = new Map(Array.from(list.children, row => [row.id, row]));
  const status = document.getElementById("result");
  const sourceCatalog = document.getElementById("source-catalog");
  const params = new URLSearchParams(location.search);
  const normalize = value => value.normalize("NFC").trim().toLowerCase();
  const roleLabels = {
    issuance_pdf: "PDF fingerprint at issuance",
    issuance_result: "Issuance result fingerprint",
    revalidation_pdf: "File fingerprint observed at revalidation",
    entry_json: "Entry JSON checksum",
    legacy_lookup: "Legacy catalog lookup value",
  };
  let model;
  let failure = false;
  queryInput.value = params.get("q") || "";

  function filter() {
    const term = normalize(queryInput.value);
    list.dataset.searching = String(Boolean(term));
    if (!model) {
      sourceCatalog.hidden = !failure;
      status.textContent = failure
        ? "Search index unavailable. The published list below is still readable."
        : term ? "Loading search index…" : elements.size + " public records";
      return;
    }
    const isDigest = /^[a-f0-9]{64}$/.test(term);
    const isFullId = /^ev424-entry-\d{6}$/.test(term);
    let count = 0;
    for (const item of model.items) {
      const row = elements.get(item.entry_id);
      const matches = isDigest ? item.fingerprints.filter(fingerprint => fingerprint.value === term) : [];
      const hit = isDigest ? matches.length > 0
        : isFullId ? normalize(item.entry_id) === term
        : item.search_terms.some(field => normalize(field).includes(term));
      row.hidden = !hit;
      if (hit) count++;
      const explanation = row.querySelector(".match");
      explanation.textContent = Array.from(new Set(matches.map(
        item => roleLabels[item.role] + (item.date ? " · " + item.date : ""),
      ))).join(" | ");
      explanation.hidden = matches.length === 0;
    }
    sourceCatalog.hidden = count > 0;
    status.textContent = !term ? count + " public records"
      : count ? count + " matching record" + (count === 1 ? "" : "s") + " · showing all"
      : "No matching records in this snapshot.";
  }

  queryInput.addEventListener("input", filter);
  document.getElementById("search").addEventListener("submit", event => {
    event.preventDefault();
    const query = queryInput.value.trim();
    const id = query.toUpperCase();
    if (model && /^EV424-ENTRY-\d{6}$/.test(id) && elements.has(id)) {
      location.assign("/?q=" + encodeURIComponent(id));
      return;
    }
    const url = new URL(location.href);
    if (query) url.searchParams.set("q", query);
    else url.searchParams.delete("q");
    if (url.href !== location.href) history.pushState(null, "", url);
    filter();
  });
  window.addEventListener("popstate", () => {
    queryInput.value = new URLSearchParams(location.search).get("q") || "";
    filter();
  });
  filter();
  fetch("/public_data/discovery.json", {cache: "no-cache"}).then(response => {
    if (!response.ok) throw new Error("Index unavailable");
    return response.json();
  }).then(index => {
    const revision = document.querySelector('meta[name="ev424-input-revision"]').content;
    if (index.schema_version !== "EV424_DISCOVERY_V1" || index.input_revision !== revision ||
        index.count !== elements.size || index.items.length !== index.count ||
        !index.items.every(item => elements.has(item.entry_id))) {
      throw new Error("Index version mismatch");
    }
    model = index;
    filter();
  }).catch(() => {
    model = null;
    failure = true;
    for (const row of elements.values()) row.hidden = false;
    filter();
  });
})();
