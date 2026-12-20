---
doc_type: contributor_guide
service: aiyo-au-nsw-cad-drawing-service
version: "1.0"
updated_at: "2026-12-19"
---

# Contributing Sheet Plugins (`aiyo-draw`)

This guide explains how architects, structural/civil/fire engineers, and software contributors add a new **one-sheet-per-file** parametric CAD/SVG drawing plugin to `aiyo-draw` in under 30 minutes—without touching core orchestration code or colliding with other contributors.

---

## 0. Mandatory Pre-Drawing Checklist (Geo-Frame, Compass & Surrounding Streets First)

Before drawing **any** building slab, elevation, louver, or 3D scene element, lock and verify the site's geographic frame first:

1. **Declare the parameter origin explicitly**: read it from the case, never from another case. `compass.x0_side` and `compass.xmax_side` in the model payload name the side of each boundary; in the bundled sample, `px = 0` is the **East** boundary, `px` grows **West**, `py = 0` is the **North** frontage and `py` grows **South**. The sheets do not yet support other orientations (ADR-001 step 4).
2. **Draw the compass rose (N / S / E / W) and surrounding streets FIRST** (the case profile lists them under `streets`) so orientation errors are impossible to miss visually.
3. **Keep 3D right-handed coordinates locked**: `+X = EAST`, `-X = WEST`, `+Y = UP`, `-Z = NORTH`, `+Z = SOUTH`, mapped from `(px, py, z)` by `wx = -(px - cx)`, `wy = z`, `wz = +(py - cy)`.
4. **Enforce orientation tests**: `validate_geo_orientation()` in `model3d.py` and `test_model3d_geo_orientation_and_neighbours()` fail immediately if neighbours or streets flip East/West or North/South.
5. **Align 2D north arrows**: on street-at-bottom plans (where North frontage sits at the bottom of the sheet), pass `angle_deg=180.0` to `Sheet79.north()` so `N*` points down toward the street rather than defaulting arbitrarily upward.

---

## 1. Hexagonal Architecture & Import Boundaries

All drawing plugins obey AIYO's strict inward dependency direction (enforced by `packages/All_Countries_Shared/tests/test_import_boundaries.py`):

| Layer | Location | What Belongs Here |
| --- | --- | --- |
| **Shared Core & Ports** | `packages/All_Countries_Shared/src/aiyo_all_countries_shared/drawing/` | `SheetMeta`, `SheetContext`, `SheetPlugin`, `SheetRegistry`, `REGISTRY`, `register_sheet` (stdlib only) |
| **Country Standards** | `packages/Australia_Shared/src/aiyo_au_shared/` | AS 1100 paper sizes, scales, line weights, abbreviations (`as1100.py`) |
| **State Adapters** | `packages/Australia_New_South_Wales_Shared/src/aiyo_au_nsw_shared/` | Chrome vector print & Open PDF Studio Desktop MCP client |
| **Discipline Plugins** | `services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/src/aiyo_au_nsw_cad_drawing/sheets/<discipline>/` | One Python file per engineering sheet (`arch/`, `struct/`, `civil/`, `fire/`, `mech/`, `land/`) |

**Rules:**
- Never import sideways between services.
- Never hardcode paths to `local_workspace/` or private client data inside a plugin.
- Never name a street, neighbour, council plan, lot or survey in a plugin. Write tokens and facts (§1.1); `test_no_case_data_in_engine.py` fails otherwise.
- Every filename must be English ASCII `snake_case` (`<id_lower>_<slug>.py`, e.g., `a404_unit_3br_enlarged.py`).

### 1.1 Case wording

`Sheet79` fills tokens in every text, note, table cell and title from the case profile. A token in capitals gives capitals.

| Write | Sample output |
| --- | --- |
| `{street}`, `{street_short}`, `{street_name}` | Example Road, Example Rd, Example |
| `{site_no}`, `{east_no}`, `{west_no}` | street numbers of the site and its neighbours |
| `{rear}`, `{rear_short}`, `{suburb}` | rear street, suburb |
| `{lep}`, `{dcp}`, `{instruments}` | council plans |
| `{east_storeys}`, `{east_ridge_m}`, `{east_wall_to_wall_m}`, `{east_wall_to_wall_mm}` | neighbour facts; same for `west_` |
| `{fact_<key>}` | a whole sentence from `facts`, such as a survey result. Prints "Not recorded" when the case has none |

In an f-string, double the braces: `f"{{street}} / {side}"`.

Where the values live:

