const state = {
  sheets: [],
  categories: [],
  fixtures: [],
  activeCategory: "All",
  searchQuery: "",
  activeFixture: "sample_g9",
  activeSheetId: null,
  activeSvgText: "",
  activeFilename: "",
  selected: new Set(),
  zoom: 1,
  fitZoom: 1,
  panX: 0,
  panY: 0,
  isDragging: false,
  dragStartX: 0,
  dragStartY: 0,
};

const els = {
  countBadge: document.getElementById("sheet-count-badge"),
  fixtureSelect: document.getElementById("fixture-select"),
  searchInput: document.getElementById("search-input"),
  categoryFilters: document.getElementById("category-filters"),
  selectedCount: document.getElementById("selected-count"),
  btnSelectVisible: document.getElementById("btn-select-visible"),
  btnClearSelection: document.getElementById("btn-clear-selection"),
  btnExportZip: document.getElementById("btn-export-zip"),
  sheetList: document.getElementById("sheet-list"),
  activeSheetId: document.getElementById("active-sheet-id"),
  activeTitleEn: document.getElementById("active-title-en"),
  activeScalePill: document.getElementById("active-scale-pill"),
  renderTimePill: document.getElementById("render-time-pill"),
  activeRegTags: document.getElementById("active-reg-tags"),
  btnZoomOut: document.getElementById("btn-zoom-out"),
  btnZoomFit: document.getElementById("btn-zoom-fit"),
  btnZoom100: document.getElementById("btn-zoom-100"),
  btnZoomIn: document.getElementById("btn-zoom-in"),
  zoomReadout: document.getElementById("zoom-readout"),
  btnDownloadSvg: document.getElementById("btn-download-svg"),
  stage: document.getElementById("stage"),
  svgWrapper: document.getElementById("svg-wrapper"),
  viewportMessage: document.getElementById("viewport-message"),
  statusFixture: document.getElementById("status-fixture"),
};

function showMessage(text, isError = false) {
  if (!text) {
    els.viewportMessage.classList.add("hidden");
    els.viewportMessage.classList.remove("error");
    return;
  }
  els.viewportMessage.textContent = text;
  els.viewportMessage.classList.remove("hidden");
  els.viewportMessage.classList.toggle("error", isError);
}

function getFilteredSheets() {
  const q = state.searchQuery.trim().toLowerCase();
  return state.sheets.filter((sheet) => {
    if (state.activeCategory !== "All" && sheet.category !== state.activeCategory) {
      return false;
    }
    if (!q) {
      return true;
    }
    const haystack = [
      sheet.sheet_id,
      sheet.title_en,
      sheet.category,
      sheet.discipline,
      ...sheet.regulations,
    ]
      .join(" ")
      .toLowerCase();
    return haystack.includes(q);
  });
}

const NO_DRAWINGS = "No drawings generated for this option yet";

function updateFixtureStatus() {
  const fx = state.fixtures.find((item) => item.id === state.activeFixture);
  if (!fx) {
    els.statusFixture.textContent = "—";
    return;
  }
  const link = document.querySelector('a[href^="/3d"]');
  link.href = `/3d?fixture=${encodeURIComponent(fx.id)}`;
  link.style.display = fx.has_3d ? "" : "none";
  document.title = `${fx.label} — Drawings`;
  document.getElementById("option-name").textContent = fx.label;
  const f = fx.summary;
  els.statusFixture.textContent = f
    ? `${fx.label} · Site ${f.site_area_m2} m² · ${f.levels} levels · ${f.units} homes · H ${f.height_m} m`
    : fx.label;
}

function renderCategories() {
  const allCats = ["All", ...state.categories];
  els.categoryFilters.replaceChildren();
  for (const cat of allCats) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "chip" + (cat === state.activeCategory ? " active" : "");
    btn.textContent = cat;
    btn.addEventListener("click", () => {
      state.activeCategory = cat;
      renderCategories();
      renderSheetList();
    });
    els.categoryFilters.appendChild(btn);
  }
}

