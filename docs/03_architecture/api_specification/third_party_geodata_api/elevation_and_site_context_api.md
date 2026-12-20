---
doc_type: api_specification
category: external_geodata_api
version: "1.0"
updated_at: "2026-12-17"
related_standard: "https://github.com/jason660519/aiyo-engine/blob/main/CONTRIBUTING.md#third-party-integration-standard-ports--adapters"
---

# 外部圖資與高程串接接口規格（Elevation & Site Context API）

本文件依據 [CONTRIBUTING.md 第三方串接標準（Ports & Adapters）](https://github.com/jason660519/aiyo-engine/blob/main/CONTRIBUTING.md#third-party-integration-standard-ports--adapters) 定義 AIYO 跨國通用的基地環境與高程 Port 契約（`ElevationPort` / `SiteContextPort`），以及 AU-NSW 與全球備援的實際資料源 Adapter 規格。

---

## 1. 通用 Port 契約（放 `packages/All_Countries_Shared`）

實作落點：`packages/All_Countries_Shared/src/aiyo_all_countries_shared/site_context/`（已實作：`domain.py`、`contract.py`、`use_case.py`、`doubles.py`、`verify.py` 與 `schemas/`）

### 1.1 ElevationPort 輸入契約（`ElevationRequest`）

```json
{
  "contract_version": "1.0.0",
  "request_id": "req-64-union-road-001",
  "center_wgs84": { "lat": -33.7524, "lon": 150.6901 },
  "radius_m": 150,
  "target_crs": "EPSG:28356",
  "local_origin_mode": "parcel_sw_corner",
  "contour_interval_m": 0.25,
  "required_stage": "G2"
}
```

### 1.2 ElevationPort 輸出契約（`ElevationResult`）

```json
{
  "contract_version": "1.0.0",
  "request_id": "req-64-union-road-001",
  "status": "ok",
  "surface_type": "DTM",
  "elevation_tier": "tier_2_gov_lidar",
  "units": "m",
  "datum": "AHD",
  "grid_resolution_m": 1.0,
  "stats": {
    "min_elevation_m": 27.42,
    "max_elevation_m": 29.18,
    "mean_slope_pct": 1.4
  },
  "artifacts": [
    { "kind": "dem_geotiff", "path": "elevation_dtm.tif" },
    { "kind": "contours_geojson", "path": "contours_0.25m.geojson" }
  ],
  "provenance": {
    "source_id": "au-dea-stac-dem-2m",
    "retrieved_at": "2026-12-17T06:00:00Z",
    "vertical_accuracy_m": 0.25,
    "license": "CC BY 4.0",
    "allowed_stages": ["G0", "G1", "G2", "G3", "G4"]
  },
  "error": null
}
```

> **規則**：
> - `surface_type` 必須明確區分 `"DTM"`（裸地）或 `"DSM"`（含地上物）；不可混用。
> - 若該階段要求高精度（如 `G5` / CC 施工），只有 `tier_1_registered_survey` 允許通過，其餘等級須回傳警告或阻擋放行。

---

## 2. 高程資料源降級順序（Elevation Waterfall）

| 優先序 | Tier 代碼 | 資料來源類型 | 典型垂直誤差 | 適用階段 |
|---:|---|---|---:|---|
| 1 | `tier_1_registered_survey` | 使用者上傳註冊測量師 Survey（DWG / DXF / LandXML / CSV） | `±0.01 – 0.02 m` | G0 – G5（含 CC 施工） |
| 2 | `tier_2_gov_lidar` | 政府空載 LiDAR 裸地 DTM（1m / 2m） | `±0.15 – 0.30 m` | G0 – G4（可行性與 DA 概念） |
| 3 | `tier_3_calibrated_drone` | 經路緣/控制點校正之空拍點雲濾波 DTM（WebODM + PDAL） | `±0.30 – 0.50 m` | G0 – G3（概念與量體檢核） |
| 4 | `tier_4_regional_dem` | 州/國家級 5m DEM 或 2m 等高線向量 | `±0.50 – 1.00 m` | G0 – G2（篩選與初估） |
| 5 | `tier_5_global_dem` | 全球 30m 衛星 DEM（Copernicus GLO-30） | `±2.00 – 5.00 m` | G0 – G1（僅作平地/山坡地初判） |

---

## 3. AU-NSW 資料源 Adapter 端點清單

實作落點：`packages/Australia_New_South_Wales_Shared/src/aiyo_au_nsw_shared/functions/`

### 3.1 高程資料源

| Adapter 名稱 | 協議 / 端點 | 解析度與類型 | 認證與授權 | 備註 |
|---|---|---|---|---|
| `NswDeaStacDemAdapter` | Digital Earth Australia STAC API<br/>`https://explorer.dea.ga.gov.au/stac/`（collections: `dem_2m`, `dem_5m`） | 2m / 5m 裸地 DTM（COG GeoTIFF） | 免 Key / CC BY 4.0 | **全自動主路徑**：透過 `pystac_client` + `rasterio` 依 `bbox` 串流裁切 |
| `NswSpatialContoursAdapter` | NSW Spatial Collaboration Portal ArcGIS REST<br/>`https://portal.spatial.nsw.gov.au/server/rest/services/NSW_Elevation_and_Depth_Theme/FeatureServer` | 層 `0`: SpotHeight<br/>層 `1`: RelativeHeight<br/>層 `2`: Contour（2m 等高線） | 免 Key / CC BY 4.0 | 即時 REST 查 GeoJSON，補齊向量高程點 |
| `NswSix5mElevationAdapter` | SIX Maps ArcGIS `ImageServer`<br/>`https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_5M_Elevation/ImageServer` | 5m DEM（`/identify` 單點、`/exportImage` 柵格） | 免 Key / CC BY 3.0 AU | 備援用即時單點/小區域查詢 |
| `LocalElvisGeotiffAdapter` | 本地檔案輸入（來自 Geoscience Australia ELVIS `elevation.fsdf.org.au`） | 1m LiDAR 裸地 DTM（GeoTIFF） | 人工/批次下載 / CC BY 4.0 | ELVIS 無公開即時裁切 REST API；下載後丟進 `input/uploads/` 由同介面讀取 |

### 3.2 基地周邊環境資料源（Site Context：地籍、鄰房、道路、樹木）

| 圖層 | 建議自動資料源 | 授權 | 注意事項 |
|---|---|---|---|
| **地籍邊界（Parcels）** | NSW Spatial Services `NSW_Land_Parcel_Property_Theme` FeatureServer | CC BY 4.0 | 含正式 Lot/DP（如 `P//DP152527`），可直接取代人工手估邊界 |
| **周邊 3D 建物（Context Massing）** | Overture Maps Foundation（Buildings） | ODbL | 屬 LOD1 平頂量體，大量建物預設 `height = 6.0 m`，關鍵鄰房需支援 `neighbour_overrides.json` 覆寫 |
| **道路（Roads）** | Geoscience Australia National Roads / NSW Transport Theme | CC BY 4.0 | 供 2D 基地配置圖標註路名與寬度 |
| **樹冠（Trees）** | Meta & WRI Global Canopy Height / Overture Base | CC BY 4.0 / ODbL | 供街景與日照背景參考 |

> **禁止事項**：
> - 不得將 **Google Maps Elevation API** 作為基地建模資料源（解析度過粗且條款禁止離線建模快取）。
> - 不得將 **TopoExport** 網頁下載寫死為產品必要依賴；TopoExport 匯出的 `.geojson` 僅能透過通用 `LocalGeoJsonContextAdapter` 作為選用輸入。

---

## 4. 未來擴充（TW / US / UK）

其他國家只需在對應地區 Shared 套件實作同一個 `ElevationPort`：
- **台灣（`Taiwan_Taipei_City_Shared`）**：內政部 20m DEM / 國土測繪中心高精度數值地形資料。
- **美國**：USGS 3DEP 1m LiDAR（STAC / AWS S3）。
- **英國**：DEFRA 1m LiDAR Composite DTM。
- **全球保底**：Copernicus DEM GLO-30（AWS Open Data S3，免 Key）。
