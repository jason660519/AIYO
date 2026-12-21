---
doc_type: system_architecture
id: ARCH-001
title: AIYO Property System Architecture
status: Draft
version: "1.0"
updated_at: "2026-12-19"
related: "../00_management/documentation_map.md"
---

# ARCH-001 · AIYO Property System Architecture

This document defines how AIYO's packages, services, compute workers, local project workspaces, future database schema, and web UI fit together across gates `G0` to `G5`. It bridges the platform requirements in [PRD-001](../01_requirements/product_requirements.md), the Ports and Adapters standard in [CONTRIBUTING.md](../../CONTRIBUTING.md), and the concrete local workspace structure used before production storage is deployed.

---

## 1. Repository & Hexagonal Boundaries

Dependencies point inward from services and adapters toward shared domain packages—never sideways between services or downward from shared packages to services. This invariant is enforced by `packages/All_Countries_Shared/tests/test_import_boundaries.py`.

| Layer | Path | Responsibility |
| --- | --- | --- |
| **Shared Domain & Ports** | `packages/All_Countries_Shared/` | Country-agnostic intake (`intake/domain.py`), evidence contracts, `ElevationPort` / `SiteContextPort`, 3D massing preview contract & Sculta CLI adapter (`massing_3d/`), drawing ports & register schema (`drawing/`) |
| **Country Standards** | `packages/Australia_Shared/` | Australian drafting subset (`as1100.py`: paper sizes, scales, line weights, abbreviations) |
| **State / Jurisdiction Adapters** | `packages/Australia_New_South_Wales_Shared/` | NSW public data adapters, spatial checks, land-use tables, council tables, Chrome headless vector printer & Open PDF Studio Desktop MCP client (`functions/open_pdf_studio.py`) |
| **Domain Services** | `services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/` | `G0`–`G4` planning gateway, yield screening, DCF cashflow model, and decision memo workflow |
| | `services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/` | `G2` preview orchestration & `G5` concept/review drawing generation (79-sheet A1 register, SVG/DXF/PDF, preflight checks) |
| | `services/AU/Australia_New_South_Wales_Property_Development_Application_Service/` | `G5` DA document inventory, gap analysis, and audit reporting |
| **Database Schemas** | `database/schemas/` | Versioned PostgreSQL DDL (`core_v1.sql`) mirroring the local workspace contract |
| **Future Client Surfaces** | `apps/` | Reserved for the future Web UI (currently empty) |
| **Private Workspaces** | `local_workspace/` | Gitignored per-project inputs, intermediate compute outputs, and review bundles |

---

## 2. Cloud Compute vs. Local / Heavy Geometry Workers

AIYO separates stateless reasoning and public-data tasks (**Cloud Workers**) from deterministic geometry, CAD, and desktop publishing tasks (**Local / Geometry Workers**).

| Worker Type | Enum Value | Where It Runs | Responsibilities | Output Location |
| --- | --- | --- | --- | --- |
| **Cloud LLM** | `cloud_llm` | Cloud API (Gemini / Claude) | Write/update rules & code, interpret regulations, synthesize G1 screening summaries, draft G4 decision memos, run DA gap audits. **Does not draw SVG geometry directly.** | `02_Site_Intelligence/site_baseline_report.md`, `03_Development_Options/<Option>/04_Cloud_AI_Reports/` |
| **Cloud API / Data** | `cloud_api` | Cloud worker / HTTP adapters | Query NSW Planning Portal, LEP/DCP/SEPP layers, flood/bushfire/heritage maps, DBYD referrals, and market comparables | `02_Site_Intelligence/cloud_planning_portal/` |
| **Local Point Cloud / GIS** | `local_pointcloud` | Local workstation or geometry container | Parse WebODM LAZ/OBJ/CSV point clouds, DSM rasters, and CAD surveys; extract lot fence spans, neighbour heights, and wall-to-wall separation (`site_geometry_pointcloud.json`) | `02_Site_Intelligence/local_pointcloud_analysis/` |
| **Local 3D Modelling** | `local_3d` | Local workstation or GPU worker | Generate `G2` envelope massing previews via external Sculta CLI (`.glb`, `.png`) and `G5` detailed models/renders via Blender (`.blend`, `.png`) | `03_Development_Options/<Option>/02_Local_3D_Models/` |
| **Local CAD & Publishing** | `local_cad` | Local workstation (Python + Chrome + Open PDF Studio) | Run `aiyo-draw` to deterministically emit A1 vector SVG sheets + DXF envelope, print PDF via Chrome headless, publish actual-size PDF with bookmarks/links and run `app_print_preflight` via Open PDF Studio Desktop MCP (`127.0.0.1:9223`) | `03_Development_Options/<Option>/03_Local_CAD_Drawings/<Rev>/` |

