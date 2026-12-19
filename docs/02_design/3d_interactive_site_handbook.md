# 3D 建築互動網站建置手冊（通用版）

給所有工程師與 AI 助理照著做的流程。適用於任何基地；個案的數值、門檻與決策寫在該案資料夾的建置報告，例如 64 Union Rd 的 `local_workspace/AU_NSW_2750_64_Union_Rd_Penrith/02_Site_Intelligence/existing_site_model/3D_Build_Report_64_Union_R01.md`。

開工前必讀：

- [`3d_pitfalls_register.md`](../04_quality/3d_pitfalls_register.md)：已經踩過的坑與對應的防呆測試。
- `.agents/skills/site-3d-modelling/SKILL.md`：AI 助理的強制步驟。

## 核心原則

1. **先定位，再畫圖。** 地界先放到地圖座標，再用點雲定位地面、鄰房、樹、電桿，最後才疊設計量體。
2. **現況一次建好，所有方案共用。** 道路、電桿、樹、鄰房只在基地現況模型建一次，各開發方案只換 64 號地上的建築。
3. **鄰房依地號各自一份檔。** 方案宣告要用哪些鄰房；合建時宣告 `amalgamate`，該鄰房改為拆除、地界合併。
4. **幾何衝突由本機程式計算。** AI 視覺只負責找候選物與複核，找到的物件一律回到程式量距離。
5. **沒有防呆測試的坑不算解決。**

## 階段總覽

```mermaid
flowchart TD
    A["S0 取得現況資料<br/>A 公開 LiDAR + 航照 / B 手機環拍 / C 無人機"] --> B["S1 座標對齊<br/>控制點剛體擬合 + 子午線收斂角"]
    B --> B2["S1b 地號與地界查核<br/>NSW 地籍 API：每塊地的 lot_id 與地界"]
    B2 --> C["S2 點雲標的物<br/>地面、鄰房屋頂、樹、電桿、路緣"]
    C --> D["S3 鄰房量體<br/>依地號各存一份：屋簷、屋脊、坡度、陽台"]
    D --> E["S4 現況合約<br/>existing_site_model.json + schema 驗證"]
    E --> F["S5 開發方案<br/>option.json：參數檔、用哪些鄰房、是否合建"]
    F --> G["S6 設計疊合與衝突檢查<br/>車道、停車、退縮、高度、日照"]
    G -->|FAIL| F
    G --> H["S7 方案網頁<br/>3D 互動頁 + 現金流報告"]
    H --> I["S8 驗收<br/>pytest + aiyo-site-model check + Chrome 巡檢"]
    I -->|有問題| G
```

| 階段 | 輸入 | 輸出 | 工具 | 防呆 |
|---|---|---|---|---|
| S0 現況資料 | 地址；選配手機照片或空拍 | 點雲 LAZ、正射圖 GeoTIFF、網格 GLB | 見下方「資料來源分級」 | 資料來源與 CRS 寫進合約 |
| S1 座標對齊 | 正射圖、地籍地界角、`site_control_points.json` | 真北偏角、地界中心 UTM／WGS84、殘差 | `aiyo_all_countries_shared.georeference` | 收斂角與剛體擬合測試 |
| S1b 地號查核 | 基地中心與鄰房位置，或已知 `lot_id` | 每塊地的 `lot_id`、地籍地界、與正射圖地界的位置差和形狀差 | `georeference.cadastre`（NSW Spatial Services） | 地號查不到時產生 HOLD 並附查詢網址，不問使用者 |
| S2 標的物 | LAZ | 電桿、樹、鄰房屋頂框、路緣 | laspy、NumPy、SciPy | 萃取演算法測試 |
| S3 鄰房量體 | 屋頂高度網格、各鄰房的 `massing` 設定、地籍地界 | `neighbours/<代號>_<街名>.json`（含 `lot_id`、地界、建物） | `roofs.py`、依地界裁切 | 屋頂分析、跨地界裁切測試 |
| S4 現況合約 | S1–S3 | `existing_site_model.json` | jsonschema | 合約 schema 驗證 |
| S5 方案 | `design_parameters.json`、`option.json` | 方案 payload | CAD Drawing Service | 地界必須和現況合約一致，否則報錯 |
| S6 衝突檢查 | 現況合約 + 方案 payload | PASS／FAIL 清單，3D 圖上標紅 | CAD Drawing Service | 見下方「衝突檢查清單」 |
| S7 方案網頁 | 方案 payload、現金流 Excel | `05_Web/` 下的 3D 頁與報告頁 | three.js、匯出指令 | 靜態資源存在測試 |
| S8 驗收 | 全部 | 測試結果、截圖 | pytest、Chrome | console 錯誤為 0，鏡頭不在建築或樹裡 |

## 座標系

- **地圖**：依資料來源而定。WebODM 無人機成果是 WGS84 / UTM（澳洲東岸多為 56S，EPSG:32756）；NSW 地籍是 GDA94／GDA2020 MGA（EPSG:28356／7856）。混用前必須做正式基準轉換，不能只改標籤。
- **地界局部座標**：`x` 沿臨街面從 `x0` 地界起算，`y` 從臨街面往後院。**每個軸指向哪個方位是個案事實**，寫在 `compass.x0_side`／`compass.xmax_side` 與 `design_parameters.json` 的 `site.origin`。不得預設 `x` 向東。
- **3D 世界**：+X 真東、−Z 真北、+Y 上，原點為地界外框中心。建築群組繞 +Y 旋轉真北偏角；正射圖與網格屬於網格座標，再額外旋轉負的收斂角。
- **高程**：無人機成果是橢球高，不是 AHD。送審前要由註冊測量師提供 AHD 高程。

## 事實從哪裡來

