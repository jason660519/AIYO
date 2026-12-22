---
doc_type: documentation_map
id: DOC-MAP-001
title: AIYO Documentation Placement Map
status: Draft
version: "1.1"
updated_at: "2026-12-23"
related: "../../CONTRIBUTING.md"
---

# DOC-MAP-001 · Documentation Placement Map

This document answers one question: where does a document live in AIYO? It states the placement rule, lists the documents that are currently misplaced, and orders the work that fixes them.

**Since the open-core split ([ADR-002](../03_architecture/adr_002_data_storage_paywall_open_core.md)), the service, package, design and quality layers live in the private `jason660519/aiyo-engine` repository.** Paths below that start with `services/`, `packages/`, `docs/02_design/` or `docs/04_quality/` refer to that repository.

It does not replace [CONTRIBUTING.md](../../CONTRIBUTING.md). That file holds the rule; this file holds the current state and the migration plan.

## 1. The Placement Rule

Four layers, each with one owner and one purpose. A document belongs to exactly one layer.

| Layer | Location | Holds | Owner |
|---|---|---|---|
| **Product and project** | `docs/` | Documents that span services or describe the product itself: requirements, architecture, quality strategy, release, project management | Product owner |
| **Service engineering** | `services/<Country>/<Service_Name>/docs/` | The engineering design of one service: its SDD, its API, its workflow, its report catalogue | Service owner |
| **Domain baseline** | `services/<Country>/<Service_Name>/knowledge/` | Proprietary domain knowledge that is not a design: regulations, decision matrices, reference specifications | Domain lead |
| **Shared code API** | `packages/<Package_Name>/README.md` | How to use a shared package | Package owner |

Supporting locations:

| Location | Holds |
|---|---|
| `terminology/` | Glossaries, one file per topic |
| `case_studies/` | Case evidence and audit reports |
| `regulations/` | Source regulation documents, unmodified |
| `dev-logs/` | Local-only working journal, never committed |
| `local_workspace/` | Private buyer data and case workspaces, never committed |

### Where does a new document go?

```
Does it describe a single service's design?
  yes -> services/<Country>/<Service_Name>/docs/
  no  -> Does it describe domain knowledge rather than a design?
          yes -> services/<Country>/<Service_Name>/knowledge/
          no  -> Does it describe the product across services, or the project itself?
                  yes -> docs/
                  no  -> Is it a glossary?
                          yes -> terminology/
                          no  -> Is it evidence from a case?
                                  yes -> case_studies/
                                  no  -> Is it a shared package API?
                                          yes -> packages/<Package_Name>/README.md
                                          no  -> Create the smallest home that fits, and
                                                  record it in this document.
```

### Where generated files go

All work lives under the Project folder, in one of three repositories that stay separate because AIYO is public and the other two are private (ADR-002). Paths are relative to the Project folder.

| Content | Only home | Repository |
|---|---|---|
| Case outputs: drawings, reports, finance, animations, models | `aiyo-engine/local_workspace/<case>/` | `aiyo-engine`, gitignored |
| Reusable code | `aiyo-engine/packages/`, `aiyo-engine/services/` | `aiyo-engine`, private |
| Engineering docs and development logs | `aiyo-engine/docs/`, `aiyo-engine/dev-logs/` | `aiyo-engine`, private |
| Product docs, decisions, terminology | `AIYO/docs/`, `AIYO/terminology/` | `AIYO`, public |
| Regulation source documents | `AIYO/regulations/` | `AIYO`, public |
| Public showcase files | `aiyo-site/showcase/` | `aiyo-site`, whitelist only |
| Temporary files | the system temporary folder, never the Project folder | none |

An agent that is about to create a file outside this table says so first.

### Where a rule value goes (ADR-001 layers)

"All countries" means code that works for any country and knows no national rule. A rule that names Australia or New South Wales never goes there.