| File | Holds |
| --- | --- |
| `<case>/02_Site_Intelligence/site_context.json` | What is true for the site, shared by every option: `lep`, `dcp`, `latitude`, `streets`, `neighbours`, `locality_plan`, `facts` |
| `<option>/01_Parameters/drawing_profile.json` | Address, street, lot, neighbour numbers |
| `<option>/option.json`, `drawing` | What belongs to one option: `controls`, `upper_setbacks_m`, `b1_deck`, `renders`, `holds` |
| `samples/sample_g9.json` | All of the above for the offline sample |

---

## 2. 30-Minute Quickstart (Zero Private Data Required)

Run all commands from the repository root using `uv`.

### 1. List currently registered sheet plugins

```bash
uv run aiyo-draw list-sheets
uv run aiyo-draw list-sheets --discipline arch
```

### 2. Scaffold a new sheet plugin

```bash
uv run aiyo-draw new-sheet \
  --discipline struct \
  --id S-101 \
  --title "Core Transfer Beam Plan" \
  --title-zh "核心筒轉移樑平面圖" \
  --scale 50
```

This creates `src/aiyo_au_nsw_cad_drawing/sheets/struct/s101_core_transfer_beam_plan.py` with a valid `@register_sheet(...)` decorator and starter A1 SVG wrapper.

### 3. Preview a single sheet in < 0.5 seconds

You do **not** need Open PDF Studio or Chrome running to iterate on a sheet. `aiyo-draw preview` uses an offline synthetic G+9 fixture by default:

```bash
uv run aiyo-draw preview A-151 --out .aiyo_preview
```

Open `.aiyo_preview/preview_A-151_R00.html` in your browser to inspect layout, labels, and scale ticks. Pass `--study <path>` only when testing against a real local project workspace.

### 4. Launch the interactive Web Sheet Catalog

Browse all 79+ registered sheets in one local UI with EN/ZH search, category filtering, pan/zoom SVG viewport, fixture switching (`sample_g9` vs `generic_g5`), and multi-sheet ZIP export:

```bash
uv run aiyo-draw serve --port 8765
```

Open `http://127.0.0.1:8765` in Chrome. See `apps/sheet_catalog/README.md` for API details.

### 5. Run offline tests and PR visual diff locally

```bash
uv run pytest \
  packages/All_Countries_Shared/tests \
  services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/tests

uv run python scripts/ci/drawing_visual_diff.py \
  --sheets A-040,A-151,A-301,A-404 \
  --out _build/visual_diff
```

Open `_build/visual_diff/visual_diff_report.html` to inspect rendered SVGs. On pull requests touching sheet plugins, `.github/workflows/drawing-visual-diff.yml` runs this check automatically against the base branch, appends `pr_summary.md` to the GitHub job summary, and uploads `_build/visual_diff` as a 14-day artifact.

---

## 3. Annotated Reference Plugin (`a404_unit_3br_enlarged.py`)

Every sheet plugin is one self-contained Python module exporting a `render(ctx: SheetContext)` function decorated with `@register_sheet(...)`:

```python
from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.floorplan import draw_unit_plan
from ...register79 import T, Sheet79


@register_sheet(
    sheet_id="A-404",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=50,
    title_en="Apartment Type 3BR — Re-Planned Bed 3 >= 3.05 m",
    title_zh="三房標準戶型 1:50 放大平面（第三臥 ≥ 3.05 m）",
    regulations=("ADG 4D-1", "NCC 2022 Class 2"),
)
def render(ctx: SheetContext) -> Sheet79:
    # 1. Construct the A1 landscape sheet (841 x 594 mm) with status/title block
    p = Sheet79("A-404", ctx.revision, ctx.model.profile)
    p.banner("R05 RE-PLANNED 3BR UNIT (L5–L8 REAR, 95 m²) — BED 3 WIDTH RESOLVED TO 3,050 mm", alert=True)
    p.north(595, 95)

    # 2. Draw geometry at exact paper scale (1:50 -> 1 m = 20 mm)
    ux, uy = 62.0, 118.0
    draw_unit_plan(p, ux, uy + 213.6, 20.0, "3BR_R05", flip_up=True, is_front=False)

    # 3. Add explicit AS 1100 dimensions, compliance table, notes, and key plan
    p.dim(ux, uy - 10, ux + 224.0, uy - 10, "11,200 mm (224.0 mm @ 1:50)")
    p.dim(ux + 4.55 * 20, uy + 224, ux + 7.60 * 20, uy + 224, "BED 3: 3,050 mm (OK)", c=T)
    p.key_plan()
    return p
```

> **Tip**: Registered plugins under `sheets/` are auto-discovered by `REGISTRY.discover("aiyo_au_nsw_cad_drawing.sheets")`. You never need to edit `run.py` or register lists manually when adding a plugin.

