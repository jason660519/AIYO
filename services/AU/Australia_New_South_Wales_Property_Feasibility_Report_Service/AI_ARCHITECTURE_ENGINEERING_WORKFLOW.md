# 64 Union Road | AI architecture and engineering workflow / AI 建築與工程流程

MDP / Project_Governance · R02 · In effect · Updated (Australia/Sydney) 2026-12-15T01:30:37+11:00 · OpenAI · GPT-6 (version undisclosed) · Codex

R01 · Previous  
Created and updated (Australia/Sydney) 2026-12-13T18:32:47+11:00  
Original author and updater — OpenAI · GPT-6 (exact version undisclosed) · Codex  
Sculta step added — Updated (Australia/Sydney) 2026-12-13T20:55:00+11:00 · Anthropic · Claude Opus 5.5 · Claude Code

Predecessor / 前版 · MDP / Project_Governance · R01 · Superseded  
Created and updated (Australia/Sydney) 2026-12-13T18:00:06+11:00  
Original author and updater — OpenAI · GPT-6 (exact version undisclosed) · Codex

## Part 1 — English

### 1. Phase A · Define the study and site

**01 · Set the brief.** Use the [modelling plan](<../../CASES_LOCAL_ONLY/Australia_New_South_Wales/Penrith_City_Council/64 Union Road/Feasibility_Analysis_and_Study/_Feasibility_Project_Template/MODELLING_PLAN.md>) in a study copy. Keep decisions in the plan and numerical inputs in CADs/Parameters/design_parameters.json. For new studies follow the [V2 floor guide](<../../CASES_LOCAL_ONLY/Australia_New_South_Wales/Penrith_City_Council/64 Union Road/Feasibility_Analysis_and_Study/_Feasibility_Project_Template/CADs/Parameters/README.md>). Cite evidence and flag assumptions. Never treat missing values as zero.

**02 · Check the site.** Start from the [register](MASTER_PROJECT_REGISTER.md) and the [site index](<../../CASES_LOCAL_ONLY/Australia_New_South_Wales/Penrith_City_Council/64 Union Road/Basic information_Land /64 Union Road_3D Site Model/INDEX.md>). Use Blender for geometry, Python for repeatable generation and checks, and Chrome for local SVG or HTML review. No x86 workstation is required for this workflow. Use the editable R01 site for context and R02 for historical reference only. Neither is survey control. Record units, origin, north, datum and source revision before coordination. Compare boundary lengths and one known dimension before building massing. Treat photos as visual references. If coordinates disagree, flag the conflict and limit work to concept studies.

**02A · Preview massing with Sculta.** For a first feasibility check, generate envelope blocks from the parameters with [Sculta](<../../CASES_LOCAL_ONLY/Australia_New_South_Wales/Penrith_City_Council/64 Union Road/Feasibility_Analysis_and_Study/_Feasibility_Project_Template/CADs/Sculta/README.md>). Compare height, setbacks and envelope area with the controls, then adjust the parameters. Move to Blender after the G4 go decision. Sculta results are previews only, not GFA or drawings.

### 2. Phase B · Generate and verify

**03 · Build.** Start with Python and Blender on the Mac. Generate storeys, core, walls and openings from the same parameters. Record stable element IDs, level, material and revision. Reuse [shared tools](<DCF_Shared Database/README.md>) when available. Keep study-specific scripts and outputs in the study.

