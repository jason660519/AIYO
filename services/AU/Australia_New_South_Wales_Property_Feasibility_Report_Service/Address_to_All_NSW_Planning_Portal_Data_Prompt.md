# 指定地址下載 All NSW Planning Portal Data — Prompt

> 用法：把下面「=== 複製開始 ===」到「=== 複製結束 ===」整段貼給 AI，
> 只改最上面 5 個變數（地址 / Lot / 目標資料夾 / 用途 / 日期）。
> 如果 AI 有 Agent Skill 功能，優先用 Skill 版（見文末說明），不用每次貼全文。

---

=== 複製開始 ===

## 任務：下載指定地址在 NSW Planning Portal 的全部相關資料

### 變數（每次只改這裡）
- ADDRESS: `64 Union Road, Penrith NSW 2750`        ← 改成你的地址
- LOT_DP: `Lot P / DP152527`（不知道就寫「待查」）
- TARGET_FOLDER: `CASES_LOCAL_ONLY/Australia_New_South_Wales/Penrith_City_Council/64 Union Road/Basic information_Land /64 Union Road_All NSW Planning Portal Docs`
- PURPOSE: `評估 2 房 granny flat（secondary dwelling）長期出租`   ← 寫用途，AI 才知道要標記哪些文件真正適用
- DATE: `今天日期（Australia/Sydney）`

### 目標
到 NSW Planning Portal Spatial Viewer（https://www.planningportal.nsw.gov.au/spatialviewer/）
搜尋 ADDRESS，把該地塊所有面板列出的文件與數據全部下載到 TARGET_FOLDER，
最後在 TARGET_FOLDER 根目錄寫一份 `00_下載報告_<地址>_<日期>.md`。

### 必須抓齊的 6 個區塊（缺一不可，抓不到要寫明原因）
1. **Property Report**：點地塊卡片旁的「Generate property report」，下載 PDF（免費、免登入）。
   同時截圖保存 Spatial Viewer 畫面（地塊黃色高亮 + zoning 標籤）。