```mermaid
flowchart TD
    U["G0 · User Input (01_User_Input)<br/>intake.json + Legal / Survey / Point Cloud / Photos / Revit / Market"] --> C1

    subgraph CLOUD ["Cloud Workers (cloud_api / cloud_llm)"]
        C1["G1 · Planning Gateway<br/>NSW Planning Portal, LEP/DCP/SEPP, Flood, DBYD<br/>(02_Site_Intelligence/cloud_planning_portal/)"]
        C2["G3–G4 · Feasibility & DA Audit<br/>DCF Cashflow, Decision Memo, DA Gap Report<br/>(04_Cloud_AI_Reports/)"]
    end

    U --> L1
    subgraph LOCAL ["Local / Heavy Geometry Workers (local_pointcloud / local_3d / local_cad)"]
        L1["G1–G2 · Point Cloud & Survey Analysis<br/>WebODM LAZ/OBJ/CSV -> site_geometry_pointcloud.json<br/>(02_Site_Intelligence/local_pointcloud_analysis/)"]
        L2["G2 · Sculta 3D Massing Preview<br/>.glb + north/street/iso .png<br/>(02_Local_3D_Models/)"]
        L3["G5 · Blender + aiyo-draw + Chrome + Open PDF Studio<br/>79-sheet SVG, DXF, PDF, QA Preflight JSON<br/>(03_Local_CAD_Drawings/Rnn/)"]
    end

    C1 --> P["Frozen Parameters (01_Parameters/)<br/>design_parameters.json · parking_ev.json · financial_inputs.json"]
    L1 --> P
    P --> L2
    P --> C2
    L2 --> G4{"G4 · Owner Decision Gate<br/>Go / Adjust / Park / Drop"}
    C2 --> G4
    G4 -- "Adjust parameters" --> P
    G4 -- "Owner Go (concept review before G4)" --> L3
    L3 --> C2
```

---

## 3. Standard 4-Layer Project Workspace Contract

Every real project under `local_workspace/<PROJECT_ID>/` follows one English ASCII, no-trailing-space folder hierarchy:

```text
local_workspace/<PROJECT_ID>/
├── README.md                              # Human-readable project overview & quick links
├── 01_User_Input/                         # READ-ONLY for AI & scripts (human uploads)
│   ├── intake.json                        # Required G0 intake (address, lot/DP, purpose, hurdles)
│   ├── 01_Legal_and_Title/                # Vendor contract, Title Search, DP, Section 10.7
│   ├── 02_Survey_and_PointCloud/          # Survey DWG/DXF/PDF, WebODM LAZ/OBJ/CSV, QGIS
│   ├── 03_Site_Photos/                    # Site, streetscape, and neighbour window photos
│   ├── 04_Existing_Designs/               # Existing Revit (.rvt), historical CAD, prior briefs
│   └── 05_Market_and_Finance/             # Appraisals, rent comps, JV terms, build quotes
├── 02_Site_Intelligence/                  # Shared site facts across all development options
│   ├── cloud_planning_portal/             # [cloud_api / cloud_llm] Portal PDFs, LEP/DCP, DBYD
│   ├── local_pointcloud_analysis/         # [local_pointcloud] Point cloud DSM, site_geometry_pointcloud.json
│   └── site_baseline_report.md            # [cloud_llm] Consolidated G1 baseline summary
├── README.md                              # Site home and links to all study options
├── 03_Development_Options/                # One isolated folder per development option
│   └── Option_<Code>/                     # e.g., Option_G9_Apartment, Option_Boarding_House
│       ├── INDEX.md                       # Current review, evidence, status and return to site home
│       ├── 01_Parameters/                 # Single source of truth (design_parameters.json, etc.)
│       ├── 02_Local_3D_Models/            # [local_3d] Sculta (.glb), Blender (.blend), renders (.png)
│       ├── 03_Local_CAD_Drawings/         # [local_cad] Revisioned sets (R07/ with PDF, DXF, SVG/, Previews/, QA JSON)
│       └── 04_Cloud_AI_Reports/           # [cloud_llm] Feasibility reports, logs, DA packages, memos
└── 04_Commercial_and_Delivery/            # Commercial agreements & formally issued deliverables
    ├── Contracts_and_JV/                  # JV agreements, consultant fee proposals
    ├── Marketing_and_DM/                  # Brochures, sales/leasing collateral
    └── Issued_Packages/                   # Empty until G4 Owner Go + surveyor + named reviewer sign-off
```

> **Immutability Rule**: Scripts and AI agents never modify or delete files inside `01_User_Input/`. Every generated output targets a new revision (`R01`, `R02`, …) and records input SHA-256 digests so stale reviews are automatically flagged.

### Study handoff

