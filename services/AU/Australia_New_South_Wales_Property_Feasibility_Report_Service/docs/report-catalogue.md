# 03. AIYO Property Report Catalogue（14 項候選輸出完整規格與階段對照）

- **Document Version**: V1.0-Discovery
- **Last Updated**: 2026-12-15
- **Related Documents** — [AIYO Property PRD](../../../governance/property/docs/aiyo-property-prd.md) · [法規資料庫](../../../governance/property/database/05_法規資料庫.md) · [研究流程](../AU_NSW_Penrith_Site_FEASIBILITY_STUDY_PROCESS.md)

---

## 1. 交付打包策略（Bundling Strategy — 避免零散附件轟炸）

雖然系統內部將分析拆解為 01～14 共 14 個邏輯輸出單元以利多代理協作與獨立 QA 驗證，但面對終端使用者時，**不應一次傾倒 14 個零散檔案**：
- **網頁互動呈現**：單一專案工作頁（Project Canvas）以分頁/摺疊抽屜呈現各模組。
- **Stage 1（MVP）匯出包**：
  1. `14_Feasibility_Report_Stage1.pdf`（單一合併 PDF，依序收錄 `02 Investment Snapshot` 作為第 1 頁，以及 `03 Property Profile`、`04 Planning Controls`、`05 Site Constraints`、`06 Development Options`、`14 DD Checklist` 階段版）
  2. `01_Address_Match.json`（機器可讀地塊與座標確認檔）
  3. `Sources.csv`（所有來源 URL、版本、生效日、查詢日與授權條款清冊）
- **Stage 2 / Stage 3（後續版本）追加匯出**：使用者點選需要時，單獨或打包下載可重算活公式試算表（`.xlsx`）與互動 3D 模型（`08_Massing.glb`）。

---

## 2. 14 項輸出總覽矩陣（Master Overview）

| 順序 | 成果名稱 | 建議檔名與格式 | 可用階段 | MVP 納入？ | 主要受眾 |
|---|---|---|---|---|---|
| **01** | Address Match（地址、地圖與地塊確認卡） | `01_Address_Match.json` + Web Card | Stage 1（只輸入地址） | **Yes (MVP)** | 全客群 |
| **02** | Investment Snapshot（一頁投資初篩摘要） | `02_Investment_Snapshot.pdf`（併入 Stage 1 PDF 首頁） | Stage 1（01 後先顯示骨架，03–06 後更新） | **Yes (MVP)** | 準買家、海外投資人、屋主 |
| **03** | Property Profile（土地基本資料） | `03_Property_Profile.pdf`（併入 Stage 1 PDF） | Stage 1 | **Yes (MVP)** | 全客群 |
| **04** | Planning Controls（分區與規劃條件） | `04_Planning_Controls.pdf`（併入 Stage 1 PDF） | Stage 1 | **Yes (MVP)** | 全客群 |
| **05** | Site Constraints（基地限制與風險） | `05_Site_Constraints.pdf`（併入 Stage 1 PDF） | Stage 1 | **Yes (MVP)** | 全客群 |
| **06** | Development Options（可研究的開發選項） | `06_Development_Options.pdf`（併入 Stage 1 PDF） | Stage 1 | **Yes (MVP)** | 準買家、屋主、小型開發商 |
| **07** | Capacity Study（開發容量試算） | `07_Capacity_Study.xlsx` | Stage 2（確認地塊與設計條件） | Phase 2 | 小型開發商、進階買家 |
| **08** | Concept Massing（互動式 3D 量體） | `08_Massing.glb` + Web 3D Preview | Stage 2 | Phase 2 | 小型開發商、屋主 |
| **09** | Yield & Parking（樓層、戶型與停車試排） | `09_Yield_Parking.xlsx` | Stage 2 | Phase 2 | 小型開發商 |
| **10** | Cost Estimate（工程成本概估） | `10_Cost_Estimate.xlsx` | Stage 3（補入交易/成本條件） | Phase 3 | 小型開發商、海外投資人 |
| **11** | Market Evidence（出售及出租市場比較） | `11_Market_Evidence.pdf` | Stage 3（需商業授權或自填） | Phase 3 | 準買家、小型開發商、海外投資人 |
| **12** | Financial Feasibility（投資試算） | `12_Feasibility.xlsx` | Stage 3 | Phase 3 | 小型開發商、海外投資人 |
| **13** | Scenario Comparison（多方案比較） | `13_Scenarios.xlsx` | Stage 3 | Phase 3 | 小型開發商、海外投資人 |
| **14** | Comprehensive Feasibility Report & DD Checklist | `14_Feasibility_Report.pdf` + `Sources.csv` | Stage 1 / 2 / 3 皆可匯出階段版 | **Yes (Stage 1 版)** | 全客群 |