All **79 architectural sheets** (`A-000`–`A-907`) are now standalone one-sheet-per-file plugins under `sheets/arch/`, powered by the case-agnostic `BuildingModel` (`model.py`, aliased as `Stack` for backward compatibility). Representative starting examples:
- `sheets/arch/a040_site_plan_setbacks.py` — Site plan, setbacks, and point-cloud wall-to-wall callout (1:200)
- `sheets/arch/a151_b1_ev_parking.py` — B1 EV lateral parking 18-bay vs 15-bay tolerance comparison (1:100)
- `sheets/arch/a404_unit_3br_enlarged.py` — Re-planned 3BR apartment with net room dimensions (1:50)
- `sheets/arch/a301_longitudinal_section_aa.py` — Longitudinal section through dual-stair core & transfer beam (1:100)

---

## 4. Reusable Drawing Primitives & Helpers

### `Sheet79` canvas methods (`register79.py`)

Coordinates are in **A1 paper millimetres** (`x` in `0..841`, `y` in `0..594`). Drawing area is `x: 24..626`, `y: 54..534`; right notes column is `x: 653..816`.

| Method | Purpose |
| --- | --- |
| `box(x, y, w, h, fill, stroke, lw, dash)` | Draw rectangle (supports SVG hatch fills such as `url(#hatch-conc)`) |
| `line(x1, y1, x2, y2, c, lw, dash)` | Draw straight line |
| `poly(pts, fill, stroke, lw)` / `polyline(pts, stroke, lw, dash)` | Draw closed polygon or open path |
| `dim(x1, y1, x2, y2, label, offset, c)` | Draw AS 1100 tick dimension line with centered label |
| `ref(x, y, tag, target_sheet)` | Draw cross-page reference bubble with clickable PDF link |
| `north(x, y)` | Draw indicative north arrow (`N*`) |
| `grid_plan(x, y, w, h)` | Draw structural grid lines (`A/B/C`, `1/2/3/4`) |
| `table(x, y, cols, rows, row_h, font_size)` | Draw styled schedule/compliance table |
| `banner(text, alert=False)` | Draw top status banner across drawing zone |
| `note(title, body, c)` | Append wrapped engineering note in the right sidebar |
| `key_plan(highlight="building")` | Draw site orientation mini-map at bottom-right |

### Shared drawing components (`components/`)

| Module | Helpers | Purpose |
| --- | --- | --- |
| `components/site.py` | `draw_site_context` | Lot polygon, street frontage, and East/West neighbour footprints |
| `components/floorplan.py` | `draw_core_detail`, `draw_unit_plan`, `draw_typical_floor`, `draw_operational_plan` | Dual-stair core, parametric apartments (`1BR`/`2BR`/`3BR_R05`/`2BR_L9`), typical floors & operational overlays |
| `components/elevation.py` | `draw_level_datums`, `draw_short_elevation`, `draw_long_elevation`, `draw_streetscape_sheet`, `draw_section_standard`, `draw_enlarged_section`, `draw_balcony_or_parapet_detail`, `draw_render_sheet` | Dynamic elevations, sections, 1:10 construction details, and render layouts |
| `components/analysis.py` | `draw_unit_study`, `draw_solar_vent`, `draw_shadow_diagram`, `draw_vfts_sheet`, `draw_height_separation`, `draw_site_works` | Unit studies, solar/ventilation matrices, shadows, View From The Sun, separation & site works |

---

## 5. Pull Request & QA Checklist

Before opening a PR for a new or updated sheet plugin, confirm:

- [ ] One sheet per Python file under `sheets/<discipline>/` with ASCII `snake_case` naming.
- [ ] `@register_sheet(...)` includes `sheet_id`, `discipline`, `jurisdiction`, `scale`, `title_en`, `title_zh`, and relevant `regulations`.
- [ ] Generated SVG parses cleanly with `xml.etree.ElementTree.fromstring`.
- [ ] Paper dimensions match declared scale (e.g., `1:100` → `1 m = 10.0 mm`, `1:50` → `1 m = 20.0 mm`, `1:200` → `1 m = 5.0 mm`).
- [ ] No hardcoded paths to `local_workspace/` or private addresses; works with `aiyo-draw preview` offline fixture.
- [ ] Retains `CONCEPT REVIEW` / `NOT FOR DA OR CONSTRUCTION` status stamping for unapproved concept sheets.
- [ ] `uv run pytest packages/All_Countries_Shared/tests services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/tests` passes with zero import-boundary errors.