function updateSelectionUI() {
  const count = state.selected.size;
  els.selectedCount.textContent = `${count} selected`;
  els.btnExportZip.disabled = count === 0;
}

function renderSheetList() {
  const filtered = getFilteredSheets();
  els.countBadge.textContent = `${filtered.length}/${state.sheets.length}`;
  els.sheetList.replaceChildren();

  if (filtered.length === 0) {
    const empty = document.createElement("div");
    empty.className = "empty-list";
    empty.textContent = state.sheets.length ? "No matching sheets." : NO_DRAWINGS;
    els.sheetList.appendChild(empty);
    return;
  }

  const frag = document.createDocumentFragment();
  for (const sheet of filtered) {
    const row = document.createElement("div");
    row.className = "sheet-item" + (sheet.sheet_id === state.activeSheetId ? " active" : "");
    row.setAttribute("role", "option");
    row.setAttribute("aria-selected", sheet.sheet_id === state.activeSheetId ? "true" : "false");
    row.dataset.sheetId = sheet.sheet_id;

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.className = "sheet-checkbox";
    checkbox.checked = state.selected.has(sheet.sheet_id);
    checkbox.setAttribute("aria-label", `Select ${sheet.sheet_id}`);
    checkbox.addEventListener("click", (evt) => {
      evt.stopPropagation();
      if (checkbox.checked) {
        state.selected.add(sheet.sheet_id);
      } else {
        state.selected.delete(sheet.sheet_id);
      }
      updateSelectionUI();
    });

    const body = document.createElement("div");
    const top = document.createElement("div");
    top.className = "sheet-card-top";

    const idSpan = document.createElement("span");
    idSpan.className = "sheet-card-id";
    idSpan.textContent = sheet.sheet_id;

    const scaleSpan = document.createElement("span");
    scaleSpan.className = "sheet-card-scale";
    scaleSpan.textContent = sheet.scale_label;
    top.append(idSpan, scaleSpan);

    const enDiv = document.createElement("div");
    enDiv.className = "sheet-card-en";
    enDiv.textContent = sheet.title_en;

    body.append(top, enDiv);
    row.append(checkbox, body);
    row.addEventListener("click", () => {
      loadSheet(sheet.sheet_id);
    });
    frag.appendChild(row);
  }
  els.sheetList.appendChild(frag);
}

function applyTransform() {
  els.svgWrapper.style.transform =
    `translate(${state.panX}px, ${state.panY}px) scale(${state.zoom})`;
  const pct = Math.round(state.zoom * 100);
  els.zoomReadout.textContent = `${pct}%`;
}

function fitToViewport() {
  const rect = els.stage.getBoundingClientRect();
  if (rect.width <= 0 || rect.height <= 0) {
    return;
  }
  const pad = 40;
  const scaleX = (rect.width - pad) / 841;
  const scaleY = (rect.height - pad) / 594;
  state.fitZoom = Math.max(0.3, Math.min(scaleX, scaleY, 2.0));
  state.zoom = state.fitZoom;
  state.panX = 0;
  state.panY = 0;
  applyTransform();
}

function setZoom(nextZoom) {
  state.zoom = Math.max(0.35, Math.min(4.0, nextZoom));
  applyTransform();
}

function updateActiveHeader(sheet, elapsedMs) {
  els.activeSheetId.textContent = sheet.sheet_id;
  els.activeTitleEn.textContent = sheet.title_en;
  els.activeScalePill.textContent = sheet.scale_label;
  els.renderTimePill.textContent = elapsedMs != null ? `${Math.round(elapsedMs)} ms` : "—";
  els.activeRegTags.replaceChildren();
  for (const reg of sheet.regulations) {
    const tag = document.createElement("span");
    tag.className = "reg-tag";
    tag.textContent = reg;
    els.activeRegTags.appendChild(tag);
  }
}