---

## 3. 逐項詳細規格（Item-by-Item Specification: 01–14）

### 01. 地址、地圖與地塊確認卡（Address Match）
- **觸發條件**：使用者提交地址字串後立即觸發；僅在「唯一 NSW 獨立地塊高信心匹配」或「使用者手動單選確認」後才標記 `VERIFIED_BY_USER` 並解鎖下游。
- **輸入來源**：使用者輸入地址、Geoscape G-NAF（開源 EULA）、NSW Spatial Services Addressing & Digital Cadastre（DCDB, CC BY 4.0）。
- **核心欄位**：`property_id`, `parcel_id`, `formatted_address`, `gnaf_pid`, `lot_dp_or_sp`, `title_type`（Torrens / Strata / Community / Unknown）, `lga_name`, `jurisdiction`, `centroid_lat_lng`（EPSG:7844 GDA2020）, `match_confidence`, `ambiguous_candidates[]`, `as_of`。
- **下載格式**：`01_Address_Match.json` + 互動地圖確認卡。
- **適用客群**：全客群。
- **失敗時替代結果**：(a) 多筆地塊/同名街道 → 列出候選清單供點選；(b) Strata 公寓單位 → 切換 Strata 例外卡；(c) 非 NSW/未支援 LGA → 阻斷並回傳「超出支援區域」；(d) 查無地址 → 拼寫建議與返回修正。
- **驗收方式**：AC-01, AC-02, AC-07（確認多地塊、Strata、跨州地址均被精準攔截）。

### 02. 一頁投資初篩摘要（Investment Snapshot）
- **觸發條件**：確認 `01` 後立即渲染骨架（顯示「哪些已查完、哪些查詢中」），待 `03–06` 與 Independent QA 完成後更新定稿。
- **輸入來源**：聚合 `01`, `03`, `04`, `05`, `06` 經 QA 放行之結構化結果，以及使用者選填之語言/身分旗標。
- **核心欄位**：五大固定段落：(1) 土地確認與資料日期、(2) 2–3 個可研究方向（含支持證據與排除條件；不足時可少於兩項）、(3) 最大未知與影響方案、(4) 下一步盡調動作（文件/管道/官費/專業人員/問題）、(5) 來源溯源與匯出版本＋未查完項目狀態列。
- **下載格式**：`02_Investment_Snapshot.pdf`（預設併入 `14_Feasibility_Report_Stage1.pdf` 第 1 頁）。
- **適用客群**：準買家（核心）、海外投資人、現有屋主。
- **失敗時替代結果**：若 `04` 或 `05` 部分來源逾時，摘要仍產出已驗證段落，未完成區段明確標註 `PENDING` 或 `UNKNOWN (Source Timeout)`，禁止以空值偽裝無風險。
- **驗收方式**：AC-01, AC-03, AC-04, AC-07（一頁內可讀完 5 大問題，所有關鍵字附 `source_id`）。

