# 3D 互動網站建置流程（Existing Site Model → /3d）

本文件記錄 `http://127.0.0.1:8765/3d` 怎麼畫出來：用了哪些工具、第三方軟體與 GitHub repo，每個階段讀哪些檔案、在哪裡運算、怎麼驗收。網頁版在 `/3d/pipeline`，會即時讀取 `/api/site-model` 的數值。

案例：64 Union Road, Penrith NSW 2750（Lot P DP152527）。路徑相對於 `local_workspace/AU_NSW_2750_64_Union_Rd_Penrith/`。

## 核心原則：先定位，再畫圖

依 `02_Site_Intelligence/local_pointcloud_analysis/Neighbour_Lots_and_Blender_Plan.md`（M0–M5）與 `docs/03_architecture/system_architecture.md`（L1 點雲分析 → 凍結參數）：

1. 先把地界放到地圖座標（M2 尺度與方向，含獨立檢核）。
2. 再用點雲定位重要標的物：地面、鄰房屋頂、樹、電桿（`04_Poles` 依桿腳、`05_Trees` 依樹幹）。
3. 最後才疊上設計量體、停車與日照。

先前版本跳過第 1、2 步：WebODM 網格用外框中心置中，因此整片偏移約 16.8 m；北向只用 −18° 估值。

## 階段總覽

| 階段 | 做什麼 | 讀取的檔案 | 工具 | 運算位置 | 產出 |
|---|---|---|---|---|---|
| G0 航拍重建（歷史） | 94 + 146 張 2018-09-19 空拍重建成點雲、網格、正射圖 | `01_User_Input/02_Survey_and_PointCloud/` 原始照片 | WebODM 3.5.5（ODM、OpenSfM、PDAL 2.4.3、Entwine） | 2025-05-06 本地工作站：AMD Threadripper 1950X、32 執行緒、31.29 GB、WSL2，17 分 21 秒 | `odm_georeferenced_model.laz`、`odm_orthophoto.tif`、`odm_textured_model_geo.glb`、`dsm.tif` |
| M2 座標對齊 | DP 地界 4 角對正射圖上的圍籬角，最小平方剛體擬合（只旋轉＋平移，不縮放），加上 UTM 子午線收斂角 | `odm_orthophoto.tif`（GeoTIFF 標籤）、`existing_site_model/site_control_points.json` | `aiyo_all_countries_shared.georeference`（純標準函式庫） | 本機 Mac，<1 秒 | 真北偏角、地界中心 UTM／WGS84、殘差 |
| 標的物萃取 | 地面模型 → 離地高度 → 顏色分植被／建物 → 連通區；電桿用垂直點連續性 | 兩套 `odm_georeferenced_model.laz` | laspy＋lazrs、NumPy、SciPy | 本機 Mac，約 10 秒 | 電桿、樹、鄰房屋頂框與屋簷／屋脊高 |
| 鄰房量體 | 在地界座標重取 0.25 m 高度網格：主體（高於門檻）→ 屋簷＝主體邊緣中位數、屋脊＝98 百分位、屋脊走向與位置取剖面、寄棟斜脊沿屋脊線量；主體外的低屋頂依東西南北分成陽台列或門廊 | 點雲快取的屋頂高度網格、`site_control_points.json` 的 `massing` 設定（門檻、屋頂型式、層數、戶數、牆色） | `roofs.py`（純 Python） | 本機 Mac | 66／60 號的牆、窗、屋頂、分戶線、陽台與門廊 |
| 獨立檢核 | 第二套航拍（02_Site_146）以離地高度相關性對到主資料 | 02_Site_146 LAZ | 同上 | 本機 Mac | 兩套資料平移量、地面高差 |
| 底圖與 QA | 正射圖裁成 120 × 120 m、0.1 m/px JPEG；畫 QA 疊圖 | `odm_orthophoto.tif` | tifffile、imagecodecs、Pillow | 本機 Mac | `orthophoto_site_tile.jpg`、`qa_existing_site_overlay.png` |
| 合約輸出 | 寫出並以 JSON Schema 驗證 | 以上結果 | jsonschema | 本機 Mac | `existing_site_model/existing_site_model.json` |
| 設計疊合 | CAD service 讀合約，與設計參數、停車、日照合成 `/api/model3d`；檢查電桿與車道衝突 | `existing_site_model.json`、`03_Development_Options/Option_G9_Apartment/01_Parameters/design_parameters.json`、`drawing_profile.json`、`site_geometry_pointcloud.json` | `aiyo_au_nsw_cad_drawing.model3d`、Python `http.server` | 本機 Mac | `/api/model3d`、`/api/site-model`、`/api/assets/ortho.jpg`、`/api/assets/webodm.glb` |
| 瀏覽器繪製 | Three.js 建立場景、日照陰影、EV 動畫；Draco 解碼 WebODM 網格 | API 回傳 | three@0.187.0（GLTFLoader、DRACOLoader、OrbitControls、GLTFExporter） | 使用者電腦 Chrome（WebGL＋WASM） | `/3d` 互動畫面 |
| 驗收 | pytest 回歸測試；Chrome 實測各視角與 console | 程式碼 | pytest、Chrome | 本機 Mac | 測試結果、截圖 |

