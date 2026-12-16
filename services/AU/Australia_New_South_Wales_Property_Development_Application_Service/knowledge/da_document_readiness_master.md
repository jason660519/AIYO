# DA Document Readiness Report (Master)

## Part 1 — English instructions for AI agents

- **Version**: v1.0 ｜ **As-at**: 2026-12-15
- **Scope**: DA document preparation for the 64 Union Road Penrith project; also serves as the **general DA document generation baseline** for the AIYO `development-feasibility` service.
- **Companion documents**:
  - [Local Council DA — Document Preparation Specification](local_da_document_requirements.md) — Local Council DA requirements baseline
  - [State Government DA (SSD) — Document Preparation Specification](ssd_document_requirements.md) — [SSD](<../../../governance/property/docs/TECHNICAL_TERMS.md#ssd-zh>) requirements baseline
  - [Approval Pathway Decision Matrix](pathway_decision_matrix.md) — the two pathways' criteria and case-by-case determination
  - [DA Document Generation Process — Architecture Design](../docs/da_document_generation_architecture.md) — generation subsystem SDD (architecture + data structures)
  - Each template-case report: `output/templates/<case>/_DA_Audit/DA_Document_Readiness_Report.md`
- **Nature**: This report consolidates the template analysis conclusions, DA document generation logic, dependent data items, generation order, validation standards, field mapping rules and exception-handling mechanisms.

---

## 1. Template Library Overview and Analysis Conclusions

### 1.1 Template library composition
`CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/` holds **11 real lodgement cases** (+1 design case study PDF), spanning both approval pathways and approved / refused outcomes (among them **#8 is a mid-lodgement snapshot**, not a decided archive; see the note in §9):

| Type | Cases | Pathway |
|---|---|---|
| SSD (state significant) | 48-storey 614-632 High St `SSD-99780457`; Atlassian `SSD-10405` | State |
| Local DA (Panel) | 14 Phillip St St Marys; 23 Lethbridge St; 96-98 Lethbridge & 42-46 Evan St; 180 GWH Kingswood; 172 Lord Sheffield; 184 Lord Sheffield | Local |
| Local DA (successful template) | 41-43 Forbes St Liverpool `2018SSW022` | Local |
| Refused | TOGA 634-638 `DA20-0148`; UPG 614-632 `DA20-0167` | Local |

### 1.2 Core analysis conclusions
1. **The main document differs between the two pathways**: Local DA = **[Statement of environmental effects (SEE)](<../../../governance/property/docs/TECHNICAL_TERMS.md#see-zh>)**; SSD = **[Environmental impact statement (EIS)](<../../../governance/property/docs/TECHNICAL_TERMS.md#eis-zh>) (with Declaration) + Scoping + [Secretary's environmental assessment requirements (SEARs)](<../../../governance/property/docs/TECHNICAL_TERMS.md#sears-zh>)**. This is the most fundamental difference and determines the structure of the whole document set.
2. **The appendix classification differs**: SSD uses **Appendix A–ZZ** (double letters); Local DA uses `Appendix N` / `Attachment N` / numeric prefix `NN.`.
3. **Compliance tables vary in form but share one axis**: all are "**control provision → proposal → complies / assessment**". Observed columns:
   - `Control ｜ Requirement ｜ Proposed ｜ Complies`
   - `Provision ｜ Compliance`
   - `Clause ｜ Provision ｜ Proposal ｜ Complies`
   - `Design ｜ Provisions ｜ Compliance`
   - SSD: `Issues and Requirements ｜ EIS Section ｜ Technical Study`
4. **The residential iron triangle**: **Site Analysis + SEE + [Building Sustainability Index (BASIX)](<../../../governance/property/docs/TECHNICAL_TERMS.md#basix-zh>)** is the minimum mandatory set for a Local DA.
5. **Apartment added-value requirements**: [State Environmental Planning Policy (SEPP)](<../../../governance/property/docs/TECHNICAL_TERMS.md#sepp-zh>) 65 / [Apartment Design Guide (ADG)](<../../../governance/property/docs/TECHNICAL_TERMS.md#adg-zh>) ([Design verification statement (DVS)](<../../../governance/property/docs/TECHNICAL_TERMS.md#dvs-zh>), solar access, cross ventilation, material board, illustrative views, models).
6. **Refusal risk is highly concentrated**: the two refused cases (TOGA / UPG) share the risks of **Penrith [Local Environmental Plan (LEP)](<../../../governance/property/docs/TECHNICAL_TERMS.md#lep-zh>) cl 8.4 design excellence**, **cl 8.7 community infrastructure**, **solar access / ADG/SEPP65**, **traffic consistency ([Development Control Plan (DCP)](<../../../governance/property/docs/TECHNICAL_TERMS.md#dcp-zh>) Figure E11.26)** and **SEPP 55 contamination**. → See §8 "Risk checklist" of this report.
7. **Naming and version control**: Penrith requires plans to be merged into a single file, prohibits CAD, and marks versions in the name.

### 1.3 Common attributes vs differentiated requirements (summary)
- **Common**: s4.15 is the core of assessment; all have a main document + technical appendices; all have compliance tables; all require Site Analysis, landscape, civil/stormwater, transport, noise, geotechnical, waste and accessibility.
- **Differentiated**: preliminary procedure (Scoping/SEARs mandatory only for SSD), appendix numbering method, jurisdiction (Commonwealth only for SSD), exhibition and [Response to submissions (RtS)](<../../../governance/property/docs/TECHNICAL_TERMS.md#rts-zh>) (mandatory for SSD), and the closing and modification procedures.

---

## 2. Pathway Determination

Criteria rest on **EP&A Act s4.36** and **SEPP (Planning Systems) 2021 Sch 1/2/6**. The decision tree, thresholds and case-by-case determinations are set out in [Approval Pathway Decision Matrix](pathway_decision_matrix.md). Key points:
- `SSD ≠ RSD ≠ Local DA`; [Regionally significant development (RSD)](<../../../governance/property/docs/TECHNICAL_TERMS.md#rsd-zh>) is a Local DA with a "different determiner".
- There is no single SSD dollar threshold for residential; verify category by category.
- Penrith: from 2026-01-16 most RSD is decided by the **LPP** on behalf of the panel.

---

## 3. Requirements Baseline

- **If taking the Local DA pathway** → follow [Local Council DA — Document Preparation Specification](local_da_document_requirements.md) (Penrith DCP 2014 F3/F4 + ADG + DVS).
- **If taking the SSD pathway** → follow [State Government DA (SSD) — Document Preparation Specification](ssd_document_requirements.md) (EIS/Scoping/SEARs + Appendix A–ZZ).

---

## 4. DA Document Generation Logic

### 4.1 Generation principles
1. **Data-driven**: each document is rendered from a structured "project data pack (casepack)" rather than written by hand.
2. **Pathway-parameterised**: `pathway ∈ {local_da, ssd, rsd}` determines the document set and the appendix numbering method.
3. **Traceable**: each document records its source data items, template version, generation time and hash.
4. **Idempotent**: identical input and template version produce identical output; re-running produces no duplicates.
5. **Gated**: the next stage begins only after the previous stage has passed validation.

### 4.2 Document classification and generator mapping

| Category | Document (example) | Generation method | Dependency |
|---|---|---|---|
| **Form class** | DA application form, Owner's Consent, DVS, BASIX summary sheet | Template fill | casepack basic fields |
| **Compliance class** | LEP/DCP/SEPP65/ADG/SEARs compliance tables | Rules engine (rules→table) | control provision library + proposal parameters |
| **Narrative class** | SEE / EIS sections, Scoping Report | Skeleton + section assembly | site analysis, proposal description |
| **Drawing class** | Site Plan, Floor, Elevation, Section, Shadow | Parameterised drawings + drawing frame | CAD/BIM geometry or drawing source |
| **Report class** | transport, noise, geotechnical, flood, contamination, landscape, waste | Import consultant reports + index | external consultant deliverables |
| **Register class** | document manifest, lodgement checklist, progress report | Aggregate the above results | all |

### 4.3 Generation order (Dependency DAG)

```
G0 Initiation and data preparation (casepack creation, title/area/CIV)
      │
G1 Pathway determination (local_da / rsd / ssd)  ← [Gate: once the pathway is fixed, it determines the subsequent document set]
      │
G2 Control provision library load (LEP/DCP/SEPP/ADG/SEARs provision retrieval and version pinning)
      │
G3 Main document skeleton generation (SEE / EIS section skeleton)
      │
G4 Compliance table generation (item-by-item comparison against draft parameters)
      │
G5 Drawing generation (Site/Floor/Elev/Section/Shadow/Landscape…)
      │
G6 Technical report aggregation and indexing (consultant deliverable import + naming normalisation)
      │
G7 Form filling (application form, DVS, BASIX summary, Owners Consent)
      │
G8 Document list and cover sheet (manifest, drawing list, BASIX commitments)
      │
G9 Lodgement check and release (Checklist gate, format check, completeness validation)
```

---

## 5. Data Dependencies

| Document | Required data items (dependencies) |
|---|---|
| Application form / checklist | applicant, owner, lot (Lot/DP), address, zoning, use, CIV/[Estimated development cost (EDC)](<../../../governance/property/docs/TECHNICAL_TERMS.md#edc-zh>) |
| SEE / EIS | site analysis elements (a–q), proposal description, control provisions, impact assessment |
| Site Analysis | boundary dimensions and area, north point, **0.5–1 m contours**, access points, services, easements, view, drainage, geology, heritage, adjoining buildings, vegetation, noise sources, contamination |
| Compliance tables | control provision library (LEP/DCP/SEPP/ADG/SEARs versions) + proposal parameters (height, FSR, setback, dwellings, parking…) |
| BASIX / [Ecologically sustainable development (ESD)](<../../../governance/property/docs/TECHNICAL_TERMS.md#esd-zh>) | dwelling count, area, energy/water/hot water system parameters |
| DVS | designer name/registration number, design-criteria correspondence |
| Shadow / Solar access | geometric model, **21 June sun path**, adjoining obstruction, living-room window and private open space locations |
| Landscape | site, retained/removed trees, deep soil zone, material standards (AS 4419/4454) |
| Transport / TMAP | dwelling count, parking, access points, road network, peak flows |
| Waste | dwelling count, use, generation rate (80 / 40 L/dwelling/week…) |
| Landscape / civil / flood | topography, contours, drainage, rainfall, **1 in 100 ARI** flood level |
| Conditional reports | trigger flags (bushfire, flood, salinity, heritage, contamination, slope>15%, area ≥5ha…) |

---

## 6. Field Mapping

### 6.1 General mapping
| Source (casepack) | Target (document field) |
|---|---|
| `site.lot_dp` / `site.address` | site identifier in all documents |
| `proposal.height_m` / `height_storeys` | compliance table `Proposed`, Elevation/Section annotation, Clause 4.6 |
| `proposal.fsr` | compliance table, Development details |
| `proposal.dwellings` / `mix` | BASIX, waste, transport, Development details |
| `proposal.parking` | transport report, Development details |
| `cost.civ` / `cost.edc` | pathway determination, fees, PS 21-022 report |
| `controls.*` (LEP/DCP provision values) | compliance table `Requirement`/`Control` columns |
| `assessment.*` (comparison results) | compliance table `Complies` / `Assessment` columns |

### 6.2 Compliance table mapping (four-column form as example)
`Control` ← control provision library; `Requirement` ← provision threshold; `Proposed` ← proposal parameters; `Complies` ← rules-engine comparison result (Complies / Does not comply + basis).

### 6.3 Naming mapping
- Local DA: `Appendix {n} - {DocType} for {DAyy nnnn} - {PPSSWC-nn}.pdf`
- SSD: `Appendix {AA} - {DocType}.pdf`
- Version: `{DocType} – Revision {X} dated {DD-MM-YY}`

---

## 7. Validation Gates

| Gate | Check | Pass standard |
|---|---|---|
| **G1 pathway** | Pathway determination consistency | No contradiction in CIV against thresholds; determiner correct |
| **G3 main document** | SEE/EIS section completeness | Section skeleton 100% in place (against §4.2 skeleton) |
| **G4 compliance tables** | Item-by-item coverage | LEP/DCP provision coverage 100%; each item has Complies or justification |
| **G5 drawings** | Scale/annotation | Scale compliant (Landscape only 1:100/1:200, etc.); includes true north and scale bar; drawing frame matches drawing number |
| **G6 technical reports** | Naming normalisation and indexing | All map to the manifest; no unnamed/duplicate files |
| **G7 Forms** | Mandatory fields | No blank fields in application form, DVS, Owners Consent mandatory fields |
| **G8 list** | List vs actual | Every manifest item `READY` and file exists; drawing list matches the drawings |
| **G9 lodgement** | Checklist | All `M` (Mandatory) items complete; format complies with Lodgement Guidelines (merged file, non-CAD, version naming) |

**M/C/O/W status codes** (following the existing skeleton): `M` mandatory, `C` conditional, `O` optional, `W` waived; document status: `READY / DRAFT / TBC / WAIVED`.

---

## 8. Exception Handling

### 8.1 Missing data
| Situation | Handling |
|---|---|
| Mandatory data missing (e.g. contours, CIV) | Mark `BLOCKED`, add to the to-be-supplied list, **do not generate wrong values** |
| Area taken from a non-title source (e.g. a website) | Mark `UNVERIFIED`, require Title Search verification before it becomes `READY` |
| Control provision version unknown | Pin the version as at the enquiry date and record the as-at; if different from the year of lodgement, list both tracks |

### 8.2 Compliance contradictions
| Situation | Handling |
|---|---|
| Proposal value exceeds the standard (height/FSR…) | Automatically mark `Does not comply`, create a **Clause 4.6 / MERIT justification** task |
| Cannot determine | Mark `TBC`, attach a list of open questions |

### 8.3 Generation failure
| Situation | Handling |
|---|---|
| Rendering failure / template incompatibility | Retry (up to N times) → isolate as `FAILED`, preserve intermediate results, support resumption |
| Drawing source missing | Produce a placeholder and mark `TBC`, do not interrupt the whole batch |

### 8.4 Risk checklist (from the refused cases)
1. cl 8.4 design excellence (competition fidelity, emerging architect, DIP concurrence)
2. cl 8.7 community infrastructure (must be a dedicated public road/recreation area of adequate value)
3. cl 8.2 public open space solar access
4. SEPP 65 / ADG (solar, overshadowing, cross ventilation, apartment mix)
5. SEPP 55 contamination
6. Traffic consistency (DCP Figure E11.26 north-south road; do not channel traffic onto roads not planned for it)
7. Completeness of the Clause 4.6 variation justification

---

## 9. Gap Analysis Summary

The per-case "already available / missing / to be supplemented / completion difficulty / follow-up schedule" is detailed in each case's `_DA_Audit/DA_Document_Readiness_Report.md`. This report lists only an index:

| Case (link to per-case report) | Pathway | Already available | Main gaps | Difficulty |
|---|---|---|---|---|
| [Five-storey apartments — 14 Phillip St St Marys](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/五層公寓-14 Phillip Street St Marys 2760,16 Phillip Street St Marys 2760,18 Phillip Street St Marys 2760-2020/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | Plans, landscape, civil, waste, transport, accessibility, Cl 4.6 | **SEE**, BASIX, standalone LEP/DCP compliance table, DVS, solar/ventilation study | Medium–High |
| [Four-storey apartments — 23 Lethbridge St St Marys](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/四層公寓-23 Lethbridge Street St Marys-2020/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | Architectural drawings, landscape, drainage, noise, accessibility (procedural documents complete) | **SEE**, BASIX, Waste, Traffic, compliance table, DVS | High |
| [Six-storey — 96-98 Lethbridge & 42-46 Evan St](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/六層-96-98 Lethbridge Street & 42-46 Evan St Penrith-2022/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | SEE, landscape, stormwater, biodiversity, flood, geotechnical, waste, noise, survey | BASIX, standalone transport, accessibility, DVS, standalone LEP/DCP compliance table | Medium |
| [Eight-storey Shop Top — 41-43 Forbes St Liverpool](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/八層-Shop Top Housing 成功案例 41-43 Forbes Street, Liverpool-R4 1188m2 FSR2.68/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | SEE, DVS, landscape, stormwater, transport, waste, 3D Visual, Survey | BASIX, standalone compliance table, QS cost, Shadow/Solar diagrams | Low–Medium |
| [Eight-storey apartments — 180 GWH Kingswood](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/八層公寓-180 Great Western Highway Kingswood 2747,26 Rodgers Street Kingswood 2747-2022/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | SEE, transport, acoustic, landscape, civil, Cl 4.6, agency concurrence/referral, peer review | BASIX, compliance table, Site Analysis, Waste, Geotech, Flood, DVS | Medium–High |
| [Ten-storey apartments — 172 Lord Sheffield](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/十層公寓-172 Lord Sheffield Circuit Penrith 2750-2022/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | SoEE, ADG table, 36 attachments (incl. BASIX, landscape, flood, geotechnical, transport, noise, heritage, accessibility, rail) | standalone LEP/DCP compliance table, standalone DVS, (numbers 15/29/31/33 missing) | Low–Medium |
| [31-storey apartments — 184 Lord Sheffield](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/31層公寓-184 Lord Sheffield Circuit Penrith 2022-1.1億澳幣建築成本/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA / RSD | SEE, Design Report, Cl 4.6, community infrastructure dedication, determination documents | compliance table, DVS, standalone technical reports, TempDoc content to be confirmed | Medium |
| [48-storey apartments — 614-632 High St](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/48層公寓-614-632 High Street, Penrith/_DA_Audit/DA_Document_Readiness_Report.md>) | **SSD** | EIS, Scoping, SEARs, Appendix A–ZZ, three compliance tables | RtS Report itself, Submissions, DVS, social/economic/climate sections | Medium–High |
| [Atlassian Office & Hotel](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/Atlassian - Office and Hotel Development/_DA_Audit/DA_Document_Readiness_Report.md>) | **SSD** | EIS, SEARs, Appendix A–II, RtS, MOD4/MOD9 packs, determination documents | EIS Declaration / compliance item confirmation (all residential-type requirements N/A) | Low |
| [TOGA 634-638 (refused)](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/37層公寓-被council否決-TOGA-634-638 High Street and 87-91 Union Road, Penrith/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | SEE, Council assessment report, design competition, Geotech, landscape, agency letters | BASIX, SEPP65 DVS/ADG, compliance table, Waste, Flood, Access, transport, SIA; **weak design-excellence/CI justification** | High |
| [UPG 614-632 (refused)](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/45層公寓-被council否決-UPG-614-632 High Street Penrith 2750-2021/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | SEE, BASIX, SEPP65 Verification, Waste, Flood, Traffic, ESD, Aboriginal Heritage | compliance table, Noise, Access, Site Analysis, Arborist, SIA, Heritage; **weak transport/CI justification** | Medium–High |

> **Two qualifiers**:
> 1. **#8 (48-storey SSD)**: at download time (2026-12-14) it is an **in-progress Response to Submissions snapshot**, not containing the Assessment Report / Consent / Notice of Determination, and is **not an "already-decided case archive"** (see the case report's preamble).
> 2. **#7 (31-storey)**: in the year of lodgement it was a Local DA (Panel); if **CIV > $30M**, under the current regime it is **RSD** (decided by the Penrith LPP), **not SSD**.

---

## 10. Sources and Legal Basis

- **Requirements baseline**: Penrith DCP 2014 Part F3/F4; ADG Appendices; DVS template (local PDF, see §7 of the two specification documents).
- **Pathway criteria**: EP&A Act 1979 s4.36, s4.15; SEPP (Planning Systems) 2021 Sch 1/2/6; EP&A Regulation 2021 Reg 91, Sch 4.
- **Regime changes**: Planning System Reforms Act 2025; NSW Planning official pages (SSD, RSD, planning panels, HDA).
- **Template evidence**: SEE/EIS, compliance tables, Panel determinations and file-naming conventions of each case under `CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/`.

> All current as at the **2026-12-15** enquiry; before formal lodgement, verify against the latest official versions.

## Part 2 — DA 文件準備報告｜DA Document Readiness Report (Master) / Bilingual guide for engineers

- **文件版本 / Version**: v1.0｜**查詢基準日 / As-at**: 2026-12-15
- **適用範圍 / Scope**: 64 Union Road Penrith 專案之 DA 文件準備；並作為 AIYO `development-feasibility` 服務之**通用 DA 文件生成基準**。
- **配套文件 / Companion documents**:
  - [local_da_document_requirements.md](local_da_document_requirements.md) — Local Council DA 要求基準
  - [ssd_document_requirements.md](ssd_document_requirements.md) — SSD 要求基準
  - [pathway_decision_matrix.md](pathway_decision_matrix.md) — 兩管道判準與逐案判定
  - [da_document_generation_architecture.md](../docs/da_document_generation_architecture.md) — 生成子系統 SDD（架構＋資料結構）
  - 各範本案例報告：`output/templates/<案例>/_DA_Audit/DA_Document_Readiness_Report.md`
- **性質 / Nature**: 本報告併入範本分析結論、DA 文件生成邏輯、依賴數據項、生成順序、驗證標準、欄位映射規則與異常處理機制。

- **Version**: v1.0 ｜ **As-at**: 2026-12-15
- **Scope**: DA document preparation for the 64 Union Road Penrith project; also serves as the **general DA document generation baseline** for the AIYO `development-feasibility` service.
- **Companion documents**:
  - [Local Council DA — Document Preparation Specification](local_da_document_requirements.md) — Local Council DA requirements baseline
  - [State Government DA (SSD) — Document Preparation Specification](ssd_document_requirements.md) — SSD requirements baseline
  - [Approval Pathway Decision Matrix](pathway_decision_matrix.md) — the two pathways' criteria and case-by-case determination
  - [DA Document Generation Process — Architecture Design](../docs/da_document_generation_architecture.md) — generation subsystem SDD (architecture + data structures)
  - Each template-case report: `output/templates/<case>/_DA_Audit/DA_Document_Readiness_Report.md`
- **Nature**: This report consolidates the template analysis conclusions, DA document generation logic, dependent data items, generation order, validation standards, field mapping rules and exception-handling mechanisms.

---

## 1. Template Library Overview and Analysis Conclusions / 範本庫總覽與分析結論

### 1.1 Template library composition / 範本庫組成
`CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/` 收錄 **11 個真實送審案例**（+1 設計案例研究 PDF），橫跨兩條審批管道與獲准／被否決結果（其中 **#8 為送審進行中快照**，非已決定存檔，見 §9 註）：

`CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/` holds **11 real lodgement cases** (+1 design case study PDF), spanning both approval pathways and approved / refused outcomes (among them **#8 is a mid-lodgement snapshot**, not a decided archive; see the note in §9):

| 類型 | 案例 | 管道 |
|---|---|---|
| SSD（州重大） | 48層 614-632 High St `SSD-99780457`；Atlassian `SSD-10405` | 州 |
| 地方 DA（Panel） | 14 Phillip St St Marys；23 Lethbridge St；96-98 Lethbridge & 42-46 Evan St；180 GWH Kingswood；172 Lord Sheffield；184 Lord Sheffield | 地方 |
| 地方 DA（成功範本） | 41-43 Forbes St Liverpool `2018SSW022` | 地方 |
| 被否決 | TOGA 634-638 `DA20-0148`；UPG 614-632 `DA20-0167` | 地方 |

| Type | Cases | Pathway |
|---|---|---|
| SSD (state significant) | 48-storey 614-632 High St `SSD-99780457`; Atlassian `SSD-10405` | State |
| Local DA (Panel) | 14 Phillip St St Marys; 23 Lethbridge St; 96-98 Lethbridge & 42-46 Evan St; 180 GWH Kingswood; 172 Lord Sheffield; 184 Lord Sheffield | Local |
| Local DA (successful template) | 41-43 Forbes St Liverpool `2018SSW022` | Local |
| Refused | TOGA 634-638 `DA20-0148`; UPG 614-632 `DA20-0167` | Local |

### 1.2 Core analysis conclusions / 核心分析結論
1. **兩管道主文件不同**：地方 DA = **SEE**；SSD = **EIS（含 Declaration）+ Scoping + SEARs**。此為最根本差異，決定整份文件集結構。
2. **附錄分類法不同**：SSD 用 **Appendix A–ZZ**（雙字母）；地方 DA 用 `Appendix N` / `Attachment N` / 數字前綴 `NN.`。
3. **合規表體例雖多，主軸一致**：皆為「**控制條文 → 提案 → 是否合規/評語**」。實測欄位：
   - `Control ｜ Requirement ｜ Proposed ｜ Complies`
   - `Provision ｜ Compliance`
   - `Clause ｜ Provision ｜ Proposal ｜ Complies`
   - `Design ｜ Provisions ｜ Compliance`
   - SSD：`Issues and Requirements ｜ EIS Section ｜ Technical Study`
4. **住宅鐵三角**：**Site Analysis + SEE + BASIX** 為地方 DA 之最小必備。
5. **公寓加值要求**：SEPP 65 / ADG（DVS、solar access、cross ventilation、material board、illustrative views、models）。
6. **否決風險高度集中**：兩被否決案（TOGA / UPG）共同風險為 **Penrith LEP cl 8.4 design excellence**、**cl 8.7 community infrastructure**、**日照 / ADG/SEPP65**、**交通一致性（DCP Figure E11.26）**、**SEPP 55 污染**。→ 見本報告 §8「風險核對清單」。
7. **命名與版本控制**：Penrith 要求計畫檔合併為單一檔、禁 CAD、版本以命名標示。

1. **The main document differs between the two pathways**: Local DA = **SEE**; SSD = **EIS (with Declaration) + Scoping + SEARs**. This is the most fundamental difference and determines the structure of the whole document set.
2. **The appendix classification differs**: SSD uses **Appendix A–ZZ** (double letters); Local DA uses `Appendix N` / `Attachment N` / numeric prefix `NN.`.
3. **Compliance tables vary in form but share one axis**: all are "**control provision → proposal → complies / assessment**". Observed columns:
   - `Control ｜ Requirement ｜ Proposed ｜ Complies`
   - `Provision ｜ Compliance`
   - `Clause ｜ Provision ｜ Proposal ｜ Complies`
   - `Design ｜ Provisions ｜ Compliance`
   - SSD: `Issues and Requirements ｜ EIS Section ｜ Technical Study`
4. **The residential iron triangle**: **Site Analysis + SEE + BASIX** is the minimum mandatory set for a Local DA.
5. **Apartment added-value requirements**: SEPP 65 / ADG (DVS, solar access, cross ventilation, material board, illustrative views, models).
6. **Refusal risk is highly concentrated**: the two refused cases (TOGA / UPG) share the risks of **Penrith LEP cl 8.4 design excellence**, **cl 8.7 community infrastructure**, **solar access / ADG/SEPP65**, **traffic consistency (DCP Figure E11.26)** and **SEPP 55 contamination**. → See §8 "Risk checklist" of this report.
7. **Naming and version control**: Penrith requires plans to be merged into a single file, prohibits CAD, and marks versions in the name.

### 1.3 Common attributes vs differentiated requirements (summary) / 共通屬性 vs 差異化要求（摘要）
- **共通**：s4.15 為評估核心；皆有主文件 + 技術附錄；皆有合規表；皆需 Site Analysis、景觀、土木/雨水、交通、噪音、地質、廢物、無障礙。
- **差異**：前置程序（Scoping/SEARs 僅 SSD 必要）、附錄編號法、法域（Commonwealth 僅 SSD）、展覽與 RtS（SSD 必要）、收尾與修改程序。

- **Common**: s4.15 is the core of assessment; all have a main document + technical appendices; all have compliance tables; all require Site Analysis, landscape, civil/stormwater, transport, noise, geotechnical, waste and accessibility.
- **Differentiated**: preliminary procedure (Scoping/SEARs mandatory only for SSD), appendix numbering method, jurisdiction (Commonwealth only for SSD), exhibition and RtS (mandatory for SSD), and the closing and modification procedures.

---

## 2. Pathway Determination / 審批管道判定

以 **EP&A Act s4.36** 與 **SEPP (Planning Systems) 2021 Sch 1/2/6** 判準。決策樹、門檻與逐案判定詳見 [pathway_decision_matrix.md](pathway_decision_matrix.md)。要點：
- `SSD ≠ RSD ≠ Local DA`；RSD 為「決定者不同」之地方 DA。
- 住宅無單一 SSD 金額門檻；須逐類別核對。
- Penrith：2026-01-16 起 RSD 多由 **LPP** 代決。

Criteria rest on **EP&A Act s4.36** and **SEPP (Planning Systems) 2021 Sch 1/2/6**. The decision tree, thresholds and case-by-case determinations are set out in [Approval Pathway Decision Matrix](pathway_decision_matrix.md). Key points:
- `SSD ≠ RSD ≠ Local DA`; RSD is a Local DA with a "different determiner".
- There is no single SSD dollar threshold for residential; verify category by category.
- Penrith: from 2026-01-16 most RSD is decided by the **LPP** on behalf of the panel.

---

## 3. Requirements Baseline / 要求基準

- **若走地方 DA** → 依 [local_da_document_requirements.md](local_da_document_requirements.md)（Penrith DCP 2014 F3/F4 + ADG + DVS）。
- **若走 SSD** → 依 [ssd_document_requirements.md](ssd_document_requirements.md)（EIS/Scoping/SEARs + Appendix A–ZZ）。

- **If taking the Local DA pathway** → follow [Local Council DA — Document Preparation Specification](local_da_document_requirements.md) (Penrith DCP 2014 F3/F4 + ADG + DVS).
- **If taking the SSD pathway** → follow [State Government DA (SSD) — Document Preparation Specification](ssd_document_requirements.md) (EIS/Scoping/SEARs + Appendix A–ZZ).

---

## 4. DA Document Generation Logic / DA 文件生成邏輯

### 4.1 Generation principles / 生成原則
1. **資料驅動（data-driven）**：每份文件由結構化「專案資料包（casepack）」渲染，非手工撰寫。
2. **管道參數化**：以 `pathway ∈ {local_da, ssd, rsd}` 決定文件集與附錄編號法。
3. **可追溯**：每份文件記錄來源資料項、範本版本、生成時間、雜湊值。
4. **冪等（idempotent）**：相同輸入與範本版本產生相同輸出；重跑不產生重複。
5. **閘門式（gated）**：前一階段驗證通過才進下一階段。

1. **Data-driven**: each document is rendered from a structured "project data pack (casepack)" rather than written by hand.
2. **Pathway-parameterised**: `pathway ∈ {local_da, ssd, rsd}` determines the document set and the appendix numbering method.
3. **Traceable**: each document records its source data items, template version, generation time and hash.
4. **Idempotent**: identical input and template version produce identical output; re-running produces no duplicates.
5. **Gated**: the next stage begins only after the previous stage has passed validation.

### 4.2 Document classification and generator mapping / 文件分類與生成器對應

| 類別 | 文件（例） | 生成方式 | 依賴 |
|---|---|---|---|
| **Form 表單類** | DA 申請表、Owner's Consent、DVS、BASIX 摘要表 | 樣板填充（template fill） | casepack 基本欄位 |
| **Compliance 合規表類** | LEP/DCP/SEPP65/ADG/SEARs 合規表 | 規則引擎（rules→table） | 管制條文庫 + 提案參數 |
| **Narrative 敘述類** | SEE / EIS 章節、Scoping Report | 骨架 + 段落組裝（section assembly） | 站點分析、提案描述 |
| **Drawing 圖則類** | Site Plan、Floor、Elevation、Section、Shadow | 參數化圖說 + 圖框（drawing frame） | CAD/BIM 幾何或圖說來源 |
| **Report 技術報告類** | 交通、噪音、地質、淹水、污染、景觀、廢物 | 由顧問報告導入 + 索引化 | 外部顧問交付物 |
| **Register 台帳類** | 文件清單 manifest、送件檢查表、進度報表 | 由前述結果彙整 | 全部 |

| Category | Document (example) | Generation method | Dependency |
|---|---|---|---|
| **Form class** | DA application form, Owner's Consent, DVS, BASIX summary sheet | Template fill | casepack basic fields |
| **Compliance class** | LEP/DCP/SEPP65/ADG/SEARs compliance tables | Rules engine (rules→table) | control provision library + proposal parameters |
| **Narrative class** | SEE / EIS sections, Scoping Report | Skeleton + section assembly | site analysis, proposal description |
| **Drawing class** | Site Plan, Floor, Elevation, Section, Shadow | Parameterised drawings + drawing frame | CAD/BIM geometry or drawing source |
| **Report class** | transport, noise, geotechnical, flood, contamination, landscape, waste | Import consultant reports + index | external consultant deliverables |
| **Register class** | document manifest, lodgement checklist, progress report | Aggregate the above results | all |

### 4.3 Generation order (Dependency DAG) / 生成順序（Dependency DAG）

```
G0 立項與資料整備 (casepack 建立、產權/面積/CIV)
      │
G1 管道判定 (local_da / rsd / ssd)  ← 【閘門：路徑一旦定案，決定後續文件集】
      │
G2 管制條文庫載入 (LEP/DCP/SEPP/ADG/SEARs 條文抓取與版本鎖定)
      │
G3 主文件骨架生成 (SEE / EIS 章節骨架)
      │
G4 合規表生成 (依草案參數逐項比對)
      │
G5 圖則生成 (Site/Floor/Elev/Section/Shadow/Landscape…)
      │
G6 技術報告彙整與索引 (顧問交付物導入 + 命名正規化)
      │
G7 Form 類填製 (申請表、DVS、BASIX 摘要、Owners Consent)
      │
G8 文件清單與封面頁 (manifest、drawing list、BASIX commitments)
      │
G9 送件檢查與放行 (Checklist gate、格式檢查、完整性驗證)
```

```
G0 Initiation and data preparation (casepack creation, title/area/CIV)
      │
G1 Pathway determination (local_da / rsd / ssd)  ← [Gate: once the pathway is fixed, it determines the subsequent document set]
      │
G2 Control provision library load (LEP/DCP/SEPP/ADG/SEARs provision retrieval and version pinning)
      │
G3 Main document skeleton generation (SEE / EIS section skeleton)
      │
G4 Compliance table generation (item-by-item comparison against draft parameters)
      │
G5 Drawing generation (Site/Floor/Elev/Section/Shadow/Landscape…)
      │
G6 Technical report aggregation and indexing (consultant deliverable import + naming normalisation)
      │
G7 Form filling (application form, DVS, BASIX summary, Owners Consent)
      │
G8 Document list and cover sheet (manifest, drawing list, BASIX commitments)
      │
G9 Lodgement check and release (Checklist gate, format check, completeness validation)
```

---

## 5. Data Dependencies / 依賴數據項

| 文件 | 必需資料項（依賴） |
|---|---|
| 申請表 / 檢查表 | 申請人、業主、地號（Lot/DP）、地址、分區、用途、CIV/EDC |
| SEE / EIS | 站點分析要素（a–q）、提案描述、管制條文、影響評估 |
| Site Analysis | 邊界尺寸面積、指北、**0.5–1 m 等高線**、出入口、服務、地役權、view、排水、地質、遺產、鄰棟、植被、噪音源、污染 |
| 各合規表 | 管制條文庫（LEP/DCP/SEPP/ADG/SEARs 版本）+ 提案參數（高度、FSR、退縮、戶數、車位…） |
| BASIX / ESD | 住宅數、面積、能源/水/熱水系統參數 |
| DVS | 設計師姓名/註冊號、設計準則對應 |
| Shadow / Solar access | 幾何模型、**6/21 太陽軌跡**、鄰棟遮擋、起居室窗與私密開放空間位置 |
| Landscape | 基地、保留/移除樹木、深土帶、材料標準（AS 4419/4454） |
| 交通 / TMAP | 戶數、車位、出入口、路網、尖峰流量 |
| 廢物 | 戶數、用途、產生率（80 / 40 L/戶/週…） |
| 景觀 / 土木 / 淹水 | 地形、等高線、排水、雨量、**1 in 100 ARI** 洪水位 |
| 條件式報告 | 觸發旗標（bushfire、flood、salinity、heritage、contamination、slope>15%、面積≥5ha…） |

| Document | Required data items (dependencies) |
|---|---|
| Application form / checklist | applicant, owner, lot (Lot/DP), address, zoning, use, CIV/EDC |
| SEE / EIS | site analysis elements (a–q), proposal description, control provisions, impact assessment |
| Site Analysis | boundary dimensions and area, north point, **0.5–1 m contours**, access points, services, easements, view, drainage, geology, heritage, adjoining buildings, vegetation, noise sources, contamination |
| Compliance tables | control provision library (LEP/DCP/SEPP/ADG/SEARs versions) + proposal parameters (height, FSR, setback, dwellings, parking…) |
| BASIX / ESD | dwelling count, area, energy/water/hot water system parameters |
| DVS | designer name/registration number, design-criteria correspondence |
| Shadow / Solar access | geometric model, **21 June sun path**, adjoining obstruction, living-room window and private open space locations |
| Landscape | site, retained/removed trees, deep soil zone, material standards (AS 4419/4454) |
| Transport / TMAP | dwelling count, parking, access points, road network, peak flows |
| Waste | dwelling count, use, generation rate (80 / 40 L/dwelling/week…) |
| Landscape / civil / flood | topography, contours, drainage, rainfall, **1 in 100 ARI** flood level |
| Conditional reports | trigger flags (bushfire, flood, salinity, heritage, contamination, slope>15%, area ≥5ha…) |

---

## 6. Field Mapping / 欄位映射規則

### 6.1 General mapping / 通用映射
| 來源（casepack） | 目標（文件欄位） |
|---|---|
| `site.lot_dp` / `site.address` | 所有文件之基地標識 |
| `proposal.height_m` / `height_storeys` | 合規表 `Proposed`、Elevation/Section 標註、Clause 4.6 |
| `proposal.fsr` | 合規表、Development details |
| `proposal.dwellings` / `mix` | BASIX、廢物、交通、Development details |
| `proposal.parking` | 交通報告、Development details |
| `cost.civ` / `cost.edc` | 管道判定、規費、PS 21-022 報告 |
| `controls.*`（LEP/DCP 條文值） | 合規表 `Requirement`/`Control` 欄 |
| `assessment.*`（比對結果） | 合規表 `Complies` / `Assessment` 欄 |

| Source (casepack) | Target (document field) |
|---|---|
| `site.lot_dp` / `site.address` | site identifier in all documents |
| `proposal.height_m` / `height_storeys` | compliance table `Proposed`, Elevation/Section annotation, Clause 4.6 |
| `proposal.fsr` | compliance table, Development details |
| `proposal.dwellings` / `mix` | BASIX, waste, transport, Development details |
| `proposal.parking` | transport report, Development details |
| `cost.civ` / `cost.edc` | pathway determination, fees, PS 21-022 report |
| `controls.*` (LEP/DCP provision values) | compliance table `Requirement`/`Control` columns |
| `assessment.*` (comparison results) | compliance table `Complies` / `Assessment` columns |

### 6.2 Compliance table mapping (four-column form as example) / 合規表映射（以四欄式為例）
`Control（管制條文）` ← 管制條文庫；`Requirement（要求值）` ← 條文門檻；`Proposed（提案值）` ← 提案參數；`Complies（是否合規）` ← 規則引擎比對結果（Complies / Does not comply + 依據）。

`Control` ← control provision library; `Requirement` ← provision threshold; `Proposed` ← proposal parameters; `Complies` ← rules-engine comparison result (Complies / Does not comply + basis).

### 6.3 Naming mapping / 命名映射
- 地方 DA：`Appendix {n} - {DocType} for {DAyy nnnn} - {PPSSWC-nn}.pdf`
- SSD：`Appendix {AA} - {DocType}.pdf`
- 版本：`{DocType} – Revision {X} dated {DD-MM-YY}`

- Local DA: `Appendix {n} - {DocType} for {DAyy nnnn} - {PPSSWC-nn}.pdf`
- SSD: `Appendix {AA} - {DocType}.pdf`
- Version: `{DocType} – Revision {X} dated {DD-MM-YY}`

---

## 7. Validation Gates / 驗證標準

| 閘門 | 驗證項 | 通過標準 |
|---|---|---|
| **G1 管道** | 管道判定一致性 | CIV 對照門檻無矛盾；決定者正確 |
| **G3 主文件** | SEE/EIS 章節完整 | 章節骨架 100% 到位（對照 §4.2 骨架） |
| **G4 合規表** | 逐項覆蓋率 | LEP/DCP 條文覆蓋率 100%；每項有 Complies 或論證 |
| **G5 圖則** | 比例尺/標註 | 比例尺符合（Landscape 僅 1:100/1:200 等）；含真北與比例尺；圖框與圖號一致 |
| **G6 技術報告** | 命名正規化與索引 | 全部可對應 manifest；無未命名/重複檔 |
| **G7 Form** | 必填欄位 | 申請表、DVS、Owners Consent 必填欄位無空白 |
| **G8 清單** | 清單 vs 實體 | manifest 每項 `READY` 且檔案存在；drawing list 與圖說一致 |
| **G9 送件** | 檢查表 | 所有 `M`（Mandatory）項完成；格式符合 Lodgement Guidelines（合併檔、非 CAD、版本命名） |

| Gate | Check | Pass standard |
|---|---|---|
| **G1 pathway** | Pathway determination consistency | No contradiction in CIV against thresholds; determiner correct |
| **G3 main document** | SEE/EIS section completeness | Section skeleton 100% in place (against §4.2 skeleton) |
| **G4 compliance tables** | Item-by-item coverage | LEP/DCP provision coverage 100%; each item has Complies or justification |
| **G5 drawings** | Scale/annotation | Scale compliant (Landscape only 1:100/1:200, etc.); includes true north and scale bar; drawing frame matches drawing number |
| **G6 technical reports** | Naming normalisation and indexing | All map to the manifest; no unnamed/duplicate files |
| **G7 Forms** | Mandatory fields | No blank fields in application form, DVS, Owners Consent mandatory fields |
| **G8 list** | List vs actual | Every manifest item `READY` and file exists; drawing list matches the drawings |
| **G9 lodgement** | Checklist | All `M` (Mandatory) items complete; format complies with Lodgement Guidelines (merged file, non-CAD, version naming) |

**M/C/O/W 狀態碼**（沿用既有骨架）：`M` 必填、`C` 條件式、`O` 選填、`W` 豁免；文件狀態：`READY / DRAFT / TBC / WAIVED`。

**M/C/O/W status codes** (following the existing skeleton): `M` mandatory, `C` conditional, `O` optional, `W` waived; document status: `READY / DRAFT / TBC / WAIVED`.

---

## 8. Exception Handling / 異常處理機制

### 8.1 Missing data / 資料缺漏
| 情形 | 處理 |
|---|---|
| 必要資料缺失（如等高線、CIV） | 標記 `BLOCKED`，列入待補清單，**不生成錯誤值** |
| 面積取自非產權來源（如網站） | 標 `UNVERIFIED`，要求 Title Search 覆核後才升為 `READY` |
| 管制條文版本不明 | 鎖定查詢當日版本並記錄 as-at；如與送審當年不同則雙軌並列 |

| Situation | Handling |
|---|---|
| Mandatory data missing (e.g. contours, CIV) | Mark `BLOCKED`, add to the to-be-supplied list, **do not generate wrong values** |
| Area taken from a non-title source (e.g. a website) | Mark `UNVERIFIED`, require Title Search verification before it becomes `READY` |
| Control provision version unknown | Pin the version as at the enquiry date and record the as-at; if different from the year of lodgement, list both tracks |

### 8.2 Compliance contradictions / 合規矛盾
| 情形 | 處理 |
|---|---|
| 提案值超標（height/FSR…） | 自動標記 `Does not comply`，建立 **Clause 4.6 / MERIT 論證** 任務 |
| 無法判定 | 標 `TBC`，附未決問題清單 |

| Situation | Handling |
|---|---|
| Proposal value exceeds the standard (height/FSR…) | Automatically mark `Does not comply`, create a **Clause 4.6 / MERIT justification** task |
| Cannot determine | Mark `TBC`, attach a list of open questions |

### 8.3 Generation failure / 生成失敗
| 情形 | 處理 |
|---|---|
| 渲染失敗／範本不相容 | 重試（上限 N 次）→ 隔離為 `FAILED`，保留中間結果，支持續傳 |
| 圖說來源缺漏 | 產生 placeholder 並標 `TBC`，不中斷整批 |

| Situation | Handling |
|---|---|
| Rendering failure / template incompatibility | Retry (up to N times) → isolate as `FAILED`, preserve intermediate results, support resumption |
| Drawing source missing | Produce a placeholder and mark `TBC`, do not interrupt the whole batch |

### 8.4 Risk checklist (from the refused cases) / 風險核對清單（源自被否決案）
1. cl 8.4 design excellence（競賽忠實度、emerging architect、DIP concurrence）
2. cl 8.7 community infrastructure（須 dedicated public road/recreation area 且價值充分）
3. cl 8.2 公共開放空間日照
4. SEPP 65 / ADG（太陽能、overshadowing、cross ventilation、apartment mix）
5. SEPP 55 污染
6. 交通一致性（DCP Figure E11.26 north-south road；勿將車流導入非規劃道路）
7. Clause 4.6 變更論證之完備性

1. cl 8.4 design excellence (competition fidelity, emerging architect, DIP concurrence)
2. cl 8.7 community infrastructure (must be a dedicated public road/recreation area of adequate value)
3. cl 8.2 public open space solar access
4. SEPP 65 / ADG (solar, overshadowing, cross ventilation, apartment mix)
5. SEPP 55 contamination
6. Traffic consistency (DCP Figure E11.26 north-south road; do not channel traffic onto roads not planned for it)
7. Completeness of the Clause 4.6 variation justification

---

## 9. Gap Analysis Summary / 差距分析總覽

逐案之「已具備／缺少／待補充／完成難度／後續時程」詳見各案例之 `_DA_Audit/DA_Document_Readiness_Report.md`。本報告僅列索引：

The per-case "already available / missing / to be supplemented / completion difficulty / follow-up schedule" is detailed in each case's `_DA_Audit/DA_Document_Readiness_Report.md`. This report lists only an index:

| 案例（連結逐案報告） | 管道 | 已具備 | 主要缺口 | 難度 |
|---|---|---|---|---|
| [五層公寓-14 Phillip St St Marys](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/五層公寓-14 Phillip Street St Marys 2760,16 Phillip Street St Marys 2760,18 Phillip Street St Marys 2760-2020/_DA_Audit/DA_Document_Readiness_Report.md>) | 地方 DA | Plans、景觀、土木、廢物、交通、無障礙、Cl 4.6 | **SEE**、BASIX、獨立 LEP/DCP 合規表、DVS、日照/通風研究 | 中–高 |
| [四層公寓-23 Lethbridge St St Marys](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/四層公寓-23 Lethbridge Street St Marys-2020/_DA_Audit/DA_Document_Readiness_Report.md>) | 地方 DA | 建築圖、景觀、排水、噪音、無障礙（程序文件完整） | **SEE**、BASIX、Waste、Traffic、合規表、DVS | 高 |
| [六層-96-98 Lethbridge & 42-46 Evan St](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/六層-96-98 Lethbridge Street & 42-46 Evan St Penrith-2022/_DA_Audit/DA_Document_Readiness_Report.md>) | 地方 DA | SEE、景觀、雨水、生物多樣性、洪水、地質、廢物、噪音、測量 | BASIX、獨立交通、無障礙、DVS、獨立 LEP/DCP 合規表 | 中 |
| [八層-Shop Top 41-43 Forbes St Liverpool](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/八層-Shop Top Housing 成功案例 41-43 Forbes Street, Liverpool-R4 1188m2 FSR2.68/_DA_Audit/DA_Document_Readiness_Report.md>) | 地方 DA | SEE、DVS、景觀、雨水、交通、廢物、3D Visual、Survey | BASIX、獨立合規表、QS 造價、Shadow/Solar 圖 | 低–中 |
| [八層公寓-180 GWH Kingswood](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/八層公寓-180 Great Western Highway Kingswood 2747,26 Rodgers Street Kingswood 2747-2022/_DA_Audit/DA_Document_Readiness_Report.md>) | 地方 DA | SEE、交通、聲學、景觀、土木、Cl 4.6、機構同意/徵詢、peer review | BASIX、合規表、Site Analysis、Waste、Geotech、Flood、DVS | 中–高 |
| [十層公寓-172 Lord Sheffield](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/十層公寓-172 Lord Sheffield Circuit Penrith 2750-2022/_DA_Audit/DA_Document_Readiness_Report.md>) | 地方 DA | SoEE、ADG 表、36 項附件（含 BASIX、景觀、洪患、地質、交通、噪音、遺產、無障礙、rail） | 獨立 LEP/DCP 合規表、獨立 DVS、（編號 15/29/31/33 缺號） | 低–中 |
| [31層公寓-184 Lord Sheffield](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/31層公寓-184 Lord Sheffield Circuit Penrith 2022-1.1億澳幣建築成本/_DA_Audit/DA_Document_Readiness_Report.md>) | 地方 DA／RSD | SEE、Design Report、Cl 4.6、社區基礎設施獻地、決定文件 | 合規表、DVS、獨立技術報告、TempDoc 內容待確認 | 中 |
| [48層公寓-614-632 High St](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/48層公寓-614-632 High Street, Penrith/_DA_Audit/DA_Document_Readiness_Report.md>) | **SSD** | EIS、Scoping、SEARs、Appendix A–ZZ、三張合規表 | RtS Report 本體、Submissions、DVS、社會經濟/氣候章節 | 中–高 |
| [Atlassian Office & Hotel](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/Atlassian - Office and Hotel Development/_DA_Audit/DA_Document_Readiness_Report.md>) | **SSD** | EIS、SEARs、Appendix A–II、RtS、MOD4/MOD9 包、決定文件 | EIS Declaration／合規項目確認（住宅類要求皆 N/A） | 低 |
| [TOGA 634-638（被否決）](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/37層公寓-被council否決-TOGA-634-638 High Street and 87-91 Union Road, Penrith/_DA_Audit/DA_Document_Readiness_Report.md>) | 地方 DA | SEE、Council 評估報告、設計競賽、Geotech、景觀、機構函文 | BASIX、SEPP65 DVS/ADG、合規表、Waste、Flood、Access、交通、SIA；**設計卓越/CI 論證弱** | 高 |
| [UPG 614-632（被否決）](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/45層公寓-被council否決-UPG-614-632 High Street Penrith 2750-2021/_DA_Audit/DA_Document_Readiness_Report.md>) | 地方 DA | SEE、BASIX、SEPP65 Verification、Waste、Flood、Traffic、ESD、Aboriginal Heritage | 合規表、Noise、Access、Site Analysis、Arborist、SIA、Heritage；**交通/CI 論證弱** | 中–高 |

| Case (link to per-case report) | Pathway | Already available | Main gaps | Difficulty |
|---|---|---|---|---|
| [Five-storey apartments — 14 Phillip St St Marys](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/五層公寓-14 Phillip Street St Marys 2760,16 Phillip Street St Marys 2760,18 Phillip Street St Marys 2760-2020/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | Plans, landscape, civil, waste, transport, accessibility, Cl 4.6 | **SEE**, BASIX, standalone LEP/DCP compliance table, DVS, solar/ventilation study | Medium–High |
| [Four-storey apartments — 23 Lethbridge St St Marys](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/四層公寓-23 Lethbridge Street St Marys-2020/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | Architectural drawings, landscape, drainage, noise, accessibility (procedural documents complete) | **SEE**, BASIX, Waste, Traffic, compliance table, DVS | High |
| [Six-storey — 96-98 Lethbridge & 42-46 Evan St](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/六層-96-98 Lethbridge Street & 42-46 Evan St Penrith-2022/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | SEE, landscape, stormwater, biodiversity, flood, geotechnical, waste, noise, survey | BASIX, standalone transport, accessibility, DVS, standalone LEP/DCP compliance table | Medium |
| [Eight-storey Shop Top — 41-43 Forbes St Liverpool](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/八層-Shop Top Housing 成功案例 41-43 Forbes Street, Liverpool-R4 1188m2 FSR2.68/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | SEE, DVS, landscape, stormwater, transport, waste, 3D Visual, Survey | BASIX, standalone compliance table, QS cost, Shadow/Solar diagrams | Low–Medium |
| [Eight-storey apartments — 180 GWH Kingswood](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/八層公寓-180 Great Western Highway Kingswood 2747,26 Rodgers Street Kingswood 2747-2022/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | SEE, transport, acoustic, landscape, civil, Cl 4.6, agency concurrence/referral, peer review | BASIX, compliance table, Site Analysis, Waste, Geotech, Flood, DVS | Medium–High |
| [Ten-storey apartments — 172 Lord Sheffield](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/十層公寓-172 Lord Sheffield Circuit Penrith 2750-2022/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | SoEE, ADG table, 36 attachments (incl. BASIX, landscape, flood, geotechnical, transport, noise, heritage, accessibility, rail) | standalone LEP/DCP compliance table, standalone DVS, (numbers 15/29/31/33 missing) | Low–Medium |
| [31-storey apartments — 184 Lord Sheffield](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/31層公寓-184 Lord Sheffield Circuit Penrith 2022-1.1億澳幣建築成本/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA / RSD | SEE, Design Report, Cl 4.6, community infrastructure dedication, determination documents | compliance table, DVS, standalone technical reports, TempDoc content to be confirmed | Medium |
| [48-storey apartments — 614-632 High St](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/48層公寓-614-632 High Street, Penrith/_DA_Audit/DA_Document_Readiness_Report.md>) | **SSD** | EIS, Scoping, SEARs, Appendix A–ZZ, three compliance tables | RtS Report itself, Submissions, DVS, social/economic/climate sections | Medium–High |
| [Atlassian Office & Hotel](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/Atlassian - Office and Hotel Development/_DA_Audit/DA_Document_Readiness_Report.md>) | **SSD** | EIS, SEARs, Appendix A–II, RtS, MOD4/MOD9 packs, determination documents | EIS Declaration / compliance item confirmation (all residential-type requirements N/A) | Low |
| [TOGA 634-638 (refused)](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/37層公寓-被council否決-TOGA-634-638 High Street and 87-91 Union Road, Penrith/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | SEE, Council assessment report, design competition, Geotech, landscape, agency letters | BASIX, SEPP65 DVS/ADG, compliance table, Waste, Flood, Access, transport, SIA; **weak design-excellence/CI justification** | High |
| [UPG 614-632 (refused)](<../../../CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/45層公寓-被council否決-UPG-614-632 High Street Penrith 2750-2021/_DA_Audit/DA_Document_Readiness_Report.md>) | Local DA | SEE, BASIX, SEPP65 Verification, Waste, Flood, Traffic, ESD, Aboriginal Heritage | compliance table, Noise, Access, Site Analysis, Arborist, SIA, Heritage; **weak transport/CI justification** | Medium–High |

> **兩點性質校正**：
> 1. **#8（48層 SSD）**：下載當下（2026-12-14）為 **Response to Submissions 進行中快照**，未含 Assessment Report／Consent／Notice of Determination，**非「已決定案件存檔」**（詳見該案報告 §前言）。
> 2. **#7（31層）**：送審當年為地方 DA（Panel），若 **CIV > $30M**，現行制度屬 **RSD**（由 Penrith LPP 決定），**非 SSD**。

> **Two qualifiers**:
> 1. **#8 (48-storey SSD)**: at download time (2026-12-14) it is an **in-progress Response to Submissions snapshot**, not containing the Assessment Report / Consent / Notice of Determination, and is **not an "already-decided case archive"** (see the case report's preamble).
> 2. **#7 (31-storey)**: in the year of lodgement it was a Local DA (Panel); if **CIV > $30M**, under the current regime it is **RSD** (decided by the Penrith LPP), **not SSD**.

---

## 10. Sources and Legal Basis / 來源與法規依據

- **要求基準**：Penrith DCP 2014 Part F3/F4；ADG Appendices；DVS 範本（本機 PDF，見兩份說明文件 §7）。
- **管道判準**：EP&A Act 1979 s4.36、s4.15；SEPP (Planning Systems) 2021 Sch 1/2/6；EP&A Regulation 2021 Reg 91、Sch 4。
- **制度變動**：Planning System Reforms Act 2025；NSW Planning 官方頁面（SSD、RSD、規劃小組、HDA）。
- **範本證據**：`CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/` 各案例之 SEE/EIS、合規表、Panel 決定書、檔名慣例。

- **Requirements baseline**: Penrith DCP 2014 Part F3/F4; ADG Appendices; DVS template (local PDF, see §7 of the two specification documents).
- **Pathway criteria**: EP&A Act 1979 s4.36, s4.15; SEPP (Planning Systems) 2021 Sch 1/2/6; EP&A Regulation 2021 Reg 91, Sch 4.
- **Regime changes**: Planning System Reforms Act 2025; NSW Planning official pages (SSD, RSD, planning panels, HDA).
- **Template evidence**: SEE/EIS, compliance tables, Panel determinations and file-naming conventions of each case under `CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/`.

> 全部以 **2026-12-15** 查詢為準；正式送件前須以官方最新版覆核。

> All current as at the **2026-12-15** enquiry; before formal lodgement, verify against the latest official versions.