The site home lists every option and group, including nested options. Each index links back to the home and identifies the current revision, dwelling count, counted floor area, financial result, uncertainties and approval status. Mark unavailable measures explicitly and separate superseded comparisons. Link the applicable drawings, previews, inputs, motion evidence and reports using relative paths.

Show the site boundary at scale on each floor and roof plan. Separate setbacks from projected distances to neighbouring buildings and identify unmeasured sides. Carry the agreed vehicle movement assumptions into each revision.

Run the engine's offline delivery check after assembling the files and updating navigation. Missing local files, broken index links and stale drawing references block handoff. Review external references separately. Give the owner absolute local links to the folder and key files in private chat. Distinguish local availability, version control and formal issue.

---

## 4. Database & Object Storage 1:1 Mapping

When migrating from `local_workspace/` to production infrastructure, every folder maps directly to PostgreSQL (`database/schemas/core_v1.sql`) and Object Storage (`s3://<bucket>/projects/<project_id>/...`):

| Local Workspace Path | PostgreSQL Table | Object Storage Prefix |
| --- | --- | --- |
| `01_User_Input/intake.json` | `projects` | — |
| `01_User_Input/01..05/*` | `uploaded_assets` | `projects/<project_id>/uploads/<category>/` |
| `02_Site_Intelligence/*` | `site_facts` | `projects/<project_id>/site_intelligence/` |
| `03_Development_Options/<Option>/01_Parameters/*` | `design_scenarios` | — |
| Compute run execution & status | `compute_jobs` | — |
| `02_Local_3D_Models/`, `03_Local_CAD_Drawings/`, `04_Cloud_AI_Reports/`, `Issued_Packages/` | `artifacts` | `projects/<project_id>/scenarios/<scenario_id>/artifacts/<run_id>/` |

---

## 5. Semantic Artifact Naming Rules

To make deliverables readable by humans directly in file explorers while staying safe for automation and CI:

- **Filesystem filenames**: English ASCII only (`[A-Za-z0-9_-]`), no spaces, no unicode punctuation, no trailing spaces.
  - Sheet SVGs (79-sheet register): `<SheetID>_<Readable_Title_Slug>_<Rev>.svg`  
    Example: `A-040_Proposed_Site_Plan_and_Setbacks_R07.svg`, `A-151_B1_Mechanical_EV_Parking_18_Bay_vs_15_Bay_R07.svg`
  - Review PDF bundle: `<StudyPrefix>_Concept_Drawings_79p_<Rev>.pdf`  
    Example: `64_Union_Rd_G9_Apartment_Concept_Drawings_79p_R07.pdf`
  - Envelope DXF: `<StudyPrefix>_CAD_Envelope_<Rev>.dxf`  
    Example: `64_Union_Rd_G9_Apartment_CAD_Envelope_R07.dxf`
  - QA / Preflight JSON: `QA_Preflight_Report_<StudyPrefix>_<Rev>.json`  
    Example: `QA_Preflight_Report_64_Union_Rd_G9_Apartment_R07.json`
- **Legacy compatibility**: The 15-sheet scaffold register (`--register 15`) retains its `APT_G9_*` filenames so existing smoke checks keep working.
- **UI display names**: The `artifacts` table stores both `display_name_en` and `display_name_zh` alongside `storage_uri`. End users browse localized titles in the UI rather than raw storage paths.

---

## 6. Future 5-Tab Web UI Blueprint (`apps/`)

| Tab | Primary User Action | Backing Tables / Workers |
| --- | --- | --- |
| **1. Project & Uploads** | Enter address, Lot/DP, development purpose; drag-and-drop contracts, surveys, point clouds, photos, Revit files | `projects`, `uploaded_assets` |
| **2. Site & Planning (`G1`)** | Review NSW Planning Portal constraints (traffic-light indicators), flood/bushfire checks, and point-cloud neighbour wall-to-wall separation | `site_facts` (`cloud_api`, `cloud_llm`, `local_pointcloud`) |
| **3. Option Comparison (`G2`–`G4`)** | Compare options (e.g., G+9 Apartment vs. Boarding House vs. Childcare) by GFA, FSR, margin, IRR, and record `G4` Owner Go | `design_scenarios` (`cloud_llm`, `local_3d` Sculta preview) |
| **4. 3D & CAD Drawings (`G5`)** | Inspect `.glb` 3D massing, browse the 79 sheets by human-readable bilingual title, download PDF / DXF / SVG bundles | `artifacts`, `compute_jobs` (`local_3d`, `local_cad`) |
| **5. DA Audit & Holds** | Track every unresolved regulatory, survey, structural, and fire engineering hold preventing formal issue | `site_facts`, `artifacts.qa_status`, `cloud_llm` DA audit |