**04 · Check independently.** Reopen the model, count units per floor and reconcile [GFA](../../governance/property/docs/TECHNICAL_TERMS.md#gfa-zh) and [FSR](../../governance/property/docs/TECHNICAL_TERMS.md#fsr-zh) with an independent calculation. List exclusions, units and discrepancies. Only add [BIM](../../governance/property/docs/TECHNICAL_TERMS.md#bim-zh) exchange or extensions when the deliverable requires them.

### 3. Phase C · Draw and review

**05 · Extract drawings.** Generate plans, elevations and sections from the same revision. Start with SVG. Use PDF for sheets, DXF for exchange and GLB when a local 3D viewer is available. Keep study outputs under its CADs folder. Use Blender/ for models, Python/ for scripts, Review/ for local previews, Drawings/ for dimensioned plans, sections and details, QA/ for checks and Received/ for originals. Create folders as needed. Keep existing exports in place.

**06 · Review in Chrome.** Open the local preview and compare a known dimension, revision and level with the model. Record what was actually viewed. Reopen models and check levels, grids, clearances, dimensions, interfaces and quantities against inputs. Check sheet scale, units, annotations and revision at print size. A browser preview cannot establish structural adequacy or construction readiness. Record outstanding engineering and drawing reviews before issue. Follow [filing rules](<../../governance/naming-and-filing.md>). Close with the [handoff procedure](<../../governance/work-log-prompt.md>).

### 4. Agent responsibilities

One person or agent may cover multiple roles. The coordinator assigns scope, planning checks evidence, architecture and structure own separate geometry, cost reviews quantities and QA checks outputs independently. Local and cloud agents use the same input revision. Share only authorised data.

When working with multiple agents, assign one writer per output. Architecture, structure and detailing can use separate scripts and model files with the same coordinate reference. Record scope, inputs, output paths and reviewer in the study log. A designated integrator links the reviewed models in Blender, checks alignment and publishes a new revision. Never have two writers save the same .blend. Keep manual edits in separate files or collections.

Record Blender and Python versions, command, parameters and required extensions with source, version, licence and Mac compatibility. Test extensions on a copy before adoption. Do not silently install dependencies or upload private models.

### 5. When to use steps 01–06
Follow the [study process](AU_NSW_Penrith_Site_FEASIBILITY_STUDY_PROCESS.md). On resumption check the status card, handoff, log and live inputs. An active folder alone does not authorise design.

| Stage | Work and evidence needed to proceed |
|---|---|
| G0–G1 · 01–02 | Name the decision, owner and reviewer. Check the study’s 01_Planning_Controls_Table.md against dated primary sources. Separate apartment and shop-top use, eligibility, bonus assumptions and unresolved exclusions. Park failed pathways. |
| G2 · 02A | After G1, compare envelopes, floor uses, dwelling mix, parking and a separate area schedule. Pair G+5–G+9 options by common site revision and use. Label relaxed setbacks as sensitivity only. Keep STH_G9_31m separate. |
| G3–G4 | Feed reconciled yield into the study Google Sheet. Check against Python `DCF_Shared Database/Python/feasibility_cashflow.py` (local only / 僅限本機), save a decision snapshot and record risks and the owner’s go, park or drop in the memo. |
| G5 · 03–06 | Only after owner go, develop a sample, coordinate disciplines and issue reviewed sheets for their stated purpose. Track consultant comments, DA revisions and conditions by element and sheet. |
| Later, if commissioned | Link construction changes to approved instructions, superseded sheets and field verification. At handover distinguish verified installed assets from design intent. |

### 6. What to store first
Start with linked records. Add a local [database](../../governance/property/docs/TECHNICAL_TERMS.md#database) such as SQLite when cross-study queries recur. Rebuild it from the sources below. Only the integrator writes the index. Avoid concurrent writes to a synced database.

| Priority and source | Fields to index and reuse |
|---|---|
| 1 · Site and evidence | Source ID, revision, date, units, coordinate transform, confidence, boundary and neighbour IDs. Separate observations of 60, 66 and Vista St from inferred openings and heights. |
| 2 · Controls and decisions | Rule ID, pathway, clause or map, effective and checked dates, test, exceptions, reviewer, status and evidence link. Recheck applicability on use or date changes. |
| 3 · Options and runs | Key by study, option and revision. Link parent, input digest, tool versions, output paths, checks and per-level quantities to the financial snapshot. Compare like units and area definitions only. |
| 4 · Components and issues | Type and version, instance ID, host, level, overrides, test case, issue, owner, resolution and retest evidence. Add supplier and asset references only when verified. |

### 7. Rebuild from relationships
**Intake.** Preserve originals. Use QGIS or WebODM outputs for context if available. On a working copy isolate grids, walls, annotations and guides. Check units, block scale, duplicate edges, gaps, intersections, closed outer rings and holes. Report object, location, measured delta, tolerance source and proposed fix. Resolve ambiguous dimensions before snapping. Test one area and overlay the result before batch repair.

**Coordinates.** V2 preview uses local metres, X from 60 towards 66 and Y from Union Road towards the rear. Record the transform to north-up sheets. Check true boundary distances separately from the inner rectangle. Locate elements by x = gridX + u, y = gridY + v. G starts at zero. Sum intervening heights upward and subtract basement heights downward. Sills reference their floor. Take the maximum of roof plate and enabled object tops, including each base offset. Flag incomplete roof data.

**Prototype.** Check one wall, opening and window together. A width change recuts the void and recalculates panes while retaining frame section and adjacent wall. Check the void is clear and the door swing misses circulation obstructions. Verify one typical floor in plan, elevation and section, save, reopen and edit again. Then repeat by type. Review G, setbacks and roof separately. Keep local overrides keyed by stable ID and flag missing hosts.

### 8. Change one option without redrawing
1. Freeze A. Create B in an isolated study copy. For a populated V2 case with L6, select the level by ID and increase only its setbacks_m.rear by 0.50 m. Record old and new values and reason. This is a test, not a site requirement.
2. Run the tests below from the project root, then follow the [Sculta commands](<../../CASES_LOCAL_ONLY/Australia_New_South_Wales/Penrith_City_Council/64 Union Road/Feasibility_Analysis_and_Study/_Feasibility_Project_Template/CADs/Sculta/README.md>) for both copies with distinct outputs. Check the resolver `DCF_Shared Database/Python/floor_parameters.py` (local only / 僅限本機) summary. Existing G+7 Blender scripts use legacy inputs. Compare level IDs, extents and elevations on a copy before adopting any V2 adapter.

```sh
python3 -IB Shared_Engineering/QA/test_floor_parameters.py
```

3. For a valid rectangular plate of unchanged width W metres, expect depth −0.50 m and envelope area −0.50 × W m². Other plates and elevations stay fixed. Reject nonpositive depth or a stranded core. Recheck upper supports, dwelling fit, actual GFA, shadow and cost. Never subtract the envelope delta directly from saleable area.
4. Mark affected results stale until rerun. Compare existing and proposed solar access using identical north, dates, time zone, intervals and receiver IDs. Report hours and change for each receiver. Unknown windows remain unverified. If the comparison fails, retain B for diagnosis and restore A as current.

| Other change | Rebuild and retest |
|---|---|
| G height | All higher levels, shaft, stair, roof, sections and shadows. Check unchanged footprints. |
| Core or grid | All linked floors, columns, bays, ramp, routes and openings. Reconcile parking targets with drawn spaces. |
| Site or pathway | Reopen G1 and downstream checks. Price-only changes restart at G3 unless they change the brief. |

### 9. AI coordination and reusable tools
**Synchronise** at input freeze, shared grid or core decisions, prototype acceptance and issue. **Run asynchronously** on the same frozen revision. Planning and site teams can gather evidence independently. After G1, compare options in separate folders while cost prepares rates. After G4 go, split structure, parking, daylight and drawing tasks once their interfaces are fixed. Final cost waits for verified quantities.

Each job returns study, option, input digest, dependencies, writer, output, checks and blockers. The integrator rejects mismatched versions, routes conflicts to the source owner and reruns dependent jobs. Until dependency tracking is tested, regenerate the full candidate and compare unaffected IDs.

| Layer | Responsibility and acceptance |
|---|---|
| Markdown | Plan records why. INDEX identifies the current revision. Log records changes and proof. Handoff specifies the next reproducible action. |
| JSON and Python | Edit study inputs once. Use the existing resolver and Sculta generator. Next extract pure functions for plates, openings and schedules with explicit units, errors and [regression tests](../../governance/property/docs/TECHNICAL_TERMS.md#regression). |
| Proposed [skills](../../governance/property/docs/TECHNICAL_TERMS.md#skill) | Start with CAD intake, option comparison and sheet review. Each recipe specifies trigger, required inputs, ordered calls, stop conditions, evidence and reviewer. Promote a fix only after replaying a failure and a second case. |
| Proposed [hooks](../../governance/property/docs/TECHNICAL_TERMS.md#hook) | On input save flag stale results. Before build stop on missing required data, duplicate IDs or broken levels. After build compare geometry and counts. Before issue block stale sheets or failed checks. Log failures without rewriting inputs. |

### 10. Delivery and implementation order
Lock boundary, building and road vectors. Align Blender orthographic views and aerial references to the same crop, scale and north. Overlay vectors after styling. Use one sheet template for margins, title, revision and legend. Derive the owner summary and full set from the same schedule. Keep drawing references, exclusions and unresolved risks in both.

**Build next.** First verify the V2 render and A/B test. Then connect one Blender floor and test save, reopen and repeat generation without duplicates. Only then add a Chrome parameter editor with change preview, validation and export to a new revision. Automate proven checks last. Database, editor, incremental regeneration, skills and hooks are proposals here. The four existing tests cover parking, roof, basements and invalid inputs only.

## Part 2 — 繁體中文對照（English terms retained）

### 1. 階段 A · 研究與基地（Site）

**01 · 定義任務。** 在研究副本使用[建模計畫](<../../CASES_LOCAL_ONLY/Australia_New_South_Wales/Penrith_City_Council/64 Union Road/Feasibility_Analysis_and_Study/_Feasibility_Project_Template/MODELLING_PLAN.md>)。計畫記決策，數值集中於 CADs/Parameters/design_parameters.json。新案依 [V2 逐層指南](<../../CASES_LOCAL_ONLY/Australia_New_South_Wales/Penrith_City_Council/64 Union Road/Feasibility_Analysis_and_Study/_Feasibility_Project_Template/CADs/Parameters/README.md>)操作。列明依據及假設，未知值不可當零。

**02 · 檢查基地。** 從[登錄表](MASTER_PROJECT_REGISTER.md)及[基地索引](<../../CASES_LOCAL_ONLY/Australia_New_South_Wales/Penrith_City_Council/64 Union Road/Basic information_Land /64 Union Road_3D Site Model/INDEX.md>)開始。Blender 建模，Python 重建及驗證，Chrome 審閱本機 SVG 或 HTML。此流程無須 x86 工作站。現況 R01 供編輯，歷史實景 R02 僅供比對，兩者皆未經測量校正。整合前記錄單位、原點、北向、高程基準與來源版次。建立量體前，核對地界長度及一項已知尺寸。照片供視覺參考，座標矛盾時列為待查並限於概念研究。

**02A · Sculta 量體預覽。** 可行性初檢時，用 [Sculta](<../../CASES_LOCAL_ONLY/Australia_New_South_Wales/Penrith_City_Council/64 Union Road/Feasibility_Analysis_and_Study/_Feasibility_Project_Template/CADs/Sculta/README.md>) 由參數生成外殼方塊，對照管制表檢查高度、退縮與外殼面積，再調整參數。G4 獲業主同意後才進入 Blender。Sculta 成果僅供預覽，不是 GFA 或圖面。

### 2. 階段 B · 生成與驗證（Build and verify）

**03 · 建模。** 優先在 Mac 執行 Python 和 Blender。使用同一份參數生成樓層、核心筒、牆體及開口。記錄固定構件代碼、樓層、材料及版次。有合用的[共用工具](<DCF_Shared Database/README.md>)就沿用，專用腳本及成果留在各案。

**04 · 獨立複核。** 重開模型、逐層核對戶數，獨立計算[總樓地板面積 GFA](../../governance/property/docs/TECHNICAL_TERMS.md#gfa-zh)及[容積率 FSR](../../governance/property/docs/TECHNICAL_TERMS.md#fsr-zh)。列出扣除項、單位和差異。交付需要時才加入 [BIM](../../governance/property/docs/TECHNICAL_TERMS.md#bim-zh) 交換或擴充套件。

### 3. 階段 C · 出圖與審閱（Review）

**05 · 提取圖面。** 由同版模型生成平面、立面和剖面。先用 SVG，圖紙採 PDF，交換用 DXF，有本機 3D 檢視器時才用 GLB。各案沿用 CADs。Blender/ 放模型、Python/ 放腳本、Review/ 放本機預覽、Drawings/ 放含尺寸的平面圖、剖面圖及詳圖、QA/ 放檢核紀錄、Received/ 放外來原件。按需建目錄，既有匯出檔保留原位。

**06 · Chrome 審閱。** 開啟本機預覽，對照一項已知尺寸、版次及樓層。記錄實際看過的內容。重開模型，比對樓層、柱網、淨距、尺寸、專業介面及數量。按實際出圖尺寸檢查比例、單位、標註及版次。瀏覽器預覽無法驗證結構安全或施工適用性。發圖前列明待完成的工程及圖面審查。依[歸檔規範](<../../governance/naming-and-filing.md>)辦理。依[交接程序](<../../governance/work-log-prompt.md>)收工。

### 4. 代理分工（Agent responsibilities）

可由一人或一個代理兼任多個角色。統籌者分派範圍，規劃者查核依據，建築和結構分別維護幾何，成本角色審查數量，QA 獨立複核成果。本地及雲端代理使用同版輸入，僅分享已獲授權的資料。

多代理工作時，每份輸出只指定一位寫入者。建築、結構及細部設計共用座標基準，各自維護腳本與模型。研究日誌記錄分工、輸入、輸出路徑和複核者。由指定整合者在 Blender 連結已檢查的模型、核對位置，再發布新版。禁止同時寫入同一 .blend。手動修改另存檔案或獨立集合。

記錄 Blender、Python 版本、執行命令、參數，以及擴充套件（Extensions）的來源、版本、授權與 Mac 相容性。先以副本測試。不得自行安裝依賴或上傳私人模型。

### 5. 何時執行步驟 01–06（Gates）
依[研究流程](AU_NSW_Penrith_Site_FEASIBILITY_STUDY_PROCESS.md)執行。接手先核對狀態卡、交接、日誌及現行輸入。資料夾標為進行中，仍需查明是否已獲設計授權。

| 階段 | 工作及進入下一步的依據 |
|---|---|
| G0–G1 · 01–02 | 指定待決問題、業主及複核者。以註明日期的原始資料核對各案 01_Planning_Controls_Table.md。分開查核公寓及店舖上方住宅的用途、資格、獎勵假設及待查排除條件。未通過的途徑暫停。 |
| G2 · 02A | G1 通過後，比較量體、逐層用途、戶型、停車及另計的面積表。G+5 至 G+9 以同版基地、相同用途成對比較。放寬退縮只作敏感度測試。STH_G9_31m 另列。 |
| G3–G4 | 將核對過的開發量帶入個案 Google Sheet。以 Python `DCF_Shared Database/Python/feasibility_cashflow.py` (local only / 僅限本機) 複算，保留決策快照，在備忘錄記錄風險及業主決定（繼續、暫停或放棄）。 |
| G5 · 03–06 | 業主同意繼續後才製作樣板、協調專業及按指定用途發行已審圖紙。依構件及圖號追蹤顧問意見、開發申請（DA）修訂及條件。 |
| 後續如獲委託 | 施工變更連回核准指示、失效圖紙及現場查驗。移交時分清實際查驗過的設備與設計預期。 |

### 6. 優先建哪些資料庫（Database）
先建立可互相追溯的紀錄。經常需要跨案查詢時，再用 SQLite 等本機[資料庫](../../governance/property/docs/TECHNICAL_TERMS.md#database)從下列來源重建索引。僅由整合者寫入，避免多人同時改雲端同步中的資料庫。

| 優先順序與來源 | 可索引及重用的欄位 |
|---|---|
| 1 · 基地及證據 | 來源代碼、版次、日期、單位、座標轉換、可信度、地界及鄰房代碼。60、66 號及 Vista St 的實測或觀察資料與推估窗位、樓高分開。 |
| 2 · 管制及決策 | 規則代碼、途徑、條文或地圖、生效及查核日期、判準、例外、複核者、狀態與證據連結。用途或日期變更須重查適用性。 |
| 3 · 方案與執行紀錄 | 以研究、方案及版次為鍵。連結母版、輸入雜湊值、工具版本、成果路徑、檢核、逐層數量與財務快照。僅比較單位及面積定義一致的數據。 |
| 4 · 構件及問題 | 類型與版本、實例代碼、依附物、樓層、個別覆寫、測例、問題、負責人、處置及複測證據。供應商及資產資料查證後再加。 |

### 7. 依構件關係重建（Parametric design）
**匯入。** 保留原件。可用時以 QGIS 或 WebODM 成果輔助判讀環境。副本分離軸線、牆、標註及輔助線。檢查單位、圖塊比例、重線、斷點、交點、外框與孔洞閉合。列出物件、位置、實測差值、容許差來源及修正建議。尺寸有疑義先釐清，避免直接吸附。先試修一區，疊圖確認再批次處理。

**定位。** V2 預覽用局部公尺座標，X 從 60 號朝 66 號，Y 從 Union Road 朝後院。記錄轉到北朝上圖紙的方式。內接矩形偏移量另須對真實地界量距。構件按 x = gridX + u、y = gridY + v 定位。G 從零起算，往上累加各層層高，往下扣各地下層高度。窗台依附本層。屋頂板及啟用設備各自計入底部偏移後取最高點。屋頂資料不全須標示。

**樣板。** 先一起驗一面牆、洞口及窗。改窗寬時重切洞口、重排玻璃分格，框料斷面及兩側牆體維持原設計。檢查洞口淨空及門扇開啟是否碰到通道障礙。核對一個標準層的平、立、剖面，存檔重開再修改一次。通過後按類型複製。地面層、退縮層及屋頂分驗。個別覆寫綁定固定代碼，依附物消失就報錯。

### 8. 調方案實例（Change control）
1. 凍結 A，另建隔離的 B 副本。在已填妥且有 L6 的 V2 案例依代碼找到該層，只將 setbacks_m.rear 增加 0.50 m。記錄原值、新值及原因。此為測例，並非基地規定。
2. 在根目錄執行下列測試，再依 [Sculta 命令](<../../CASES_LOCAL_ONLY/Australia_New_South_Wales/Penrith_City_Council/64 Union Road/Feasibility_Analysis_and_Study/_Feasibility_Project_Template/CADs/Sculta/README.md>)分別生成兩案，輸出分開。核對逐層計算程式 `DCF_Shared Database/Python/floor_parameters.py` (local only / 僅限本機)摘要。既有 G+7 Blender 腳本使用舊格式。採用任何 V2 轉接程式前，先在副本比對樓層代碼、範圍及標高。

```sh
python3 -IB Shared_Engineering/QA/test_floor_parameters.py
```

3. 矩形樓板有效且寬 W 公尺不變時，預期深度減 0.50 m，外殼面積減 0.50 × W m²。其他樓板及標高不變。深度非正或核心筒超界即退回。重查上層支承、戶型容納、實際 GFA、陰影及成本。不可把外殼差額直接扣自可售面積。
4. 受影響結果重跑前標為失效。現況與提案日照採相同北向、日期、時區、間隔及受光點代碼。逐點列時數及差值。窗位不明就保留待查。比對失敗保留 B 供追查，恢復 A 為現行版。

| 其他變更 | 重建及複驗範圍 |
|---|---|
| G 層高 | 上方全部樓層、井道、樓梯、屋頂、剖面及陰影。平面輪廓應不變。 |
| 核心筒或柱網 | 所有相依樓層、柱、車位、坡道、動線及開口。車位目標與實畫數分開核對。 |
| 基地或途徑 | 重查 G1 及後續結果。單純價格變更從 G3 重算，若改變需求則回頭重審。 |

### 9. AI 同步協調、非同步作業與工具化
**同步決定**輸入凍結、共用柱網或核心筒、樣板驗收及發行。**非同步作業**共用同版快照。規劃及基地組可各自蒐證。G1 通過後各方案分目錄比較，成本組同時整理單價。G4 同意後，介面確定即可分頭處理結構、停車、日照及圖面。最終成本須等數量核對完成。

每項工作回傳研究、方案、輸入雜湊值、相依項、寫入者、成果、檢核及阻礙。整合者退回版本不符的結果，衝突交來源負責人處理，再重跑相依工作。相依追蹤驗證前，完整重建候選案並比對未受影響的代碼。

| 層次 | 責任與驗收 |
|---|---|
| Markdown | 計畫記原因，INDEX 指現行版，日誌記變更與證據，交接給出可重現的下一步。 |
| JSON 與 Python | 個案輸入只改一次。沿用逐層計算及 Sculta 生成器。接著將樓板、洞口、面積表寫成純函式，明訂單位、錯誤及[回歸測試](../../governance/property/docs/TECHNICAL_TERMS.md#regression)。 |
| 建議[技能 Skill](../../governance/property/docs/TECHNICAL_TERMS.md#skill) | 先做圖資匯入、方案比較、圖紙審閱。逐項寫觸發情境、必要輸入、呼叫順序、停止條件、證據及複核人。先重現錯誤並驗證修正，再用第二案例通過才共用。 |
| 建議[事件觸發程序 Hook](../../governance/property/docs/TECHNICAL_TERMS.md#hook) | 儲存參數時標記失效結果。生成前遇必填缺漏、重複代碼或斷層即停。生成後比對幾何及數量。發行前攔截過期圖紙或未通過項。記錄錯誤，保留原輸入。 |

### 10. 交付與開發順序（Delivery）
鎖定地界、建築及道路向量線。Blender 正投影與空拍參考統一裁切範圍、比例及北向。美化後疊回線稿。共用圖框管理邊距、標題、版次及圖例。業主摘要及完整圖冊取自同一份數量表，兩者都保留圖號、排除項及待查風險。

**開發順序。** 先驗 V2 渲染及 A/B 測例，再串接一層 Blender，測試存檔重開及重複生成不多出構件。之後才做 Chrome 參數編輯器，提供變更預覽、驗證及另存新版。最後把驗證有效的檢查自動化。資料庫、編輯器、局部重建、技能及觸發程序均為本文件的建議。現有四組測試只涵蓋停車、屋頂、地下層與無效輸入。
