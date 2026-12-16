# Blank Official Forms Register — DA Lodgement Pathways

## Part 1 — English instructions for AI agents

- **Version**: v1.0 · **As-at**: 2026-12-15 (Asia/Shanghai)
- **Purpose**: One findable library of the **blank official forms and templates** used to lodge a development application (DA) on each NSW approval pathway. An AI agent copies a blank form from here and fills it per case, instead of re-downloading it every time.
- **Pathways covered (all four)**: Common (every pathway), Local DA (including [Regionally significant development (RSD)](<../../../../governance/property/docs/TECHNICAL_TERMS.md#rsd-zh>)), [State significant development (SSD)](<../../../../governance/property/docs/TECHNICAL_TERMS.md#ssd-zh>), [Complying development certificate (CDC)](<../../../../governance/property/docs/TECHNICAL_TERMS.md#cdc-zh>), Integrated.
- **Not in scope**: (a) completed worked examples — those live in `CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/` (local-only); (b) legislation and guidance PDFs — those live under `Appendix_002_All_Construction_Code/` (local-only).
- **Companion documents**: [pathway decision matrix](../../../Australia_New_South_Wales_Property_Development_Application_Service/knowledge/pathway_decision_matrix.md), [local DA specification](../../../Australia_New_South_Wales_Property_Development_Application_Service/knowledge/local_da_document_requirements.md), [SSD specification](../../../Australia_New_South_Wales_Property_Development_Application_Service/knowledge/ssd_document_requirements.md), [document-generation architecture (ADR-002)](../../../Australia_New_South_Wales_Property_Development_Application_Service/docs/da_document_generation_architecture.md).

> ⚠️ **Honesty rule**: do not invent form titles, official URLs or versions. Record an entry precisely only when the official source is confirmed; otherwise leave the URL/version cell as `— (record on download)` and keep the row in §6.

---

### 1. Where this library lives, and why

- **Folder**: `products/Australia_New_South_Wales_Property_Feasibility_Report_Service/templates/blank-forms/`
- The **register** (`00-index.md`) is tracked in Git. The **downloaded official PDFs are local-only** — they are third-party material and must never be committed (see root `.gitignore` and `governance/naming-and-filing.md`).
- **Note on filing**: `governance/naming-and-filing.md` §2 files "reference templates" under the local-only `output/templates/`. This blank-forms library sits under the *service* `templates/` because it is a **reusable input to the document-generation service** (ADR-002 `TemplateRepository` port; `TemplateDescriptor = {id, version, language, kind, variables[], output_format}`). If the owner prefers a single reference-templates home, consolidate into `output/templates/` and update both this file and the service instructions.

### 2. Folder map

```
templates/blank-forms/
├── 00-index.md      ← this register (tracked)
├── common/          ← forms used on every pathway
├── local-da/        ← Local DA (incl. RSD)
├── ssd/             ← State Significant Development
├── cdc/             ← Complying Development Certificate
└── integrated/      ← Integrated development (s4.46 approvals)
```

### 3. Naming and placement

- Keep the **official file name** where it is meaningful; otherwise use `NN_<pathway>_<form-name>.pdf`.
- One blank form per file. **Never fill a blank in place** — copy it into the case folder first, then edit the copy.
- For every stored file record: issuing authority, official URL, version and download date (`as-at`).

---

### 4. Register — blank forms by pathway

**Status legend**: `local` = already available in this repo (see §5, do not re-download) · `to download` = not yet stored, queued in §6 · `online tool` = generated in a web tool, not a downloadable blank · `project-prepared` = no official blank form; AIYO prepares it from a project template.

#### 4.1 Common — every pathway

| # | Blank form / template | Issuing authority | Status | Local path / note |
|---|---|---|---|---|
| C1 | Design Verification Statement — **Development Applications** | NSW DPE | `local` | [design-verification-statement-template-development-applications-form.pdf](../../Appendix_002_All_Construction_Code/Form-design-verification-statement-template-complying-development/design-verification-statement-template-development-applications-form.pdf) |
| C2 | Design Verification Statement — **Complying Development** | NSW DPE | `local` | [design-verification-statement-template-complying-development-form.pdf](../../Appendix_002_All_Construction_Code/Form-design-verification-statement-template-complying-development/design-verification-statement-template-complying-development-form.pdf) |
| C3 | Development Application form (incl. Owner's Consent) | NSW Planning Portal | `online tool` | Completed in the Portal per application; no blank PDF to store |
| C4 | [Building Sustainability Index (BASIX)](<../../../../governance/property/docs/TECHNICAL_TERMS.md#basix-zh>) Certificate | NSW DPE (BASIX) | `online tool` | Generated via the BASIX online tool against stamped plans |
| C5 | Cost report / Cost Estimate (QS) | Quantity Surveyor / applicant | `project-prepared` | No official blank; > $3M requires a detailed cost report (Planning Circular PS 21-022) |
| C6 | Title search / cadastral plan | NSW LRS | `to download` | Obtained per property |

#### 4.2 Local DA (incl. RSD)

| # | Blank form / template | Issuing authority | Status | Local path / note |
|---|---|---|---|---|
| L1 | DA submission requirements (F3) | Penrith City Council ([Development Control Plan (DCP)](<../../../../governance/property/docs/TECHNICAL_TERMS.md#dcp-zh>) 2014) | `local` | [Penrith_DCP_2014_Part_F3_DA_Submission_Requirements.pdf](../../Appendix_002_All_Construction_Code/PENRITH%20DCP/Penrith_DCP_2014_Part_F3_DA_Submission_Requirements.pdf) |
| L2 | Technical information (F4) | Penrith City Council (DCP 2014) | `local` | [f4_technical_information.pdf](../../Appendix_002_All_Construction_Code/PENRITH%20DCP/f4_technical_information.pdf) |
| L3 | DA information sheet | Penrith City Council | `local` | [Penrith DA form dainformationsheet_190516.pdf](../../Appendix_002_All_Construction_Code/PENRITH%20DCP/Penrith%20DA%20form%20dainformationsheet_190516.pdf) |
| L4 | Construction Work Zone application | Penrith City Council | `local` | [Construction_Work_Zone_Application_FY2022-23.pdf](../../Appendix_002_All_Construction_Code/PENRITH%20DCP/Construction_Work_Zone_Application_FY2022-23.pdf) |
| L5 | Statement of Environmental Effects ([Statement of environmental effects (SEE, 環境影響說明書)](<../../../../governance/property/docs/TECHNICAL_TERMS.md#see-zh>)) template | AIYO (no official form) | `project-prepared` | Skeleton in [local DA specification §4.2](../../../Australia_New_South_Wales_Property_Development_Application_Service/knowledge/local_da_document_requirements.md) |
| L6 | [Local Environmental Plan (LEP)](<../../../../governance/property/docs/TECHNICAL_TERMS.md#lep-zh>) / DCP compliance table | AIYO (no official form) | `project-prepared` | `Control ｜ Requirement ｜ Proposed ｜ Complies` |
| L7 | Clause 4.6 variation request | AIYO (no official form) | `project-prepared` | Six-step justification |
| L8 | Council lodgement / checklist forms (per Council) | LGA (Council) | `to download` | Add per LGA as cases require (Penrith confirmed local) |

#### 4.3 SSD — State Significant Development

| # | Blank form / template | Issuing authority | Status | Local path / note |
|---|---|---|---|---|
| S1 | Generic [Secretary's environmental assessment requirements (SEARs)](<../../../../governance/property/docs/TECHNICAL_TERMS.md#sears-zh>) template ([State Environmental Planning Policy (SEPP)](<../../../../governance/property/docs/TECHNICAL_TERMS.md#sepp-zh>) (Planning Systems) 2021 Sch 1 s19(2)(a)/s26(1), Sch 2 s1–16) | NSW [NSW Department of Planning, Housing and Infrastructure (DPHI)](<../../../../governance/property/docs/TECHNICAL_TERMS.md#dphi-zh>) | `to download` | A generic copy exists **outside the repo** (Desktop PDF); file the official copy into `ssd/` |
| S2 | SEARs industry-specific templates (e.g. Housing) | NSW DPHI | `to download` | Placeholders already used in the 64 Union Road case (`03_SEARs/`) |
| S3 | Scoping Report template | NSW DPHI | `to download` | — |
| S4 | [Environmental impact statement (EIS, 環境影響評估報告)](<../../../../governance/property/docs/TECHNICAL_TERMS.md#eis-zh>) template / structure | NSW DPHI (SEARs-driven) | `project-prepared` | Structure in [SSD specification §3.2](../../../Australia_New_South_Wales_Property_Development_Application_Service/knowledge/ssd_document_requirements.md) |
| S5 | EIS Declaration | NSW DPHI | `to download` | Signed by applicant + principal environmental consultant |
| S6 | SEARs / Statutory / DCP compliance-table templates | NSW DPHI / AIYO | `project-prepared` | Column structure in [SSD specification §3.3](../../../Australia_New_South_Wales_Property_Development_Application_Service/knowledge/ssd_document_requirements.md) |
| S7 | Major Projects application form | NSW Planning Portal — Major Projects | `online tool` | Completed in the Portal |
| S8 | Response to Submissions ([Response to submissions (RtS)](<../../../../governance/property/docs/TECHNICAL_TERMS.md#rts-zh>)) Report template | NSW DPHI | `to download` | — |

#### 4.4 CDC — Complying Development Certificate

| # | Blank form / template | Issuing authority | Status | Local path / note |
|---|---|---|---|---|
| D1 | Application for a Complying Development Certificate | Council / registered certifier | `to download` | Confirm current title and version before filing |
| D2 | CDC determination / certificate template | Council / registered certifier | `to download` | — |
| D3 | Complying-development checklists (Housing SEPP) | NSW DPHI | `to download` | Verify applicable code/SEPP at download time |

#### 4.5 Integrated development (s4.46)

| # | Blank form / template | Issuing authority | Status | Local path / note |
|---|---|---|---|---|
| I1 | Integrated Development section of the DA form | NSW Planning Portal | `online tool` | Completed in the Portal (declare the approvals required) |
| I2 | Approval-body referral / general-terms-of-approval forms | WaterNSW, NRAR, Transport for NSW, EPA, Heritage NSW, DPI Fisheries, etc. | `to download` | Add per approval body as cases require |

---

### 5. Existing local official documents — already available, do NOT re-download

These official PDFs are already in the repository (local-only) and are linked from §4; they are listed here once so they are not downloaded twice.

| Document | Local path | Used by |
|---|---|---|
| Design Verification Statement — Development Applications | `Appendix_002_All_Construction_Code/Form-design-verification-statement-template-complying-development/design-verification-statement-template-development-applications-form.pdf` | Common (apartments) |
| Design Verification Statement — Complying Development | `Appendix_002_All_Construction_Code/Form-design-verification-statement-template-complying-development/design-verification-statement-template-complying-development-form.pdf` | Common / CDC |
| Penrith DCP 2014 Part F3 — DA Submission Requirements | `Appendix_002_All_Construction_Code/PENRITH DCP/Penrith_DCP_2014_Part_F3_DA_Submission_Requirements.pdf` | Local DA / RSD |
| Penrith DCP 2014 Part F4 — Technical Information | `Appendix_002_All_Construction_Code/PENRITH DCP/f4_technical_information.pdf` | Local DA / RSD |
| Penrith DA information sheet | `Appendix_002_All_Construction_Code/PENRITH DCP/Penrith DA form dainformationsheet_190516.pdf` | Local DA |
| Construction Work Zone application | `Appendix_002_All_Construction_Code/PENRITH DCP/Construction_Work_Zone_Application_FY2022-23.pdf` | Local DA |
| Apartment Design Guide ([Apartment Design Guide (ADG, 公寓設計指南)](<../../../../governance/property/docs/TECHNICAL_TERMS.md#adg-zh>)) — DA documentation checklist (Appendices 1–5) | `Appendix_002_All_Construction_Code/NSW DPE/apartment-design-guide-appendices-DA範本.pdf` | Common (apartments) |
| Residential flat design code | `Appendix_002_All_Construction_Code/00_All_Construction_Code/residential-flat-design-code.pdf` | Guidance |

> The case folder `CASES_LOCAL_ONLY/Australia_New_South_Wales/Penrith_City_Council/64 Union Road/…/DA_Submission_Package/03_SEARs/` currently holds **placeholder** SEARs documents (`01 - SSD SEARs Industry Specific Cover Letter.placeholder.md`, `02 - Industry Specific SEARs Housing.placeholder.md`). The formally issued, project-specific SEARs must replace them there; the generic templates belong in this register (`ssd/`).

---

### 6. Download queue

A blank official form enters this queue when it is required but not yet stored. On download, move the row into §4, fill authority / URL / version / as-at, and save the PDF into the matching pathway folder.

| Priority | Pathway | Form (function) | Likely source to verify | Status |
|---|---|---|---|---|
| 1 | SSD | Generic SEARs template | NSW DPHI / NSW Planning Portal | `to download` |
| 2 | SSD | Scoping Report + EIS Declaration templates | NSW DPHI | `to download` |
| 3 | Local DA | Council lodgement checklist (per LGA) | Council websites | `to download` |
| 4 | CDC | CDC application + determination forms | Council / registered certifier | `to download` |
| 5 | Integrated | Approval-body referral forms | WaterNSW / TfNSW / EPA / Heritage NSW / DPI Fisheries | `to download` |

> **Verify before filing**: confirm the current official title, version and URL from the issuing authority's own site at download time. NSW planning legislation changed intensively during 2024–2026; treat every entry as perishable.

---

### 7. Governance and rules

1. **Bilingual**: AI-generated Markdown follows the two-part structure — Part 1 English, Part 2 paired Chinese and English (see `governance/project-terminology.md` §5).
2. **Local-only third-party material**: downloaded official PDFs are never committed; only this register (`*.md` under `templates/`) is tracked.
3. **One home**: do not duplicate a blank form across folders; link to it instead.
4. **Date every entry**: record `as-at` for each downloaded file; a form without a date is treated as unverified.
5. **Copy, don't edit**: fill a copy inside the case folder, never the blank itself.

---

## Part 2 — 空白官方表單登錄冊｜Blank Official Forms Register — 中英對照

- **文件版本 / Version**: v1.0 · **查詢基準日 / As-at**: 2026-12-15（Asia/Shanghai）
- **用途 / Purpose**: 建立**單一可尋**的官方**空白表單與樣板**庫，供各條 NSW 送審管道申請 DA 時取用。AI 代理由此**複製空白表單再依個案填寫**，不必每次重新下載。
- **涵蓋管道 / Pathways covered（四條全含）**: 通用（所有管道）、地方 DA（含 RSD）、SSD、CDC、整合開發（Integrated）。
- **不含 / Not in scope**:（a）完成案例（置於 `CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/`，僅留本機）；（b）法規與指引 PDF（置於 `Appendix_002_All_Construction_Code/`，僅留本機）。

> ⚠️ **誠實原則**：不得虛構表單名稱、官方網址或版本。僅在官方來源確認後才精確登錄；否則網址／版本欄填 `—（下載時記錄）`，並留在 §6 待辦佇列。

### 1. 本庫位置與理由

- **資料夾**：`products/Australia_New_South_Wales_Property_Feasibility_Report_Service/templates/blank-forms/`
- **登錄冊**（`00-index.md`）納入 Git 追蹤；**下載的官方 PDF 僅留本機**，屬第三方素材，永不提交（見根目錄 `.gitignore` 與 `governance/naming-and-filing.md`）。
- **歸檔說明**：`governance/naming-and-filing.md` §2 將「參考範本」歸於僅留本機的 `output/templates/`。本空白表單庫置於**服務層** `templates/`，因其為文件生成服務（ADR-002 `TemplateRepository` 埠）的**可重用輸入**。若偏好單一參考範本位置，請整併至 `output/templates/`，並同步更新本檔與服務說明。

### 2. 資料夾結構

```
templates/blank-forms/
├── 00-index.md      ← 本登錄冊（納入追蹤）
├── common/          ← 所有管道通用表單
├── local-da/        ← 地方 DA（含 RSD）
├── ssd/             ← 州重大開發 SSD
├── cdc/             ← 遵行開發證明 CDC
└── integrated/      ← 整合開發（s4.46 核准）
```

### 3. 命名與置放

- 具意義者**保留官方檔名**；否則用 `NN_<管道>_<表單名稱>.pdf`。
- 一表單一檔；**永不就地填寫空白件**——先複製到個案資料夾再編輯。
- 每個檔案記錄：發證機關、官方網址、版本、下載日期（`as-at`）。

### 4. 登錄冊 — 依管道

**狀態圖例**：`local` 已存於本庫（見 §5，勿重複下載）｜`to download` 尚未存入，列於 §6 佇列｜`online tool` 由網頁工具產生，非可下載空白件｜`project-prepared` 無官方空白件，由 AIYO 依專案樣板製作。

#### 4.1 通用 / Common — 所有管道

| # | 空白表單 / 樣板 | 發證機關 | 狀態 | 本機路徑 / 說明 |
|---|---|---|---|---|
| C1 | 設計驗證聲明 — **開發申請 DA** | NSW DPE | `local` | [design-verification-statement-template-development-applications-form.pdf](../../Appendix_002_All_Construction_Code/Form-design-verification-statement-template-complying-development/design-verification-statement-template-development-applications-form.pdf) |
| C2 | 設計驗證聲明 — **遵行開發** | NSW DPE | `local` | [design-verification-statement-template-complying-development-form.pdf](../../Appendix_002_All_Construction_Code/Form-design-verification-statement-template-complying-development/design-verification-statement-template-complying-development-form.pdf) |
| C3 | 開發申請表（含業主同意） | NSW Planning Portal | `online tool` | 於 Portal 依案填寫；無空白 PDF 可存 |
| C4 | BASIX 憑證 | NSW DPE（BASIX） | `online tool` | 依蓋章圖說於 BASIX 線上工具產生 |
| C5 | 造價報告 / Cost Estimate（QS） | 工料測量師 / 申請人 | `project-prepared` | 無官方空白件；> $3M 須詳細造價報告（PS 21-022） |
| C6 | 產權查詢 / 地籍圖 | NSW LRS | `to download` | 依物業取得 |

#### 4.2 地方 DA / Local DA（含 RSD）

| # | 空白表單 / 樣板 | 發證機關 | 狀態 | 本機路徑 / 說明 |
|---|---|---|---|---|
| L1 | 送件要求（F3） | Penrith City Council（DCP 2014） | `local` | [Penrith_DCP_2014_Part_F3_DA_Submission_Requirements.pdf](../../Appendix_002_All_Construction_Code/PENRITH%20DCP/Penrith_DCP_2014_Part_F3_DA_Submission_Requirements.pdf) |
| L2 | 技術資訊（F4） | Penrith City Council（DCP 2014） | `local` | [f4_technical_information.pdf](../../Appendix_002_All_Construction_Code/PENRITH%20DCP/f4_technical_information.pdf) |
| L3 | DA 資訊說明 | Penrith City Council | `local` | [Penrith DA form dainformationsheet_190516.pdf](../../Appendix_002_All_Construction_Code/PENRITH%20DCP/Penrith%20DA%20form%20dainformationsheet_190516.pdf) |
| L4 | 施工工作區申請 | Penrith City Council | `local` | [Construction_Work_Zone_Application_FY2022-23.pdf](../../Appendix_002_All_Construction_Code/PENRITH%20DCP/Construction_Work_Zone_Application_FY2022-23.pdf) |
| L5 | 環境影響聲明（SEE）樣板 | AIYO（無官方件） | `project-prepared` | 骨架見[地方 DA 說明 §4.2](../../../Australia_New_South_Wales_Property_Development_Application_Service/knowledge/local_da_document_requirements.md) |
| L6 | LEP / DCP 合規表 | AIYO（無官方件） | `project-prepared` | `Control ｜ Requirement ｜ Proposed ｜ Complies` |
| L7 | Clause 4.6 變更申請 | AIYO（無官方件） | `project-prepared` | 六步論證 |
| L8 | Council 送件 / 檢核表（依議會） | LGA（Council） | `to download` | 依個案所需之 LGA 增補（Penrith 已存本機） |

#### 4.3 SSD — 州重大開發

| # | 空白表單 / 樣板 | 發證機關 | 狀態 | 本機路徑 / 說明 |
|---|---|---|---|---|
| S1 | 通用 SEARs 樣板（SEPP (Planning Systems) 2021 Sch 1 s19(2)(a)/s26(1)、Sch 2 s1–16） | NSW DPHI | `to download` | 通用版現存於**本庫外**（桌面 PDF）；請將官方版歸入 `ssd/` |
| S2 | SEARs 產業專用樣板（如 Housing） | NSW DPHI | `to download` | 64 Union Road 案 `03_SEARs/` 已用佔位檔 |
| S3 | Scoping Report 樣板 | NSW DPHI | `to download` | — |
| S4 | EIS 樣板 / 結構 | NSW DPHI（依 SEARs 驅動） | `project-prepared` | 結構見[SSD 說明 §3.2](../../../Australia_New_South_Wales_Property_Development_Application_Service/knowledge/ssd_document_requirements.md) |
| S5 | EIS Declaration | NSW DPHI | `to download` | 由申請人與主任環評顧問簽署 |
| S6 | SEARs / Statutory / DCP 合規表樣板 | NSW DPHI / AIYO | `project-prepared` | 欄位結構見[SSD 說明 §3.3](../../../Australia_New_South_Wales_Property_Development_Application_Service/knowledge/ssd_document_requirements.md) |
| S7 | Major Projects 申請表 | NSW Planning Portal — Major Projects | `online tool` | 於 Portal 填寫 |
| S8 | Response to Submissions（RtS）報告樣板 | NSW DPHI | `to download` | — |

#### 4.4 CDC — 遵行開發證明

| # | 空白表單 / 樣板 | 發證機關 | 狀態 | 本機路徑 / 說明 |
|---|---|---|---|---|
| D1 | 遵行開發證明（CDC）申請表 | Council / 註冊驗證師 | `to download` | 歸檔前確認現行名稱與版本 |
| D2 | CDC 決定 / 證書樣板 | Council / 註冊驗證師 | `to download` | — |
| D3 | 遵行開發檢核表（Housing SEPP） | NSW DPHI | `to download` | 下載時確認適用之 code / SEPP |

#### 4.5 整合開發 / Integrated development（s4.46）

| # | 空白表單 / 樣板 | 發證機關 | 狀態 | 本機路徑 / 說明 |
|---|---|---|---|---|
| I1 | DA 表單之 Integrated Development 欄節 | NSW Planning Portal | `online tool` | 於 Portal 填寫（聲明所需核准） |
| I2 | 核准機關轉介 / 一般同意條款表 | WaterNSW、NRAR、Transport for NSW、EPA、Heritage NSW、DPI Fisheries 等 | `to download` | 依個案所需核准機關增補 |

### 5. 既有本機官方文件 — 已具備，請勿重複下載

以下官方 PDF 已存於本庫（僅留本機），且已由 §4 連結；此處僅列一次以免重複下載。

| 文件 | 本機路徑 | 用於 |
|---|---|---|
| 設計驗證聲明 — 開發申請 | `Appendix_002_All_Construction_Code/Form-design-verification-statement-template-complying-development/design-verification-statement-template-development-applications-form.pdf` | 通用（公寓） |
| 設計驗證聲明 — 遵行開發 | `Appendix_002_All_Construction_Code/Form-design-verification-statement-template-complying-development/design-verification-statement-template-complying-development-form.pdf` | 通用 / CDC |
| Penrith DCP 2014 Part F3 — DA 送件要求 | `Appendix_002_All_Construction_Code/PENRITH DCP/Penrith_DCP_2014_Part_F3_DA_Submission_Requirements.pdf` | 地方 DA / RSD |
| Penrith DCP 2014 Part F4 — 技術資訊 | `Appendix_002_All_Construction_Code/PENRITH DCP/f4_technical_information.pdf` | 地方 DA / RSD |
| Penrith DA 資訊說明 | `Appendix_002_All_Construction_Code/PENRITH DCP/Penrith DA form dainformationsheet_190516.pdf` | 地方 DA |
| 施工工作區申請 | `Appendix_002_All_Construction_Code/PENRITH DCP/Construction_Work_Zone_Application_FY2022-23.pdf` | 地方 DA |
| 公寓設計指南（ADG）— DA 文件檢核（附錄 1–5） | `Appendix_002_All_Construction_Code/NSW DPE/apartment-design-guide-appendices-DA範本.pdf` | 通用（公寓） |
| 住宅平層設計準則 | `Appendix_002_All_Construction_Code/00_All_Construction_Code/residential-flat-design-code.pdf` | 指引 |

> 個案資料夾 `CASES_LOCAL_ONLY/Australia_New_South_Wales/Penrith_City_Council/64 Union Road/…/DA_Submission_Package/03_SEARs/` 目前為 SEARs **佔位檔**（`01 - SSD SEARs Industry Specific Cover Letter.placeholder.md`、`02 - Industry Specific SEARs Housing.placeholder.md`）。正式核發之 project-specific SEARs 應於該處取代佔位檔；通用樣板則歸入本登錄冊（`ssd/`）。

### 6. 下載佇列

當某空白官方表單為所需但尚未存入時，進入本佇列。下載後將其列移入 §4，填妥機關 / 網址 / 版本 / as-at，並將 PDF 存入對應管道資料夾。

| 優先 | 管道 | 表單（功能） | 待確認來源 | 狀態 |
|---|---|---|---|---|
| 1 | SSD | 通用 SEARs 樣板 | NSW DPHI / NSW Planning Portal | `to download` |
| 2 | SSD | Scoping Report + EIS Declaration 樣板 | NSW DPHI | `to download` |
| 3 | 地方 DA | Council 送件檢核表（依 LGA） | 各 Council 網站 | `to download` |
| 4 | CDC | CDC 申請 + 決定表 | Council / 註冊驗證師 | `to download` |
| 5 | 整合開發 | 核准機關轉介表 | WaterNSW / TfNSW / EPA / Heritage NSW / DPI Fisheries | `to download` |

> **歸檔前務必覆核**：於下載時向發證機關官網確認現行官方名稱、版本與網址。NSW 規劃法規於 2024–2026 年密集變動，所有登錄項目皆具時效性。

### 7. 治理與規則

1. **雙語**：AI 生成之 Markdown 採兩段式結構——Part 1 英文、Part 2 中英對照（見 `governance/project-terminology.md` §5）。
2. **第三方素材僅留本機**：下載之官方 PDF 永不提交；僅本登錄冊（`templates/` 下 `*.md`）納入追蹤。
3. **單一歸屬**：不得跨資料夾重複存放同一空白表單，改以連結指向。
4. **逐項記日**：每個下載檔記錄 `as-at`；無日期者視為未驗證。
5. **複製而非就地編輯**：於個案資料夾內填寫複本，永不改動空白件本身。