async function loadSheet(sheetId) {
  const sheet = state.sheets.find((item) => item.sheet_id === sheetId);
  if (!sheet) {
    return;
  }
  state.activeSheetId = sheetId;
  renderSheetList();
  showMessage(`Rendering ${sheetId}…`);

  const t0 = performance.now();
  const url = `/api/sheets/${encodeURIComponent(sheetId)}.svg?fixture=${encodeURIComponent(state.activeFixture)}`;
  try {
    const res = await fetch(url);
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    const svgText = await res.text();
    if (state.activeSheetId !== sheetId || !state.sheets.includes(sheet)) {
      return;
    }
    const parser = new DOMParser();
    const doc = parser.parseFromString(svgText, "image/svg+xml");
    const parseErr = doc.querySelector("parsererror");
    if (parseErr) {
      throw new Error("Invalid SVG XML");
    }
    const svgEl = doc.documentElement;
    els.svgWrapper.replaceChildren(document.importNode(svgEl, true));
    state.activeSvgText = svgText;
    state.activeFilename = sheet.filename;
    els.btnDownloadSvg.disabled = false;
    updateActiveHeader(sheet, performance.now() - t0);
    fitToViewport();
    showMessage("");
  } catch (err) {
    showMessage(`Failed to render ${sheetId}: ${err.message}`, true);
  }
}