2. **Search Results（全部展開，含收合項）**：逐項記錄所有欄位，特別是
   Land Zoning（zone code + 名稱）、Lot Size（m² + [Local Environmental Plan (LEP, 地方環境計畫)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#lep-zh) clause）、Height of Buildings（m + clause）、
   Floor Space Ratio、Heritage、Land Application、Local Provisions、Special Provisions
   （[Building Sustainability Index (BASIX, 建築永續指標)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#basix-zh) Climate Zones class/label、Water Use %、Thermal Energy 等）、
   Tree Canopy %（各年份）、Local Aboriginal Land Council、Regional Plan Boundary。
   每一項的 Amendment / Commenced / Currency / Published 日期都要記。
3. **[State Environmental Planning Policy (SEPP, 州環境規劃政策)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#sepp-zh) Results**：每一部 SEPP 都要下載現行全文（in-force current 版），
   記錄 EPI 編號（epi-YYYY-NNNN）。不要用 as-made 舊版（例如 2021-12-02 的骨架版）。
4. **Development Control Plans ([Development Control Plan (DCP, 開發控制計畫)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#dcp-zh))**：面板列出的每一份都下載；
   另外查 Council 官網有沒有更新版（Portal 標籤常過時，例如寫 2016 但 Council 已有 2026 版），
   新舊版都存，檔名標明版本日期，報告裡註明哪份是現行版。
5. **Contribution Plans (LGA-Based)**：面板列出的每一份都下載，
   但報告必須逐份標記「可能適用 / 地理上不可能適用（其他 precinct）/ 需查邊界圖」。
   注意：LGA-Based 清單是全 LGA 的，不代表每一份都適用於這個地址。
6. **Housing and Productivity Contribution**：記錄 Component、Commenced Date，
   下載 Ministerial Order + Regions Map。

### 額外必查（跟用途相關的風險圖層）
- Layers > Hazard：**Flood Planning Map** 和 **Bush Fire Prone Land** 各開一次，
  記錄該地塊有沒有被 overlay 覆蓋、圖例分類。截圖存證。
- 明確註明：Spatial Viewer 圖層 ≠ Section 10.7 證書；淹水/山火最終以 s10.7(2)+(5) 為準，
  報告要提醒使用者訂證書（寫出 Council 費用/天數如果查得到）。
- 如果 PURPOSE 是 granny flat：額外核對 Housing SEPP secondary dwelling 條件
  （最小地塊、最大樓地板 60m² 等）與該地塊面積/zoning 是否符合，寫進報告「重點判讀」。

### 執行方式（省 token + 快的關鍵，照做）
1. **不要用瀏覽器一份一份點 PDF 下載**（慢、耗 token、容易點錯）。
   正確流程：先用瀏覽器/搜尋「收集 URL 清單」→ 寫成 manifest（JSON 或 Python list）
   → 用一支下載腳本批次下載 → 腳本自動驗證（HTTP 200、%PDF 檔頭、檔案大小、SHA256）
   → 輸出 `_download-results.json`。AI 只看結果摘要，不逐份讀 PDF 內容。
2. **平行化**：SEPP / DCP+Contribution / LEP+Maps 三組研究同時進行（subagent 或平行搜尋），
   不要串行等。
3. **URL 只能用工具輸出裡出現過的原文**，禁止自己拼湊/猜測 URL。
   猜的連結下載到 404 或錯文件，比沒下載更糟。
4. **Legislation 網站（legislation.nsw.gov.au）常擋自動下載（Cloudflare 403）**：
   先試 PDF 版 `…/view/whole/pdf/inforce/current/<epi-id>`，
   被擋就改用瀏覽器開 HTML 版存檔，或在該 SEPP 資料夾放一個 `.url`/`.md` 連結檔
   並在報告標記「全文連結（網站擋自動下載）」，不要假裝已下載。
5. **面板內容會變**：Spatial Viewer 有時先顯示舊清單、幾分鐘後才刷新成新清單
   （畫面會寫 "Fetching results..."）。等載入完成再抄清單；
   如果使用者提供的截圖清單跟即時清單不同，**兩份都下載**，報告裡列出差異，不要二選一。
6. **連結標題與實際檔案可能不符**（Portal 已知問題）：下載後用檔名/首頁標題核對，
   不符的在報告標記，不要用錯標題命名。
7. 大檔案（DCP、BASIX 地圖、Regional Plan 常 10–30MB）直接串流下載到硬碟，
   不要把內容讀進對話。報告只寫檔名、大小、來源 URL、適用性。

### 資料夾結構（固定，不要自創）
```
TARGET_FOLDER/
  00_下載報告_<地址>_<日期>.md        ← 最後寫，總報告
  00_Prompt-and-Skill/               ← 本 Prompt 檔副本
  01_Search-Results_and_LEP/         ← Property Report、截圖、LEP 地圖、BASIX 地圖、Regional Plan、BFPL 地圖
  02_SEPP/                           ← 每部 SEPP 全文或連結檔
  03_Development-Control-Plans/
  04_Contribution-Plans/
  05_Contribution-Plans_Portal-live-extra/   ← 即時清單多出來的（如果有）
  06_Housing-and-Productivity-Contribution/
  _download-results.json             ← 腳本驗證結果
```
檔名規則：`<文件正式名稱>_<版本或日期>.pdf`，空格換 `-`，現行版加 `_CURRENT`，
不適用/僅供參考的加註在報告，不要改檔名誤導。

### 報告格式（00_下載報告_*.md 必須包含）
1. 地塊基本資料：地址、Lot/DP、Council、地塊面積、zoning、查核日期時間。
2. 重點數據表：Zoning / Lot Size 標準 / Height / FSR / Heritage / BASIX class / Water % /
   Canopy % / LALC / Regional Plan / Flood 圖層結果 / Bushfire 圖層結果。
   ⚠️ 特別標記「標準 > 現況」的矛盾（例：Lot Size 標準 800m² 但地塊只有 656m²）。
3. 全部下載清單表：分類 | 檔名 | 大小 | 來源 URL | Portal 標題 | 適用性（適用/不適用/需查邊界）。
4. 沒抓到的清單：項目 | 原因（404 / 網站擋 / 無獨立 PDF / 已廢止）| 替代文件或下一步。
5. 清單差異說明：使用者截圖 vs 即時 Portal（如果有差異）。
6. 重點判讀（依 PURPOSE）：對這個用途真正關鍵的 3–5 件事 + 下一步建議
   （例：訂 s10.7、先不要付某筆評估費、哪份 DCP 章節要先看）。
7. 免責一句：本報告為公開資料彙整，不取代 s10.7 證書與專業規劃意見。

### 完成標準（全部打勾才算完成）
- [ ] TARGET_FOLDER 實際存在且檔案真的在裡面（列目錄驗證，不憑下載紀錄宣稱）
- [ ] 每份 PDF 驗證過檔頭 %PDF + 大小 > 10KB（或標記異常）
- [ ] 6 個區塊都有交代：下載了 / 連結檔 / 抓不到+原因
- [ ] 報告 md 已寫入 TARGET_FOLDER 根目錄
- [ ] 回覆使用者時只給：重點數據、檔案總數/總大小、沒抓到的、報告位置。不要貼整份報告。

=== 複製結束 ===

---

## 附錄 A：Prompt / Skill / Script 怎麼選？（給 Jason 的建議）

| 方式 | 適合 | 缺點 |
|---|---|---|
| **Prompt copy-paste（本檔）** | 換任何 AI 都能用（ChatGPT/Claude/Gemini/Muse）；偶爾用一次 | 每次貼全文耗 token；AI 每次重新理解，品質浮動 |
| **Agent Skill** | 在 Muse 裡常用：一句「下載 X 地址的 Portal 資料到 Y」就觸發，流程固定 | 只在支援 Skill 的環境有效；要維護 |
| **下載腳本（manifest-driven）** | 真正省 token 又快的部分：URL 清單一旦確定，下載+驗證全自動，零 token | 腳本不會自己找 URL；Portal 改版要更新清單邏輯 |

**結論：三者疊加最好。** Skill 當入口（記住流程與你的資料夾習慣）→
Prompt 當跨平台備份（本檔）→ Script 做苦工（批次下載驗證）。
我已經幫你把 Skill 建好：`~/workspace/custom-skills/nsw_planning_portal_download/`，
以後在 Muse 只要說地址 + 目標資料夾即可，不用再貼這份 Prompt。
去別的 AI 時，再貼本檔。

## 附錄 B：為什麼 Muse 這次動作這麼快？
1. **平行分工**：同時派出 3 個研究員（SEPP / DCP+Contribution / LEP+Maps）
   + 1 個瀏覽器去 Spatial Viewer 抄即時清單與產 Property Report，
   四條線同時跑，不是排隊。
2. **腳本批次下載**：URL 清單確定後用 Python 一次抓全部 PDF 並驗證，
   而不是在瀏覽器裡點 40 次下載（那是最慢又最耗 token 的做法）。
3. **記憶與脈絡**：已經知道你的 Mac Google Drive 路徑、granny flat 用途、
   地塊 656m²/R4、山火問題，所以不用重新問、不用重新查背景。
4. **直接寫入你的 Mac**：檔案先在雲端暫存驗證，再批次傳到你指定的
   Google Drive 資料夾，不用你手動搬。
5. 誠實說：瓶頸不在 AI 思考，在**下載頻寬與網站擋爬**（legislation.nsw.gov.au
   擋自動下載、部分 Portal 連結 404 或標題不符）。這些在報告裡都會標記，不會假裝成功。

## 附錄 C：已知地雷（2026-12-14 實測，64 Union Road）
- Portal DCP 標籤停在 2016，Council 官網已有 Volume 1（2026-02）與 Amendment 18 版。
- Contribution Plans 是 LGA 全清單：Glenmore Park / St Marys / Orchard Hills /
  Aerotropolis 等 precinct 計畫地理上不可能適用於 Penrith 市中心地址，下載了也不要誤用。
- Greater Sydney Region Plan 已於 2026-08-13 被 The Sydney Plan 取代，
  但 Spatial Viewer 圖層仍顯示 "Greater Sydney"。
- SEPP 全文在 legislation.nsw.gov.au，自動下載常被 Cloudflare 擋（403）。
- Spatial Viewer 面板會先顯示舊清單再刷新；截圖清單與即時清單不同時，兩份都抓。
- Lot Size Map 標準（800m²）可能大於地塊本身（656m²）——這是 subdivision 標準，
  不等於不能蓋 granny flat，但報告必須標記並依 Housing SEPP 再判讀。

## 附錄 D：官方 API 與費用（2026-12-14 查證）
爬蟲容易被擋是真的：legislation.nsw.gov.au 有 Cloudflare bot 防護（自動下載回 403）、
Portal 部分文件連結已失效（404）、面板清單會先顯示舊版再刷新。合法且穩定的路分三條：

1. **空間數據（zoning/限高/lot size/FSR/heritage/flood 等圖層）→ 用 Open Data API，免費。**
   NSW Planning Portal Open Data（CKAN 目錄）提供 EPI datasets，
   格式含 ArcGIS REST Service / WMS / WFS / JSON，授權 CC BY（需標註來源）。
   用座標查詢回 JSON/GeoJSON，不用爬 Spatial Viewer 畫面。
   Shapefile 數據包：聯絡 data.broker@environment.nsw.gov.au。
2. **申請流程（DA/[Complying development certificate (CDC, 合規開發證書)](../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#cdc-zh)/證書）→ ePlanning APIs，不是給一般開發者抓文件的。**
   對象是 Council、私人 certifier、州政府機關與其軟體廠商；
   subscription key 需 email 申請（ePlanningAPI@planning.nsw.gov.au，附組織名稱與聯絡人），
   throttling 150 calls/60 秒。官方未公布 API call 單價；
   Portal 收的是「申請服務費」（FY26/27 多數申請 $47、BASIX 證書 $5、證書註冊 $6/張），
   那是申請人付的規費，不是 API 費用。
3. **文件 PDF（DCP/Contribution Plans/SEPP 全文）→ 沒有開發者 API。**
   公開 PDF 低頻直接下載沒問題，但要控制速率、尊重網站條款；
   SEPP/LEP 全文在 legislation.nsw.gov.au，該站提供 XML bulk export，
   自動下載被擋時改用瀏覽器或連結檔，不要繞過 bot 防護硬闖。
4. **地址/地籍 API（NSW Point）→ 僅限 NSW 政府機關**，cost-recovery 報價制，
   機關有 90 天免費試用；私人開發者一般申請不到。
5. **API.NSW** 有免費額度（standard APIs 2,500 calls/月），但目錄是
   licensing/transport/fuel 等，沒有 planning 文件。

結論：個人/小團隊做地址查詢工具，最佳組合 =
Open Data ArcGIS 查詢（免費、合法、結構化）+ 公開 PDF manifest 下載（低頻+快取）
+ s10.7 證書作權威確認。若要做商業產品，先 email ePlanningAPI 團隊與 data broker
確認授權與用量，再決定是否需要正式 subscription。
