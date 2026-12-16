# DA Document Generation — Solution Design Document (SDD)

> **Path and module names changed on 2026-12-16** ([ADR-003](../../../platform/docs/architecture/adr/0003-jurisdiction-packages-and-service-workspaces.md)). The text below keeps the earlier names.
>
> | Earlier | Now |
> |---|---|
> | `aiyo_baseline`, `aiyo_docset`, `aiyo_docgen`, `aiyo_da` | `aiyo_au_nsw_development_application.{baseline,docset,docgen,cli}` |
> | `aiyo_nsw.casepack`, `public_data`, `spatial`, `adapter` | `aiyo_au_nsw_shared.functions.*` |
> | `aiyo_screening.domain`, `engine`; `aiyo_intake.domain`; `aiyo_preview` | `aiyo_all_countries_shared.{evidence,intake,preview}` |
> | `aiyo_report`, `aiyo_commissioning` | `aiyo_au_nsw_feasibility_report.{reports,commissioning}` |
> | `products/property/services/development-feasibility/` | The [Feasibility Report](../../Australia_New_South_Wales_Property_Feasibility_Report_Service/README.md) and [Development Application](../README.md) services |
> | `packages/contracts/` | `packages/data_format_contracts/` |


## Part 1 — English

- **Document version**: v0.1 (design draft) | **As-at**: 2026-12-15
- **Service**: `aiyo-property` → `development-feasibility`
- **Status**: Draft (proposal, not yet implemented; registered as [ADR-002](../../../platform/docs/architecture/adr/0002-da-document-generation.md))
- **Authority**:
  - [ADR-001 · Hexagonal architecture](../../../platform/docs/architecture/adr/0001-hexagonal-architecture.md)
  - [ADR-002 · DA document generation](../../../platform/docs/architecture/adr/0002-da-document-generation.md)
  - [Service PRD](../../Australia_New_South_Wales_Property_Feasibility_Report_Service/docs/prd.md) (section 8 pilot and release gates; section 9 service expansion order G0–G5)
  - [Report catalogue](../../Australia_New_South_Wales_Property_Feasibility_Report_Service/docs/report-catalogue.md) (output units and naming)
  - [DA Document Readiness Report](../knowledge/da_document_readiness_master.md) (section 4 generation logic; section 7 validation criteria)
  - [Local Council DA Document Preparation Specification](../knowledge/local_da_document_requirements.md), [State Government DA Document Preparation Specification](../knowledge/ssd_document_requirements.md), [Approval Pathway Decision Matrix](../knowledge/pathway_decision_matrix.md)
- **Naming**: `governance/naming-and-filing.md` (service supplementary specifications live under `services/<service-id>/docs/`)

> This document defines the architecture and data structures of the subsystem that generates a DA submission document set from structured case data. It is a design specification, not legal advice; amounts and areas are subject to QS and title document verification.

---

### 1. Purpose and Scope

#### 1.1 Problem statement