function wireEvents() {
  els.fixtureSelect.addEventListener("change", () => {
    state.activeFixture = els.fixtureSelect.value;
    history.replaceState(null, "", `/?fixture=${encodeURIComponent(state.activeFixture)}`);
    loadFixture(state.activeSheetId).catch((err) => showMessage(`Failed to load drawings: ${err.message}`, true));
  });

  els.searchInput.addEventListener("input", () => {
    state.searchQuery = els.searchInput.value;
    renderSheetList();
  });

  els.btnSelectVisible.addEventListener("click", () => {
    for (const sheet of getFilteredSheets()) {
      state.selected.add(sheet.sheet_id);
    }
    updateSelectionUI();
    renderSheetList();
  });

  els.btnClearSelection.addEventListener("click", () => {
    state.selected.clear();
    updateSelectionUI();
    renderSheetList();
  });

  els.btnExportZip.addEventListener("click", () => {
    if (state.selected.size === 0) {
      return;
    }
    const ids = Array.from(state.selected).sort().join(",");
    const url =
      `/api/export/bundle?sheets=${encodeURIComponent(ids)}` +
      `&fixture=${encodeURIComponent(state.activeFixture)}`;
    window.location.href = url;
  });

  els.btnDownloadSvg.addEventListener("click", () => {
    if (!state.activeSvgText) {
      return;
    }
    const blob = new Blob([state.activeSvgText], { type: "image/svg+xml;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = state.activeFilename || `${state.activeSheetId}.svg`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  });

  els.btnZoomOut.addEventListener("click", () => setZoom(state.zoom * 0.8));
  els.btnZoomIn.addEventListener("click", () => setZoom(state.zoom * 1.25));
  els.btnZoom100.addEventListener("click", () => {
    state.panX = 0;
    state.panY = 0;
    setZoom(1.0);
  });
  els.btnZoomFit.addEventListener("click", fitToViewport);

  els.stage.addEventListener("wheel", (evt) => {
    evt.preventDefault();
    const factor = evt.deltaY < 0 ? 1.12 : 0.89;
    setZoom(state.zoom * factor);
  }, { passive: false });

  els.stage.addEventListener("pointerdown", (evt) => {
    if (evt.button !== 0) {
      return;
    }
    state.isDragging = true;
    state.dragStartX = evt.clientX - state.panX;
    state.dragStartY = evt.clientY - state.panY;
    els.stage.classList.add("dragging");
    els.stage.setPointerCapture(evt.pointerId);
  });

  els.stage.addEventListener("pointermove", (evt) => {
    if (!state.isDragging) {
      return;
    }
    state.panX = evt.clientX - state.dragStartX;
    state.panY = evt.clientY - state.dragStartY;
    applyTransform();
  });

  const endDrag = () => {
    state.isDragging = false;
    els.stage.classList.remove("dragging");
  };
  els.stage.addEventListener("pointerup", endDrag);
  els.stage.addEventListener("pointercancel", endDrag);

  window.addEventListener("resize", fitToViewport);

  document.addEventListener("keydown", (evt) => {
    if (document.activeElement === els.searchInput) {
      return;
    }
    if (evt.key !== "ArrowDown" && evt.key !== "ArrowUp") {
      return;
    }
    const filtered = getFilteredSheets();
    if (filtered.length === 0) {
      return;
    }
    evt.preventDefault();
    const idx = filtered.findIndex((s) => s.sheet_id === state.activeSheetId);
    const nextIdx =
      evt.key === "ArrowDown"
        ? Math.min(filtered.length - 1, idx + 1)
        : Math.max(0, idx - 1);
    const nextSheet = filtered[nextIdx];
    if (nextSheet && nextSheet.sheet_id !== state.activeSheetId) {
      loadSheet(nextSheet.sheet_id);
      const row = els.sheetList.querySelector(`[data-sheet-id="${nextSheet.sheet_id}"]`);
      if (row) {
        row.scrollIntoView({ block: "nearest" });
      }
    }
  });
}

function fillFixtureSelect() {
  els.fixtureSelect.replaceChildren();
  for (const name of [...new Set(state.fixtures.map((f) => f.group))]) {
    const group = document.createElement("optgroup");
    group.label = name;
    for (const fx of state.fixtures.filter((f) => f.group === name)) {
      const opt = document.createElement("option");
      opt.value = fx.id;
      opt.textContent = `${fx.label} (${fx.sheet_count ? `${fx.sheet_count} drawings` : "no drawings yet"})`;
      group.appendChild(opt);
    }
    els.fixtureSelect.appendChild(group);
  }
}

// The list always belongs to the selected option. It never falls back to another scheme's sheets.
async function loadFixture(wantedSheet) {
  const asked = state.activeFixture;
  const res = await fetch(`/api/sheets${asked ? `?fixture=${encodeURIComponent(asked)}` : ""}`);
  const payload = await res.json();
  if (!res.ok) {
    throw new Error(payload.error || `HTTP ${res.status}`);
  }
  if (state.activeFixture !== asked) {
    return;
  }
  state.fixtures = payload.fixtures;
  state.activeFixture = payload.fixture;
  state.sheets = payload.sheets;
  state.categories = payload.categories;
  state.activeCategory = "All";
  state.activeSheetId = null;
  state.selected.clear();
  document.getElementById("status-paper").textContent = payload.paper;
  fillFixtureSelect();
  els.fixtureSelect.value = state.activeFixture;
  updateFixtureStatus();
  renderCategories();
  updateSelectionUI();
  renderSheetList();
  const first = state.sheets.find((s) => s.sheet_id === wantedSheet) ?? state.sheets[0];
  if (first) {
    await loadSheet(first.sheet_id);
    return;
  }
  els.svgWrapper.replaceChildren();
  state.activeSvgText = null;
  els.btnDownloadSvg.disabled = true;
  els.activeSheetId.textContent = "—";
  els.activeTitleEn.textContent = "No drawings";
  els.activeScalePill.textContent = "—";
  els.renderTimePill.textContent = "—";
  els.activeRegTags.replaceChildren();
  showMessage(NO_DRAWINGS);
}

async function init() {
  wireEvents();
  const params = new URLSearchParams(window.location.search);
  state.activeFixture = params.get("fixture");
  try {
    await loadFixture(params.get("sheet"));
  } catch (err) {
    showMessage(`Failed to load catalog: ${err.message}`, true);
  }
}

init();