公開資料一律自己查，不問使用者：地號、地界（NSW Spatial Services 地籍 API；人工查詢 https://www.planningportal.nsw.gov.au/spatialviewer/#/find-a-property/address）、分區、FSR、限高、文資、淹水。查之前先搜尋案子資料夾，前人可能已經整理過。只有決策與私人資訊（預算、業主意向、選哪個方案）才問使用者。

## 資料來源分級（S0）

原則：使用者只要輸入地址，越簡單越快越好。

| 等級 | 使用者提供 | 來源 | 適合 | 限制 |
|---|---|---|---|---|
| A | 地址 | NSW Spatial Services 公開空載 LiDAR（ELVIS 下載）、NSW 航照、NSW 地籍 | 地面高程、電桿、樹、鄰房量體與屋頂；概念設計 | 點密度較低、年份可能較舊；無立面細節 |
| B | 地址 + 手機繞基地拍的照片 | 自建 WebODM（雲端或本機 Docker） | 補立面、圍牆、車道開口細節 | 需要現場拍攝；屋頂較難重建 |
| C | 無人機空拍 | WebODM | 最高精度，可做正射圖與完整網格 | 需要設備與飛行許可 |

注意：Google 街景與 Google 3D 地圖的使用條款不允許拿來做 3D 重建或匯出模型，不可當作重建資料來源。可以給人或 AI 視覺看一眼找物件，找到後仍要回到 A／B／C 的資料量距離。

等級 A 的準確度待驗證：先用已有無人機資料的基地比對公開 LiDAR，量化誤差後再開放給使用者。

## 衝突檢查清單（S6）

一律由本機程式依幾何計算。規則數值以 Council DCP、AS 2890.1、電力公司與 Sydney Water 原文為準；尚未查證的數值在程式中標為 HOLD，不能直接判 PASS。

| 類別 | 項目 |
|---|---|
| 車道與人行道 | 電桿、行道樹與樹根保護區、雨水井、消防栓、路燈、鄰居既有車道開口、視距三角形、車道坡度與轉彎半徑、車梯排隊空間 |
| 地界 | 退縮距離；牆面與屋簷越界；車道侵入鄰地 |
| 量體 | 高度限制、FSR、ADG 建築間距、高度平面 |
| 日照 | 冬至 9am–3pm 本案住戶日照；對鄰房的遮蔭 |
| 地下 | 地役權、污水幹管退縮、淹水等級、開挖與鄰房基礎 |
| 停車與結構 | 車位與柱子、車梯碰撞；車道淨高 |

FAIL 必須同時出現在：方案首頁狀態、3D 圖上的紅色標示、HOLD 清單。只出現在 HOLD 清單不算回報（見踩坑紀錄 P07）。

## 開發方案資料夾

```
03_Development_Options/Option_<名稱>/
  option.json          參數檔位置、context 鄰房、amalgamate、現金流檔案
  ...                  既有的 CADs、Design_Logs、Financial 等
  05_Web/
    index.html         方案摘要、法規與衝突檢查、HOLD
    3d.html            3D 互動頁（共用同一份 viewer 程式）
    cashflow.html      現金流報告（讀該方案的 Feasibility Excel）
```

鄰房檔放在 `02_Site_Intelligence/existing_site_model/neighbours/<地號>.json`，所有方案共用。

## 雲端 AI 與本機算力分工

| 工作 | 誰做 |
|---|---|
| 需求討論、流程規劃、寫程式與測試 | 雲端 LLM 程式助理；只產生程式與文件，不直接畫幾何 |
| 航拍重建 | 本機或雲端 WebODM |
| 座標擬合、點雲萃取、衝突檢查 | 本機 Python |
| 3D 場景、陰影、Draco 解碼 | 使用者瀏覽器（WebGL、WASM） |

## 程式位置

| 角色 | 路徑 |
|---|---|
| 通用地理對位與合約 schema | `packages/All_Countries_Shared/src/aiyo_all_countries_shared/georeference/` |
| 現況基地模型 | `services/AU/Australia_New_South_Wales_Existing_Site_Model_Service/` |
| 3D payload、衝突檢查、HTTP server | `services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/src/aiyo_au_nsw_cad_drawing/` |
| 前端 | `apps/sheet_catalog/public/` |

兩個 service 不互相 import（`test_import_boundaries.py` 強制），只透過 `existing_site_model.json` 交換資料。

## 指令

```sh
# 現況基地模型
uv run --package aiyo-au-nsw-existing-site-model --extra pointcloud --extra ortho \
  aiyo-site-model build <study>

# 啟動 2D／3D 網站
uv run --all-packages aiyo-draw serve --port 8765 --study <study>
```

## 第三方軟體

| 用途 | 軟體 | Repo |
|---|---|---|
| 航拍重建 | WebODM、ODM | github.com/OpenDroneMap/WebODM、github.com/OpenDroneMap/ODM |
| 點雲工具 | PDAL、Entwine | github.com/PDAL/PDAL、github.com/connormanning/entwine |
| LAZ 解碼 | laspy、lazrs | github.com/laspy/laspy、github.com/laz-rs/laz-rs |
| 數值運算 | NumPy、SciPy | github.com/numpy/numpy、github.com/scipy/scipy |
| GeoTIFF | tifffile、imagecodecs | github.com/cgohlke/tifffile |
| 影像 | Pillow | github.com/python-pillow/Pillow |
| 合約驗證 | jsonschema | github.com/python-jsonschema/jsonschema |
| 3D 繪製 | three.js、Draco | github.com/mrdoob/three.js、github.com/google/draco |
| 環境與測試 | uv、pytest | github.com/astral-sh/uv、github.com/pytest-dev/pytest |
