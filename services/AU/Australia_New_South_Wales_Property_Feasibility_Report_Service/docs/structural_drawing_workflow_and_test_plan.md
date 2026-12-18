# AIYO Property — 結構出圖開發流程與測試計劃（Single Source of Truth）

> **Path and module names changed on 2026-12-16** ([ADR-003](../../../../CONTRIBUTING.md#third-party-integration-standard-ports--adapters)). The text below keeps the earlier names.
>
> | Earlier | Now |
> |---|---|
> | `aiyo_baseline`, `aiyo_docset`, `aiyo_docgen`, `aiyo_da` | `aiyo_au_nsw_development_application.{baseline,docset,docgen,cli}` |
> | `aiyo_nsw.casepack`, `public_data`, `spatial`, `adapter` | `aiyo_au_nsw_shared.functions.*` |
> | `aiyo_screening.domain`, `engine`; `aiyo_intake.domain`; `aiyo_preview` | `aiyo_all_countries_shared.{evidence,intake,preview}` |
> | `aiyo_report`, `aiyo_commissioning` | `aiyo_au_nsw_feasibility_report.{reports,commissioning}` |
> | `products/property/services/development-feasibility/` | The [Feasibility Report](../README.md) and [Development Application](../../Australia_New_South_Wales_Property_Development_Application_Service/README.md) services |
> | `packages/contracts/` | `packages/data_format_contracts/` |


- **文件狀態**：v0.1（工程開發與測試唯一基準 / Single Source of Truth）
- **建立時間**：2026-12-16T01:02:55+11:00（Australia/Sydney）
- **所屬服務**：`aiyo-property` → `development-feasibility`
- **上位文件**：[Ports & Adapters 標準](../../../../CONTRIBUTING.md#third-party-integration-standard-ports--adapters) · [結構出圖技術選型與架構決策](structural_drawing_technology_and_architecture_decisions.md) · [AI 建築與工程流程](../AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md)

---

## 1. 系統架構與模組邊界（Ports & Adapters 標準）

所有結構建模、分析與出圖程式碼必須嚴格遵守依賴反轉原則（Domain Core 不可依賴 Blender `bpy`、`ifcopenshell`、`openseespy` 或 `ezdxf`）：

| 架構層級 | 建議模組名稱 | 職責與允許依賴 |
| :--- | :--- | :--- |
| **Domain Core** | `aiyo_structural` | 純 Python 實作。負責：柱網與車位模數對齊、31.2 m 限高與樓板淨高檢核、雙量體伸縮縫（Movement Joint）分離規則、荷載傳遞與 AS 3600/4100/2870 初步斷面估算、BOQ 彙總與合法性檢查。 |
| **Output Ports** | `aiyo_structural.ports` | 定義抽象介面：`StructuralAnalysisPort`、`BimModelPort`、`DrawingExportPort`、`CalculationReportPort`。 |
| **Driven Adapters** | `aiyo_opensees_adapter`<br>`aiyo_bonsai_adapter`<br>`aiyo_dxf_adapter`<br>`aiyo_structural_doubles` | 分別實作 OpenSeesPy 無頭分析、Blender+Bonsai IFC 4/GLB/SVG 出圖、`ezdxf` 2D 圖層匯出，以及離線 CI 測試替身（Test Doubles）。 |
| **Schemas / Contracts** | `schemas/structural/` | `structural-request-v1.json`、`structural-result-v1.json`。統一單位為公尺（m）、千牛（kN）、千帕（kPa），座標原點對齊 `AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md`。 |

### 1.1 契約強制欄位（v1.0.0）
- **Request**：`contract_version`, `job_id`, `scenario_id`, `input_sha256`, `site_boundary`, `buildings[]`（支援多棟與 `movement_joint_gap_m`）, `levels[]`（含 `floor_to_floor_m`, `slab_thickness_mm`, `clear_height_min_m`）, `column_grid`, `geotech_class`（如 `Class P`）, `groundwater_depth_m`。
- **Result**：`status`, `error_category`, `retry_eligible`, `artefacts[]`（相對路徑＋SHA-256：`*.ifc`, `*.glb`, `*.dxf`, `*.pdf`, `boq.json`）, `boq_summary`, `statutory_disclaimer_applied: true`。

---

## 2. 分階段開發流程（Phases S0–S4）

### Phase S0：契約、核心規則與離線測試替身（Baseline）
- **目標**：建立 `aiyo_structural` 核心與 JSON Schema，確保所有數值計算與法規檢核可在無外部引擎下離線測試。
- **交付物**：
  - `schemas/structural/structural-request-v1.json` 與 `result-v1.json`。
  - 限高／淨高衝突檢查器（驗證 31.2 m 限高下之 200 mm 樓板餘裕）與雙量體伸縮縫檢查器。
  - `aiyo_structural_doubles`（模擬成功輸出與超時／缺檔／不相容版本等失敗情境）。
- **准出條件**：`npm test --workspace @aiyo/property` 新增測試全數離線通過；`python -I -S` 可獨立執行核心計算。

### Phase S1：Scheme B 單層標準層＋地下室柱網樣板（Bonsai + DXF）
- **目標**：驗證 Blender + Bonsai (`IfcOpenShell`) 無頭腳本可從同一份 JSON 穩定產出 3D IFC 4 模型與 2D 結構平面圖。
- **交付物**：
  - `aiyo_bonsai_adapter`：生成 1 個標準 PT 無梁平板樓層 ＋ 地下室柱網／樁位（`7.8–8.4 m` 柱跨對齊 `2.6 × 5.4 m` 車位）。
  - `aiyo_dxf_adapter`：匯出標準圖層（`S-COLS`, `S-WALL`, `S-SLAB`, `S-PILE`, `S-GRID`, `S-ANNO`）之 `.dxf` 與審圖 `.pdf`。
- **准出條件**：`ifcopenshell.validate` 零錯誤；重複執行相同輸入產出一致構件 ID（不重複疊加物件）。

### Phase S2：OpenSeesPy 力學分析與 AS 規範計算書初稿
- **目標**：串接 `OpenSeesPy` 進行 3D 骨架重力與側向力（AS/NZS 1170.2 / 1170.4）分析，產出可追溯計算書。
- **交付物**：
  - `aiyo_opensees_adapter`：隔離於獨立 Python 環境或 Docker Worker（含超時與資源上限）。
  - 確定性計算書 PDF 生成器：輸出荷載組合、柱軸力包絡表、樁基反力與初估配筋／板厚。
- **准出條件**：對稱簡化測試模型（2×2 跨）手算彎矩與剪力誤差 `< 2%`；引擎超時不覆蓋既有有效成果。

### Phase S3：外部註冊技師實測接手驗證（Handover Gate）
- **目標**：驗證「兩段式商業模式」可行性，確認合作技師能直接匯入並願意大幅折讓繪圖工時。
- **執行動作**：將 S1+S2 產出的 `IFC 4`、`DXF`、`PDF 計算書`、`BOQ` 交付 1–2 位 NSW 註冊結構技師（CPEng / Design Practitioner）。
- **准出條件**：
  1. 合作技師成功將 IFC 匯入 **ETABS / RAPT / Revit**，無幾何破面或座標錯位。
  2. 取得書面工時評估與第二段「覆核＋DCD 簽證」報價基準（目標：較傳統全包設計費省 30%–40%）。

### Phase S4：Scheme B 全棟雙量體整合與委託計費對接
- **目標**：完成 64 Union Road（10 層獨立公寓）＋ Vista/Worth（連排／商住量體）＋ 共用 2–3 層地下室全棟模型，並對接 `aiyo_commissioning`。
- **交付物**：完整 G5 Stage-1 出圖包、與 `10_Cost_Estimate.xlsx` 聯動之精算 BOQ、冪等請款與版本失效標記（修改任一基地參數即標記舊圖過期）。

---

## 3. 驗收測試計劃（Acceptance Test Matrix）

所有 PR 與版本發布前必須通過以下 8 項自動化或人工驗收測試：

| 測試編號 | 測試項目 | 測試方法與輸入條件 | 通過標準（Acceptance Criteria） |
| :--- | :--- | :--- | :--- |
| **STR-01** | **離線核心不變性** | 移除 OpenSeesPy 與 Blender，使用 `aiyo_structural_doubles` 執行核心邏輯 | 核心計算與 BOQ 數值 100% 一致；Adapter 失敗時保留前次有效圖檔與來源雜湊。 |
| **STR-02** | **限高與淨高衝突攔截** | 輸入 Scheme B（31.2 m 限高、G=3.7m、9×2.9m、淨高≥2.7m）；再測試將層高改為 3.0m | 正常案通過並鎖定 `slab_allowance_mm <= 200`；3.0m 案必須觸發 `HEIGHT_LIMIT_EXCEEDED` 阻斷。 |
| **STR-03** | **雙量體伸縮縫隔離** | 輸入 64 號獨立公寓與 Vista/Worth 量體，設定 `movement_joint_gap_m = 0.05` | 上部結構構件分屬不同 `building_id` 且無跨縫連接；共用地下室頂板（Transfer Slab）正確承接兩者反力。 |
| **STR-04** | **柱網與車位淨距檢核** | 將地下室柱位疊合 `2.6 × 5.4 m` 車位與 `6.2 m` 車道矩形 | 柱體投影與車位／車道重疊數為 0（或明確標記受影響車位編號與扣除數）。 |
| **STR-05** | **IFC 4 結構驗證與跨軟體相容** | 執行 `ifcopenshell.validate` 並實測匯入第三方 BIM/結構軟體 | Schema 驗證 0 Errors；樓層標高、柱位座標與外部軟體讀取誤差 `< 1 mm`。 |
| **STR-06** | **DXF 圖層與比例規範** | 解析輸出 `.dxf` 之圖層表、單位設定（`$INSUNITS`）與文字標註 | 僅含規定標準圖層；單位明確鎖定為 mm 或 m；軸線號與北向箭頭對齊 `North-up` 標準。 |
| **STR-07** | **BOQ 數量與幾何一致性** | 比對 `boq.json` 混凝土總方數與 IFC 模型所有構件體積加總 | 兩者誤差 `<= 0.5%`；任何輸入參數變更後，舊版 BOQ 狀態立即標記為 `STALE`。 |
| **STR-08** | **法定免責與浮水印閘門** | 檢查未經第二段技師簽證之所有輸出 PDF 圖面與計算書 | 每頁圖框與計算書首頁皆強制印有 `PRELIMINARY / FOR REGISTERED ENGINEER REVIEW ONLY — NOT FOR CONSTRUCTION (NSW DBP ACT)`，缺失則阻斷匯出。 |

---

## 4. 工程師接手與協作規則

1. **禁止雙寫同一 `.blend`**：建築（`Architecture`）與結構（`Structure`）各自維護獨立生成腳本與 `.blend`／`.ifc` 檔案，由整合腳本依共同原點座標連結比對。
2. **版本與輸入綁定**：每次出圖必須在檔名或 Manifest 記錄 `input_sha256`、`blender_version`、`bonsai_version` 與 `openseespy_version`。
3. **變更與日誌**：完成 S0–S4 任一階段後，須依 [WORK_LOG_PROMPT](../project_work_log_prompt_dcf.md) 同步更新 `PROJECT_STATUS.md` 與對應開發日誌。