| Rule | Layer | Home |
|---|---|---|
| Geometry, parking layout solver, model schema, check framework, delivery file check | L0 global core | `aiyo-engine/packages/All_Countries_Shared` |
| AS 2890.1 bay and aisle sizes, AS 1100, NCC | L1 Australia | `aiyo-engine/packages/Australia_Shared` |
| Housing SEPP s22A and s148, Apartment Design Guide 3J, Transport for NSW rates | L2 New South Wales | `aiyo-engine/packages/Australia_New_South_Wales_Shared` |
| Penrith DCP values (setbacks, landscape, parking rates) | L2 council, keyed by council inside the New South Wales package | same package, `data/site_intelligence/` and `councils/` |
| Which checks run on a New South Wales delivery, such as the parking and screening summaries | L3 sheet set | `aiyo-engine/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service` |
| One site's decisions and numbers | L4 case | `aiyo-engine/local_workspace/<case>/` |

### Three rules that keep the map stable

1. **One document, one home.** A document is never duplicated across layers. If two copies exist, one is a copy and must be deleted.
2. **A service folder root holds only `README.md` and `AGENTS.md`.** Every other document moves into `docs/` or `knowledge/`.
3. **Links are relative and verified.** A document that points at a file which does not exist is a defect, not a note.

## 2. Current State

### 2.1 `docs/` after the 2026-12-18 restructure

| Folder | Contents | State |
|---|---|---|
| `00_management/` | `documentation_map.md`, `decision_log.md` | This map and DEC-LOG-001, the owner decision log (started 2026-12-20). Contract and WBS — not yet written |
| `01_requirements/` | `product_requirements.md`, `vision.md` | PRD-001 (Draft), VISION-001 (Draft). Common flows — not yet written |
| `02_design/` | moved to `aiyo-engine` | 3D interactive site handbook (private since ADR-002) |
| `03_architecture/` | `system_architecture.md`, `adr_001_drawing_engine_layering.md`, `adr_002_data_storage_paywall_open_core.md`, `api_specification/third_party_geodata_api/elevation_and_site_context_api.md`, `api_specification/third_party_drawing_tools/open_pdf_studio.json` | `ARCH-001` (Draft), `ADR-001` drawing engine layering (Accepted), `ADR-002` data storage, paid downloads and open-core split (Accepted) and two API specs written; database design (`database/schemas/core_v1.sql`) initialized; deployment notes not yet written |
| `04_quality/` | moved to `aiyo-engine` | QA, test plan, service test reports and pitfalls register (private since ADR-002) |
| `05_release/` | empty | No release has been cut yet |
| `99_archive/` | empty | Nothing retired yet |

### 2.2 Documents that are written but not in their home

The Feasibility Report Service keeps eight documents in its folder root. Under the rule above, each belongs elsewhere.

| Current location | Target | Note |
|---|---|---|
| `.../Property_Feasibility_Report_Service/AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md` | `.../docs/ai_architecture_engineering_workflow.md` | Service engineering design |
| `.../Property_Feasibility_Report_Service/AU_NSW_Penrith_Site_FEASIBILITY_STUDY_PROCESS.md` | `.../docs/feasibility_study_process.md` | Service engineering design; in active revision by another workstream, move after it lands |
| `.../Property_Feasibility_Report_Service/Address_to_All_NSW_Planning_Portal_Data_Prompt.md` | `.../docs/planning_portal_data_prompt.md` | Service engineering design |
| `.../Property_Feasibility_Report_Service/BLENDER_WORKFLOW.md` | `.../docs/blender_workflow.md` | Service engineering design |
| `.../Property_Feasibility_Report_Service/project_work_log_prompt_dcf.md` | `.../docs/project_work_log_prompt.md` | Service engineering design |
| `.../Property_Feasibility_Report_Service/TERMINOLOGY_GUIDE.md` | `terminology/README.md` (merge) | A glossary guide, not a service document. The registries now exist, so the guide only has to be merged into the index. |
| `.../Property_Feasibility_Report_Service/SKILL_nsw_planning_portal_download.md` | `.agents/skills/nsw-planning-portal-download/SKILL.md` | An agent operating procedure, matching the existing thin-SOP skill convention |
| `.../Property_Feasibility_Report_Service/MASTER_PROJECT_REGISTER.md` | the 64 Union Road case workspace | A case register that points at private case paths; it belongs with its case |