## 座標系

- 地圖：WGS84 / UTM 56S（EPSG:32756），來自 WebODM 無人機 GPS，沒有地面控制點。NSW 地籍用 GDA94／GDA2020 MGA56，混用前必須做正式基準轉換，不能只改標籤。
- 地界局部座標：原點為 Union Road 臨街、60 號側的地界角；x 往 66 號（西）、y 往後院（南）。與 `design_parameters.json` 相同。
- 3D 世界：+X 真東、−Z 真北、+Y 上；原點為地界外框中心。建築群組繞 +Y 旋轉「真北偏角」；正射圖與 WebODM 屬網格座標，再額外旋轉 −收斂角。
- 高程：WebODM 是橢球高，不是 AHD。兩套航拍的地面差 1.65 m，模型只用相對高度。

## 本案目前數值（2026-12-20 建置）

| 項目 | 數值 |
|---|---|
| 網格旋轉 | −17.178° |
| 子午線收斂角 | +1.284° |
| 真北偏角（3D、2D、日照共用） | −18.462° |
| 控制點 RMS／最大殘差 | 0.267 m／0.367 m |
| 第二套航拍平移 | 1.52 m（E −1.50、N −0.25），地面高差 1.65 m |
| 電桿 | 5 支（POLE01 在車道中心線 0.26 m 內，地界外 3.2 m） |
| 推估電線 | 2 跨（POLE02→POLE01→POLE05，33 m、41 m） |
| 樹 | 39 棵（36 棵保留；64 號地界內 3 棵隨改建移除） |
| 66 號量體 | 主屋頂外緣 16.75 × 23.0 m，寄棟、屋簷 9.9 m、屋脊 12.9 m、坡度約 20°，前後斜脊 6.5／5.5 m；四周陽台列頂約 7.2 m；牆色 66 clinker `#7b5040` |
| 60 號量體 | 主屋頂外緣 13.0 × 28.5 m，雙坡（屋脊南北向）、屋簷 5.5 m、屋脊 7.5 m，5 戶均分；西側 3 座門廊約 2.8 m；牆色 60 biscuit `#af9077` |

## 程式位置

| 角色 | 路徑 |
|---|---|
| 通用地理對位（UTM 反算、收斂角、剛體擬合、GeoTIFF 讀取、合約 schema） | `packages/All_Countries_Shared/src/aiyo_all_countries_shared/georeference/` |
| Existing Site Model Service | `services/AU/Australia_New_South_Wales_Existing_Site_Model_Service/src/aiyo_au_nsw_existing_site_model/` |
| 3D payload 與合約讀取 | `services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/src/aiyo_au_nsw_cad_drawing/model3d.py` |
| HTTP server 與路由 | `.../aiyo_au_nsw_cad_drawing/catalog.py` |
| 前端 | `apps/sheet_catalog/public/viewer3d.js`、`existing_site.js`、`parking.js`、`pipeline.html` |

兩個 service 不互相 import（`test_import_boundaries.py` 強制），只透過 `existing_site_model.json` 合約交換資料。