### 03. 土地基本資料（Property Profile）
- **觸發條件**：`01` 確認唯一地塊且 NSW Spatial Services DCDB 可取得時。
- **輸入來源**：NSW Spatial Services DCDB（Lot/DP、幾何邊界、推算面積）、NSW Planning Portal LGA 界線、選配公開地形圖層（DEM/Contours，若可用）。
- **核心欄位**：`lot_number`, `plan_label`（DP/SP）, `cadastral_area_m2`（標註「地籍幾何計算值，非測量認證」）, `frontage_estimate_m`（近似臨街寬度＋精度標籤）, `lga_name`, `crs`, `boundary_map_image`, `title_encumbrances_status`（固定標註 `Unknown — Requires NSW LRS Title Search`）, `source_id`, `as_of`。
- **下載格式**：`03_Property_Profile.pdf`（併入 Stage 1 PDF）。
- **適用客群**：全客群。
- **失敗時替代結果**：DCDB 幾何暫時無法取得時，僅顯示 G-NAF 點位與 LGA，面積與臨街寬標示 `Unknown`，暫停面積依賴型篩選（並鎖定 `07–08`）。
- **驗收方式**：AC-01, AC-05（面積必須附註精度警語，絕不宣稱已查核權狀或地役權）。

### 04. 分區與規劃條件（Planning Controls）
- **觸發條件**：`01` 確認地塊與 LGA，且已核對該 LGA 適用之 [Local Environmental Plan (LEP, 地方環境計畫)](<../../../governance/property/docs/TECHNICAL_TERMS.md#lep-zh>) 與 NSW 州級 [State Environmental Planning Policy (SEPP, 州環境規劃政策)](<../../../governance/property/docs/TECHNICAL_TERMS.md#sepp-zh>) 生效版本後。
- **輸入來源**：NSW Planning Portal EPI ArcGIS REST Layers（LZN, HOB, FSR, LSZ, Heritage, LMR/TOD 相關圖層）、NSW Legislation（`legislation.nsw.gov.au` LEP Land Use Table & SEPP 條文 XML/文本）、試點 Council [Development Control Plan (DCP, 開發控制計畫)](<../../../governance/property/docs/TECHNICAL_TERMS.md#dcp-zh>) 關鍵條文索引。
- **核心欄位**：`applicable_lep_name_and_effective_date`, `zone_code_and_name`（e.g. R2 Low Density Residential）, `permitted_with_consent[]`, `prohibited[]`, `max_hob_m`, `max_fsr`, `min_lot_size_m2`, `applicable_sepps[]`（如 Housing SEPP Ch.6 LMR / TOD / Codes SEPP）, `control_classification`（Statutory / Proposal / Guideline）, `conflicts[]`, `source_id`, `as_of`。
- **下載格式**：`04_Planning_Controls.pdf`（併入 Stage 1 PDF）。
- **適用客群**：全客群。
- **失敗時替代結果**：(a) 若 LEP 與 SEPP 或新舊版本衝突 → 同時列出兩方條文與日期，標記 `CONFLICT` 並停用自動採用最有利值；(b) 若某項控制無圖層（如未劃設 FSR）→ 標註 `Not Mapped in EPI — Check LEP Clauses / DCP`。
- **驗收方式**：AC-04（測試法規版本衝突與未證實獎勵不得自動取最有利值）。

### 05. 基地限制與風險（Site Constraints）
- **觸發條件**：`01` 確認地塊後，依「該 LGA 已納入驗證的圖層覆蓋清單」逐項套疊查詢。
- **輸入來源**：NSW RFS Bush Fire Prone Land（CC BY 4.0）、NSW Planning Portal Heritage / Biodiversity / Acid Sulfate Soils / Landslide / Coastal 圖層、NSW Flood Data Portal & Council 公開洪水圖層（需逐案核對授權與覆蓋度）。
- **核心欄位**：固定檢查清單表格（Flooding / Overland Flow、Bushfire Prone Land、Heritage Item & HCA、Biodiversity / Native Veg、Acid Sulfate Soils、Mine Subsidence、Easements/Covenants、Contamination、Sewer/Stormwater Infrastructure），每列必填：`status`（`FLAGGED` / `NOT_MAPPED_IN_LAYER` / `UNKNOWN_LAYER_MISSING` / `UNKNOWN_REQUIRES_CERTIFICATE`）、`layer_coverage`、`evidence_detail`、`impact_on_options`、`verification_action`、`source_id`, `as_of`。
- **下載格式**：`05_Site_Constraints.pdf`（併入 Stage 1 PDF）。
- **適用客群**：全客群。
- **失敗時替代結果**：圖層缺漏、未覆蓋該 Council 或 API 逾時，強制顯示 `UNKNOWN_LAYER_MISSING` 並要求申請 Section 10.7(2)/(5) 核查；**永不將查無圖層標示為 `NO RISK`**（對地役權、污染、下水道固定顯示 `UNKNOWN_REQUIRES_TITLE_OR_DIAGRAM`）。
- **驗收方式**：AC-03（模擬 Council 洪水圖層逾時，確認結果標註 `Unknown` 而非「無洪水風險」）。

### 06. 可研究的開發選項（Development Options）
- **觸發條件**：`03`、`04`、`05` 完成且通過 QA 一致性檢查後（至少具分區與核心限制狀態）。
- **輸入來源**：確定性法規資格規則引擎（Deterministic Rule Engine：比對分區允許用途、最小地塊面積、臨街寬、SEPP 條件）＋ AI 整理說明與例外情境。
- **核心欄位**：每個候選選項（如 Single Dwelling Alterations、Secondary Dwelling / Granny Flat、Dual Occupancy / Duplex、Multi-Dwelling Housing / Townhouses、Low/Mid-Rise RFB、Land Subdivision）包含：`option_name`, `screening_status`（`WORTH_INVESTIGATING` / `CONDITIONAL_ON_UNKNOWN` / `LIKELY_EXCLUDED`）, `supporting_evidence[]`, `exclusion_or_dealbreaker_conditions[]`, `likely_approval_pathway`（[Complying development certificate (CDC, 合規開發證書)](<../../../governance/property/docs/TECHNICAL_TERMS.md#cdc-zh>) vs DA — 標註待驗證）, `missing_info_to_verify[]`, `professionals_to_engage[]`。
- **下載格式**：`06_Development_Options.pdf`（併入 Stage 1 PDF）。
- **適用客群**：準買家、現有屋主、小型開發商。
- **失敗時替代結果**：若地塊屬高度受限（如極端洪水＋遺產核心區）或 Strata 單位，允許產出 0 或 1 個選項，明確交代排除原因，禁止硬湊 3 個選項。
- **驗收方式**：AC-01, AC-02, AC-04（若關鍵法規衝突，依賴該法規的選項必須標示 `CONDITIONAL_ON_CONFLICT`）。

### 07. 開發容量試算（Capacity Study） — *Phase 2*
- **觸發條件**：Stage 2 啟動，且地塊面積（`03`）與適用高度/FSR/退縮控制（`04`）皆有明確來源、無未解衝突時。
- **輸入來源**：`03` 幾何面積、`04` 法規控制、Council DCP 退縮與覆蓋率（Site Coverage / Deep Soil）、使用者確認之設計假設。
- **核心欄位**：嚴格區分三欄數值：(1) **Theoretical Statutory Max（法規理論上限 GFA）**、(2) **Geometric Fit Estimate（扣除退縮/深土/車道後之幾何可容納量）**、(3) **Unknown / Unverified Factors（如既有坡度、樹保、日照鄰地影響）**；所有公式以 Excel 原生公式寫入。
- **下載格式**：`07_Capacity_Study.xlsx`。
- **適用客群**：小型開發商、進階買家。
- **失敗時替代結果**：若缺乏有效 FSR/HOB 依據或地塊面積未知，拒絕輸出偽造 GFA，改輸出「空白公式模板＋缺失參數清單」。
- **驗收方式**：AC-05, AC-06（修改地塊面積或退縮參數後，Excel 公式可重算且不混入舊值）。

### 08. 互動式 3D 量體（Concept Massing） — *Phase 2*
- **觸發條件**：`07` 完成，且具備可用地界幾何、方位（正北方向）、高程依據（或明示平坦地假設 `FLAT_SITE_ASSUMPTION`）、退縮與層高假設。
- **輸入來源**：DCDB 地界或使用者上傳 Survey、公開 DEM（若可用）、`04` 高度/退縮規則、確定性幾何建模引擎（非純 LLM 生成）。
- **核心欄位**：3D Envelope Mesh（`08_Massing.glb`）、標示座標精度與高程來源（`Surveyed` vs `DEM` vs `Flat Assumed`）、樓層切片、退縮線與高度上限包絡面（Height Plane）；明示「非建築設計圖、未驗證結構與鄰地日照法規」。
- **下載格式**：`08_Massing.glb` + 瀏覽器互動 3D 預覽（WebGL / Three.js）。
- **適用客群**：小型開發商、現有屋主。
- **失敗時替代結果**：缺少有效邊界幾何時不生成 3D 檔案，改以 2D 面積示意塊並標註 `3D Unavailable`。
- **驗收方式**：AC-05（輸出檔必帶精度標籤與非工程認證警語，且可由參數重現）。

### 09. 樓層、戶型與停車試排（Yield & Parking） — *Phase 2*
- **觸發條件**：使用者選定 `06` 候選用途並確認 `07/08` 量體配置後。
- **輸入來源**：`07/08` 樓地板面積、Council DCP 最低停車位與住宅面積標準（或 Housing SEPP / [Apartment Design Guide (ADG, 公寓設計指南)](<../../../governance/property/docs/TECHNICAL_TERMS.md#adg-zh>) 標準）、使用者目標戶型配比。
- **核心欄位**：清楚拆分為四欄：(1) `User Target`（目標戶數/房型）、(2) `Planning Requirement`（法規車位/面積/開放空間要求）、(3) `Fitted Estimate`（實際可排入數與估計 NSA）、(4) `Unverified Items`（如地下室開挖可行性、轉彎半徑、無障礙電梯核）。
- **下載格式**：`09_Yield_Parking.xlsx`。
- **適用客群**：小型開發商。
- **失敗時替代結果**：DCP 停車條文尚未結構化之 LGA，於 `Planning Requirement` 欄顯示 `Unknown — Check Council DCP` 並允許使用者自填數值試排。
- **驗收方式**：AC-05（不得將未驗證之地下室車位視為已滿足）。

### 10. 工程成本概估（Cost Estimate） — *Phase 3*
- **觸發條件**：具備 `07/09` 面積數量、所在地區（Sydney Metro vs Regional NSW）、明確成本基準日（Cost Base Date）及授權單價來源或使用者輸入之可追溯假設。
- **輸入來源**：`07/09` 建築面積（GFA / Basement / External Works）、未來授權造價資料庫（如 Rawlinsons / Cordell 商業授權 — `[待採購]`）或使用者自填 AUD/m² 假設。
- **核心欄位**：分項造價（Demolition、Site Works、Construction、External/Landscaping、Contingency、Professional Fees、Council Contributions / Section 7.11-7.12 標記待查）、`unit`（AUD/m²）、`cost_base_date`、`source_type`（Licensed Index vs User Input）、`gst_treatment`。
- **下載格式**：`10_Cost_Estimate.xlsx`。
- **適用客群**：小型開發商、海外投資人。
- **失敗時替代結果**：無授權造價庫且使用者未輸入單價時，輸出帶公式結構但單價欄留白（待填）的試算表，不硬塞無來源單價。
- **驗收方式**：AC-05（每個單價均須標示來源、日期與幣別 AUD）。

### 11. 出售及出租市場比較（Market Evidence） — *Phase 3*
- **觸發條件**：取得合法商業授權之可比銷售/租賃資料（如未來對接 Cotality/CoreLogic、Domain、PropTrack API），或由使用者手動匯入可比物件清單後。
- **輸入來源**：商業授權市場資料源（**嚴禁直接商用 NSW Valuer General CC BY-NC-ND 4.0 免費資料**）或使用者自提供之清單。
- **核心欄位**：嚴格區分四類標籤：`Asking Price（開價）`、`Settled Sale（已成交價）`、`Rental Listing / Bond（租金）`、`Model Estimate（推估值）`；含成交/掛牌日期、距離、土地/室內面積、AUD/m² 基準與資料授權聲明。
- **下載格式**：`11_Market_Evidence.pdf`（附來源頁）。
- **適用客群**：準買家、小型開發商、海外投資人。
- **失敗時替代結果**：無商業授權資料時顯示 `Market Data Module Locked / User Input Required`，提供 CSV 範本供使用者自行貼上仲介可比清單進行整理。
- **驗收方式**：AC-05（未授權情況下絕不抓取侵權資料，亦不混淆開價與成交價）。

### 12. 投資試算（Financial Feasibility） — *Phase 3*
- **觸發條件**：使用者補入買價或持有成本、開發工期、融資條件（LVR/利率/費用）、收入（GRV 或租金）及退出/稅務假設後。
- **輸入來源**：`10 Cost Estimate`、`11 Market Evidence`（或使用者自填收入）、使用者財務輸入、NSW 印花稅/外籍附加稅公式模組（標記僅供參考，須會計師確認）。
- **核心欄位**：GRV、Total Development Cost (TDC)、Development Margin (MDC)、Residual Land Value (RLV)、簡易現金流與 3×3 敏感度分析表（造價 ±10% × 售價 ±10%）；所有欄位保留活公式、幣別 `AUD`、`as_of` 及 `assumptions` 附表。
- **下載格式**：`12_Feasibility.xlsx`。
- **適用客群**：小型開發商、海外投資人。
- **失敗時替代結果**：缺買價、售價或融資任一關鍵項時，僅計算可驗證的子總計，報酬率與 RLV 欄位顯示 `N/A — Missing Inputs`，**嚴禁編造報酬率**。
- **驗收方式**：AC-05, AC-06（缺融資/售價時不產出虛假 IRR；修改假設後即時重算）。

### 13. 多方案比較（Scenario Comparison） — *Phase 3*
- **觸發條件**：同一 `parcel_id` 下存在至少兩個可比方案（例如 Duplex vs Townhouses），且兩方案同步基準日、幣別（AUD）、GST 口徑與成本口徑。
- **輸入來源**：多個 `scenario_id` 之 `07`, `09`, `10`, `12` 輸出。
- **核心欄位**：並排比較表（方案名稱、審批路徑難度、GFA/戶數、預估工期、TDC、GRV、MDC、最大風險、**缺項差異提醒**），清楚標示哪一方案含有未確認假設。
- **下載格式**：`13_Scenarios.xlsx`。
- **適用客群**：小型開發商、海外投資人。
- **失敗時替代結果**：若僅有一個可用方案或兩方案口徑/日期不一致，阻止直接排名並提示需先對齊基準日與口徑。
- **驗收方式**：AC-06（切換母地塊或修改任一方案假設，比較表立即同步失效並標示需重跑）。

### 14. 綜合開發可行性報告與盡調清單（Comprehensive Feasibility Report & DD Checklist）
- **觸發條件**：**隨時可匯出階段版**（Stage 1 僅含 01–06 結果；Stage 2 含 01–09；Stage 3 含 01–13）。
- **輸入來源**：全部已完成且通過 Independent QA 之模組、來源註冊表、衝突紀錄、缺漏紀錄與專業轉介規則。
- **核心欄位**：報告封面（明確標示階段完成度如 `Stage 1 of 3 — Screening Only`）、`02 Snapshot` 置首、各已完成章節、完整風險與缺漏矩陣、**下一步盡調清單（文件名稱、取得方式、預估官費、專業人員、必問問題）**、法務免責聲明，以及獨立 `Sources.csv`。
- **下載格式**：`14_Feasibility_Report.pdf` + `Sources.csv`。
- **適用客群**：全客群。
- **失敗時替代結果**：若部分子模組失敗或被 QA 阻擋，報告仍可匯出安全段落，被阻擋段落以紅/黃框標註阻擋原因與待補證據。
- **驗收方式**：AC-01, AC-03, AC-05, AC-08（任何階段均可安全匯出且 `Sources.csv` 100% 覆蓋報告內所有法規引用）。