The template library (`output/templates/`, 11 real cases, see [DA Document Readiness Report](../knowledge/da_document_readiness_master.md) section 1) shows that a DA submission set is built from a **main document ([Statement of environmental effects (SEE, 環境影響說明書)](<../../../governance/property/docs/TECHNICAL_TERMS.md#see-zh>) or [Environmental impact statement (EIS, 環境影響評估報告)](<../../../governance/property/docs/TECHNICAL_TERMS.md#eis-zh>)) + compliance tables + drawings + technical reports + forms + register**. It spans many items, several disciplines and is highly affected by jurisdiction and pathway. The current preparation process is manually assembled, which causes:

- document lists that vary by case and are prone to omission;
- inconsistent compliance argument formats that are hard to verify;
- untraceable sources, versions and currency;
- no ability to rerun or incrementally update.

#### 1.2 In scope

Using `nsw-casepack` as input, produce — **deterministically, traceably and through gates** — a DA document set and its manifest that match the approval pathway, and support gap analysis.

#### 1.3 Out of scope

- substantive professional judgement (traffic/noise/geotechnical consultant conclusions); this subsystem only **indexes and integrates** and does not generate opinions;
- geometric resolution of drawings (provided by CAD/BIM or `aiyo_preview`/Sculta; this subsystem handles layout and sheet frames only);
- lodgement portal account and payment flows;
- commercial licensing and jurisdiction release approval (per PRD section 8).

#### 1.4 Glossary

| Term | Definition |
|---|---|
| Pathway | Approval pathway: `local_da` / `rsd` / `ssd` |
| Baseline | Control instrument library (the set of [Local Environmental Plan (LEP)](<../../../governance/property/docs/TECHNICAL_TERMS.md#lep-zh>)/[Development Control Plan (DCP)](<../../../governance/property/docs/TECHNICAL_TERMS.md#dcp-zh>)/[State Environmental Planning Policy (SEPP)](<../../../governance/property/docs/TECHNICAL_TERMS.md#sepp-zh>)/[Apartment Design Guide (ADG)](<../../../governance/property/docs/TECHNICAL_TERMS.md#adg-zh>)/[Secretary's environmental assessment requirements (SEARs)](<../../../governance/property/docs/TECHNICAL_TERMS.md#sears-zh>) requirements, with version lock) |
| DocSet | A DA document set (including manifest and per-document status) |
| Gate | Stage gate G0–G9; the next gate is entered only after the previous one passes |

---

### 2. Requirements

#### 2.1 Functional requirements

- **F1 Pathway parameterisation**: `pathway` determines the main document type (SEE vs EIS), the appendix numbering scheme (`Appendix N`/`Attachment N` vs `Appendix A–ZZ`) and the front-end process (Scoping/SEARs for [State significant development (SSD)](<../../../governance/property/docs/TECHNICAL_TERMS.md#ssd-zh>) only), exhibition and [Response to submissions (RtS)](<../../../governance/property/docs/TECHNICAL_TERMS.md#rts-zh>).
- **F2 Document set derivation**: derive the document list required for the case from the Baseline mandatory (`M`) / conditional (`C`) rules.
- **F3 Compliance table generation**: compare Baseline clauses with the proposal parameters item by item and output four-column compliance rows.
- **F4 Gap analysis**: existing documents vs Baseline, outputting present / missing / to-supplement and completion difficulty (see [DA Document Readiness Report](../knowledge/da_document_readiness_master.md) section 9).
- **F5 Drawing and technical report index**: normalise naming, map to the manifest and mark sources.
- **F6 Form completion**: field mapping for the application form, [Design verification statement (DVS)](<../../../governance/property/docs/TECHNICAL_TERMS.md#dvs-zh>), [Building Sustainability Index (BASIX)](<../../../governance/property/docs/TECHNICAL_TERMS.md#basix-zh>) summary and Owner's Consent.
- **F7 Register and cover**: manifest, drawing list, BASIX commitments.
- **F8 Lodgement check**: format checks (merged files, non-CAD, version naming) and completeness validation.

#### 2.2 Non-functional requirements

- **N1 Deterministic / idempotent**: the same inputs and template version always produce the same output; reruns do not duplicate (following the existing `revision` sha256 convention).
- **N2 Traceable**: each document records the source data items, Baseline version, template version, renderer version, generation time and hash.
- **N3 No fabrication**: missing values always produce a placeholder marked `TBC`; **inferred values are prohibited**.
- **N4 Language**: original documents use English. Keep legacy localisation fields readable and generate translations separately.
- **N5 Dual-track legal currency**: the Baseline locks a version and records `as_of`; when it differs from the lodgement year, both are shown side by side.
- **N6 Data isolation**: private evidence from one case **must not** be reused in another client's output (Property AGENTS rule).
- **N7 Test data**: only synthetic/public data as test fixtures; private drawings **must not** be used as test fixtures.

#### 2.3 Assumptions and constraints

- `packages/contracts/` currently exists but is empty; `nsw-casepack.v1` is still a product-internal structure (`src/aiyo_nsw/casepack.py`) and has not been promoted to a cross-product contract.
- The source of drawing geometry is not yet stable; this design isolates it behind a **port interface**.
- The template library is third-party data and is **read-only**; only review subfolders may be added inside it.

---

### 3. Architecture (per ADR-001, hexagonal)

#### 3.1 Boundary mapping (Boundary → DA subsystem elements)

| ADR-001 boundary | DA subsystem element |
|---|---|
| **Driving adapter** | CLI subcommands `aiyo-da build` / `aiyo-da gap`; later HTTP/background jobs |
| **Input port & use case** | `BuildDocSet`, `AnalyseGap`, `ExportPackage` (orchestrate G0→G9 and failure handling) |
| **Domain core** | Baseline model, DocSet model, Gate rules, ComplianceRow comparison rules, pathway decision tree |
| **Output port** | `BaselineSource`, `TemplateRepository`, `DrawingSource`, `DocumentRenderer`, `PackageWriter`, `Clock` |
| **Driven adapter** | NSW instrument/portal adapter, local template library adapter, PDF/Office renderer, Sculta/`aiyo_preview` drawing adapter, file-system writer |
| **Composition root** | Select the implementation per environment: local CLI, test doubles, isolated worker |

#### 3.2 Module decomposition (following the `aiyo_<thing>` naming)

| Module | Type | Responsibility | Relationship with existing modules |
|---|---|---|---|
| `aiyo_baseline` | domain + driven adapter | Load/lock LEP/DCP/SEPP/ADG/SEARs requirements and output a Baseline | Reads `Control`/`Finding` from `aiyo_screening.domain` |
| `aiyo_docset` | **domain core** | DocSet model, derivation rules, Gate state machine, ComplianceRow comparison | Depends on `aiyo_nsw.casepack` and `aiyo_baseline` |
| `aiyo_docgen` | input port + use case | Orchestrate G0→G9; call ports; produce the manifest and check results | Calls `aiyo_report` (PDF assembly), `aiyo_preview` (geometry) |
| `aiyo_da` | driving adapter | CLI: `build` / `gap` / `export` | Follows the existing per-module `__main__.py` convention |

> Dependencies always point **inward**: `aiyo_da` → `aiyo_docgen` → `aiyo_docset` (core); adapters implement the ports defined by the core. The core **must not** import template files, SDKs, the file system or CLI arguments.
>
> **Decided ([ADR-002](../../../platform/docs/architecture/adr/0002-da-document-generation.md))**: the four modules above are **independent modules** and are **not merged into** `aiyo_report`; `aiyo_docgen` may call `aiyo_report` and `aiyo_preview` as adapters.

#### 3.3 Dependency graph (text DAG)

```
aiyo_da (driving adapter)
   └─> aiyo_docgen (input port / use case)
          ├─> aiyo_docset (domain core)  ← single source of rules
          │      └─> aiyo_nsw.casepack (nsw-casepack.v1)  ──> aiyo_intake.domain
          │      └─> aiyo_baseline (Baseline model)        ──> aiyo_screening.domain
          └─ports: BaselineSource | TemplateRepository | DrawingSource
                    | DocumentRenderer | PackageWriter | Clock
                        ↑ implemented in driven adapters (NSW / local template library / PDF / Sculta / FS)
```

#### 3.4 Relationship with existing stages

This subsystem belongs to **G5 Professional delivery** ("modelling, drawing, review, DA") in the PRD. The existing G0–G4 `aiyo_intake`/`aiyo_screening`/`aiyo_report`/`aiyo_preview` are unchanged; this subsystem **consumes** their outputs (casepack, geometry) without changing their contracts.

---

### 4. Data Structures

> Version naming follows the `nsw-casepack.v1` convention: `<domain>-<name>.v<n>`, implemented as Python `dataclass` + manual validation + dedicated Error, **without** introducing zod/JSON Schema (consistent with the status quo).

#### 4.1 Existing input: `nsw-casepack.v1` (recap, unchanged)

`src/aiyo_nsw/casepack.py`; `VERSION = "nsw-casepack.v1"`. Top-level fields:

| Field | Type | Purpose |
|---|---|---|
| `version` | str | Fixed to `nsw-casepack.v1` |
| `jurisdiction` | `{code, supported, reason}` | Jurisdiction and whether supported |
| `address` | `{canonical, source, parcels[]}` | Site identifier and parcels |
| `as_of` | str | Data cut-off date |
| `sources` | `{source_id: Source}` | Source registry |
| `controls` | `Control[] = {name, critical, findings[]}` | Planning/site controls |
| `options` | `Option[] = {name, requires, basis, exclusion}` | Development options |
| `provenance` | `{data_source, verification, release_ready, note}` | Provenance and release flags |

**New requirement (decided, see [ADR-002](../../../platform/docs/architecture/adr/0002-da-document-generation.md))**: this subsystem needs two **proposal-level** data items — `proposal` (height/floors/FSR/dwellings/parking/CIV/[Estimated development cost (EDC)](<../../../governance/property/docs/TECHNICAL_TERMS.md#edc-zh>)) and `pathway`. Decided to extend via **`nsw-casepack.v2`** (adding `proposal` and `pathway`) and **not** to create `da-casepack.v1`; the `nsw-casepack.v1` reader remains valid and consumers pin the version they read.

#### 4.2 Control instrument library: `da-baseline.v1`

| Structure | Fields | Description |
|---|---|---|
| `Baseline` | `version, jurisdiction, pathway_scope, as_of, instruments[]` | Root of one Baseline load |
| `Instrument` | `id, kind, name, version_label, source_ref` | A single legal document (LEP/DCP/SEPP/ADG/SEARs/Reg) |
| `Requirement` | `id, instrument_id, clause, text, applicability, required_level, evidence_expected[]` | A single requirement |
| `applicability` | `{pathway: local_da|rsd|ssd, trigger?}` | Applicable pathway and conditional trigger (bushfire/flood/heritage/…) |
| `required_level` | `M | C | O` (+ `W` waiver) | Mandatory / conditional / optional / waived |

- `trigger` is the flag for conditional requirements (e.g. `contamination`, `slope>15%`, `flood`, `bushfire`, `heritage`, `area>=5ha`).
- The Baseline is a **version-locked** object; if the lodgement year ≠ current, two Baselines may be held and output on two tracks.

#### 4.3 DA document set: `da-docset.v1`

| Structure | Fields | Description |
|---|---|---|
| `DocSet` | `version, casepack_ref, pathway, baseline_ref, as_of, entries[], compliance_refs[], gaps[]` | Root of a document set |
| `DocEntry` | `id, title_zh, title_en, category, requirement_refs[], status, produces[], evidence, naming` | A single required document |
| `category` | `form | compliance | narrative | drawing | report | register` | Maps to the main report section 4.2 generators |
| `status` | `READY | DRAFT | TBC | WAIVED | BLOCKED | FAILED` | Document status |
| `provenance` | `source_ids[], baseline_version, template_id, template_version, renderer_version, generated_at, hash` | Provenance |
| `naming` | `pattern, resolved` | Naming mapping result (section 6.3) |

#### 4.4 Compliance table row model (`ComplianceRow`)

| Field | Source | Header |
|---|---|---|
| `ref` | Baseline `Requirement.id` | Clause number |
| `requirement_text` | Baseline `Requirement.text` | `Requirement` / `Control` |
| `proposed` | casepack `proposal.*` | `Proposed` / `Proposal` |
| `assessment` | Domain rule comparison result | `Complies` / `Compliance` / `Assessment` |
| `evidence` | Referenced report/drawing `DocEntry.id` | Evidence |

- Supports the four existing header formats: `Control｜Requirement｜Proposed｜Complies`, `Provision｜Compliance`, `Clause｜Provision｜Proposal｜Complies` and `Design｜Provisions｜Compliance`; SSD additionally supports `Issues and Requirements｜EIS Section｜Technical Study`.
- `assessment ∈ {Complies, Does not comply (+basis), Not applicable, TBC}`; `Does not comply` automatically creates a **Clause 4.6 / MERIT argument** task.

#### 4.5 Gate state machine (Gates G0–G9)

```
G0 Initiate (casepack) → G1 Pathway determination [gate] → G2 Baseline load → G3 Main document skeleton
   → G4 Compliance tables → G5 Drawings → G6 Technical report index → G7 Form completion
   → G8 Register/cover → G9 Lodgement check [release]
```

Each Gate is `pass | fail | blocked`; on `fail` the flow must not continue (except as a marked isolation). Status codes follow `M / C / O / W` and `READY / DRAFT / TBC / WAIVED`.

#### 4.6 Provenance and versioning

| Item | Rule |
|---|---|
| Source | Each data item carries `source_id` (following the `sources` registry of `nsw-casepack.v1`) |
| Revision | sha256 `revision` (following the `aiyo_report.domain.make_report_id()` convention) |
| Currency | `as_of` throughout; record both versions under dual-track |
| Output | Hash + generation time per document; failures must not overwrite previous results |

---

### 5. Use Cases and Flows

| ID | Use case | Input | Output | Gate |
|---|---|---|---|---|
| UC-1 | Load/update Baseline | Legal sources | `da-baseline.v1` | G2 |
| UC-2 | Create/update casepack | Address, title, proposal parameters | `nsw-casepack.v1/v2` | G0 |
| UC-3 | Pathway determination | CIV/EDC, category | `pathway` | G1 |
| UC-4 | Generate DocSet | casepack + Baseline | `da-docset.v1` + manifest | G3–G8 |
| UC-5 | Gap analysis | Existing file list + Baseline | present / missing / to-supplement + difficulty | any (read-only) |
| UC-6 | Export submission package | DocSet | merged file set + check results | G9 |

**Main flow (UC-4)**

1. Read casepack (`aiyo_nsw`) → 2. Determine pathway (core decision tree) → 3. Load Baseline (port) → 4. Derive `DocEntry[]` (core) → 5. Generate main document/compliance tables (core + renderer port) → 6. Import drawings and consultant reports (ports) → 7. Complete forms (form port) → 8. Produce manifest → 9. Lodgement check (G9).

**Gap analysis flow (UC-5)**: list actual files (drive adapter) → normalise naming → compare item by item against Baseline `M/C` → output three classes (present / missing / to-supplement) and difficulty (rules: missing main document = high, missing compliance tables = medium, procedural documents = low).

---

### 6. Templates and Rendering

#### 6.1 Template contract

`TemplateDescriptor = {id, version, language: zh-Hant|en, kind, variables[], output_format}`; templates are separated from data and templates must not contain case data.

#### 6.2 Rendering rules

- **Deterministic**: same input, same output; no randomness and no clock leakage (time is injected via the `Clock` port).
- **Missing values**: always a placeholder + `TBC`, and listed in the to-supplement register.
- **Language**: use English titles and key fields in originals. Translate reader copies separately.

#### 6.3 Naming mapping

| Pathway | Pattern |
|---|---|
| Local DA | `Appendix {n} - {DocType} for {DAyy nnnn} - {PPSSWC-nn}.pdf` |
| SSD | `Appendix {AA} - {DocType}.pdf` |
| Revision | `{DocType} – Revision {X} dated {DD-MM-YY}` |
| Report ID | `RPT-<sha256:16>` (existing convention) |

#### 6.4 Drawing source interface (`DrawingSource` port)

Only requires the delivery of **resolved geometry or layout** and sheet frame parameters; CAD details must not be handled inside the core. Integration with `aiyo_preview` / Sculta lives in the driven adapter.

---

### 7. Validation Gates

| Gate | Check | Pass criterion |
|---|---|---|
| G1 | Pathway consistency | Confirm the [date-specific cost measure and scope](../knowledge/pathway_decision_matrix.md), threshold and decision-maker |
| G3 | Main document sections | Skeleton 100% in place |
| G4 | Compliance table coverage | LEP/DCP clause coverage 100%; every item has an `assessment` |
| G5 | Drawings | Scale/true north/sheet frame/drawing number consistent (Landscape 1:100/1:200 only; ESCP 1:500+) |
| G6 | Report naming | All mapped to the manifest; no unnamed/duplicate |
| G7 | Forms | Mandatory fields not blank (application form/DVS/Owner's Consent) |
| G8 | Register vs actual | Every item `READY` and the file exists |
| G9 | Lodgement | All `M` complete; format matches the Lodgement Guidelines |

**Test strategy**: `unittest` (following the `tests/test_*.py` convention); use `synthetic.py` and public examples as fixtures; private drawings are **prohibited** (N7). Add `tests/test_docset.py`, `tests/test_baseline.py`, `tests/test_docgen.py`.

---

### 8. Exception Handling

| Case | Handling |
|---|---|
| Missing essential data (contours, CIV) | Mark `BLOCKED` and add to the to-supplement register; **do not generate wrong values** |
| Area from a non-title source | Mark `UNVERIFIED`; require a Title Search to verify before promoting to `READY` |
| Unknown control instrument version | Lock the version as at the query date and record `as_of`; if different, use dual-track |
| Proposal exceeds the standard | Automatically mark `Does not comply` and create a Clause 4.6 task |
| Render failure | Retry up to N times → isolate as `FAILED`, retain intermediate results, support resume |
| Missing drawing source | Produce a placeholder marked `TBC`; do not interrupt the whole batch |

**Risk checklist (from the refused applications)**: cl 8.4 design excellence, cl 8.7 community infrastructure, cl 8.2 solar access, SEPP 65/ADG, SEPP 55 contamination, traffic consistency (DCP Figure E11.26), Clause 4.6 argument completeness.

---

### 9. Security and Governance

- **Data isolation**: cases must not reference each other's private evidence (N6); output is bounded by case.
- **Source attribution**: all factual references must carry `source_id` and a date.
- **Legal currency**: the Baseline version is locked; show `as_of` and dual-track differences in documents.
- **Commercial licensing**: before each jurisdiction release is approved under PRD section 8, it must not be claimed as verified.

---

### 10. Milestones (order-only)

| Stage | Content | Dependency | Acceptance |
|---|---|---|---|
| **M1** | Baseline schema (`da-baseline.v1`) + template library parsing (read-only) | — | 11 cases can be parsed into a requirement list |
| **M2** | casepack extension (`proposal`/`pathway`) + pathway decision tree | M1 | G1 gate passes |
| **M3** | DocSet derivation + compliance table generation | M2 | G3/G4 coverage 100% |
| **M4** | Drawing interface + technical report index | M3 | G5/G6 pass |
| **M5** | Form completion + register/cover + lodgement check | M4 | G7–G9 pass |
| **M6** | Scheme B (9 lots) pilot: Local DA/SEE main-line end-to-end | M5 | Pilot DocSet ready for submission review |

> Per AGENTS: private drawings **must not** be used as test fixtures; the pilot uses synthetic and public data.

---

### 11. Decisions and Open Questions

**Decided (2026-12-15, owner confirmed; registered as [ADR-002](../../../platform/docs/architecture/adr/0002-da-document-generation.md))**:

1. **Casepack version**: extend to **`nsw-casepack.v2`** (adding `proposal` and `pathway` fields), **without** creating `da-casepack.v1`; the `nsw-casepack.v1` reader remains valid.
2. **Module naming**: `aiyo_baseline` / `aiyo_docset` / `aiyo_docgen` / `aiyo_da` are **independent modules** and are **not merged into** `aiyo_report`.
3. **Registration**: this architecture is registered as **ADR-002**.

**Open (for later)**:

4. Should the Baseline be promoted to `packages/contracts/` (a cross-product contract)? The directory is currently empty; decide when a second product needs it.
5. Priority order for the `DrawingSource` geometry source (Sculta / Blender / external CAD)?

---

### 12. Sources and Legal Basis

- **Architecture**: `platform/docs/architecture/adr/0001-hexagonal-architecture.md` (2026-12-15), `platform/docs/architecture/adr/0002-da-document-generation.md` (ADR-002, 2026-12-15).
- **Existing contracts**: `products/property/services/development-feasibility/src/aiyo_nsw/casepack.py` (`nsw-casepack.v1`).
- **Existing modules**: `src/aiyo_intake`, `src/aiyo_screening`, `src/aiyo_report`, `src/aiyo_nsw`, `src/aiyo_preview`, `src/aiyo_commissioning`; tests under `tests/`.
- **Product/service specifications**: [prd.md](../../Australia_New_South_Wales_Property_Feasibility_Report_Service/docs/prd.md), [report-catalogue.md](../../Australia_New_South_Wales_Property_Feasibility_Report_Service/docs/report-catalogue.md), `AU_NSW_Penrith_Site_FEASIBILITY_STUDY_PROCESS.md`.
- **DA requirement basis**: [Local Council DA Document Preparation Specification](../knowledge/local_da_document_requirements.md), [State Government DA Document Preparation Specification](../knowledge/ssd_document_requirements.md), [Approval Pathway Decision Matrix](../knowledge/pathway_decision_matrix.md).
- **Template evidence**: `CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/` per-case `_DA_Audit/DA_Document_Readiness_Report.md`.
- **Naming rules**: `governance/naming-and-filing.md`.

> All as at **2026-12-15**; verify against the latest official versions before implementation and record progress per `governance/work-log-prompt.md`.

---

## Part 2 — 繁中與英文對照 / Bilingual guide

The original language requirement in this archive was superseded by the [platform policy](../../../governance/project-terminology.md#5-bilingual-documents).

### 1. Purpose and Scope / 目的與範圍

#### 1.1 問題陳述

範本庫（`output/templates/`，11 個真實案例，見 [da_document_readiness_master.md](../knowledge/da_document_readiness_master.md) §1）顯示：一套 DA 送審文件由**主文件（SEE 或 EIS）＋合規表＋圖則＋技術報告＋表單＋清單**構成，項目多、跨專業、且高度受法域與管道影響。目前準備流程為人工拼裝，導致：
- 文件清單隨個案而異，易漏件；
- 合規論證體例不一致，難以覆核；
- 來源、版本、時效無法追溯；
- 無法重跑或增量更新。

The template library (`output/templates/`, 11 real cases, see [DA Document Readiness Report](../knowledge/da_document_readiness_master.md) section 1) shows that a DA submission set is built from a **main document (SEE or EIS) + compliance tables + drawings + technical reports + forms + register**. It spans many items, several disciplines and is highly affected by jurisdiction and pathway. The current preparation process is manually assembled, which causes:
- document lists that vary by case and are prone to omission;
- inconsistent compliance argument formats that are hard to verify;
- untraceable sources, versions and currency;
- no ability to rerun or incrementally update.

#### 1.2 範圍（In scope）

以 `nsw-casepack` 為輸入，**決定性、可追溯、閘門式**地產出一套與審批管道相符的 DA 文件集與其 manifest，並支援差距分析（gap analysis）。

Using `nsw-casepack` as input, produce — **deterministically, traceably and through gates** — a DA document set and its manifest that match the approval pathway, and support gap analysis.

#### 1.3 範圍外（Out of scope）

- 專業判斷之實質內容（交通/噪音/地質等顧問結論），本子系統僅**索引與整合**，不生成見解；
- 圖則之幾何解算（由 CAD/BIM 或 `aiyo_preview`/Sculta 提供，本子系統只做版式與圖框）；
- 送件入口之帳號與付款流程；
- 商用授權與轄區發布批准（依 PRD §8）。

- substantive professional judgement (traffic/noise/geotechnical consultant conclusions); this subsystem only **indexes and integrates** and does not generate opinions;
- geometric resolution of drawings (provided by CAD/BIM or `aiyo_preview`/Sculta; this subsystem handles layout and sheet frames only);
- lodgement portal account and payment flows;
- commercial licensing and jurisdiction release approval (per PRD section 8).

#### 1.4 詞彙

| 術語 | 定義 |
|---|---|
| Pathway | 審批管道：`local_da` / `rsd` / `ssd` |
| Baseline | 管制條文庫（LEP/DCP/SEPP/ADG/SEARs 之要求集合，含版本鎖定） |
| DocSet | 一套 DA 文件集（含 manifest 與各文件狀態） |
| Gate | 階段閘門 G0–G9，前一關通過才進下一關 |

| Term | Definition |
|---|---|
| Pathway | Approval pathway: `local_da` / `rsd` / `ssd` |
| Baseline | Control instrument library (the set of LEP/DCP/SEPP/ADG/SEARs requirements, with version lock) |
| DocSet | A DA document set (including manifest and per-document status) |
| Gate | Stage gate G0–G9; the next gate is entered only after the previous one passes |

---

### 2. Requirements / 需求

#### 2.1 功能性需求

- **F1 管道參數化**：以 `pathway` 決定主文件型態（SEE vs EIS）、附錄編號法（`Appendix N`/`Attachment N` vs `Appendix A–ZZ`）、前置程序（Scoping/SEARs 僅 SSD）、展覽與 RtS。
- **F2 文件集推導**：由 Baseline 之必填（`M`）/條件式（`C`）規則推導出本案應備文件清單。
- **F3 合規表生成**：由 Baseline 條文與提案參數逐項比對，輸出四欄式合規列。
- **F4 差距分析**：現有文件 vs Baseline，輸出已具備/缺少/需補充與完成難度（見 [da_document_readiness_master.md](../knowledge/da_document_readiness_master.md) §9）。
- **F5 圖則與技術報告索引**：正規化命名、對應 manifest、標記來源。
- **F6 表單填製**：申請表、DVS、BASIX 摘要、Owner's Consent 之欄位映射。
- **F7 清單與封面**：manifest、drawing list、BASIX commitments。
- **F8 送件檢查**：格式檢查（合併檔、非 CAD、版本命名）與完整性驗證。

- **F1 Pathway parameterisation**: `pathway` determines the main document type (SEE vs EIS), the appendix numbering scheme (`Appendix N`/`Attachment N` vs `Appendix A–ZZ`) and the front-end process (Scoping/SEARs for SSD only), exhibition and RtS.
- **F2 Document set derivation**: derive the document list required for the case from the Baseline mandatory (`M`) / conditional (`C`) rules.
- **F3 Compliance table generation**: compare Baseline clauses with the proposal parameters item by item and output four-column compliance rows.
- **F4 Gap analysis**: existing documents vs Baseline, outputting present / missing / to-supplement and completion difficulty (see [DA Document Readiness Report](../knowledge/da_document_readiness_master.md) section 9).
- **F5 Drawing and technical report index**: normalise naming, map to the manifest and mark sources.
- **F6 Form completion**: field mapping for the application form, DVS, BASIX summary and Owner's Consent.
- **F7 Register and cover**: manifest, drawing list, BASIX commitments.
- **F8 Lodgement check**: format checks (merged files, non-CAD, version naming) and completeness validation.

#### 2.2 非功能性需求

- **N1 決定性 / 冪等**：相同輸入與範本版本必產生相同輸出；重跑不產生重複（沿用既有 `revision` sha256 慣例）。
- **N2 可追溯**：每份文件記錄來源資料項、Baseline 版本、範本版本、渲染器版本、生成時間、雜湊。
- **N3 不得虛構**：缺值一律產生 placeholder 並標 `TBC`，**禁止填推測值**。
- **N4 雙語**：文件標題與關鍵欄位中英對照（沿用既有 docs 體例）。
- **N5 法規時效雙軌**：Baseline 鎖定版本並記錄 `as_of`；與送審當年不同時雙軌並列。
- **N6 資料隔離**：**不得**將他案私人證據重用於另一客戶之輸出（Property AGENTS 規則）。
- **N7 測試資料**：僅用合成/公開資料作 test fixture，**不得**以私人圖說作測試夾具。

- **N1 Deterministic / idempotent**: the same inputs and template version always produce the same output; reruns do not duplicate (following the existing `revision` sha256 convention).
- **N2 Traceable**: each document records the source data items, Baseline version, template version, renderer version, generation time and hash.
- **N3 No fabrication**: missing values always produce a placeholder marked `TBC`; **inferred values are prohibited**.
- **N4 Language**: original documents use English. Keep legacy localisation fields readable and generate translations separately.
- **N5 Dual-track legal currency**: the Baseline locks a version and records `as_of`; when it differs from the lodgement year, both are shown side by side.
- **N6 Data isolation**: private evidence from one case **must not** be reused in another client's output (Property AGENTS rule).
- **N7 Test data**: only synthetic/public data as test fixtures; private drawings **must not** be used as test fixtures.

#### 2.3 假設與限制

- 目前 `packages/contracts/` 存在但為空；`nsw-casepack.v1` 仍為產品內部結構（`src/aiyo_nsw/casepack.py`），尚未提升為跨產品契約。
- 圖則幾何來源尚不穩定；本設計以 **port 介面**隔離。
- 範本庫為第三方資料，**唯讀**；僅可在其內新增審核用子夾。

- `packages/contracts/` currently exists but is empty; `nsw-casepack.v1` is still a product-internal structure (`src/aiyo_nsw/casepack.py`) and has not been promoted to a cross-product contract.
- The source of drawing geometry is not yet stable; this design isolates it behind a **port interface**.
- The template library is third-party data and is **read-only**; only review subfolders may be added inside it.

---

### 3. Architecture / 架構（依 ADR-001 六角形）

#### 3.1 分層對應（Boundary → DA 子系統元素）

| ADR-001 邊界 | 本子系統元素 |
|---|---|
| **Driving adapter**（輸入轉接器） | CLI 子命令 `aiyo-da build` / `aiyo-da gap`；日後 HTTP/背景任務 |
| **Input port & use case**（輸入埠與使用案例） | `BuildDocSet`、`AnalyseGap`、`ExportPackage`（編排 G0→G9 與失敗處理） |
| **Domain core**（領域核心） | Baseline 模型、DocSet 模型、Gate 規則、ComplianceRow 比對規則、pathway 決策樹 |
| **Output port**（輸出埠） | `BaselineSource`、`TemplateRepository`、`DrawingSource`、`DocumentRenderer`、`PackageWriter`、`Clock` |
| **Driven adapter**（輸出轉接器） | NSW 法規/入口轉接器、本機範本庫轉接器、PDF/Office 渲染器、Sculta/`aiyo_preview` 圖則轉接器、檔案系統寫入器 |
| **Composition root**（啟動組裝） | 依環境選擇實作：本機 CLI、測試替身（doubles）、隔離 worker |

| ADR-001 boundary | DA subsystem element |
|---|---|
| **Driving adapter** | CLI subcommands `aiyo-da build` / `aiyo-da gap`; later HTTP/background jobs |
| **Input port & use case** | `BuildDocSet`, `AnalyseGap`, `ExportPackage` (orchestrate G0→G9 and failure handling) |
| **Domain core** | Baseline model, DocSet model, Gate rules, ComplianceRow comparison rules, pathway decision tree |
| **Output port** | `BaselineSource`, `TemplateRepository`, `DrawingSource`, `DocumentRenderer`, `PackageWriter`, `Clock` |
| **Driven adapter** | NSW instrument/portal adapter, local template library adapter, PDF/Office renderer, Sculta/`aiyo_preview` drawing adapter, file-system writer |
| **Composition root** | Select the implementation per environment: local CLI, test doubles, isolated worker |

#### 3.2 模組分解（沿用 `aiyo_<thing>` 命名）

| 模組 | 型態 | 職責 | 與既有模組關係 |
|---|---|---|---|
| `aiyo_baseline` | domain + driven adapter | 載入/鎖定 LEP/DCP/SEPP/ADG/SEARs 要求，輸出 Baseline | 讀取 `aiyo_screening.domain` 的 `Control`/`Finding` |
| `aiyo_docset` | **domain core** | DocSet 模型、推導規則、Gate 狀態機、ComplianceRow 比對 | 依賴 `aiyo_nsw.casepack` 與 `aiyo_baseline` |
| `aiyo_docgen` | input port + use case | 編排 G0→G9；呼叫 ports；產出 manifest 與檢查結果 | 呼叫 `aiyo_report`（PDF 組裝）、`aiyo_preview`（幾何） |
| `aiyo_da` | driving adapter | CLI：`build` / `gap` / `export` | 對應既有各模組 `__main__.py` 慣例 |

| Module | Type | Responsibility | Relationship with existing modules |
|---|---|---|---|
| `aiyo_baseline` | domain + driven adapter | Load/lock LEP/DCP/SEPP/ADG/SEARs requirements and output a Baseline | Reads `Control`/`Finding` from `aiyo_screening.domain` |
| `aiyo_docset` | **domain core** | DocSet model, derivation rules, Gate state machine, ComplianceRow comparison | Depends on `aiyo_nsw.casepack` and `aiyo_baseline` |
| `aiyo_docgen` | input port + use case | Orchestrate G0→G9; call ports; produce the manifest and check results | Calls `aiyo_report` (PDF assembly), `aiyo_preview` (geometry) |
| `aiyo_da` | driving adapter | CLI: `build` / `gap` / `export` | Follows the existing per-module `__main__.py` convention |

> 依賴方向一律**由外向內**：`aiyo_da` → `aiyo_docgen` → `aiyo_docset`（core）；adapters 實作 core 所定義之 ports。core **不得**匯入範本檔、SDK、檔案系統或 CLI 參數。
>
> **已定案（[ADR-002](../../../platform/docs/architecture/adr/0002-da-document-generation.md)）**：上述四模組為**獨立模組**，**不併入** `aiyo_report`；`aiyo_docgen` 可將 `aiyo_report` 與 `aiyo_preview` 作為 adapter 呼叫。

> Dependencies always point **inward**: `aiyo_da` → `aiyo_docgen` → `aiyo_docset` (core); adapters implement the ports defined by the core. The core **must not** import template files, SDKs, the file system or CLI arguments.
>
> **Decided ([ADR-002](../../../platform/docs/architecture/adr/0002-da-document-generation.md))**: the four modules above are **independent modules** and are **not merged into** `aiyo_report`; `aiyo_docgen` may call `aiyo_report` and `aiyo_preview` as adapters.

#### 3.3 依賴圖（文字 DAG）

```
aiyo_da (driving adapter)
   └─> aiyo_docgen (input port / use case)
          ├─> aiyo_docset (domain core)  ← 規則唯一所在
          │      └─> aiyo_nsw.casepack (nsw-casepack.v1)  ──> aiyo_intake.domain
          │      └─> aiyo_baseline (Baseline 模型)        ──> aiyo_screening.domain
          └─ports: BaselineSource | TemplateRepository | DrawingSource
                    | DocumentRenderer | PackageWriter | Clock
                        ↑實作於 driven adapters（NSW / 本機範本庫 / PDF / Sculta / FS）
```

#### 3.4 與既有 Stage 的關係

本子系統屬 PRD 之 **G5 專業交付**（「建模、出圖、審閱、DA」）。G0–G4 既有的 `aiyo_intake`/`aiyo_screening`/`aiyo_report`/`aiyo_preview` 不變；本子系統**消費**其成果（casepack、幾何）而不改其契約。

This subsystem belongs to **G5 Professional delivery** ("modelling, drawing, review, DA") in the PRD. The existing G0–G4 `aiyo_intake`/`aiyo_screening`/`aiyo_report`/`aiyo_preview` are unchanged; this subsystem **consumes** their outputs (casepack, geometry) without changing their contracts.

---

### 4. Data Structures / 資料結構

> 版本命名沿用 `nsw-casepack.v1` 慣例：`<domain>-<name>.v<n>`，以 Python `dataclass` + 手動驗證 + 專屬 Error 實作，**不引入** zod/JSON Schema（與現況一致）。

> Version naming follows the `nsw-casepack.v1` convention: `<domain>-<name>.v<n>`, implemented as Python `dataclass` + manual validation + dedicated Error, **without** introducing zod/JSON Schema (consistent with the status quo).

#### 4.1 既有輸入：`nsw-casepack.v1`（回顧，不改動）

`src/aiyo_nsw/casepack.py`；`VERSION = "nsw-casepack.v1"`。頂層欄位：

| 欄位 | 型別 | 用途 |
|---|---|---|
| `version` | str | 固定 `nsw-casepack.v1` |
| `jurisdiction` | `{code, supported, reason}` | 管轄區與是否支援 |
| `address` | `{canonical, source, parcels[]}` | 基地標識與地塊 |
| `as_of` | str | 資料截止日 |
| `sources` | `{source_id: Source}` | 來源註冊表 |
| `controls` | `Control[] = {name, critical, findings[]}` | 規劃/基地控制 |
| `options` | `Option[] = {name, requires, basis, exclusion}` | 開發選項 |
| `provenance` | `{data_source, verification, release_ready, note}` | 溯源與發布旗標 |

| Field | Type | Purpose |
|---|---|---|
| `version` | str | Fixed to `nsw-casepack.v1` |
| `jurisdiction` | `{code, supported, reason}` | Jurisdiction and whether supported |
| `address` | `{canonical, source, parcels[]}` | Site identifier and parcels |
| `as_of` | str | Data cut-off date |
| `sources` | `{source_id: Source}` | Source registry |
| `controls` | `Control[] = {name, critical, findings[]}` | Planning/site controls |
| `options` | `Option[] = {name, requires, basis, exclusion}` | Development options |
| `provenance` | `{data_source, verification, release_ready, note}` | Provenance and release flags |

**新增需求（已定案，見 [ADR-002](../../../platform/docs/architecture/adr/0002-da-document-generation.md)）**：本子系統需要 `proposal`（高度/樓層/FSR/戶數/車位/CIV/EDC）與 `pathway` 兩個**提案層**資料。定案以 **`nsw-casepack.v2`** 擴充（新增 `proposal`、`pathway` 欄位），**不另立** `da-casepack.v1`；`nsw-casepack.v1` 讀取器維持有效，消費端固定其讀取版本。

**New requirement (decided, see [ADR-002](../../../platform/docs/architecture/adr/0002-da-document-generation.md))**: this subsystem needs two **proposal-level** data items — `proposal` (height/floors/FSR/dwellings/parking/CIV/EDC) and `pathway`. Decided to extend via **`nsw-casepack.v2`** (adding `proposal` and `pathway`) and **not** to create `da-casepack.v1`; the `nsw-casepack.v1` reader remains valid and consumers pin the version they read.

#### 4.2 管制條文庫：`da-baseline.v1`

| 結構 | 欄位 | 說明 |
|---|---|---|
| `Baseline` | `version, jurisdiction, pathway_scope, as_of, instruments[]` | 一次 Baseline 載入之根 |
| `Instrument` | `id, kind, name, version_label, source_ref` | 單一法規文件（LEP/DCP/SEPP/ADG/SEARs/Reg） |
| `Requirement` | `id, instrument_id, clause, text, applicability, required_level, evidence_expected[]` | 單一要求 |
| `applicability` | `{pathway: local_da|rsd|ssd, trigger?}` | 適用管道與條件觸發（bushfire/flood/heritage/…） |
| `required_level` | `M | C | O`（+ `W` 豁免） | 必填 / 條件式 / 選填 / 豁免 |

| Structure | Fields | Description |
|---|---|---|
| `Baseline` | `version, jurisdiction, pathway_scope, as_of, instruments[]` | Root of one Baseline load |
| `Instrument` | `id, kind, name, version_label, source_ref` | A single legal document (LEP/DCP/SEPP/ADG/SEARs/Reg) |
| `Requirement` | `id, instrument_id, clause, text, applicability, required_level, evidence_expected[]` | A single requirement |
| `applicability` | `{pathway: local_da|rsd|ssd, trigger?}` | Applicable pathway and conditional trigger (bushfire/flood/heritage/…) |
| `required_level` | `M | C | O` (+ `W` waiver) | Mandatory / conditional / optional / waived |

- `trigger` 為條件式要求之旗標（如 `contamination`、`slope>15%`、`flood`、`bushfire`、`heritage`、`area>=5ha`）。
- Baseline 為**版本鎖定**物件；若送審當年 ≠ 現行，允許持有兩份 Baseline 並雙軌輸出。

- `trigger` is the flag for conditional requirements (e.g. `contamination`, `slope>15%`, `flood`, `bushfire`, `heritage`, `area>=5ha`).
- The Baseline is a **version-locked** object; if the lodgement year ≠ current, two Baselines may be held and output on two tracks.

#### 4.3 DA 文件集：`da-docset.v1`

| 結構 | 欄位 | 說明 |
|---|---|---|
| `DocSet` | `version, casepack_ref, pathway, baseline_ref, as_of, entries[], compliance_refs[], gaps[]` | 一套文件集之根 |
| `DocEntry` | `id, title_zh, title_en, category, requirement_refs[], status, produces[], evidence, naming` | 單一應備文件 |
| `category` | `form | compliance | narrative | drawing | report | register` | 與主報告 §4.2 生成器對應 |
| `status` | `READY | DRAFT | TBC | WAIVED | BLOCKED | FAILED` | 文件狀態 |
| `provenance` | `source_ids[], baseline_version, template_id, template_version, renderer_version, generated_at, hash` | 溯源 |
| `naming` | `pattern, resolved` | 命名映射結果（§6.3） |

| Structure | Fields | Description |
|---|---|---|
| `DocSet` | `version, casepack_ref, pathway, baseline_ref, as_of, entries[], compliance_refs[], gaps[]` | Root of a document set |
| `DocEntry` | `id, title_zh, title_en, category, requirement_refs[], status, produces[], evidence, naming` | A single required document |
| `category` | `form | compliance | narrative | drawing | report | register` | Maps to the main report section 4.2 generators |
| `status` | `READY | DRAFT | TBC | WAIVED | BLOCKED | FAILED` | Document status |
| `provenance` | `source_ids[], baseline_version, template_id, template_version, renderer_version, generated_at, hash` | Provenance |
| `naming` | `pattern, resolved` | Naming mapping result (section 6.3) |

#### 4.4 合規表列模型（`ComplianceRow`）

| 欄位 | 來源 | 對應表頭 |
|---|---|---|
| `ref` | Baseline `Requirement.id` | 條文編號 |
| `requirement_text` | Baseline `Requirement.text` | `Requirement` / `Control` |
| `proposed` | casepack `proposal.*` | `Proposed` / `Proposal` |
| `assessment` | 領域規則比對結果 | `Complies` / `Compliance` / `Assessment` |
| `evidence` | 引用之報告/圖則 `DocEntry.id` | 佐證 |

| Field | Source | Header |
|---|---|---|
| `ref` | Baseline `Requirement.id` | Clause number |
| `requirement_text` | Baseline `Requirement.text` | `Requirement` / `Control` |
| `proposed` | casepack `proposal.*` | `Proposed` / `Proposal` |
| `assessment` | Domain rule comparison result | `Complies` / `Compliance` / `Assessment` |
| `evidence` | Referenced report/drawing `DocEntry.id` | Evidence |

- 支援既有四種表頭體例：`Control｜Requirement｜Proposed｜Complies`、`Provision｜Compliance`、`Clause｜Provision｜Proposal｜Complies`、`Design｜Provisions｜Compliance`；SSD 另支援 `Issues and Requirements｜EIS Section｜Technical Study`。
- `assessment ∈ {Complies, Does not comply (+依據), Not applicable, TBC}`；`Does not comply` 自動建立 **Clause 4.6 / MERIT 論證** 任務。

- Supports the four existing header formats: `Control｜Requirement｜Proposed｜Complies`, `Provision｜Compliance`, `Clause｜Provision｜Proposal｜Complies` and `Design｜Provisions｜Compliance`; SSD additionally supports `Issues and Requirements｜EIS Section｜Technical Study`.
- `assessment ∈ {Complies, Does not comply (+basis), Not applicable, TBC}`; `Does not comply` automatically creates a **Clause 4.6 / MERIT argument** task.

#### 4.5 閘門狀態機（Gates G0–G9）

```
G0 立項(casepack) → G1 管道判定[閘門] → G2 Baseline 載入 → G3 主文件骨架
   → G4 合規表 → G5 圖則 → G6 技術報告索引 → G7 Form 填製
   → G8 清單/封面 → G9 送件檢查[放行]
```

每個 Gate 有 `pass | fail | blocked`；`fail` 時不得續行（除標記隔離）。狀態碼沿用 `M / C / O / W` 與 `READY / DRAFT / TBC / WAIVED`。

```
G0 Initiate (casepack) → G1 Pathway determination [gate] → G2 Baseline load → G3 Main document skeleton
   → G4 Compliance tables → G5 Drawings → G6 Technical report index → G7 Form completion
   → G8 Register/cover → G9 Lodgement check [release]
```

Each Gate is `pass | fail | blocked`; on `fail` the flow must not continue (except as a marked isolation). Status codes follow `M / C / O / W` and `READY / DRAFT / TBC / WAIVED`.

#### 4.6 追溯與版本（Provenance）

| 項目 | 規則 |
|---|---|
| 來源 | 每筆資料帶 `source_id`（沿用 `nsw-casepack.v1` 之 `sources` 註冊表） |
| 版次 | 以 sha256 `revision`（沿用 `aiyo_report.domain.make_report_id()` 體例） |
| 時效 | `as_of` 貫穿；法規雙軌時記錄兩版本 |
| 產出 | 每份文件 hash + 生成時間；失敗不得覆蓋舊成果 |

| Item | Rule |
|---|---|
| Source | Each data item carries `source_id` (following the `sources` registry of `nsw-casepack.v1`) |
| Revision | sha256 `revision` (following the `aiyo_report.domain.make_report_id()` convention) |
| Currency | `as_of` throughout; record two versions under dual-track |
| Output | Hash + generation time per document; failures must not overwrite previous results |

---

### 5. Use Cases and Flows / 使用案例與流程

| ID | 使用案例 | 輸入 | 輸出 | 對應 Gate |
|---|---|---|---|---|
| UC-1 | 載入/更新 Baseline | 法規來源 | `da-baseline.v1` | G2 |
| UC-2 | 建立/更新 casepack | 地址、產權、提案參數 | `nsw-casepack.v1/v2` | G0 |
| UC-3 | 管道判定 | CIV/EDC、類別 | `pathway` | G1 |
| UC-4 | 生成 DocSet | casepack + Baseline | `da-docset.v1` + manifest | G3–G8 |
| UC-5 | 差距分析 | 現有檔案清單 + Baseline | 已具備/缺少/待補 + 難度 | 任意（唯讀） |
| UC-6 | 匯出送件包 | DocSet | 合併檔案集 + 檢查結果 | G9 |

| ID | Use case | Input | Output | Gate |
|---|---|---|---|---|
| UC-1 | Load/update Baseline | Legal sources | `da-baseline.v1` | G2 |
| UC-2 | Create/update casepack | Address, title, proposal parameters | `nsw-casepack.v1/v2` | G0 |
| UC-3 | Pathway determination | CIV/EDC, category | `pathway` | G1 |
| UC-4 | Generate DocSet | casepack + Baseline | `da-docset.v1` + manifest | G3–G8 |
| UC-5 | Gap analysis | Existing file list + Baseline | present / missing / to-supplement + difficulty | any (read-only) |
| UC-6 | Export submission package | DocSet | merged file set + check results | G9 |

**主流程（UC-4）**
1. 讀 casepack（`aiyo_nsw`）→ 2. 判管道（core 決策樹）→ 3. 載 Baseline（port）→ 4. 推導 `DocEntry[]`（core）→ 5. 生成主文件/合規表（core + renderer port）→ 6. 導入圖則與顧問報告（ports）→ 7. 填表（form port）→ 8. 產 manifest → 9. 送件檢查（G9）。

**Main flow (UC-4)**
1. Read casepack (`aiyo_nsw`) → 2. Determine pathway (core decision tree) → 3. Load Baseline (port) → 4. Derive `DocEntry[]` (core) → 5. Generate main document/compliance tables (core + renderer port) → 6. Import drawings and consultant reports (ports) → 7. Complete forms (form port) → 8. Produce manifest → 9. Lodgement check (G9).

**差距分析流程（UC-5）**：列實際檔案（drive adapter）→ 正規化命名 → 對 Baseline `M/C` 逐項比對 → 輸出三類（已具備/缺少/需補充）與難度（規則：主文件缺失=高、合規表缺失=中、程序文件=低）。

**Gap analysis flow (UC-5)**: list actual files (drive adapter) → normalise naming → compare item by item against Baseline `M/C` → output three classes (present / missing / to-supplement) and difficulty (rules: missing main document = high, missing compliance tables = medium, procedural documents = low).

---

### 6. Templates and Rendering / 模板與渲染

#### 6.1 模板契約

`TemplateDescriptor = {id, version, language: zh-Hant|en, kind, variables[], output_format}`；模板與資料分離，模板不得內含個案資料。

`TemplateDescriptor = {id, version, language: zh-Hant|en, kind, variables[], output_format}`; templates are separated from data and templates must not contain case data.

#### 6.2 渲染規則

- **決定性**：同輸入同輸出；禁止隨機與時鐘外漏（時間由 `Clock` port 注入）。
- **缺值**：一律 placeholder + `TBC`，並列入待補清單。
- **雙語**：主標題與關鍵欄位中英並列。

- **Deterministic**: same input, same output; no randomness and no clock leakage (time is injected via the `Clock` port).
- **Missing values**: always a placeholder + `TBC`, and listed in the to-supplement register.
- **Language**: use English titles and key fields in originals. Translate reader copies separately.

#### 6.3 命名映射

| 管道 | 樣式 |
|---|---|
| Local DA | `Appendix {n} - {DocType} for {DAyy nnnn} - {PPSSWC-nn}.pdf` |
| SSD | `Appendix {AA} - {DocType}.pdf` |
| 版本 | `{DocType} – Revision {X} dated {DD-MM-YY}` |
| 報告 ID | `RPT-<sha256:16>`（沿用既有體例） |

| Pathway | Pattern |
|---|---|
| Local DA | `Appendix {n} - {DocType} for {DAyy nnnn} - {PPSSWC-nn}.pdf` |
| SSD | `Appendix {AA} - {DocType}.pdf` |
| Revision | `{DocType} – Revision {X} dated {DD-MM-YY}` |
| Report ID | `RPT-<sha256:16>` (existing convention) |

#### 6.4 圖則來源介面（`DrawingSource` port）

僅要求交付**已解算幾何或版式**與圖框參數；不得在 core 內處理 CAD 細節。與 `aiyo_preview` / Sculta 之整合置於 driven adapter。

Only requires the delivery of **resolved geometry or layout** and sheet frame parameters; CAD details must not be handled inside the core. Integration with `aiyo_preview` / Sculta lives in the driven adapter.

---

### 7. Validation Gates / 驗證與品質閘門

| 閘門 | 驗證項 | 通過標準 |
|---|---|---|
| G1 | 管道一致性 | 依[適用日期與成本範圍](../knowledge/pathway_decision_matrix.md)核對門檻與決定者 |
| G3 | 主文件章節 | 骨架 100% 到位 |
| G4 | 合規表覆蓋 | LEP/DCP 條文覆蓋率 100%；每項有 `assessment` |
| G5 | 圖則 | 比例尺/真北/圖框/圖號一致（Landscape 僅 1:100/1:200；ESCP 1:500+） |
| G6 | 報告命名 | 全數對應 manifest；無未命名/重複 |
| G7 | 表單 | 必填欄位無空白（申請表/DVS/Owner's Consent） |
| G8 | 清單 vs 實體 | 每項 `READY` 且檔案存在 |
| G9 | 送件 | 所有 `M` 完成；格式符合 Lodgement Guidelines |

| Gate | Check | Pass criterion |
|---|---|---|
| G1 | Pathway consistency | Confirm the [date-specific cost measure and scope](../knowledge/pathway_decision_matrix.md), threshold and decision-maker |
| G3 | Main document sections | Skeleton 100% in place |
| G4 | Compliance table coverage | LEP/DCP clause coverage 100%; every item has an `assessment` |
| G5 | Drawings | Scale/true north/sheet frame/drawing number consistent (Landscape 1:100/1:200 only; ESCP 1:500+) |
| G6 | Report naming | All mapped to the manifest; no unnamed/duplicate |
| G7 | Forms | Mandatory fields not blank (application form/DVS/Owner's Consent) |
| G8 | Register vs actual | Every item `READY` and the file exists |
| G9 | Lodgement | All `M` complete; format matches the Lodgement Guidelines |

**測試策略**：`unittest`（沿用 `tests/test_*.py` 慣例）；以 `synthetic.py` 與公開範例作 fixture；**禁止**使用私人圖說（N7）。新增 `tests/test_docset.py`、`tests/test_baseline.py`、`tests/test_docgen.py`。

**Test strategy**: `unittest` (following the `tests/test_*.py` convention); use `synthetic.py` and public examples as fixtures; private drawings are **prohibited** (N7). Add `tests/test_docset.py`, `tests/test_baseline.py`, `tests/test_docgen.py`.

---

### 8. Exception Handling / 錯誤處理與例外

| 情形 | 處理 |
|---|---|
| 必要資料缺失（等高線、CIV） | 標 `BLOCKED`，列入待補；**不生成錯誤值** |
| 面積取自非產權來源 | 標 `UNVERIFIED`，要求 Title Search 覆核後方可升為 `READY` |
| 管制條文版本不明 | 鎖定查詢當日版本並記錄 `as_of`；不同則雙軌 |
| 提案超標 | 自動標 `Does not comply` 並建立 Clause 4.6 任務 |
| 渲染失敗 | 重試上限 N 次 → 隔離為 `FAILED`，保留中間結果，支援續傳 |
| 圖說來源缺漏 | 產生 placeholder 標 `TBC`，不中斷整批 |

| Case | Handling |
|---|---|
| Missing essential data (contours, CIV) | Mark `BLOCKED` and add to the to-supplement register; **do not generate wrong values** |
| Area from a non-title source | Mark `UNVERIFIED`; require a Title Search to verify before promoting to `READY` |
| Unknown control instrument version | Lock the version as at the query date and record `as_of`; if different, use dual-track |
| Proposal exceeds the standard | Automatically mark `Does not comply` and create a Clause 4.6 task |
| Render failure | Retry up to N times → isolate as `FAILED`, retain intermediate results, support resume |
| Missing drawing source | Produce a placeholder marked `TBC`; do not interrupt the whole batch |

**風險核對清單（源自被否決案）**：cl 8.4 design excellence、cl 8.7 community infrastructure、cl 8.2 日照、SEPP 65/ADG、SEPP 55 污染、交通一致性（DCP Figure E11.26）、Clause 4.6 論證完備性。

**Risk checklist (from the refused applications)**: cl 8.4 design excellence, cl 8.7 community infrastructure, cl 8.2 solar access, SEPP 65/ADG, SEPP 55 contamination, traffic consistency (DCP Figure E11.26), Clause 4.6 argument completeness.

---

### 9. Security and Governance / 安全與治理

- **資料隔離**：案件間不得互相引用私人證據（N6）；輸出以案為界。
- **來源標註**：所有事實引用須帶 `source_id` 與日期。
- **法規時效**：Baseline 版本鎖定；於文件標示 `as_of` 與雙軌差異。
- **商用授權**：轄區發布依 PRD §8 逐項批准前，不得對外宣稱已驗證。

- **Data isolation**: cases must not reference each other's private evidence (N6); output is bounded by case.
- **Source attribution**: all factual references must carry `source_id` and a date.
- **Legal currency**: the Baseline version is locked; show `as_of` and dual-track differences in documents.
- **Commercial licensing**: before each jurisdiction release is approved under PRD section 8, it must not be claimed as verified.

---

### 10. Milestones (order-only) / 分階段實作計畫

| 階段 | 內容 | 依賴 | 驗收 |
|---|---|---|---|
| **M1** | Baseline schema（`da-baseline.v1`）+ 範本庫解析（唯讀） | — | 11 案例可解析出要求清單 |
| **M2** | casepack 擴充（`proposal`/`pathway`）+ 管道決策樹 | M1 | G1 閘門通過 |
| **M3** | DocSet 推導 + 合規表生成 | M2 | G3/G4 覆蓋率 100% |
| **M4** | 圖則介面 + 技術報告索引 | M3 | G5/G6 通過 |
| **M5** | 表單填製 + 清單/封面 + 送件檢查 | M4 | G7–G9 通過 |
| **M6** | 合建方案B（9 lots）試點：Local DA/SEE 主線端到端 | M5 | 試點 DocSet 可送件審閱 |

| Stage | Content | Dependency | Acceptance |
|---|---|---|---|
| **M1** | Baseline schema (`da-baseline.v1`) + template library parsing (read-only) | — | 11 cases can be parsed into a requirement list |
| **M2** | casepack extension (`proposal`/`pathway`) + pathway decision tree | M1 | G1 gate passes |
| **M3** | DocSet derivation + compliance table generation | M2 | G3/G4 coverage 100% |
| **M4** | Drawing interface + technical report index | M3 | G5/G6 pass |
| **M5** | Form completion + register/cover + lodgement check | M4 | G7–G9 pass |
| **M6** | Scheme B (9 lots) pilot: Local DA/SEE main-line end-to-end | M5 | Pilot DocSet ready for submission review |

> 依 AGENTS：**不得**以私人圖說作測試夾具；試點用合成與公開資料。

> Per AGENTS: private drawings **must not** be used as test fixtures; the pilot uses synthetic and public data.

---

### 11. Decisions and Open Questions / 決議與未決問題

**已定案（2026-12-15，業主確認；登錄 [ADR-002](../../../platform/docs/architecture/adr/0002-da-document-generation.md)）**：

1. **案件包版本**：擴充為 **`nsw-casepack.v2`**（新增 `proposal`、`pathway` 欄位），**不另立** `da-casepack.v1`；`nsw-casepack.v1` 讀取器維持有效。
2. **模組命名**：`aiyo_baseline` / `aiyo_docset` / `aiyo_docgen` / `aiyo_da` 為**獨立模組**，**不併入** `aiyo_report`。
3. **登錄**：本架構登錄為 **ADR-002**。

**未決（待後續）**：

4. Baseline 是否提升至 `packages/contracts/`（跨產品契約）？目前該目錄為空；待第二個產品有需求時再定。
5. `DrawingSource` 幾何來源之優先序（Sculta / Blender / 外部 CAD）？

**Decided (2026-12-15, owner confirmed; registered as [ADR-002](../../../platform/docs/architecture/adr/0002-da-document-generation.md))**:

1. **Casepack version**: extend to **`nsw-casepack.v2`** (adding `proposal` and `pathway` fields), **without** creating `da-casepack.v1`; the `nsw-casepack.v1` reader remains valid.
2. **Module naming**: `aiyo_baseline` / `aiyo_docset` / `aiyo_docgen` / `aiyo_da` are **independent modules** and are **not merged into** `aiyo_report`.
3. **Registration**: this architecture is registered as **ADR-002**.

**Open (for later)**:

4. Should the Baseline be promoted to `packages/contracts/` (a cross-product contract)? The directory is currently empty; decide when a second product needs it.
5. Priority order for the `DrawingSource` geometry source (Sculta / Blender / external CAD)?

---

### 12. Sources and Legal Basis / 來源與依據

- **架構**：`platform/docs/architecture/adr/0001-hexagonal-architecture.md`（2026-12-15）、`platform/docs/architecture/adr/0002-da-document-generation.md`（ADR-002，2026-12-15）。
- **既有契約**：`products/property/services/development-feasibility/src/aiyo_nsw/casepack.py`（`nsw-casepack.v1`）。
- **既有模組**：`src/aiyo_intake`、`src/aiyo_screening`、`src/aiyo_report`、`src/aiyo_nsw`、`src/aiyo_preview`、`src/aiyo_commissioning`；測試於 `tests/`。
- **產品/服務規格**：[prd.md](../../Australia_New_South_Wales_Property_Feasibility_Report_Service/docs/prd.md)、[report-catalogue.md](../../Australia_New_South_Wales_Property_Feasibility_Report_Service/docs/report-catalogue.md)、`AU_NSW_Penrith_Site_FEASIBILITY_STUDY_PROCESS.md`。
- **DA 要求基準**：[local_da_document_requirements.md](../knowledge/local_da_document_requirements.md)、[ssd_document_requirements.md](../knowledge/ssd_document_requirements.md)、[pathway_decision_matrix.md](../knowledge/pathway_decision_matrix.md)。
- **範本證據**：`CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/` 各案例之 `_DA_Audit/DA_Document_Readiness_Report.md`。
- **命名規範**：`governance/naming-and-filing.md`。

- **Architecture**: `platform/docs/architecture/adr/0001-hexagonal-architecture.md` (2026-12-15), `platform/docs/architecture/adr/0002-da-document-generation.md` (ADR-002, 2026-12-15).
- **Existing contracts**: `products/property/services/development-feasibility/src/aiyo_nsw/casepack.py` (`nsw-casepack.v1`).
- **Existing modules**: `src/aiyo_intake`, `src/aiyo_screening`, `src/aiyo_report`, `src/aiyo_nsw`, `src/aiyo_preview`, `src/aiyo_commissioning`; tests under `tests/`.
- **Product/service specifications**: [prd.md](../../Australia_New_South_Wales_Property_Feasibility_Report_Service/docs/prd.md), [report-catalogue.md](../../Australia_New_South_Wales_Property_Feasibility_Report_Service/docs/report-catalogue.md), `AU_NSW_Penrith_Site_FEASIBILITY_STUDY_PROCESS.md`.
- **DA requirement basis**: [Local Council DA Document Preparation Specification](../knowledge/local_da_document_requirements.md), [State Government DA Document Preparation Specification](../knowledge/ssd_document_requirements.md), [Approval Pathway Decision Matrix](../knowledge/pathway_decision_matrix.md).
- **Template evidence**: `CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/` per-case `_DA_Audit/DA_Document_Readiness_Report.md`.
- **Naming rules**: `governance/naming-and-filing.md`.

> 全部以 **2026-12-15** 查詢為準；實作前須以官方最新版覆核，並依 `governance/work-log-prompt.md` 記錄進度。

> All as at **2026-12-15**; verify against the latest official versions before implementation and record progress per `governance/work-log-prompt.md`.
