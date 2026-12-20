---
doc_type: terminology_registry
id: TERM-PROJECT
title: Project Technical Terms (EN / 繁中)
status: Draft
version: "1.0"
updated_at: "2026-12-18"
scope: Project
related: "./README.md"
---

# TERM-PROJECT · Project Technical Terms (EN / 繁中)

Vocabulary for the project itself: the hierarchy from project to case study, the study gates, the status dimensions, the integration vocabulary, and the agent operating vocabulary. These terms are shared by every jurisdiction.

**Anchor policy.** Every term carries two explicit anchors: the canonical `#<id>` and the legacy `#<id>-zh`. Links written before 2026-12-18 use the legacy form and keep working; new links should use the canonical form. Anchors are explicit `<a id>` tags, so rewording a heading never breaks a link.

**Currency.** Planning instruments and standards change. Every entry records its source and carries a status. An entry leaves Draft only after its source instrument has been checked and dated. Verify against the instrument in force before relying on a definition; nothing here is legal or planning advice.

## Index

| Anchor | Abbreviation | English | 繁體中文 | Status |
|---|---|---|---|---|
| [`#project`](#project) | — | Project | 專案 | Draft |
| [`#product-line`](#product-line) | — | Product line | 產品線 | Draft |
| [`#service`](#service) | — | Service | 服務 | Draft |
| [`#workflow`](#workflow) | — | Workflow | 工作流程 | Draft |
| [`#task`](#task) | — | Task | 任務 | Draft |
| [`#module`](#module) | — | Module | 模組 | Draft |
| [`#case-study`](#case-study) | — | Case study | 案例研究 | Draft |
| [`#study-gate`](#study-gate) | — | Study gate | 研究關卡 | Draft |
| [`#status-dimensions`](#status-dimensions) | — | Status dimensions | 狀態維度 | Draft |
| [`#port`](#port) | — | Port | 連接埠 | Draft |
| [`#adapter`](#adapter) | — | Adapter | 轉接器 | Draft |
| [`#provenance`](#provenance) | — | Provenance | 出處 | Draft |
| [`#contract-version`](#contract-version) | — | Contract version | 契約版本 | Draft |
| [`#input-hash`](#input-hash) | — | Input hash | 輸入雜湊 | Draft |
| [`#revision`](#revision) | — | Revision | 版次 | Draft |
| [`#database`](#database) | — | Local database | 本機資料庫 | Draft |
| [`#hook`](#hook) | — | Hook | 事件觸發程序 | Draft |
| [`#skill`](#skill) | — | Skill | 技能 | Draft |
| [`#regression`](#regression) | — | Regression test | 回歸測試 | Draft |

## Terms

<a id="project"></a><a id="project-zh"></a>
### Project ｜ 專案

- **English** — Project
- **Abbreviation** — none
- **Meaning** — AIYO itself: the shared platform and repository that owns access control and the standards every product line follows.
- **意義** — AIYO 本身：共用的平台與儲存庫，負責存取控制與所有產品線共同遵守的標準。
- **Source** — [CONTRIBUTING.md](../CONTRIBUTING.md) Project Terminology and Statuses
- **Scope / Status** — Project · Draft

<a id="product-line"></a><a id="product-line-zh"></a>
### Product line ｜ 產品線

- **English** — Product line
- **Abbreviation** — none
- **Meaning** — A set of related user outcomes governed by one PRD. AIYO Property is the current product line.
- **意義** — 由同一份 PRD 治理的一組相關使用者成果；目前的产品線為 AIYO Property。
- **Source** — [CONTRIBUTING.md](../CONTRIBUTING.md) Project Terminology and Statuses
- **Scope / Status** — Project · Draft

<a id="service"></a><a id="service-zh"></a>
### Service ｜ 服務

- **English** — Service
- **Abbreviation** — none
- **Meaning** — An outcome a user can request, such as land development screening.
- **意義** — 使用者可以請求的一項成果，例如土地開發初篩。
- **Source** — [CONTRIBUTING.md](../CONTRIBUTING.md) Project Terminology and Statuses
- **Scope / Status** — Project · Draft

<a id="workflow"></a><a id="workflow-zh"></a>
### Workflow ｜ 工作流程

- **English** — Workflow
- **Abbreviation** — none
- **Meaning** — The ordered decisions and checks that deliver a service.
- **意義** — 交付一項服務所需的有序決策與檢查。
- **Source** — [CONTRIBUTING.md](../CONTRIBUTING.md) Project Terminology and Statuses
- **Scope / Status** — Project · Draft

<a id="task"></a><a id="task-zh"></a>
### Task ｜ 任務

- **English** — Task
- **Abbreviation** — none
- **Meaning** — One action with a verifiable result.
- **意義** — 具有可驗證結果的單一動作。
- **Source** — [CONTRIBUTING.md](../CONTRIBUTING.md) Project Terminology and Statuses
- **Scope / Status** — Project · Draft

<a id="module"></a><a id="module-zh"></a>
### Module ｜ 模組

- **English** — Module
- **Abbreviation** — none
- **Meaning** — A software component that serves several workflows or products.
- **意義** — 服務多個工作流程或產品的軟體元件。
- **Source** — [CONTRIBUTING.md](../CONTRIBUTING.md) Project Terminology and Statuses
- **Scope / Status** — Project · Draft

<a id="case-study"></a><a id="case-study-zh"></a>
### Case study ｜ 案例研究

- **English** — Case study
- **Abbreviation** — none
- **Meaning** — A bounded real-world example with its own evidence and decisions.
- **意義** — 具備自身證據與決策的有限範圍真實案例。
- **Source** — [CONTRIBUTING.md](../CONTRIBUTING.md) Project Terminology and Statuses
- **Scope / Status** — Project · Draft

<a id="study-gate"></a><a id="study-gate-zh"></a>
### Study gate ｜ 研究關卡

- **English** — Study gate
- **Abbreviation** — none
- **Meaning** — One of the six gates G0 to G5 that a feasibility study passes in order. A study may stop at any gate, and stopping early is a result rather than a failure.
- **意義** — 可行性研究依序通過的六個關卡 G0 至 G5；任何一關都可以停止，提早停止是結論而非失敗。
- **Source** — [PRD-001](../docs/01_requirements/product_requirements.md) section 4
- **Scope / Status** — Project · Draft

<a id="status-dimensions"></a><a id="status-dimensions-zh"></a>
### Status dimensions ｜ 狀態維度

- **English** — Status dimensions
- **Abbreviation** — none
- **Meaning** — The three independent status dimensions: work lifecycle, owner decision and deliverable status. They are recorded separately rather than merged into one label.
- **意義** — 三個彼此獨立的狀態維度：工作生命週期、業主決策與交付物狀態；分開記錄，不合併為單一標籤。
- **Source** — [CONTRIBUTING.md](../CONTRIBUTING.md) Project Terminology and Statuses
- **Scope / Status** — Project · Draft

<a id="port"></a><a id="port-zh"></a>
### Port ｜ 連接埠

- **English** — Port
- **Abbreviation** — none
- **Meaning** — A versioned contract that isolates business logic from an external platform, SDK or CLI engine.
- **意義** — 將業務邏輯與外部平台、SDK 或 CLI 引擎隔離的版本化契約。
- **Source** — [CONTRIBUTING.md](../CONTRIBUTING.md) Third-Party Integration Standard
- **Scope / Status** — Project · Draft

<a id="adapter"></a><a id="adapter-zh"></a>
### Adapter ｜ 轉接器

- **English** — Adapter
- **Abbreviation** — none
- **Meaning** — The implementation that satisfies a Port for one specific external source.
- **意義** — 為特定外部來源實作某個 Port 的元件。
- **Source** — [CONTRIBUTING.md](../CONTRIBUTING.md) Third-Party Integration Standard
- **Scope / Status** — Project · Draft

<a id="provenance"></a><a id="provenance-zh"></a>
### Provenance ｜ 出處

- **English** — Provenance
- **Abbreviation** — none
- **Meaning** — The record of where a result came from: source, licence, check date, applicability and accuracy.
- **意義** — 記載結果來源的資訊：來源、授權、查核日期、適用範圍與精度。
- **Source** — [CONTRIBUTING.md](../CONTRIBUTING.md) Third-Party Integration Standard
- **Scope / Status** — Project · Draft

<a id="contract-version"></a><a id="contract-version-zh"></a>
### Contract version ｜ 契約版本

- **English** — Contract version
- **Abbreviation** — none
- **Meaning** — The semantic version of a Port contract. Requests and results round-trip it so an output can be traced to the contract that produced it.
- **意義** — Port 契約的語意版本；請求與結果都會帶回該版本，使輸出可追溯到產生它的契約。
- **Source** — [CONTRIBUTING.md](../CONTRIBUTING.md) Third-Party Integration Standard
- **Scope / Status** — Project · Draft

<a id="input-hash"></a><a id="input-hash-zh"></a>
### Input hash ｜ 輸入雜湊

- **English** — Input hash
- **Abbreviation** — none
- **Meaning** — The hash of the inputs that produced a snapshot, so a decision can be traced back to the parameters behind it.
- **意義** — 產生某個快照的輸入雜湊，使決策可以追溯到背後的參數。
- **Source** — [PRD-001](../docs/01_requirements/product_requirements.md) requirement PRD-R07
- **Scope / Status** — Project · Draft

<a id="revision"></a><a id="revision-zh"></a>
### Revision ｜ 版次

- **English** — Revision
- **Abbreviation** — none
- **Meaning** — The identifier of one output version. Reruns do not duplicate work, and the repository uses a sha256 revision convention.
- **意義** — 單一輸出版本的識別碼；重跑不會重複產出，儲存庫採 sha256 版次慣例。
- **Source** — [da_document_generation_architecture.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_Development_Application_Service/docs/da_document_generation_architecture.md) requirement N1
- **Scope / Status** — Project · Draft

<a id="database"></a><a id="database-zh"></a>
### Local database ｜ 本機資料庫

- **English** — Local database
- **Abbreviation** — none
- **Meaning** — A local index such as SQLite, added when cross-study queries recur. It is rebuilt from the sources, written only by the integrator, and never written concurrently.
- **意義** — 跨案查詢反覆出現時才建立的本機索引（如 SQLite）；由來源重建、僅由整合者寫入，且不得並行寫入。
- **Source** — [AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md) section 6
- **Scope / Status** — Project · Draft

<a id="hook"></a><a id="hook-zh"></a>
### Hook ｜ 事件觸發程序

- **English** — Hook
- **Abbreviation** — none
- **Meaning** — A check that runs at a defined moment: on input save, before build, after build and before issue. Hooks flag stale results and stop on missing data, duplicate IDs or broken levels.
- **意義** — 在特定時點執行的檢查：參數儲存時、生成前、生成後與發行前；用來標記失效結果，並在資料缺漏、代碼重複或斷層時停止。
- **Source** — [AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md) proposed hooks
- **Scope / Status** — Project · Draft

<a id="skill"></a><a id="skill-zh"></a>
### Skill ｜ 技能

- **English** — Skill
- **Abbreviation** — none
- **Meaning** — A cross-agent operating procedure stored as a SKILL.md file. Each recipe states its trigger, required inputs, ordered calls, stop conditions, evidence and reviewer.
- **意義** — 以 SKILL.md 儲存的跨代理作業程序；每個程序須載明觸發情境、必要輸入、呼叫順序、停止條件、證據與複核人。
- **Source** — [AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md) proposed skills
- **Scope / Status** — Project · Draft

<a id="regression"></a><a id="regression-zh"></a>
### Regression test ｜ 回歸測試

- **English** — Regression test
- **Abbreviation** — none
- **Meaning** — A test that replays a past failure so a fix can be proven. A fix is promoted only after replaying a failure and a second case.
- **意義** — 重現過往錯誤以證明修正有效的測試；必須先重現錯誤並通過第二個案例，修正才會被共用。
- **Source** — [AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md) proposed skills
- **Scope / Status** — Project · Draft