## 重跑指令

```sh
# 1. 現況基地模型（需要 pointcloud、ortho 兩個 optional extra）
uv run --package aiyo-au-nsw-existing-site-model --extra pointcloud --extra ortho \
  aiyo-site-model build local_workspace/AU_NSW_2750_64_Union_Rd_Penrith

# 只改控制點時可沿用點雲快取與底圖
uv run --package aiyo-au-nsw-existing-site-model aiyo-site-model build <study> --no-pointcloud --no-ortho

# 2. 啟動 2D／3D 網站
uv run --all-packages aiyo-draw serve --port 8765 --study local_workspace/AU_NSW_2750_64_Union_Rd_Penrith
```

## 第三方軟體與 GitHub repo

| 用途 | 軟體 | Repo |
|---|---|---|
| 航拍重建 | WebODM 3.5.5、ODM | github.com/OpenDroneMap/WebODM、github.com/OpenDroneMap/ODM |
| 點雲統計、EPT | PDAL 2.4.3、Entwine | github.com/PDAL/PDAL、github.com/connormanning/entwine |
| 2019 照片稀疏對位測試（M1） | PyCOLMAP 4.1.1 | github.com/colmap/colmap |
| 現況草模 R01／R02 | Blender 5.3.0 | projects.blender.org/blender/blender |
| LAZ 解碼 | laspy 2.7.0、lazrs 0.8.2 | github.com/laspy/laspy、github.com/laz-rs/laz-rs |
| 數值運算 | NumPy、SciPy | github.com/numpy/numpy、github.com/scipy/scipy |
| GeoTIFF 讀取 | tifffile、imagecodecs | github.com/cgohlke/tifffile、github.com/cgohlke/imagecodecs |
| 影像輸出 | Pillow 11.3.0 | github.com/python-pillow/Pillow |
| 合約驗證 | jsonschema 4.26.0 | github.com/python-jsonschema/jsonschema |
| 3D 繪製 | three.js 0.187.0 | github.com/mrdoob/three.js |
| 網格壓縮解碼 | Draco（three.js 內附 WASM decoder） | github.com/google/draco |
| 套件與環境 | uv 0.13.7 | github.com/astral-sh/uv |
| 測試 | pytest 8.4.2 | github.com/pytest-dev/pytest |

執行期間沒有呼叫外部 CDN、地圖 API 或雲端運算；所有檔案由本機 server 提供。

## 雲端 AI 與本地算力分工

| 工作 | 誰做 | 說明 |
|---|---|---|
| 需求討論、流程規劃、寫程式與測試 | 雲端 LLM 程式助理（Antigravity、OpenAI Codex、Claude Code，依對話紀錄先後接手） | 只產生程式與文件，不直接畫幾何 |
| 航拍重建 | 歷史本地工作站（WSL2） | WebODM 紀錄可查 |
| 座標擬合、點雲萃取、正射裁切 | 本機 Mac（Python） | 本次建置約 10 秒 |
| 3D 場景、陰影、Draco 解碼、EV 動畫 | 使用者瀏覽器（WebGL、WASM） | 每次開頁面時在本機執行 |

## 尚未解決（HOLD）

- 沒有地面控制點：絕對位置帶有無人機 GPS 誤差。送 DA 前需註冊測量師放樣。
- 高程不是 AHD，不能引用 RL。
- 地界角是從 2018 正射圖數位化，邊界敏感決策前要用 NSW 地籍（MGA56）複核。
- 攝影測量不會重建電線；電線只依電桿排列推估，導線數、高度、垂度未測。
- POLE01 落在車道正前方人行道：車道入口需電力公司（Endeavour Energy）遷桿，或調整車道位置。
- 鄰房牆色取自 R03 街景色票，不是點雲量測；屋頂色為點雲中位數。牆線由屋頂外緣內縮 0.45 m 推定，窗戶為示意。60 號分戶線為均分推估。
- 屋頂分析的主體門檻（66 號 9.0 m、60 號 4.5 m）由人工依剖面設定，記錄在 `site_control_points.json`。
