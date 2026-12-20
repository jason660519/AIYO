# Feasibility study process: start and take over / 可行性研究流程：開始與接手

MDP · Process · R01 · In effect (pilot on APT_G5)  
Created (Australia/Sydney) 2026-12-13T21:22+11:00 · Anthropic · Claude Opus 5.5 · Claude (Cowork session, folder access to the owner's Mac)

## Part 1 — English

Use this for every [FSP](../../../CONTRIBUTING.md#project-terminology--statuses) (Feasibility Study Project). It decides *whether* a study is worth designing. [AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md](AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md) covers *how* to model and draw it. Filing follows [FILE_NAMING_AND_FILING.md](../../../CONTRIBUTING.md#naming-conventions); close-out follows [WORK_LOG_PROMPT.md](project_work_log_prompt_dcf.md). This is screening work, not legal, planning, tax or financial advice. A town planner, quantity surveyor (QS), valuer and lender confirm before money is committed.

### 1. Gates

Pass the gates in order. A study may stop at any gate. Stopping early is a result, not a failure. Record each gate in the study's INDEX.md status card (§3) and its log.

| Gate | Question | Deliverable in the study folder | Stop or park if |
|---|---|---|---|
| **G0 Intake** | Which decision does this study test? | INDEX.md status card: code, one-line question, owner, reviewer | No clear question or owner |
| **G1 Planning gateway** | Is the use permitted, does the lot qualify, which pathway applies? | `01_Planning_Controls_Table.md` with knock-out items first | A knock-out item fails and there is no realistic variation path (e.g. [Local Environmental Plan (LEP)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#lep-zh) cl 4.6) |
| **G2 Yield** | How much can be built inside the controls? | `CADs/Parameters/design_parameters.json`, Sculta preview (workflow step 02A), GFA and dwelling or room count | Yield cannot reach what G3 needs |
| **G3 Financial** | Does the money work? | `Financial/financial_inputs.json`, model run, `02_Financial_Feasibility.md` | Below the owner's hurdle after sensitivity |
| **G4 Decision** | Go, park or drop? | `03_Decision_Memo_R<nn>.md`: one page, recommendation, top risks, what would change it | Owner decides |
| **G5 Design** | Model, draw, review, DA | Workflow steps 03–06 | Only after an owner "go" at G4 |

Run G1 before any design time. Run a quick G2/G3 together when G1 passes: a negative screening result saves the cost of drawings.

### 2. What each gate must check

**G1 Planning (NSW hierarchy).** Check from the top down. Cite instrument, clause and check date; mark ✅ confirmed, 🟡 estimated or ❓ to check.

1. Site: title (lot/DP), area, frontage, easements, Section 10.7 planning certificate, hazards (flood, bushfire, heritage, contamination).
2. Permissibility: zone and land-use table (Penrith LEP 2010), and any State pathway that overrides it (Housing [State Environmental Planning Policy (SEPP)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#sepp-zh) chapters such as in-fill affordable housing, boarding houses, co-living, low and mid-rise housing; TOD).
3. Knock-out standards: minimum lot size or frontage, site-area minimums in the pathway, storey limits, prohibited uses. List these first.
4. Built form: height, FSR (LEP map or SEPP non-discretionary standard, plus any bonus and its conditions), setbacks and separation (Penrith [Development Control Plan (DCP)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#dcp-zh) 2014, [Apartment Design Guide (ADG)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#adg-zh)), deep soil, landscaping.
5. Parking and access: SEPP or DCP rates, vehicle access, waste.
6. Use-specific standards (e.g. Child Care Planning Guideline, boarding room sizes).
7. Approval pathway and authority (Council, Local Planning Panel, State).
8. Building code ([National Construction Code (NCC)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#ncc-zh)/[Building Code of Australia (BCA)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#bca-zh) class, effective height, exits) is noted here but resolved in G5.

**G2 Yield.** Use the Sculta preview for the envelope. Convert to GFA with the study's own rules (walls, core, exclusions). Record dwellings or rooms per level. Never report the envelope FSR as GFA.

**The Excel-driven parameter loop (G2 to G3).** The parameter contract lives in a spreadsheet, so the owner tunes the scheme in Excel and the pipeline reads the result without anyone editing JSON or code.

1. Pick the shared template that matches the property type and exit strategy from `packages/All_Countries_Shared/templates/financial_models/`.
2. The parameters live in one sheet with the columns `parameter_key | value | unit | description`. A template that carries no sheet ships the same rows in a `.inputs.csv` sidecar beside it; the shared workbooks are never rewritten, because a workbook round trip drops embedded drawings.
3. Run the sync to turn the workbook into `design_parameters.json`:

   ```bash
   uv run --all-packages python scripts/dev/sync_financial_model_inputs.py \
       <workbook>.xlsx --output local_workspace/<case>/output/01_parameters/design_parameters.json
   ```

4. The `design_parameters.json` carries the site metrics, the envelope, and the per-floor outlines. It feeds the Sculta preview for G2 and the yield that G3 consumes.
5. Change a parameter, sync again, preview again. Each iteration is a new snapshot with its own `input_hash`, so a decision can be traced to the parameters that produced it.

The shared template is the parameter contract, not the financial model. The financial model of record stays the per-study Google Sheet described below.

**G3 Financial.** The model of record is a **Google Sheet per study**, tailored to that study. Copy the template Sheet R02 (legacy path unverified / 舊路徑待核對 — `https://docs.google.com/spreadsheets/d/1dX72xtyk3eTzkQk0o7jwwTQbxoSMbE2ZeW9xdq48g4s/edit`) (`_Feasibility_Project_Template/Financial/FSP_Feasibility_Template_R02`) into the study's `Financial/` folder as `<CODE>_Feasibility_R<nn>`, then add or rename revenue and cost lines for the product (sale, rent, operator lease, retail). Keep the nine tabs, their order and the Summary metric names so studies stay comparable: `Site` (land and planning controls, each with source and check date) → `Market` (sale prices by 1BR/2BR/3BR/4BR, parking, rents, vacancy, opex, cap rate, hurdles) → `Structure` (building type, level table with floor-to-floor heights, unit mix, parking) → `Costs` (land, land finance, basement and above-ground rates, fees, contributions, marketing, programme) → `SalesCashflow` (monthly, base plus five scenarios) → `LeaseCashflow` (monthly hold case, base plus five scenarios) → `LeaseAnnual` (year by year: occupancy, vacancy, NOI, NOI growth, net and cumulative cash flow, yield on cost, IRR) → `Sensitivity` → `Summary`. Record the Sheet link and revision in `02_Financial_Feasibility.md`. At every gate decision, export an `.xlsx` snapshot to `Financial/<CODE>_Feasibility_R<nn>.xlsx`, because Git cannot see inside a Google Sheet. Industry sources behind the layout are listed in REFERENCES.md.

Optional independent check: feasibility_cashflow.py `dcf_shared_database/Python/feasibility_cashflow.py` (local only / 僅限本機) recomputes the same standard model from `Financial/financial_inputs.json`; enter its result on the Sheet's Summary tab and confirm the difference is zero.

```bash
python3 -I Shared_Engineering/Python/feasibility_cashflow.py "<study>/Financial/financial_inputs.json" "<study>/Financial/<CODE>_Feasibility_R<nn>"
```

- Every input has value, source and status. Unknowns stay null; the model stops and lists them.
- Conventions: sale prices GST-inclusive, costs ex-GST, GST on sales by the margin scheme (screening only). Land enters at month 0 at market value, even if already owned (opportunity cost). Other costs are debt-funded with monthly interest.
- Outputs: margin on cost and on revenue, residual land value (break-even and illustrative margins), unlevered IRR and NPV, and sensitivity (price ±10%, cost ±10%, construction +6 months).
- Cost sources in order of preference: QS estimate → shared cost parameters (legacy path unverified / 舊路徑待核對 — `Parameter_001_Cost_and_Finance_Management/`) (e.g. RLB Riders Digest rates) → earlier study figures. Prices: agent appraisal → recent comparable sales → earlier desk estimates.
- Hurdles (required margin, IRR) are owner-set inputs. The model reports; it does not decide.
- Check the numbers independently once per new model (e.g. recompute IRR/NPV from the cash-flow CSV with another tool).

**G4 Decision memo.** One page: recommendation, key numbers with their status, top three risks, the cheapest next step that could change the answer, and what is not covered.

### 3. Start a new FSP

1. Copy `Feasibility_Analysis_and_Study/_Feasibility_Project_Template` to a new folder named for the study (no ampersands, no leading or trailing spaces).
2. Choose a study code (e.g. `APT_G5`, `BH`) and fill the status card in the copy's INDEX.md (G0).
3. Copy shared site facts by link, not by value: site information. Re-check dated facts.
4. Work through G1 → G4. Log each gate in `Design_Logs/` (bilingual). Close out with a dated handoff.

### 4. Take over an existing FSP

1. **Read** in order: INDEX.md (status card) → latest handoff → latest logs → `01_Planning_Controls_Table.md` → parameters and financial inputs.
2. **Verify** the handoff against the files: do the named outputs exist, do their revisions match, do key figures agree across documents? List every conflict (e.g. different unit mixes or controls in different files).
3. **Confirm** open decisions with the owner before acting on them.
4. **Record** a takeover entry in the study log: date, who, the gate the study is really at, what was verified, conflicts found, what you will do next.
5. **Update** the status card if it was wrong, then continue at the right gate.

If there is no status card, create one from what you verified. Do not infer approval from file names or revision numbers.

### 5. Status card (top of every study INDEX.md)

```markdown
| Status | Value |
|---|---|
| Study code / question | APT_G5 · Is a G+5 apartment building on the lot worth designing? |
| Current gate | G4 (decision pending) |
| Last owner decision | 2026-12-11 · G+5 preferred (see log) |
| Key numbers | Withheld from the public repository; kept in the case folder (see [ADR-002 §6](../../../docs/03_architecture/adr_002_data_storage_paywall_open_core.md)) |
| Blockers | Price and cost evidence |
| Next action | Agent appraisal and QS desktop estimate |
| Updated | 2026-12-13 · agent / person |
```

## Part 2 — 繁體中文對照（English terms retained）

每個 [FSP](../../../CONTRIBUTING.md#project-terminology--statuses)（可行性研究子專案）都依本流程。本文件判斷「值不值得設計」；[AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md](AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md) 負責「怎麼建模出圖」。歸檔依 [FILE_NAMING_AND_FILING.md](../../../CONTRIBUTING.md#naming-conventions)，收工依 [WORK_LOG_PROMPT.md](project_work_log_prompt_dcf.md)。本流程屬初步篩選，不構成法律、規劃、稅務或財務意見；投入資金前須由 town planner、工料測量師（QS）、估價師及貸方確認。

### 1. 關卡（Gates）

依序通過，任何關卡都可停止；提早停止也是結論，不是失敗。每關都記錄於該案 INDEX.md 狀態卡（第 5 節）及日誌。

| 關卡 | 問題 | 本案資料夾內的產出 | 停止或暫緩條件 |
|---|---|---|---|
| **G0 立案** | 本研究要測試哪個決策？ | INDEX.md 狀態卡：代碼、一句話問題、負責人、複核者 | 問題或負責人不明 |
| **G1 法規門檻** | 用途是否許可？基地是否符合？適用哪個途徑？ | `01_Planning_Controls_Table.md`，致命項目列在最前 | 致命項目不符且無實際偏離途徑（如 LEP cl 4.6） |
| **G2 產量** | 在管制內能蓋多少？ | 參數 JSON、Sculta 預覽（步驟 02A）、GFA 與戶數或房數 | 產量無法達到 G3 所需 |
| **G3 財務** | 錢算得過來嗎？ | `Financial/financial_inputs.json`、模型結果、`02_Financial_Feasibility.md` | 敏感度後仍低於業主門檻 |
| **G4 決策** | 繼續、暫緩或放棄？ | `03_Decision_Memo_R<nn>.md`：一頁、建議、主要風險、什麼會改變結論 | 由業主決定 |
| **G5 設計** | 建模、出圖、審閱、DA | 流程步驟 03–06 | 只在業主於 G4 同意後進行 |

任何設計工作前先做 G1。G1 通過後，G2 與 G3 可快速一起做：初篩結果為負時，可省下出圖成本。

### 2. 各關檢查內容

**G1 法規（NSW 層級）**，由上而下檢查，每項附法規、條號與查核日期，標示 ✅ 已確認、🟡 推估、❓ 待查：
1. 基地：地籍（lot/DP）、面積、面寬、地役權、Section 10.7 規劃證明、災害（洪水、山火、古蹟、污染）。
2. 用途許可：分區與用途表（Penrith LEP 2010），以及可凌駕的州途徑（Housing SEPP 各章，如 in-fill affordable housing、boarding houses、co-living、low and mid-rise housing；TOD）。
3. 致命標準：最小基地面積或面寬、途徑本身的基地面積門檻、樓層數上限、禁止用途，列在最前。
4. 量體：高度、FSR（LEP 圖或 SEPP non-discretionary standard，加上獎勵及其條件）、退縮與棟距（Penrith DCP 2014、ADG）、深土、綠化。
5. 停車與出入：SEPP 或 DCP 標準、車道、垃圾。
6. 用途專屬標準（如 Child Care Planning Guideline、boarding room 面積）。
7. 審批途徑與機關（Council、Local Planning Panel、州政府）。
8. 建築規範（NCC/BCA 類別、effective height、出口）於此註記，G5 解決。

**G2 產量**：以 Sculta 預覽外殼，再依本案規則（牆、核心、扣除項）換算 GFA，逐層記錄戶數或房數。envelope FSR 不可當作 GFA。

**以 Excel 驅動的參數迴圈（G2 到 G3）**。參數契約放在試算表裡，業主直接在 Excel 調整方案，管線讀結果即可，不必手動改 JSON 或程式碼。

1. 依產品類型與退出策略，從 `packages/All_Countries_Shared/templates/financial_models/` 選對範本。
2. 參數集中在一張分頁，欄位為 `parameter_key | value | unit | description`。範本若沒有內嵌該分頁，同一份參數以 `.inputs.csv` 側車檔放在旁邊；共享試算表本身不被改寫，因為工作簿往返會遺失內嵌圖形。
3. 執行同步，把試算表轉成 `design_parameters.json`：

   ```bash
   uv run --all-packages python scripts/dev/sync_financial_model_inputs.py \
       <workbook>.xlsx --output local_workspace/<case>/output/01_parameters/design_parameters.json
   ```

4. `design_parameters.json` 帶有基地指標、外殼面積與逐層外框。它餵給 G2 的 Sculta 預覽，也餵給 G3 所需的產量。
5. 改參數、同步、再預覽，反覆迭代。每一次迭代都是一份新快照，帶自己的 `input_hash`，決策可回溯到當時的參數。

共享範本是參數契約，不是財務模型。財務正式模型仍是下述的每案 Google Sheet。

**G3 財務**：正式模型是**每個研究各自量身打造的 Google Sheet**。把 範本 Sheet R02 (legacy path unverified / 舊路徑待核對 — `https://docs.google.com/spreadsheets/d/1dX72xtyk3eTzkQk0o7jwwTQbxoSMbE2ZeW9xdq48g4s/edit`) 複製到該案 `Financial/`，命名 `<CODE>_Feasibility_R<nn>`，再依產品增改收入與成本項目。九個分頁、順序與 Summary 指標名稱維持不變：`Site`（土地與法規，附來源與查核日）→ `Market`（1–4 房售價、車位、租金、空置、營運費用、cap rate、門檻）→ `Structure`（建築類型、各層樓高、戶數配置、車位）→ `Costs`（土地、土地融資、地下室與地上單價、費用、規費、行銷、時程）→ `SalesCashflow`（逐月，基準加五情境）→ `LeaseCashflow`（逐月持有，基準加五情境）→ `LeaseAnnual`（逐年：入住率、空置率、NOI、NOI 年增率、淨現金流與累計、yield on cost、IRR）→ `Sensitivity` → `Summary`。在 `02_Financial_Feasibility.md` 記錄 Sheet 連結與版次；每次關卡決策匯出 `.xlsx` 快照到 `Financial/`。版面依據見 REFERENCES.md。`feasibility_cashflow.py` 為選用的獨立驗算工具，結果填入 Summary 並確認差額為零。
- 每項輸入都有數值、來源與狀態；未知值留 null，模型會停止並列出缺項。
- 慣例：售價含 GST、成本不含 GST，銷售 GST 以 margin scheme 估算（僅供篩選）。土地於第 0 月以市價計入，即使已持有（機會成本）。其他成本以貸款支應，按月計息。
- 產出：成本利潤率與收入利潤率、土地剩餘價值（損益平衡及示意利潤率）、未槓桿 IRR 與 NPV、敏感度（售價 ±10%、成本 ±10%、工期 +6 個月）。
- 成本來源優先順序：QS 估算 → 共用成本參數 (legacy path unverified / 舊路徑待核對 — `Parameter_001_Cost_and_Finance_Management/`)（如 RLB Riders Digest）→ 既有研究數字。售價：仲介估價 → 近期成交 → 既有桌上估計。
- 門檻（要求利潤率、IRR）由業主設定；模型只報告，不做決定。
- 每個新模型至少獨立驗算一次（例如以另一工具從現金流 CSV 重算 IRR/NPV）。

**G4 決策備忘錄**：一頁，列建議、關鍵數字及狀態、前三大風險、能改變結論的最便宜下一步，以及未涵蓋事項。

### 3. 開始新 FSP

1. 複製 `Feasibility_Analysis_and_Study/_Feasibility_Project_Template` 為新資料夾（禁用 &、首尾空白）。
2. 決定方案代碼（如 `APT_G5`、`BH`），填寫副本 INDEX.md 狀態卡（G0）。
3. 共用基地資料以連結引用，不複製數值：基地資料，有日期的資料重新核對。
4. 依序完成 G1 → G4，每關在 `Design_Logs/` 雙語記錄，收工時建立日期版交接。

### 4. 接手既有 FSP

1. **讀**：INDEX.md（狀態卡）→ 最新交接 → 最新日誌 → 管制表 → 參數與財務輸入。
2. **核對**交接與實際檔案：所列成果是否存在、版次是否相符、各文件關鍵數字是否一致；列出所有衝突（例如不同檔案的戶型組合或管制不同）。
3. **確認**：待決事項先向業主確認再動手。
4. **記錄**：在本案日誌寫一筆接手紀錄，包括日期、接手者、實際所在關卡、已核對內容、發現的衝突、下一步。
5. **更新**：狀態卡有誤就修正，再從正確關卡繼續。

沒有狀態卡時，依核對結果建立一張。不可從檔名或版號推定已核准。

### 5. 狀態卡

格式見 Part 1 第 5 節，放在每個方案 INDEX.md 最上方。
