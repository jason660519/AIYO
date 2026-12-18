---
doc_type: terminology_note
region: AU-NSW
topic: surveying_and_elevation
version: "1.0"
updated_at: "2026-12-17"
---

# 澳洲測量與高程專業詞彙（DSM / DTM / DEM / AHD / NGL）

> **定義以註冊檔為準** — 本檔是主題筆記。權威詞彙定義在 [`AU_SURVEYING_TECHNICAL_TERMS_EN_TW.md`](../../AU_SURVEYING_TECHNICAL_TERMS_EN_TW.md)；本檔僅保留脈絡與案例說明，請勿在此新增或修改定義。

本文件整理 AIYO 在基地分析、可行性研究（Feasibility）、DA 申請與 2D/3D 建模流程中常見的高程與空間測量詞彙，供工程、建築與產品團隊統一用語。

## 1. 地表與高程模型（DSM / DTM / DEM）

### DSM（Digital Surface Model，數值地表模型）
- **定義**：記錄地表**最頂層表面**的高程模型，包含建築物屋頂、樹冠、車輛、電線桿等所有地上物。
- **常見來源**：無人機空拍攝影測量（如 DJI + WebODM）、衛星立體影像、未濾除地上物的 LiDAR 第一回波（First Return）。
- **適用場景**：估算鄰房實際屋脊高度、樹冠遮蔭分析、現況實景視覺比對。
- **注意事項**：**不可直接當作地基開挖面或自然地表（NGL）使用**，否則會把既有舊屋屋頂高度誤判成地面高度。

### DTM（Digital Terrain Model，數值地形模型）
- **定義**：將建築物、樹木、車輛等地上物全部濾除後，只保留**純裸地（bare-earth）**表面的高程模型。
- **常見來源**：空載 LiDAR 地面點分類（如 NSW Spatial Services / ELVIS 1m–2m 裸地 DEM）、註冊測量師現場測量（Detail & Level Survey）。
- **適用場景**：地基設計、土方挖填估算、車道坡度檢核、排水設計、檢核 LEP 建築高度限制（HOB）。

### DEM（Digital Elevation Model，數值高程模型）
- **定義**：高程柵格模型的統稱。實務上各機構定義略有差異，但在澳洲政府圖資（Geoscience Australia ELVIS、NSW Spatial Services）中，標示為 DEM 的產品**通常指裸地 DTM**；使用前仍須核對中繼資料確認 `surface_type` 為 DTM 或 DSM。

---

## 2. 澳洲法定高程與法規基準（AHD / NGL / RL / FFL）

### AHD（Australian Height Datum，澳洲高程基準）
- **定義**：澳洲全國統一的海拔高程基準面（以 1966–1968 年澳洲大陸 30 個驗潮站平均海平面為 `0.000 m AHD`）。
- **重要性**：NSW DA 送件圖說、淹水規劃高程（Flood Planning Level, FPL）、排水設計與測量圖都必須標示為 `RL xx.xx m AHD`。消費級空拍機 GPS 產出的 WGS84 橢球高不可直接當作 AHD 使用。

### RL（Reduced Level，相對/換算高程）
- **定義**：相對於指定基準面（通常為 AHD）的垂直高度標註，例如 `RL 28.45`。

### NGL（Natural Ground Level，自然地表高程 / Existing Ground Level）
- **定義**：基地開發前的既有自然地表高度。
- **法規意義**：在 NSW Penrith LEP 2010 等規劃法規中，**建築高度限制（HOB, Height of Buildings）是由現況地表（existing ground level）垂直向上量測至建築最高點**，因此地表高程若差 0.5–1.0 m，可能直接影響是否違反 Clause 4.3 限高。

### FFL（Finished Floor Level，完成面樓板高程）
- **定義**：各樓層鋪面完成後的室內地板高程（例如 `G/F FFL RL 29.10`），用於檢核防洪最低地板高程（FPL）與無障礙坡道銜接。

---

## 3. 空拍測量精度指標（GSD / GCP / RTK）

### GSD（Ground Sample Distance，地面取樣距離）
- **定義**：空拍正射影像中「單一像素對應到真實地面的寬度」（例如 `GSD = 0.8 cm/px`）。
- **常見誤區**：GSD 代表**影像清晰度（解析度）**，**不等於**絕對地理定位精度。即使 GSD 達 `0.8 cm`，沒有控制點校正時，整張圖的 GPS 座標仍可能偏移 `1–3 m`。

### GCP（Ground Control Point，地面控制點）
- **定義**：在地面上預先量測精準座標（通常用專業 GNSS 測至公分級）的可辨識標記點，用來將空拍點雲校正對齊到真實地圖座標與 AHD 高程。

### RTK（Real-Time Kinematic，即時動態差分定位）
- **定義**：無人機或測量儀透過基地台即時修正衛星誤差的技術，可將空拍定位誤差由公尺級縮小至公分級（`±2–3 cm`）。
