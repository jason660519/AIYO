# Work log, progress and handoff / 工作日誌、進度與交接

R05 · Previous · 2026-12-13T18:00:06+11:00 · OpenAI · GPT-6 (exact version undisclosed) · Codex

R04 · Updated (Australia/Sydney) 2026-12-13T17:49:59+11:00 · OpenAI · GPT-6 (exact version undisclosed) · Codex

建立日期（Australia/Sydney） 2026-12-13T15:49+11:00  
建立者及本次更新者 OpenAI ChatGPT（Codex）｜模型版本未揭露  

最後更新 2026-12-13T15:51+11:00｜OpenAI ChatGPT（Codex）｜模型版本未揭露｜收工範本 R02

R03 · 2026-12-13T17:20:55+11:00 · OpenAI · GPT-6 (exact version undisclosed) · Codex

R06 · Previous · 2026-12-13T18:32:47+11:00 · OpenAI · GPT-6 (exact version undisclosed) · Codex

R07 · In effect · 2026-12-13T22:25:00+11:00 · Anthropic · Claude Opus 5.5 · Claude (Cowork) · Adds clock check, feasibility gates and status card, Google Sheet snapshots, linked file list

## Part 1 — English

For any study or shared site task, copy this entire block without filling in fields. See [Project terminology](../../../CONTRIBUTING.md#project-terminology--statuses).

```text
For model work follow AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md. Record writers, versions, extensions, rebuild command, review output and pending checks.
Complete the 64 Union Road close-out directly in the workspace. Verify terminology links and add missing bilingual definitions. Apply project-terminology.md §§2–5 to scope, status and bilingual records. Check the results after writing.

1. Read AGENTS.md, FILE_NAMING_AND_FILING.md, the package index (status card first), local rules, the latest log and handoff. For a study you are taking over, follow AU_NSW_Penrith_Site_FEASIBILITY_STUDY_PROCESS.md §4: read, verify the handoff against the files, confirm open decisions, record a takeover entry. Compare this conversation, actual files, differences and tests. Exclude pre-existing changes from your claims. Record studies separately and link to shared material once using relative paths.

2. Read the current time from the system clock before writing any timestamp or time-suffixed filename (e.g. `TZ=Australia/Sydney date -Iseconds`). Never estimate it. For each new log, report and handoff, record scope (MDP, FSP or SWP), name or ID, document type, creation and update timestamps (Australia/Sydney with UTC offset), author, updater, revision and status. Separate AI provider, full model name and version, and platform or agent. Preserve original authors and dates. Append the current author and time. Mark undisclosed model versions explicitly and unknown fields as pending. Never guess or use the platform as the model.

3. Follow AGENTS.md. Append a numbered section to the appropriate Design_Logs Markdown file, combining the work log and progress report. Open with three sentences covering work completed, main limitation and next step. Include objectives, before and after, decisions and reasons, relative output links, tool versions and parameters, verification methods and results, failures, untested items, risks and open decisions. Distinguish confirmed facts, estimates and unknowns. Cite sources, units and check dates for important figures and clauses for regulations. Append dated corrections without changing earlier statements.

4. Update only affected authoritative records. For a study, update the INDEX.md status card (gate, last owner decision, key numbers, blockers, next action) and record which feasibility gate (G0–G5) the work belongs to. For a financial model, record the Google Sheet link and revision in 02_Financial_Feasibility.md and, at each gate decision, export an .xlsx snapshot to the study's Financial/ folder; Git cannot see inside a Google Sheet. Keep AGENTS.md in English and change it only for enduring shared guidance or navigation. Never duplicate logs or create AGENT.md. Do not change project figures without authorisation. Update indexes and verification records for changed photos, drawings or code.

5. Create a dated handoff in the same package’s Handoff_Prompt folder. Add a time suffix for repeat handoffs on the same day. Give executable instructions, required reading, versions, reproduction steps, priorities, acceptance criteria, missing-data handling and protected items. Link the log, controls and CAD files. Mark irrelevant items as not applicable.

6. If a Git commit is requested, check each file’s size, ignore rules and tracked exceptions. Exclude photos, videos, models, point clouds, textures and unrelated changes. Verify the remote before claiming a successful push. Check purpose, location, revision, current source and superseded status against the filing rules. Update affected indexes. Verify relative links and outputs and preserve history and others’ edits. Exclude passwords, private contact details and confidential information. Report only actual writes, verification results, unfinished work and next steps. In the reply to the owner, give every file written or changed as a clickable link, not a plain path. Without write access, supply complete copyable text and disclose that no files were written.
```

## Part 2 — 繁體中文對照（English terms retained）

各研究方案及共用基地均適用。複製此完整區塊即可，無須預填。參見[專案管理術語](../../../CONTRIBUTING.md#project-terminology--statuses)。

```text
建模依 AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md，記錄各檔寫入者、版本、擴充套件、重建命令、預覽成果與待查事項。
驗證術語連結（Terminology links）並補齊缺少的雙語定義。
依 project-terminology.md 第 2 至 5 節標示範圍、區分狀態並撰寫雙語紀錄。請為 64 Union Road 完成本次收工紀錄。直接讀取並更新工作區檔案，完成後核對結果。

1. 先讀根目錄 AGENTS.md、FILE_NAMING_AND_FILING.md、工作包成果索引（先看狀態卡）、適用的子目錄規則、最新日誌與交接檔。接手研究方案時依 AU_NSW_Penrith_Site_FEASIBILITY_STUDY_PROCESS.md 第 4 節：讀取、將交接與實際檔案對照、確認待決事項、寫入接手紀錄。以本次對話、實際檔案、修改差異和測試結果確認範圍。不要將既有修改算成本次成果。多方案分開記錄，共用資料只寫一份並相對連結。

2. 寫入任何時間戳記或含時間的檔名前，先讀系統時鐘（例如 `TZ=Australia/Sydney date -Iseconds`），不可估計。所有新日誌、報告、交接檔都要填寫 MDP、FSP 或 SWP 及名稱／識別碼、文件類型、檔案建立日期與時間、最後更新時間（Australia/Sydney，含 UTC 偏移）、建立者（AI 供應商、完整模型名稱及版本）、代理或平台、本次更新者、版本及狀態。既有檔保留原作者與原建立日期，追加本次時間和作者。模型不可見時明寫「模型版本未揭露」，未知欄位填「待查」。不可猜測或把平台當模型。

3. 依 AGENTS.md 在相應 Design_Logs 追加編號章節，以一份 Markdown 同時提供工作日誌與進度報告。開頭用三句說明完成項目、最大限制及下一步。正文列出目標、變更前後、關鍵決策與原因、產出相對連結、工具版本與參數、驗證方法和結果、失敗與未測項目、風險、待決事項。標示已確認／推估／待查。重要數值附來源、單位和查核日，法規附條號。修正舊結論時另加有日期的更正，保留原文。

4. 只更新本次受影響的權威文件。研究方案須更新 INDEX.md 狀態卡（關卡、業主最後決策、關鍵數字、卡關事項、下一步），並註明工作屬於哪個可行性關卡（G0–G5）。財務模型須在 02_Financial_Feasibility.md 記錄 Google Sheet 連結與版次，每次關卡決策時匯出 .xlsx 快照到該案 Financial/；Git 看不到 Google Sheet 內容。長期共用注意事項及索引才追加到 AGENTS.md，AGENTS.md 維持純英文，若無新規則則維持原檔。不要複製整篇日誌或另外建立 AGENT.md。專案數字未經授權不得修改。照片、圖面或程式有異動時同步更新對應索引及驗證紀錄。

5. 在相同工作包的 Handoff_Prompt 建立新的日期版交接檔。同日重複交接加時間後綴。提供下一位工程師可直接執行的指令，列出必讀檔案、目前版本、能重現工作的步驟、優先工作、驗收條件、缺資料時的處理及不可覆寫項目。連結對應日誌、管制表與 CAD，無關項目註明不適用。

6. 若要求提交 Git，逐檔檢查大小、忽略規則及已追蹤例外，排除照片、影片、模型、點雲、貼圖與無關修改。確認遠端結果後才報告推送成功。依命名與歸檔規範核對用途、位置、版號、有效主檔及舊版狀態，同步更新受影響的索引。驗證相對連結和產出存在，確認沒有覆寫歷史或其他人的修改。不得寫入密碼、私人聯絡資料或機密內容。只回報實際寫入的檔案、驗證結果、未完成項目與下一步。回覆業主時，每個寫入或修改的檔案都要給可點選的連結，不可只寫純文字路徑。若無寫入權限，提供可貼上的完整內容並明示未寫入。
```