Also stale: `結構出圖技術選型與架構決策.md.gdoc` and `結構出圖開發流程與測試計劃.md.gdoc` in `services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/docs/` are Google Docs shortcuts for files that have since been renamed in place. They are untracked local artifacts and should be deleted.

Resolved 2026-12-18: the terminology index was rebuilt as five category registries under `terminology/` — `PROJECT`, `AU_CONSTRUCTION`, `AU_STRUCTURAL`, `AU_SURVEYING` and `AU_CAD_DRAWING` — holding 78 terms and 156 anchors, and 249 links were repointed to them. `terms.en.json` was not restored: `docs/terms.en.json` is not trackable under the current `.gitignore` allowlist and no code consumes it. Still open: `tools/en_to_entw_translation/` reads `docs/terms.en.json` and a `governance/property/docs/TECHNICAL_TERMS.md` path that no longer exists, and its tests are not wired into CI.

### 2.3 Specification backlog

Ranked by what unblocks the most downstream work.

| Priority | Document | Home | Why it matters now |
|---|---|---|---|
| 1 | Product Requirements | `docs/01_requirements/product_requirements.md` | Written 2026-12-18 as PRD-001 (Draft). It fixes the gate vocabulary and states the shared rules; its section 10 open questions still need an owner decision. |
| 2 | System Architecture | `docs/03_architecture/system_architecture.md` | Written 2026-12-19 as `ARCH-001` (Draft). Covers hexagonal boundaries, Cloud vs. Local/Geometry workers, 4-layer workspace contract, DB/S3 mapping, semantic naming rules, and 5-tab UI blueprint. |
| 3 | API Specification index | `docs/03_architecture/api_specification/README.md` | Four API families are planned (internal, public paid, third-party financial, third-party geodata) and only one is written. An index gives the rest a home. |
| 4 | Work Breakdown Structure | `docs/00_management/work_breakdown_structure.md` | The gates G0–G5 exist in the engineering workflow, but there is no schedule, no owner per gate, and no definition of done per gate. |
| 5 | Decision log | `docs/00_management/decision_log.md` | Written 2026-12-20 as DEC-LOG-001. Owner decisions are now recorded durably instead of only in chat and in local-only developer logs. |
| 6 | Deployment and Operations | `docs/03_architecture/deployment_and_operations.md` | The workspace, the `uv` toolchain and the CI jobs exist; how the workspace is built and released is undocumented. |
| 7 | Release checklist | `docs/05_release/release_checklist.md` | No release has been cut. This is the first document to write when one is. |
| 8 | Design and UX | `docs/02_design/` | 3D interactive site handbook; other UI/UX docs deferred. |

## 3. Migration Order

1. Move the eight misplaced Feasibility Report Service documents to their homes, then update every inbound link.
2. Delete the two stale `.gdoc` shortcuts.
3. Resolve the open questions in PRD-001 with the owner, then promote it from Draft.
4. Write the System Architecture document, using the Packages and Services layers as the skeleton.
5. Write the API Specification index so the three unwritten API families have a declared home.
6. Add a CI check that fails when a service folder root contains a document other than `README.md` or `AGENTS.md`, and when a tracked markdown file contains a broken relative link. Both checks are cheap and prevent the drift that produced this list.

## 4. Open Questions for the Owner

1. **Resolved 2026-12-18 — `docs/` holds product-level documents only.** The owner confirmed the four-layer rule in §1: service engineering design stays in `services/<Service>/docs/`, domain baselines in `services/<Service>/knowledge/`, shared package usage in `packages/<Package>/README.md`. This matches `CONTRIBUTING.md`, so no rule changes there.
2. **Should `02_design/` and `05_release/` exist while empty?** They currently do. If empty folders are noise, remove them and recreate on first use.
3. **Does the master project register belong in Git at all?** It points at private case paths, so most of it cannot be committed. Either it becomes a local case artefact, or it is rewritten to reference only public case studies.
