---
doc_type: architecture_decision_record
id: ADR-001
title: Drawing Engine Layering (Global Core, Country Packs, Sheet Sets, Cases)
status: Accepted
version: "1.0"
updated_at: "2026-12-20"
related: "system_architecture.md"
---

# ADR-001 · Drawing Engine Layering

## 1. Context

AIYO produces 2D drawing sets (SVG, PDF, DXF) for NSW development feasibility and DA work. The plumbing already looks like an engine:

- a cross-country one-sheet-per-file plugin registry whose `SheetMeta` carries a `jurisdiction` field ([`drawing/plugins.py`](https://github.com/jason660519/aiyo-engine/blob/main/packages/All_Countries_Shared/src/aiyo_all_countries_shared/drawing/plugins.py));
- AS 1100 line weights, scales and paper sizes ([`as1100.py`](https://github.com/jason660519/aiyo-engine/blob/main/packages/Australia_Shared/src/aiyo_au_shared/as1100.py));
- set-level checks for duplicate sheet numbers, scale compliance and broken cross-references ([`check.py`](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/src/aiyo_au_nsw_cad_drawing/check.py));
- a visual diff on every pull request ([`drawing-visual-diff.yml`](https://github.com/jason660519/aiyo-engine/blob/main/.github/workflows/drawing-visual-diff.yml)).

The drawing content is not yet general:

1. **Case data in engine code** (fixed by step 1). Before it, 62 source files in the [CAD drawing service](https://github.com/jason660519/aiyo-engine/tree/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/src/aiyo_au_nsw_cad_drawing) mentioned `Union` or `Penrith`. The service docs ([`contributing_sheets.md`](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/contributing_sheets.md), [`drawing_workflow.md`](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/drawing_workflow.md)) hardcoded that site's orientation and street names.
2. **A narrow building model.** [`model.py`](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/src/aiyo_au_nsw_cad_drawing/model.py) describes one rectangular slab with one core, stacked `G, L1 … Ln`. It cannot express polygonal footprints, stepped setbacks that change the plan shape, or more than one building.
3. **A fixed sheet list.** The 79-sheet register ([`full79.py`](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/src/aiyo_au_nsw_cad_drawing/full79.py), [`register79.py`](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/src/aiyo_au_nsw_cad_drawing/register79.py)) assumes a G+9 option with a basement. Other options (for example the G+8 shop top housing option with no basement) fall back to it.
4. **Standards mixed with code.** Drawing conventions live as Python constants without per-value clause citations. That makes them hard to audit against the standard and hard for non-programmers to contribute.
5. **No second country.** The [Taipei CAD drawing service](https://github.com/jason660519/aiyo-engine/tree/main/services/TW/Taiwan_Taipei_City_Property_CAD_Drawing_Service) has no code, so the country abstraction has never been tested. The [`landscape`](https://github.com/jason660519/aiyo-engine/tree/main/packages/All_Countries_Shared/src/aiyo_all_countries_shared/landscape) package is an empty scaffold.

[Vision](../01_requirements/vision.md) names multi-jurisdiction coverage, traceable evidence and CAD/3D output as the moat. This ADR sets the architecture that makes the drawing part of that claim true.

## 2. Decision

### 2.1 The engine is a deterministic compiler; AI edits the model, not the linework

```
design intent ──► Building Model (JSON) ──► view generators ──► renderers ──► SVG / PDF / DXF (later IFC)
      ▲                                          │
      └──────── AI vision QA on rendered sheets ◄┘
```

- Every line on a sheet is produced by deterministic code from the building model plus the active standard pack. The same inputs always give byte-comparable output.
- AI has two jobs: (a) create or modify the building model (layout, unit mix, parking, landscape intent) as structured JSON that the schema validates; (b) review the rendered sheets visually and report defects as model or code changes.
- AI never draws linework directly. Hand-drawn AI output is not reproducible, cannot be tested, and its token cost scales with every sheet and every revision, which works against the service fee schedule.

### 2.2 Five layers

| Layer | Owns | Contains no | Home (target) |
| --- | --- | --- | --- |
| **L0 Global core** | Building model schema (site, levels, polygonal footprints, spaces, walls, openings, cores, parking, landscape); view generators (plan cut, section, elevation, site plan, area schedules); renderers (SVG, PDF, DXF, later IFC); plugin registry; check framework; visual diff. **Solvers** that write into the model: landscape planner, parking layout, massing, sun and shadow, unit mix. | Country standards, regulation values, case data | [`packages/All_Countries_Shared`](https://github.com/jason660519/aiyo-engine/tree/main/packages/All_Countries_Shared) (split into dedicated drawing-core and solver packages once they outgrow it) |
| **L1 Country standard pack** | Drawing conventions as data: line weights, layers, symbols and hatches, dimension style, title block, sheet numbering scheme, scales, paper, units, drawing language. National building rules used by checks. Examples: AU = AS 1100 + NCC/BCA + AS 2890; TW = CNS 11567 + 建築技術規則; US = NCS. | State or council rules, case data | `packages/<Country>_Shared/` (AU today: [`Australia_Shared`](https://github.com/jason660519/aiyo-engine/tree/main/packages/Australia_Shared)) |
| **L2 State / council pack** | Which drawings a lodgement requires (for example NSW DA submission requirements per council); state and council controls used by checks (ADG, LEP, DCP). | Case data | `packages/<Country>_<State>_Shared/` (NSW today: [`Australia_New_South_Wales_Shared`](https://github.com/jason660519/aiyo-engine/tree/main/packages/Australia_New_South_Wales_Shared)) |
| **L3 Sheet-set template** | A sheet set per building type and lodgement (for example "NSW residential flat building DA set", "NSW shop top housing DA set"). The sheet list is **expanded from the model**: number of levels, basement or not, number of buildings. Nothing is hardcoded to 79 sheets. | Case data | The country/state drawing service, for example [`Australia_New_South_Wales_Property_CAD_Drawing_Service`](https://github.com/jason660519/aiyo-engine/tree/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service) |
| **L4 Case** | Site, options, model JSON, `drawing_profile.json`, per-case overrides, issued revisions. | — | `local_workspace/<case>/` (gitignored), later the production store |

Rules:

1. Dependencies point downward only (L4 → L3 → L2 → L1 → L0), consistent with the existing [import boundary test](https://github.com/jason660519/aiyo-engine/blob/main/packages/All_Countries_Shared/tests/test_import_boundaries.py).
2. Addresses, street names, site bearings, lot IDs and option IDs exist only in L4. Engine code (L0–L3) reads them from the case. This is about generality, not secrecy: case material that is public on purpose (such as the 64 Union Rd case study) can still live in `case_studies/` or the README.
3. Standard and regulation values in L1 and L2 are **data files with a schema**, and every value cites its source clause (for example `AS 1100.101 §x.y`). Logic that applies them stays in Python. Values marked "to be verified" stay flagged until a qualified reviewer confirms them.
4. A country is supported only when its L1 pack passes the same L0 test suite as AU. A second country (TW) is the proof that the abstraction holds.

### 2.3 Where the moat is

The renderer alone is not defensible; open libraries (ezdxf, IfcOpenShell) and commercial tools already render drawings from models. The defensible assets are the ones that compound with every case:

- jurisdiction packs (L1, L2) with clause-level traceability, per council;
- the [pitfalls register](https://github.com/jason660519/aiyo-engine/blob/main/docs/04_quality/3d_pitfalls_register.md) and its guard tests;
- a backtest set of real, reviewed cases that every engine change must pass;
- sign-off by human specialists on the output.

## 3. Roadmap

Each step is a separate pull request with tests. Steps 1–3 come first because they are cheap and expose whether the layering holds.

| Step | Work | Done when |
| --- | --- | --- |
| 1 | **Remove hardcoded case data** from the CAD drawing service code and docs. Move it into the case's `drawing_profile.json` / site model. Add a guard test that fails when known case identifiers appear under `packages/` or `services/*/src/`. | **Done 2026-12-20.** Guard: `test_no_case_data_in_engine.py`. The 79 sheets and the 3D payload of the 64 Union Rd G+9 case are byte-identical before and after. |
| 2 | **Sheet list expanded from the model** (L3). Fixes the fallback to the G+9 set, and removes the G+9 dimensions, areas and `APT_9S` labels still written into the sheets. Validate with a second option (G+8 shop top housing, no basement). | Both options render complete, correct sheet sets from the same code. |
| 3 | **Extract the AS 1100 pack to data** with clause citations (L1), and write a **TW CNS 11567 pack skeleton** that drives at least one sheet. | One sheet renders under both AU and TW packs with no code branch on country. |
| 4 | **Generalise the building model** (L0): polygonal footprints, plan-changing setbacks, multiple buildings. This is the largest step. | Existing cases still render; a non-rectangular test site renders a full set. |
| 5 | **AI loop**: AI edits the model JSON through a validated interface; a vision QA pass reviews rendered sheets and files defects. | Token use per drawing set is measured per stage and trends down release over release. |

## 4. Consequences

- New sheets are written against the model and the standard pack, never against one site. Contributors follow [`contributing_sheets.md`](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/contributing_sheets.md), which step 1 rewrites to be case-neutral.
- Standard values become reviewable by architects without reading Python.
- Short-term cost: steps 1–2 touch most of the 79 sheet files. The visual diff makes these refactors safe.
- Token cost per drawing set falls as the engine matures, which feeds the service fee schedule.

## 5. Open questions

1. **Where the engine code is hosted.** Decided in [ADR-002](./adr_002_data_storage_paywall_open_core.md): open-core. L0–L3 move to a private repository; the public repository keeps the showcase, docs, schemas and viewer. ADR-002 also covers data storage and paid downloads.
2. **Standard pack format.** YAML or JSON with a JSON Schema; decide in step 3.
3. **IFC output.** Wanted for interoperability with architects' tools; not scheduled.
4. **Licences.** Any third-party geometry kernel or solver must pass licence review first (see the GPL review item for Sculta).
