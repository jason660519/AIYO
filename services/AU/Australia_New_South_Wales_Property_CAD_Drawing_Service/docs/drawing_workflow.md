---
doc_type: engineering_workflow
service: aiyo-au-nsw-cad-drawing-service
version: "1.0"
updated_at: "2026-12-17"
---

# AU NSW Property CAD & 3D Drawing Workflow

Generic, case-agnostic pipeline for turning a confirmed property intake into 3D massing previews (Sculta), coordinated 3D models (Blender + Python), and architectural/engineering drawing sheets (SVG / PDF / DXF / GLB).

## End-to-End Pipeline

```mermaid
flowchart TD
    A["1. User Intake (intake/domain.py)<br/>Address, Parcel selection, Purpose"] --> B["2. Planning Controls & Feasibility (G0-G2)<br/>Zoning, Lot Area, HOB, FSR, Setbacks, Parking"]
    B --> C["design_parameters.json<br/>Per-floor footprint, height, elevation, mix"]
    C --> D["3. Massing Preview (G2 / 02A)<br/>preview/contract.py + sculta_cli.py"]
    D --> E["Preview Artifacts<br/>3x PNG (top/front/iso) + 1x GLB"]
    E --> F{"4. Financial & Owner Gate (G3-G4)<br/>DCF Cashflow + Option Comparison"}
    F -- "Adjust parameters" --> C
    F -- "Owner Go" --> G["5. Detailed 3D Modelling (G5 / 03-04)<br/>Blender + Python (core, walls, openings, units)"]
    G --> H["6. Independent Verification (04)<br/>Reconcile GFA, FSR, unit count, clearances"]
    H -- "Discrepancy found" --> G
    H -- "Verified" --> I["7. Sheet Extraction & Review (05-06)<br/>SVG -> PDF sheets (pdf.py) / DXF / GLB"]
    I --> J["Browser Review (Chrome)<br/>Verify scale, north, revision, dimensions"]
```

## Stage Responsibilities & Data Contracts

### Stage 1 — Intake (`G0`)
- **Owner**: User + `packages/All_Countries_Shared` (`intake/domain.py`).
- **Inputs**: Property address / parcel IDs, included vs. excluded lots, development purpose, and optional survey/title uploads.
- **Rule**: Preserve all original uploads untouched. Never treat missing values as zero.

### Stage 2 — Planning Controls & Parameterisation (`G1–G2`)
- **Owner**: Feasibility & Planning Controls Engine (`services/AU/.../Feasibility_Report_Service` + `packages/Australia_New_South_Wales_Shared`).
- **Outputs**: A single source-of-truth parameter file (`design_parameters.json`) containing site dimensions, setbacks, storey heights, basement levels, parking targets, and dwelling mix.
- **Coordinate Convention**: Local metres (`x-east, y-north, z-up`), `G` starts at elevation `0.0 m`, upper storeys accumulate positively, basements subtract negatively.

### Stage 3 — 3D Massing Preview via Sculta (`G2 / 02A`)
- **Owner**: `packages/All_Countries_Shared` (`massing_3d/contract.py`, `massing_3d/sculta_cli.py`, `massing_3d/verify.py`).
- **Contract (`aiyo_preview v1.1`)**: Sculta is invoked as an external GPL OS process (never imported as a Python/Node dependency). It consumes only pure per-floor geometry (`floors[]`: `id`, `outline_m`, `elevation_m`, `height_m`) and outputs validated `PNG` views (`north-up`, `street-south`, `iso`) plus a shared `GLB` model.
- **Boundary**: Sculta outputs are **envelope previews only** — never certified GFA, statutory compliance, or construction drawings.

### Stage 4 — Financial & Owner Gate (`G3–G4`)
- **Owner**: Feasibility & DCF Cashflow review.
- **Rule**: Detailed Blender modelling does **not** begin until the owner records an explicit Go decision on a frozen parameter revision. Any parameter tweak (e.g., increasing a setback) must mark downstream artifacts stale until rerun.

### Stage 5 — Detailed Modelling & Independent Verification (`G5 / 03–04`)
- **Owner**: CAD Drawing Service (Python + Blender on macOS; no x86 workstation required).
- **Build**: Generate storeys, structural core, walls, and openings from the same frozen `design_parameters.json`, tagging elements with stable IDs, levels, and revision.
- **Single-Writer Rule**: Never let two agents or scripts write to the same `.blend` file concurrently; separate disciplines and link them during integration.
- **Independent Check**: Reopen the generated model and independently reconcile unit count, GFA, and FSR against the parameter table.

### Stage 6 — Drawing Extraction & Browser Review (`G5 / 05–06`)
- **Formats**: `SVG` (canonical vector source) → `PDF` (printable sheets via `pdf.py`), `DXF` (CAD exchange), `GLB` (local 3D viewer).
- **Per-Study Output Layout**:
  - `Parameters/` — Frozen `design_parameters.json` and revision notes
  - `Sculta/` — Massing preview requests, PNGs, and GLB
  - `Blender/` — `.blend` models and discipline-linked assemblies
  - `Drawings/` — Dimensioned plans, elevations, sections (`SVG` / `PDF` / `DXF`)
  - `QA/` — Automated checks, reconciliation logs, and review sign-offs
- **Review Gate**: Inspect sheets in Chrome at print scale against known dimensions, north orientation, and revision stamp before issue.

## Related Modules

- Shared intake model: [`packages/All_Countries_Shared/src/aiyo_all_countries_shared/intake/domain.py`](../../../../packages/All_Countries_Shared/src/aiyo_all_countries_shared/intake/domain.py)
- Shared 3D massing contract & Sculta CLI adapter: [`packages/All_Countries_Shared/src/aiyo_all_countries_shared/massing_3d/`](../../../../packages/All_Countries_Shared/src/aiyo_all_countries_shared/massing_3d/)
- Shared PDF generator: [`packages/All_Countries_Shared/src/aiyo_all_countries_shared/pdf.py`](../../../../packages/All_Countries_Shared/src/aiyo_all_countries_shared/pdf.py)
