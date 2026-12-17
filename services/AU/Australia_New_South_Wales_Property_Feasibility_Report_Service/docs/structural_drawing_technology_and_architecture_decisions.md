# AIYO Property — 結構出圖技術選型與商業架構決策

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


- **版本**：v0.1（決策基準稿）
- **建立時間**：2026-12-16T01:02:55+11:00（Australia/Sydney）
- **所屬服務**：`aiyo-property` → `development-feasibility`
- **架構依據**：[Ports & Adapters 標準](../../../../CONTRIBUTING.md#third-party-integration-standard-ports--adapters) · [AI 建築與工程流程](../AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md) · [服務 PRD](prd.md)
- **基準驗證案例**：Scheme B 九塊地合建

---

## 1. 背景與問題定義

在規劃 `development-feasibility` 的 G2–G5 結構分析與出圖商業服務時，必須同時滿足兩個條件：
1. **工程自動化相容性**：必須能無頭（Headless）執行於 AIYO 現有的 **Mac / Linux Docker + Python + Blender** 管線，並符合 Ports & Adapters 標準的輸入雜湊與可重現性要求。
2. **澳洲 NSW 法定合規性**：10 層公寓屬於 **[National Construction Code (NCC, 國家建築規範)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#ncc-zh) / [Building Code of Australia (BCA, 澳洲建築規範)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#bca-zh) Class 2 建築**，受 *Design and Building Practitioners Act 2020 (DBP Act)* 管轄。任何用於申請 Construction Certificate (CC) 或施工的結構圖說，皆須由 NSW 註冊的 Design Practitioner (Structural Engineering) / CPEng 簽發 **Design Compliance Declaration (DCD)**。

---

## 2. 技術選型評估矩陣

### 2.1 採用技術棧（AIYO 核心管線）

| 模組領域 | 採用工具 | 選型理由與架構定位 |
| :--- | :--- | :--- |
| **G2 概念量體預覽** | **Sculta**（維持現狀） | 已實作 `RenderPreview` 契約，專責快速生成概念量體與 `08_Massing.glb`，不承擔結構計算與施工圖責任。 |
| **G5 3D 結構 BIM 與 2D 出圖** | **Blender + Bonsai (`IfcOpenShell`)** | 與既有 `AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md` 無縫銜接；支援 Python 參數化生成原生 **IFC 4** 結構構件（`IfcColumn`, `IfcSlab`, `IfcWall`, `IfcPile`），並自動切出聯動的 2D 平立剖面（SVG/PDF）與工程量（BOQ）。 |
| **結構力學分析引擎** | **OpenSeesPy** | 柏克萊 PEER 主導、學界與耐震工程界廣泛認可的開源引擎；純 Python 驅動，適合封裝於 `StructuralAnalysisPort` 後方執行重力、風載（AS/NZS 1170.2）與地震（AS/NZS 1170.4）分析。 |
| **2D CAD 交換與計算書** | **`ezdxf` + Python 確定性 PDF** | 延續 `aiyo_report` 的確定性 PDF 生成計算書初稿（AS 3600 / AS 4100 / AS 2870），並以標準 `.dxf` 輸出結構平面與樁位圖，確保外部合作技師可直接於 AutoCAD / ETABS / Revit 開啟。 |

### 2.2 排除或不納入核心管線的工具

- **早期／未經驗證工具（Stabileo、CalcSteel、NovaSolver Studio）**：開發階段過早或偏向機械零件，缺乏結構業界長期驗證與規範完整性，不適合作為商業交付底座。
- **單機 GUI／限 Windows 工具（Ftool、MASTAN2、PrePoMax + CalculiX、SMath Studio、QCAD/LibreCAD）**：雖為實務工程師常用的輔助工具，但偏重手動操作或限 Windows 環境，無法融入 AIYO 的自動化無頭 Worker；僅保留作為人工覆核時的輔助驗算參考。
- **商用主力軟體（ETABS、Tekla、Advance Steel、RAPT）**：授權成本高且封閉，不內嵌於 AIYO 核心；改以 **標準 IFC 4 + DXF 雙向交換格式** 作為介面，讓合作註冊技師直接匯入其既有商用軟體進行覆核與簽證。

---

## 3. 兩段式商業模式與收費規劃

AIYO 不直接販售「無簽證的施工圖」，而是將結構出圖拆分為「AI 預設計與出圖包」＋「合作註冊技師覆核簽證」兩段式交付：

| 階段 / 產品包 | 交付內容 | 目標定價邏輯（參考悉尼市場） | 責任邊界 |
| :--- | :--- | :--- | :--- |
| **第一段（A）：G3 結構選型與 BOQ 包** | 結構系統建議、基礎/地下室概念模型（GLB/IFC）、混凝土與鋼筋/鋼骨估算 BOQ（對接 `10_Cost_Estimate.xlsx`） | 固定費 **A\$4,000–A\$8,000**（依基地規模調整） | 僅供可行性評估與造價鎖定，標註 `CONCEPT ONLY`。 |
| **第一段（B）：G5 技師就緒出圖包** | 完整 3D IFC 4 模型、2D 結構平立剖與樁位初稿（PDF + DXF）、AS 規範荷載與構件計算書初稿 | 傳統結構設計費之 **20%–30%**（例如大型案約 **A\$20,000–A\$35,000**） | 幫客戶省去 60%–70% 建模與繪圖工時；明確標註「待註冊技師覆核，不得直接施工」。 |
| **第二段：合作技師覆核與簽證** | 合作 CPEng / NER / NSW Design Practitioner 匯入 IFC/DXF 進行獨立複核、細部配筋微調、簽發 **DCD 與 Certificate of Compliance** | 傳統結構設計費之 **35%–45%**（由合作技師或打包報價） | 總價較市場傳統模式省 **30%–40%**，客戶取得合法可送 CC 的正式簽證圖說。 |

---

## 4. 基準案例關鍵工程約束（64 Union Road — Scheme B）

本決策以 **Scheme B（9 塊地約 5,340 m²，G+9 共 10 層）** 作為首發高難度驗證基準，設計時必須遵守以下硬性約束：
1. **31.2 m 限高與無梁平板選型**：G+9（首層 3.7 m ＋ 9 層住宅各 2.9 m ＝ 29.8 m，加屋頂 1.2 m ＝ 31.0 m）在 2.7 m 淨高要求下，樓板＋裝修僅餘 **200 mm** 空間。地上結構必須採用 **後張預力平板（PT Flat Slab）或無梁平板 ＋ 剪力牆／核心筒**，禁止使用深梁。
2. **雙量體伸縮縫脫開**：64 Union Road（17.2 m 寬旗桿基地）獨立公寓與 Vista/Worth 側連排／商住量體，地下室可共用（由地下室頂板作 Transfer Slab），地上結構必須以 **伸縮縫（Movement Joint）** 分離並各自獨立建模分析。
3. **Penrith 地質與地下室抗浮**：依地質評估（Bringelly 頁岩 Class P 膨脹土 ＋ 5–10 m 淺層地下水），2–3 層地下室須採 **排樁／連續壁擋土 ＋ 岩石嵌固鑽孔灌注樁（一柱一樁）＋ 抗浮底板**，柱網須對齊 `2.6 × 5.4 m` 車位模數（取 **7.8–8.4 m**）。
